//! Printing: cards and text made into PDF documents, which open in the
//! system's viewer to print or save. HyperCard printed to the printer
//! directly; a PDF does the same job on any system, with no printer setup.

mod card;
pub use card::field_lines;
mod layout;
pub mod pdf;

use std::path::PathBuf;

use crate::model::{Id, Rect, Stack, TextAlign};
use card::Canvas;
use pdf::{Document, PAGE_HEIGHT, PAGE_WIDTH};

const MARGIN: f32 = 36.0;
const GAP: f32 = 18.0;

/// A document of cards at full size (smaller only if a card won't fit),
/// as many to a page as fit; `alone` puts each on a page of its own. With
/// `area`, only that part of each card is printed.
pub fn cards_pdf(stack: &Stack, cards: &[Id], alone: bool, area: Option<Rect>) -> Vec<u8> {
    let area = area.unwrap_or(Rect::new(0, 0, stack.width as i32, stack.height as i32));
    let (w, h) = ((area.right - area.left).max(1) as f32, (area.bottom - area.top).max(1) as f32);
    let scale = (1.0f32).min((PAGE_WIDTH - 2.0 * MARGIN) / w).min((PAGE_HEIGHT - 2.0 * MARGIN) / h);
    let per_page = if alone { 1 } else { (((PAGE_HEIGHT - 2.0 * MARGIN + GAP) / (h * scale + GAP)) as usize).max(1) };
    let mut doc = Document::new();
    for page in cards.chunks(per_page) {
        let mut c = Canvas { doc: &mut doc, ops: String::new() };
        for (i, &id) in page.iter().enumerate() {
            let x = ((PAGE_WIDTH - w * scale) / 2.0).round();
            let top = MARGIN + i as f32 * (h * scale + GAP);
            // Card coordinates: y down from the card's top left.
            c.ops.push_str(&format!("q {scale} 0 0 -{scale} {x} {} cm\n", PAGE_HEIGHT - top));
            c.ops.push_str(&format!("0 0 {w} {h} re W n 1 0 0 1 {} {} cm\n", -area.left, -area.top));
            card::draw_card(&mut c, stack, id);
            c.ops.push_str(&format!("1 0 0 1 {} {} cm\n", area.left, area.top));
            // A hairline round the card's edge.
            c.ops.push_str(&format!("0.6 G 0.5 w -0.25 -0.25 {} {} re S\nQ\n", w + 0.5, h + 0.5));
        }
        let ops = std::mem::take(&mut c.ops);
        doc.add_page(&ops);
    }
    doc.finish()
}

/// A document of plain text in one font, size and style.
pub fn text_pdf_in(text: &str, font: &str, size: u32, style: &str) -> Vec<u8> {
    text_pdf_with(text, &TextPrint { font: font.into(), size, style: style.into(), ..TextPrint::default() })
}

/// How `print "text"` sets its text: HyperCard's printTextFont,
/// printTextSize, printTextStyle, printTextAlign, printTextHeight and
/// printMargins (left, top, right, bottom, added to the page's own).
#[derive(Clone, Debug)]
pub struct TextPrint {
    pub font: String,
    pub size: u32,
    pub style: String,
    pub align: TextAlign,
    /// Every line this high, or by the size if `None`.
    pub height: Option<u32>,
    pub margins: [i32; 4],
}

impl Default for TextPrint {
    fn default() -> TextPrint {
        TextPrint { font: "Geneva".into(), size: 10, style: "plain".into(), align: TextAlign::Left, height: None, margins: [0; 4] }
    }
}

impl TextPrint {
    /// The line height: as set, or the size's own, 4/3 of it rounded down
    /// (10 gives 13, 12 gives 16), as in HyperCard.
    pub fn line_height(&self) -> u32 {
        self.height.unwrap_or(self.size * 4 / 3)
    }
}

/// A document of plain text, set as `how` says, wrapped and paginated.
pub fn text_pdf_with(text: &str, how: &TextPrint) -> Vec<u8> {
    let [ml, mt, mr, mb] = how.margins.map(|m| m.max(0) as f32);
    let (left, top) = (MARGIN + ml, MARGIN + mt);
    let width = (PAGE_WIDTH - 2.0 * MARGIN - ml - mr).max(36.0);
    let setting = layout::Setting {
        font: &how.font,
        size: how.size,
        style: &how.style,
        align: how.align,
        wrap: true,
        line_height: how.height,
    };
    let lines = layout::layout(text, &[], &setting, width);
    let mut doc = Document::new();
    let page_height = (PAGE_HEIGHT - 2.0 * MARGIN - mt - mb).max(36.0);
    let mut start = 0;
    while start < lines.len() || doc.page_count() == 0 {
        let first_top = lines.get(start).map_or(0.0, |l| l.top);
        let end = (start..lines.len()).find(|&i| lines[i].top + lines[i].height - first_top > page_height).unwrap_or(lines.len());
        let end = end.max(start + 1).min(lines.len());
        let page: Vec<layout::Line> = lines[start..end]
            .iter()
            .map(|l| layout::Line { top: l.top - first_top, baseline: l.baseline - first_top, ..l.clone() })
            .collect();
        let mut c = Canvas { doc: &mut doc, ops: format!("q 1 0 0 -1 {left} {} cm\n", PAGE_HEIGHT - top) };
        c.text_lines(&page);
        c.ops.push_str("Q\n");
        let ops = std::mem::take(&mut c.ops);
        doc.add_page(&ops);
        start = end;
    }
    doc.finish()
}

/// Write a document where it can be found again, named after what it holds.
pub fn save(name: &str, pdf: &[u8]) -> Result<PathBuf, String> {
    let dir = std::env::temp_dir().join("RandomCard");
    std::fs::create_dir_all(&dir).map_err(|e| format!("Can't print: {e}"))?;
    let safe: String = name.chars().map(|c| if c.is_alphanumeric() || c == ' ' || c == '-' { c } else { '_' }).collect();
    let path = dir.join(format!("{}.pdf", safe.trim()));
    std::fs::write(&path, pdf).map_err(|e| format!("Can't print: {e}"))?;
    Ok(path)
}

/// Open a document in the system's viewer, to print it from there. A URL
/// (`mailto:`, `https:`) opens in the program that handles it.
pub fn open_in_viewer(path: &std::path::Path) -> Result<(), String> {
    let mut cmd = if cfg!(target_os = "macos") {
        std::process::Command::new("open")
    } else if cfg!(target_os = "windows") {
        let mut c = std::process::Command::new("cmd");
        c.args(["/C", "start", ""]);
        c
    } else {
        std::process::Command::new("xdg-open")
    };
    cmd.arg(path).spawn().map(|_| ()).map_err(|e| format!("Can't open {}: {e}", path.display()))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn prints_cards_and_text() {
        let s = Stack::demo();
        let ids: Vec<Id> = s.cards.iter().map(|c| c.id).collect();
        let pdf = String::from_utf8_lossy(&cards_pdf(&s, &ids, false, None)).to_string();
        // Two 512×342 cards fit on a Letter page.
        assert!(pdf.contains(&format!("/Count {}", ids.len().div_ceil(2))), "{}", &pdf[pdf.len() - 300..]);
        assert!(pdf.contains("/BaseFont /Helvetica"));
        let one = String::from_utf8_lossy(&cards_pdf(&s, &ids[..1], true, None)).to_string();
        assert!(one.contains("/Count 1"));
        let long = "word ".repeat(5000);
        let text = String::from_utf8_lossy(&text_pdf_with(&long, &TextPrint::default())).to_string();
        assert!(!text.contains("/Count 1 ") && text.contains("/Count "));
    }
}
