//! The scene view of the app: shows the picture of a `Session` and turns
//! the keys and the mouse into its `Input`. The keys are the keys of
//! `bent puppet` (`puppet::HELP`), except Esc: the app quits from its menu.

use super::Mode;
use crate::puppet::{Act, Grab, Input, Session};
use eframe::egui;

#[derive(Default)]
pub struct View {
    texture: Option<egui::TextureHandle>,
    /// The size of the free space for the picture, from the last frame.
    room: Option<egui::Vec2>,
    /// The zoom of the stage (B-024): 1 shows all of it. 0 means 1.
    zoom: f32,
    /// The point of the picture in the middle of the view, from 0 to 1.
    /// None is the middle of the picture.
    centre: Option<egui::Pos2>,
    /// Where the picture is in the window, from the last frame.
    #[cfg(test)]
    rect: Option<egui::Rect>,
}

/// The largest zoom of the stage.
const MAX_ZOOM: f32 = 8.0;
/// The zoom changes by this factor for each notch of the mouse wheel.
const ZOOM_STEP: f32 = 1.25;

/// The smallest and the largest picture width. A wider picture is sharper
/// but slower to draw.
const MIN_WIDTH: u32 = 480;
const MAX_WIDTH: u32 = 960;

impl View {
    /// The picture width for a new session: the free width, in steps of
    /// 160 pixels, from `MIN_WIDTH` to `MAX_WIDTH`.
    pub fn picture_width(&self) -> u32 {
        let Some(room) = self.room else { return 800 };
        let fit = room.x.min(room.y * 4.0 / 3.0).max(0.0) as u32;
        (fit / 160 * 160).clamp(MIN_WIDTH, MAX_WIDTH)
    }

    /// Forgets the picture of the last session.
    pub fn forget(&mut self) {
        self.texture = None;
        self.reset_zoom();
    }

    /// Shows all of the stage again.
    pub fn reset_zoom(&mut self) {
        self.zoom = 1.0;
        self.centre = None;
    }

    #[cfg(test)]
    pub fn picture_rect(&self) -> egui::Rect {
        self.rect.expect("the view was shown")
    }

    /// The zoom, as text for the status line. Empty at no zoom.
    pub fn zoom_text(&self) -> String {
        let z = self.zoom.max(1.0);
        if z > 1.0 {
            format!("zoom {z:.1}x (0 shows all)")
        } else {
            String::new()
        }
    }

    /// The part of the stage that the session draws (D30): the session
    /// draws the stage again at the zoom, so that it stays sharp.
    pub fn zoom(&self) -> crate::stage::Zoom {
        let uv = self.shown_uv();
        crate::stage::Zoom {
            zoom: self.zoom.max(1.0),
            at: [uv.left(), uv.top()],
        }
    }

    /// The part of the stage that shows, from 0 to 1.
    fn shown_uv(&self) -> egui::Rect {
        let z = self.zoom.max(1.0);
        let half = 0.5 / z;
        let c = self.centre.unwrap_or(egui::pos2(0.5, 0.5));
        let c = egui::pos2(c.x.clamp(half, 1.0 - half), c.y.clamp(half, 1.0 - half));
        egui::Rect::from_center_size(c, egui::vec2(2.0 * half, 2.0 * half))
    }

    /// Zooms by `factor` and keeps the picture point `at` (0 to 1) under
    /// the mouse.
    fn zoom_by(&mut self, factor: f32, at: egui::Pos2) {
        let uv = self.shown_uv();
        let z = (self.zoom.max(1.0) * factor).clamp(1.0, MAX_ZOOM);
        let size = 1.0 / z;
        // Where `at` is in the view, from 0 to 1, stays the same.
        let fx = (at.x - uv.left()) / uv.width();
        let fy = (at.y - uv.top()) / uv.height();
        let left = at.x - fx * size;
        let top = at.y - fy * size;
        self.zoom = z;
        self.centre = Some(egui::pos2(left + size / 2.0, top + size / 2.0));
        // Hold the centre in the picture.
        self.centre = Some(self.shown_uv().center());
    }

