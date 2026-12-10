//! The joint view of the app (B-024, D19): a panel beside the stage that
//! shows the picked part and its children alone and large, at the pose on
//! the stage. A limit dial on it shows the allowed arc of the joint, the
//! turn now, and whether the turn is inside the two limit lines.
//!
//! A drag on the picture poses the part as a drag on the stage does
//! (B-037, D23): the panel gives the stage a mouse that moves as the
//! drag does, scaled to the stage. A click on a child part picks it.

use crate::puppet::{Channel, Closeup, Dial, Edge, Session};
use eframe::egui;
use std::f32::consts::TAU;

#[derive(Default)]
pub struct JointView {
    texture: Option<egui::TextureHandle>,
    /// The serial number of the picture that the texture holds.
    shown: Option<u64>,
    /// While a drag on the picture holds the button: where the mouse of
    /// the stage is, in pixels of the stage picture (B-037).
    mouse: Option<(f32, f32)>,
}

/// The name of the joint view's picture, for the window tests (B-037).
pub const JOINT_VIEW_LABEL: &str = "The joint view: drag to pose, click a part to pick it";

const GREEN: egui::Color32 = egui::Color32::from_rgb(60, 190, 90);
const RED: egui::Color32 = egui::Color32::from_rgb(230, 50, 40);
const YELLOW: egui::Color32 = egui::Color32::from_rgb(240, 200, 40);
const NEEDLE: egui::Color32 = egui::Color32::from_rgb(40, 120, 240);

impl JointView {
    /// Forgets the picture of the last session.
    pub fn forget(&mut self) {
        self.texture = None;
        self.shown = None;
        self.mouse = None;
    }

    /// Puts a drag of the joint view in the stage's input: the drag
    /// poses as a drag on the stage does (B-037).
    pub fn steer(&self, input: &mut crate::puppet::Input) {
        if let Some((x, y)) = self.mouse {
            input.mouse_down = true;
            (input.mouse_x, input.mouse_y) = (x, y);
            input.in_joint_view = true;
        }
    }

    pub fn show(&mut self, ui: &mut egui::Ui, s: &mut Session) {
        let (name, n, of) = s.joint();
        if of == 0 {
            ui.label("This scene has no joints.");
            return;
        }
        ui.heading(format!("{name} ({n}/{of})"));
        channel_form(ui, s);
        let turning = s.channel() == (Channel::Turn, false);
        let dial = s.dial();
        let side = ui.available_width().max(64.0);
        let ppp = ui.ctx().pixels_per_point();
        let px = (side * ppp) as u32;
        let Some(c) = s.closeup(px, px) else {
            ui.label("The joint shows after the first picture.");
            return;
        };
        self.update(ui.ctx(), c);
        let (rect, response) =
            ui.allocate_exact_size(egui::vec2(side, side), egui::Sense::click_and_drag());
        response
            .widget_info(|| egui::WidgetInfo::labeled(egui::Role::Image, true, JOINT_VIEW_LABEL));
        if let Some(t) = &self.texture {
            let uv = egui::Rect::from_min_max(egui::pos2(0.0, 0.0), egui::pos2(1.0, 1.0));
            ui.painter().image(t.id(), rect, uv, egui::Color32::WHITE);
        }
        let k = side / c.w as f32;
        let pin = rect.min + egui::vec2(c.pin.0, c.pin.1) * k;
        let picture_per_px = c.picture_per_px;
        if turning {
            draw_dial(ui.painter(), pin, c.radius * k, c, &dial);
        }
        // A drag with the left button poses (B-037). The stage turns the
        // drag into a turn, a squash or a move, with its limits, auto-key
        // and undo. The mouse of the stage moves as the drag does, scaled
        // to the stage: a part that moves follows the mouse in this view.
        if response.dragged_by(egui::PointerButton::Primary) {
            let d = response.drag_delta() / k * picture_per_px;
            let (x, y) = self.mouse.unwrap_or((0.0, 0.0));
            self.mouse = Some((x + d.x, y + d.y));
            ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
        } else {
            self.mouse = None;
        }
        // A click picks the part under the mouse: a child of the part.
        if response.clicked()
            && let Some(p) = response.interact_pointer_pos()
        {
            let p = (p - rect.min) / k;
            s.pick_in_closeup(p.x, p.y);
        }
        ui.add_space(4.0);
        ui.small("Here too: drag to pose, click a part to pick it.");
        if !turning {
            // The dial is of the turn of a part (B-025).
            ui.small("Stage: the wheel zooms, a right drag moves the view, 0 shows all.");
            return;
        }
        for (text, colour) in dial_text(&dial) {
            match colour {
                Some(c) => ui.colored_label(c, egui::RichText::new(text).strong()),
                None => ui.label(text),
            };
        }
        ui.add_space(4.0);
        ui.small(
            "Green arc: the turns that the limit allows. Red: past the limit. \
             Blue: the turn now. Yellow: the two limit lines (broken when unlocked).",
        );
        ui.small("Stage: the wheel zooms, a right drag moves the view, 0 shows all.");
    }

