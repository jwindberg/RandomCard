//! What scripts show over everything: a hint balloon (FullBalloons'
//! showDirect) and the screen fading to black and back (Fade).

use eframe::egui::{self, Color32};

impl super::App {
    /// A script's hint balloon (FullBalloons' showDirect) over everything,
    /// its tip at its point on the card; and the screen fading to black
    /// and back (Fade), over the whole window.
    pub(super) fn balloon_and_fade(&mut self, ctx: &egui::Context) {
        use egui::{FontId, Stroke, StrokeKind, pos2, vec2};
        let (balloon, (dark, fading)) = {
            let w = self.world();
            (w.balloon.clone(), w.screen_fade.level())
        };
        if let Some(b) = balloon {
            let painter = ctx.layer_painter(egui::LayerId::new(egui::Order::Tooltip, egui::Id::unique("hint balloon")));
            let tip = self.card_origin + vec2(b.at.0 as f32, b.at.1 as f32);
            let font = FontId::proportional(12.0);
            let galley = painter.layout(b.text.clone(), font, Color32::BLACK, 220.0);
            let pad = vec2(8.0, 6.0);
            let size = galley.size() + pad * 2.0;
            // The balloon sits above and to the right of its tip, or below
            // it near the top of the window.
            let screen = ctx.content_rect();
            let above = tip.y - 14.0 - size.y >= screen.top();
            let left = (tip.x - 16.0).clamp(screen.left() + 2.0, (screen.right() - size.x - 2.0).max(screen.left() + 2.0));
            let top = if above { tip.y - 14.0 - size.y } else { tip.y + 14.0 };
            let body = egui::Rect::from_min_size(pos2(left, top), size);
            let edge = Stroke::new(1.0, Color32::BLACK);
            painter.rect_filled(body, 6.0, Color32::WHITE);
            painter.rect_stroke(body, 6.0, edge, StrokeKind::Inside);
            let base_y = if above { body.bottom() - 0.5 } else { body.top() + 0.5 };
            let foot = tip.x.clamp(body.left() + 10.0, body.right() - 20.0);
            let tail = vec![pos2(foot, base_y), tip, pos2(foot + 10.0, base_y)];
            painter.add(egui::Shape::convex_polygon(tail.clone(), Color32::WHITE, Stroke::NONE));
            painter.line_segment([tail[0], tail[1]], edge);
            painter.line_segment([tail[1], tail[2]], edge);
            painter.galley(body.min + pad, galley, Color32::BLACK);
        }
        if dark > 0.0 {
            let painter = ctx.layer_painter(egui::LayerId::new(egui::Order::Debug, egui::Id::unique("screen fade")));
            painter.rect_filled(ctx.content_rect(), 0.0, Color32::from_black_alpha((dark.clamp(0.0, 1.0) * 255.0) as u8));
        }
        if fading {
            ctx.request_repaint();
        }
    }
}