    /// Puts the new picture of the session on the screen.
    pub fn update(&mut self, ctx: &egui::Context, s: &Session) {
        let pixels = s
            .buf
            .iter()
            .map(|&p| egui::Color32::from_rgb((p >> 16) as u8, (p >> 8) as u8, p as u8))
            .collect();
        let image = egui::ColorImage::new([s.w as usize, s.h as usize], pixels);
        match &mut self.texture {
            Some(t) => t.set(image, egui::TextureOptions::LINEAR),
            None => {
                self.texture = Some(ctx.load_texture("scene", image, egui::TextureOptions::LINEAR))
            }
        }
    }

    /// True while a key or the mouse button is held: the scene must step
    /// again soon, even when it is paused.
    pub fn busy(&self, ctx: &egui::Context) -> bool {
        ctx.input(|i| {
            i.pointer.primary_down()
                || i.key_down(egui::Key::ArrowUp)
                || i.key_down(egui::Key::ArrowDown)
        })
    }

    /// Shows the picture, as large as fits at 4:3, and reads the input.
    /// `keys`: false while a question waits, so that keys do nothing.
    pub fn show(&mut self, ui: &mut egui::Ui, s: &Session, mode: Mode, keys: bool) -> Input {
        let room = ui.available_size();
        self.room = Some(room);
        let scale = (room.x / s.w as f32).min(room.y / s.h as f32).max(0.1);
        let size = egui::vec2(s.w as f32 * scale, s.h as f32 * scale);
        let (rect, response) = ui.allocate_exact_size(room, egui::Sense::click_and_drag());
        let rect = egui::Rect::from_center_size(rect.center(), size);
        #[cfg(test)]
        {
            self.rect = Some(rect);
        }
        // Zoom and pan (B-024): the wheel zooms in Play and Puppet mode
        // (in Cast mode it scales the puppet), a drag with the right or
        // the middle button moves the view, and 0 shows all.
        if keys && response.hovered() {
            let at = ui.input(|i| i.pointer.latest_pos()).map(|p| {
                let uv = self.shown_uv();
                egui::pos2(
                    uv.left() + (p.x - rect.left()) / rect.width() * uv.width(),
                    uv.top() + (p.y - rect.top()) / rect.height() * uv.height(),
                )
            });
            let wheel: Vec<f32> = ui.input(|i| {
                i.events
                    .iter()
                    .filter_map(|e| match e {
                        egui::Event::MouseWheel { delta, .. } => Some(delta.y),
                        _ => None,
                    })
                    .collect()
            });
            if !matches!(mode, Mode::Cast | Mode::Camera)
                && let Some(at) = at
            {
                for d in wheel {
                    if d > 0.0 {
                        self.zoom_by(ZOOM_STEP, at);
                    } else if d < 0.0 {
                        self.zoom_by(1.0 / ZOOM_STEP, at);
                    }
                }
            }
        }
        if response.dragged_by(egui::PointerButton::Secondary)
            || response.dragged_by(egui::PointerButton::Middle)
        {
            let uv = self.shown_uv();
            let d = response.drag_delta();
            let c = uv.center();
            self.centre = Some(egui::pos2(
                c.x - d.x / rect.width() * uv.width(),
                c.y - d.y / rect.height() * uv.height(),
            ));
            self.centre = Some(self.shown_uv().center());
            ui.ctx().set_cursor_icon(egui::CursorIcon::AllScroll);
        }
        if keys && ui.input(|i| i.key_pressed(egui::Key::Num0)) {
            self.reset_zoom();
        }
        // The picture is the zoomed stage already (D30): it fills the view.
        let all = egui::Rect::from_min_max(egui::pos2(0.0, 0.0), egui::pos2(1.0, 1.0));
        if let Some(t) = &self.texture {
            ui.painter().image(t.id(), rect, all, egui::Color32::WHITE);
        }
        if let Some(f) = s.camera_frame() {
            paint_frame(ui.painter(), rect, f, s.w as f32, s.h as f32);
        }
        // The mouse position in picture pixels.
        let to_picture = |p: egui::Pos2| {
            let x = (p.x - rect.left()) / rect.width() * s.w as f32;
            let y = (p.y - rect.top()) / rect.height() * s.h as f32;
            (
                x.clamp(0.0, s.w as f32 - 1.0),
                y.clamp(0.0, s.h as f32 - 1.0),
            )
        };
        // A press on the stage takes the keys back from a text box.
        if response.is_pointer_button_down_on() {
            response.request_focus();
        }
        // The view keeps the keys: Tab and the arrows do not move the
        // focus to the menu.
        if keys {
            response.request_focus();
            ui.memory_mut(|m| {
                m.set_focus_lock_filter(
                    response.id,
                    egui::EventFilter {
                        tab: true,
                        horizontal_arrows: true,
                        vertical_arrows: true,
                        escape: false,
                    },
                )
            });
        }
        let mut input = Input::default();
        if !keys {
            return input;
        }
        let puppet = mode == Mode::Puppet;
        let cast = mode == Mode::Cast;
        let camera = mode == Mode::Camera;
        ui.input(|i| {
            for e in &i.events {
                let egui::Event::Key {
                    key,
                    pressed: true,
                    repeat,
                    modifiers,
                    ..
                } = e
                else {
                    continue;
                };
                if let Some(act) = act_of(*key, modifiers.shift, *repeat, mode) {
                    input.acts.push(act);
                }
            }
            // The mouse wheel scales the picked puppet (B-019), or takes the
            // camera closer (B-042).
            // One step for each wheel event, so one notch is one step.
            if (cast || camera) && response.hovered() {
                for e in &i.events {
                    if let egui::Event::MouseWheel { delta, .. } = e {
                        if delta.y > 0.0 {
                            input.acts.push(Act::Bigger);
                        } else if delta.y < 0.0 {
                            input.acts.push(Act::Smaller);
                        }
                    }
                }
            }
            if puppet {
                input.up = i.key_down(egui::Key::ArrowUp);
                input.down = i.key_down(egui::Key::ArrowDown);
            }
        });
        // Only the left button poses and moves: the others pan.
        let left_down = response.is_pointer_button_down_on()
            && ui.input(|i| i.pointer.button_down(egui::PointerButton::Primary));
        if cast || (s.is_drawing() && !puppet && !camera) {
            input.mouse_down = left_down;
            if let Some(p) = ui.input(|i| i.pointer.latest_pos()) {
                (input.mouse_x, input.mouse_y) = to_picture(p);
            }
            if input.mouse_down {
                ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
            }
        }
        if camera {
            input.mouse_down = left_down;
            if let Some(p) = ui.input(|i| i.pointer.latest_pos()) {
                (input.mouse_x, input.mouse_y) = to_picture(p);
                let held = s.camera_dragging();
                let over = held.or_else(|| {
                    s.camera_grab(input.mouse_x, input.mouse_y)
                        .filter(|_| response.hovered())
                });
                match over {
                    Some(Grab::Corner(x, y)) if x == y => {
                        ui.ctx().set_cursor_icon(egui::CursorIcon::ResizeNwSe)
                    }
                    Some(Grab::Corner(..)) => {
                        ui.ctx().set_cursor_icon(egui::CursorIcon::ResizeNeSw)
                    }
                    Some(Grab::Frame) => ui.ctx().set_cursor_icon(egui::CursorIcon::Move),
                    None => {}
                }
            }
        }
        if puppet {
            input.mouse_down = left_down;
            if let Some(p) = ui.input(|i| i.pointer.latest_pos()) {
                // The mouse position in picture pixels, held to the picture.
                (input.mouse_x, input.mouse_y) = to_picture(p);
                // A hand over a limit line: it can be dragged (B-017).
                let on_edge =
                    response.hovered() && s.edge_at(input.mouse_x, input.mouse_y).is_some();
                if s.dragging_edge() {
                    ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
                } else if on_edge {
                    ui.ctx().set_cursor_icon(egui::CursorIcon::Grab);
                }
            }
        }
        input
    }
}