    fn update(&mut self, ctx: &egui::Context, c: &Closeup) {
        let key = c.serial;
        if self.texture.is_some() && self.shown == Some(key) {
            return;
        }
        let pixels = c
            .buf
            .iter()
            .map(|&p| egui::Color32::from_rgb((p >> 16) as u8, (p >> 8) as u8, p as u8))
            .collect();
        let image = egui::ColorImage::new([c.w as usize, c.h as usize], pixels);
        match &mut self.texture {
            Some(t) => t.set(image, egui::TextureOptions::LINEAR),
            None => {
                self.texture = Some(ctx.load_texture("joint", image, egui::TextureOptions::LINEAR))
            }
        }
        self.shown = Some(key);
    }
}

/// What a pose sets (B-025): the channel, the part or the whole puppet,
/// and the value, which Mikey can also type when paused.
fn channel_form(ui: &mut egui::Ui, s: &mut Session) {
    let (mut ch, mut whole) = s.channel();
    ui.horizontal_wrapped(|ui| {
        ui.radio_value(&mut ch, Channel::Turn, "Turn");
        ui.radio_value(&mut ch, Channel::Scale, "Squash and stretch");
        ui.radio_value(&mut ch, Channel::Move, "Move");
    });
    ui.checkbox(&mut whole, "The whole puppet");
    s.set_channel(ch, whole);
    let mut auto = s.auto_key();
    let label = "Auto-key: a pose keys itself (A)";
    if ui.checkbox(&mut auto, label).changed() {
        s.set_auto_key(auto);
    }
    if !auto {
        ui.colored_label(
            egui::Color32::from_rgb(230, 40, 40),
            format!(
                "Free poses: {}. Nothing is keyed or saved; K keys one.",
                s.free_poses()
            ),
        );
    }
    ui.label(format!("{}: {}", s.target_name(), s.channel_name()));
    let mut v = s.value();
    let paused = (!s.playing() || !s.auto_key()) && !s.recording();
    let changed = ui
        .add_enabled_ui(paused, |ui| match ch {
            Channel::Turn => ui
                .add(egui::DragValue::new(&mut v[0]).speed(0.5).suffix("°"))
                .changed(),
            Channel::Scale => {
                let x = ui.add(
                    egui::DragValue::new(&mut v[0])
                        .speed(0.002)
                        .prefix("x ")
                        .max_decimals(3),
                );
                let y = ui.add(
                    egui::DragValue::new(&mut v[1])
                        .speed(0.002)
                        .prefix("y ")
                        .max_decimals(3),
                );
                x.changed() || y.changed()
            }
            Channel::Move => {
                let x = ui.add(
                    egui::DragValue::new(&mut v[0])
                        .speed(0.5)
                        .prefix("x ")
                        .max_decimals(1),
                );
                let y = ui.add(
                    egui::DragValue::new(&mut v[1])
                        .speed(0.5)
                        .prefix("y ")
                        .max_decimals(1),
                );
                x.changed() || y.changed()
            }
        })
        .inner;
    if changed {
        s.set_value(v);
    }
    let help = match ch {
        Channel::Turn => "Drag up or down on the stage, or hold Up or Down.",
        Channel::Scale => {
            "Drag right for wider, up for taller, or hold Up or Down. 1 is the rig's size."
        }
        Channel::Move => "The part follows a drag on the stage. Up and Down move it up and down.",
    };
    ui.small(help);
    ui.small(
        "A drag while it plays records a take. Paused: K sets the key, X deletes it. C and W switch.",
    );
    ui.separator();
}

