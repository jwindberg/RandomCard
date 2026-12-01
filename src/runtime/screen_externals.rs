//! Externals that games and tours carried for the screen, the Finder and
//! the System Folder, built in under the same names. Cannons and Castles
//! carries all of them:
//!
//! - FullBalloons (Frédéric Rinaldi): Balloon Help on and off, and a hint
//!   balloon of the script's own (`showDirect`), taken away by `remove` or
//!   when the pointer leaves the part.
//! - Fade (Giles Kuntz's Fading XCMD): `fade in` darkens the screen to
//!   black, so a script can change things unseen, and `fade out` brings it
//!   back. The number after it is how slowly, in tenths of a second.
//! - DeskCover (Prisim's games and Squirt): `deskCover on, black` covered
//!   the Finder's desktop and other windows behind the card window, so the
//!   game was all there was; `deskCover off` took it away. Here the window
//!   fills the screen, the card centered on that color.
//! - maxDepth (Steve Checkley's ALS): the deepest screen's bits a pixel,
//!   so a stack colors itself only on a color screen. Today's show millions.
//! - ColorizeHC (ALS): `colorizeHC "colorfill", rect, "r,g,b"` colors a
//!   rectangle of the card as AddColor does, in front of its other colors;
//!   `colorizeHC "erase"` takes them away.
//! - SetMode (Rinaldi): switched the screen to so many colors or grays.
//!   Today's screens show millions, always, so it changes nothing.
//! - TDWindow (Dartmouth XCMDs): a field's text in a window of its own.
//! - SystemFolder (Dartmouth): the folder where settings go, as
//!   GetSysFolder answers.
//! - SetFInfo, TextRes, ResText (Rinaldi) and RInstall (Dartmouth): a
//!   file's Mac type and creator, and resources in its resource fork. Files
//!   today have neither, so setting them does nothing and reading answers
//!   empty.

use std::time::Duration;

use super::interp::{Interp, R};
use super::world::{Balloon, ScreenFade, ScriptWindow, WindowKind};

impl Interp {
    /// One of these functions' answer, or None if it isn't one.
    pub(super) fn screen_function(&mut self, name: &str, _args: &[String]) -> Option<R<String>> {
        Some(Ok(match name {
            "systemfolder" => super::settings::config_dir().map(|d| super::paths::folder(&d)).unwrap_or_default(),
            "restext" => String::new(),
            "maxdepth" => "32".into(),
            _ => return None,
        }))
    }

    /// Run one of these commands, or answer None if it isn't one.
    pub(super) fn screen_command(&mut self, name: &str, args: &[String]) -> Option<R<()>> {
        let arg = |i: usize| args.get(i).map(|a| a.trim().to_string()).unwrap_or_default();
        match name {
            "fullballoons" => Some(self.full_balloons(args)),
            "fade" => {
                let darker = !arg(0).eq_ignore_ascii_case("out");
                let tenths = arg(1).parse::<f32>().unwrap_or(3.0).clamp(0.0, 100.0);
                Some(self.fade(darker, tenths / 10.0))
            }
            "setmode" | "setfinfo" | "textres" | "rinstall" => {
                self.result.clear();
                Some(Ok(()))
            }
            "tdwindow" => Some(self.td_window(args)),
            "colorizehc" => Some(self.colorize_hc(args)),
            "deskcover" => {
                self.result.clear();
                let on = arg(0).eq_ignore_ascii_case("on");
                self.w().desk_cover = on.then(|| desk_color(&arg(1)));
                Some(Ok(()))
            }
            _ => None,
        }
    }

    /// FullBalloons isOn | on | off | showDirect, text [, point] | remove.
    fn full_balloons(&mut self, args: &[String]) -> R<()> {
        let arg = |i: usize| args.get(i).map(|a| a.trim().to_string()).unwrap_or_default();
        self.result.clear();
        match arg(0).to_ascii_lowercase().as_str() {
            "ison" => {
                let on = self.w().balloons_on;
                self.result = on.to_string();
            }
            "on" => self.w().balloons_on = true,
            "off" => self.w().balloons_on = false,
            "remove" => self.w().balloon = None,
            "showdirect" => {
                let text = args.get(1).cloned().unwrap_or_default();
                let mut w = self.w();
                // At the point given on the card, else where the pointer is.
                let at = crate::hypertalk::value::parse_point(&arg(2)).unwrap_or((w.mouse.x, w.mouse.y));
                w.balloon = (!text.trim().is_empty()).then_some(Balloon { text, at });
            }
            _ => {}
        }
        Ok(())
    }