/// The camera's frame on the stage (B-042): dark outside of it, a yellow
/// line around it and a handle at each corner. `f` is left, top, width
/// and height in picture pixels, in a picture of `w` by `h`.
fn paint_frame(p: &egui::Painter, rect: egui::Rect, f: [f32; 4], w: f32, h: f32) {
    let at = |x: f32, y: f32| {
        egui::pos2(
            rect.left() + x / w * rect.width(),
            rect.top() + y / h * rect.height(),
        )
    };
    let frame = egui::Rect::from_min_max(at(f[0], f[1]), at(f[0] + f[2], f[1] + f[3]));
    let p = p.with_clip_rect(rect);
    let inner = frame.intersect(rect);
    let dark = egui::Color32::from_black_alpha(130);
    if inner.is_positive() {
        for (min, max) in [
            (rect.min, egui::pos2(rect.right(), inner.top())),
            (egui::pos2(rect.left(), inner.bottom()), rect.max),
            (
                egui::pos2(rect.left(), inner.top()),
                egui::pos2(inner.left(), inner.bottom()),
            ),
            (
                egui::pos2(inner.right(), inner.top()),
                egui::pos2(rect.right(), inner.bottom()),
            ),
        ] {
            p.rect_filled(egui::Rect::from_min_max(min, max), 0.0, dark);
        }
    }
    let yellow = egui::Color32::from_rgb(255, 212, 0);
    // A dark line under the yellow one, so that it shows on white paper.
    for (width, colour) in [(4.0, egui::Color32::from_black_alpha(160)), (2.0, yellow)] {
        p.rect_stroke(
            frame,
            0.0,
            egui::Stroke::new(width, colour),
            egui::StrokeKind::Middle,
        );
    }
    for c in [
        frame.left_top(),
        frame.right_top(),
        frame.left_bottom(),
        frame.right_bottom(),
    ] {
        p.circle(
            c,
            6.0,
            yellow,
            egui::Stroke::new(1.5, egui::Color32::from_black_alpha(200)),
        );
    }
}