/// The dial: an arc around the pin, green where the limit allows the
/// turn and red where it does not, the two limit lines, and a needle at
/// the turn now.
fn draw_dial(p: &egui::Painter, pin: egui::Pos2, radius: f32, c: &Closeup, d: &Dial) {
    let r = radius * 0.97;
    let at = |a: f32, r: f32| pin + egui::vec2(a.cos(), a.sin()) * r;
    let arc = |a0: f32, a1: f32, colour: egui::Color32| {
        let steps = ((a1 - a0).abs() / TAU * 120.0).ceil().max(2.0) as usize;
        let pts: Vec<egui::Pos2> = (0..=steps)
            .map(|i| at(a0 + (a1 - a0) * i as f32 / steps as f32, r))
            .collect();
        p.add(egui::Shape::line(pts, egui::Stroke::new(6.0, colour)));
    };
    let ang = |v: f32| c.angle(v, d.cur);
    match d.limit {
        Some(l) if l.hi - l.lo < 360.0 => {
            let (a0, a1) = (ang(l.lo), ang(l.hi));
            // The allowed arc, from lo to hi in the direction of a larger
            // turn; the rest of the circle is red.
            let span = c.sign * (l.hi - l.lo).to_radians();
            arc(a0, a0 + span, GREEN.gamma_multiply(0.8));
            arc(a0 + span, a0 + c.sign * TAU, RED.gamma_multiply(0.6));
            for (a, label) in [(a0, l.lo), (a1, l.hi)] {
                let end = at(a, radius * 1.02);
                let stroke = egui::Stroke::new(2.0, YELLOW);
                if l.locked {
                    p.line_segment([pin, end], stroke);
                } else {
                    p.extend(egui::Shape::dashed_line(&[pin, end], stroke, 8.0, 6.0));
                }
                p.text(
                    at(a, radius * 0.8),
                    egui::Align2::CENTER_CENTER,
                    format!("{label:.0}°"),
                    egui::FontId::proportional(13.0),
                    egui::Color32::BLACK,
                );
            }
        }
        Some(_) => arc(0.0, TAU, GREEN.gamma_multiply(0.8)),
        None => arc(0.0, TAU, egui::Color32::GRAY),
    }
    // The needle at the turn now: red when it is past the limit.
    let past = d.limit.and_then(|l| l.past(d.cur));
    let colour = if past.is_some() || d.stopped.is_some() {
        RED
    } else {
        NEEDLE
    };
    p.line_segment(
        [pin, at(ang(d.cur), radius * 0.95)],
        egui::Stroke::new(3.0, colour),
    );
    p.circle_filled(pin, 5.0, colour);
}

/// The lines under the dial, and a colour for a warning.
fn dial_text(d: &Dial) -> Vec<(String, Option<egui::Color32>)> {
    let mut out = vec![(format!("turn now {:.1}°", d.cur), None)];
    let Some(l) = d.limit else {
        out.push(("no limit (N sets one at this turn)".into(), None));
        return out;
    };
    let lock = if l.locked { "locked" } else { "UNLOCKED" };
    out.push((format!("limit {:.0}° to {:.0}°, {lock}", l.lo, l.hi), None));
    let edge = |e: Edge| match e {
        Edge::Lo => format!("the low line ({:.0}°)", l.lo),
        Edge::Hi => format!("the high line ({:.0}°)", l.hi),
    };
    if let Some(e) = d.stopped {
        out.push((format!("STOPPED at {}", edge(e)), Some(RED)));
    }
    match l.past(d.cur) {
        Some(e) => {
            let by = match e {
                Edge::Lo => l.lo - d.cur,
                Edge::Hi => d.cur - l.hi,
            };
            out.push((format!("outside: past {} by {by:.1}°", edge(e)), Some(RED)));
        }
        None => out.push((
            format!(
                "inside: {:.1}° from the low line, {:.1}° from the high line",
                d.cur - l.lo,
                l.hi - d.cur
            ),
            Some(GREEN),
        )),
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::puppet::Limit;

    fn limit() -> Option<Limit> {
        Some(Limit {
            lo: -25.0,
            hi: 25.0,
            locked: true,
        })
    }

    #[test]
    fn the_text_says_which_side_of_the_lines_the_turn_is_on() {
        let inside = dial_text(&Dial {
            cur: 10.0,
            limit: limit(),
            stopped: None,
        });
        assert!(inside.last().unwrap().0.starts_with("inside: 35.0°"));
        let past = dial_text(&Dial {
            cur: 40.0,
            limit: limit(),
            stopped: None,
        });
        assert!(
            past.last()
                .unwrap()
                .0
                .contains("past the high line (25°) by 15.0°")
        );
        let stopped = dial_text(&Dial {
            cur: -25.0,
            limit: limit(),
            stopped: Some(Edge::Lo),
        });
        assert!(
            stopped
                .iter()
                .any(|(t, _)| t == "STOPPED at the low line (-25°)")
        );
    }
}