    /// Fade the screen to black (`darker`) or back, over `seconds`, and wait
    /// for it, as the XCMD did.
    fn fade(&mut self, darker: bool, seconds: f32) -> R<()> {
        self.result.clear();
        {
            let mut w = self.w();
            let (now, _) = w.screen_fade.level();
            let to = if darker { 1.0 } else { 0.0 };
            w.screen_fade = ScreenFade { from: now, to, start: std::time::Instant::now(), seconds };
        }
        self.watch_pause(Duration::from_secs_f32(seconds))
    }

    /// ColorizeHC "colorfill", rect, color | "erase".
    fn colorize_hc(&mut self, args: &[String]) -> R<()> {
        use crate::model::Layer;
        use crate::model::color::{ColorItem, ColorTarget};
        let arg = |i: usize| args.get(i).map(|a| a.trim().to_string()).unwrap_or_default();
        self.result.clear();
        let mut w = self.w();
        let card = w.card_id;
        match arg(0).to_ascii_lowercase().as_str() {
            "colorfill" => {
                let (Some(rect), Some(color)) = (super::addcolor::parse_rect(&arg(1)), super::addcolor::parse_color16(&arg(2))) else {
                    drop(w);
                    return super::interp::err(format!("ColorizeHC needs a rectangle and a color like \"65535,0,0\", not \"{}\" and \"{}\"", arg(1), arg(2)));
                };
                let item = ColorItem { target: ColorTarget::Rect { rect, color, bevel: 0 }, enabled: true };
                w.addcolor.temp.push((card, Layer::Card, item));
            }
            "erase" => w.addcolor.temp.retain(|(c, _, _)| *c != card),
            other => {
                drop(w);
                self.result = format!("ColorizeHC can't {other}");
            }
        }
        Ok(())
    }

    /// TDWindow source, "field" | "text", rect, title: a window showing a
    /// field's text (source names the field), or the text itself, to read
    /// but not change. Its rect is the window's, on the screen.
    fn td_window(&mut self, args: &[String]) -> R<()> {
        let arg = |i: usize| args.get(i).cloned().unwrap_or_default();
        self.result.clear();
        let text = if arg(1).trim().eq_ignore_ascii_case("field") {
            match self.value_of(&arg(0)) {
                Ok(t) => t,
                Err(_) => {
                    self.result = format!("Error: no such field: {}", arg(0).trim());
                    return Ok(());
                }
            }
        } else {
            arg(0)
        };
        let n: Vec<i32> = arg(2).split(',').filter_map(|v| v.trim().parse::<f64>().ok().map(|f| f.round() as i32)).collect();
        let rect = match n[..] {
            [l, t, r, b] => crate::model::Rect::new(l, t, r, b),
            _ => crate::model::Rect::new(40, 40, 440, 300),
        };
        let title = if arg(3).trim().is_empty() { "Text".to_string() } else { arg(3).trim().to_string() };
        let window = ScriptWindow {
            name: title,
            kind: WindowKind::Text,
            text,
            rect,
            font: "Geneva".into(),
            size: 12,
            visible: true,
            dirty: false,
            locked: true,
            palette: None,
            apple: None,
            image: None,
            texas: None,
            dialoger: None,
        };
        let mut w = self.w();
        w.script_windows.retain(|t| !t.name.eq_ignore_ascii_case(&window.name));
        w.script_windows.push(window);
        Ok(())
    }
}

/// DeskCover's colors: black (the usual), white or gray.
fn desk_color(name: &str) -> (u8, u8, u8) {
    match name.trim().to_ascii_lowercase().as_str() {
        "white" => (255, 255, 255),
        "gray" | "grey" => (128, 128, 128),
        _ => (0, 0, 0),
    }
}