/// The act of a key. A held key repeats only the acts that step.
fn act_of(key: egui::Key, shift: bool, repeat: bool, mode: Mode) -> Option<Act> {
    use egui::Key as K;
    let cast = mode == Mode::Cast;
    let camera = mode == Mode::Camera;
    let act = match key {
        K::PageUp if cast => Act::Front,
        K::PageDown if cast => Act::Behind,
        K::Plus | K::Equals if cast || camera => Act::Bigger,
        K::Minus if cast || camera => Act::Smaller,
        K::Delete if cast => Act::Remove,
        K::R if cast && shift => Act::TurnLeft,
        K::R if cast => Act::TurnRight,
        K::F if cast => Act::Flip,
        K::B if cast => Act::FreeBackground,
        K::Space => Act::PlayPause,
        K::Home => Act::Start,
        K::ArrowLeft => Act::Back,
        K::ArrowRight => Act::On,
        K::S => Act::Save,
        K::Tab if shift => Act::LastJoint,
        K::Tab => Act::NextJoint,
        K::P if shift => Act::LastProp,
        K::P => Act::NextProp,
        K::H => Act::Light,
        K::OpenBracket => Act::LastKey,
        K::CloseBracket => Act::NextKey,
        K::Z => Act::Undo,
        K::K => Act::SetKey,
        K::X | K::Delete => Act::DeleteKey,
        K::L if shift => Act::NoLimit,
        K::L => Act::Lock,
        K::N => Act::Near,
        K::C => Act::NextChannel,
        K::W => Act::Whole,
        K::A => Act::AutoKey,
        _ => return None,
    };
    let steps = matches!(
        act,
        Act::Back
            | Act::On
            | Act::LastKey
            | Act::NextKey
            | Act::Bigger
            | Act::Smaller
            | Act::TurnRight
            | Act::TurnLeft
    );
    if repeat && !steps {
        return None;
    }
    let play = matches!(act, Act::PlayPause | Act::Start | Act::Back | Act::On);
    let cast_act = matches!(
        act,
        Act::NextJoint
            | Act::LastJoint
            | Act::NextProp
            | Act::LastProp
            | Act::Front
            | Act::Behind
            | Act::Bigger
            | Act::Smaller
            | Act::Remove
            | Act::TurnRight
            | Act::TurnLeft
            | Act::Flip
            | Act::FreeBackground
            | Act::Undo
            | Act::Save
            | Act::Light
    );
    let camera_act = matches!(
        act,
        Act::LastKey
            | Act::NextKey
            | Act::SetKey
            | Act::DeleteKey
            | Act::Bigger
            | Act::Smaller
            | Act::Undo
            | Act::Save
    );
    let ok = match mode {
        Mode::Play => play,
        Mode::Puppet => true,
        Mode::Cast => play || cast_act,
        Mode::Camera => play || camera_act,
    };
    ok.then_some(act)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn play_mode_has_only_the_play_keys() {
        assert_eq!(
            act_of(egui::Key::Space, false, false, Mode::Play),
            Some(Act::PlayPause)
        );
        assert_eq!(act_of(egui::Key::K, false, false, Mode::Play), None);
        assert_eq!(
            act_of(egui::Key::K, false, false, Mode::Puppet),
            Some(Act::SetKey)
        );
    }

    #[test]
    fn a_held_key_repeats_only_the_steps() {
        assert_eq!(
            act_of(egui::Key::ArrowRight, false, true, Mode::Puppet),
            Some(Act::On)
        );
        assert_eq!(act_of(egui::Key::Space, false, true, Mode::Puppet), None);
        assert_eq!(
            act_of(egui::Key::Tab, true, false, Mode::Puppet),
            Some(Act::LastJoint)
        );
    }

    #[test]
    fn cast_mode_has_its_own_keys() {
        let c = Mode::Cast;
        assert_eq!(act_of(egui::Key::PageUp, false, false, c), Some(Act::Front));
        assert_eq!(act_of(egui::Key::R, false, true, c), Some(Act::TurnRight));
        assert_eq!(act_of(egui::Key::R, true, false, c), Some(Act::TurnLeft));
        assert_eq!(act_of(egui::Key::F, false, false, c), Some(Act::Flip));
        assert_eq!(act_of(egui::Key::F, false, false, Mode::Play), None);
        let p = Mode::Puppet;
        assert_eq!(act_of(egui::Key::L, true, false, p), Some(Act::NoLimit));
        assert_eq!(act_of(egui::Key::L, false, false, p), Some(Act::Lock));
        assert_eq!(act_of(egui::Key::Minus, false, true, c), Some(Act::Smaller));
        assert_eq!(
            act_of(egui::Key::Tab, false, false, c),
            Some(Act::NextJoint)
        );
        assert_eq!(act_of(egui::Key::K, false, false, c), None);
        assert_eq!(
            act_of(egui::Key::Delete, false, false, c),
            Some(Act::Remove)
        );
        assert_eq!(act_of(egui::Key::Delete, false, true, c), None);
        assert_eq!(act_of(egui::Key::X, false, false, c), None);
        assert_eq!(
            act_of(egui::Key::Delete, false, false, Mode::Puppet),
            Some(Act::DeleteKey)
        );
        assert_eq!(act_of(egui::Key::PageUp, false, false, Mode::Puppet), None);
    }
}
