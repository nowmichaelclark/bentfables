//! The scene view of the app: shows the picture of a `Session` and turns
//! the keys and the mouse into its `Input`. The keys are the keys of
//! `bent puppet` (`puppet::HELP`), except Esc: the app quits from its menu.

use super::Mode;
use crate::puppet::{Act, Input, Session};
use eframe::egui;

#[derive(Default)]
pub struct View {
    texture: Option<egui::TextureHandle>,
    /// The size of the free space for the picture, from the last frame.
    room: Option<egui::Vec2>,
}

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
        if let Some(t) = &self.texture {
            let uv = egui::Rect::from_min_max(egui::pos2(0.0, 0.0), egui::pos2(1.0, 1.0));
            ui.painter().image(t.id(), rect, uv, egui::Color32::WHITE);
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
            // The mouse wheel scales the picked puppet (B-019).
            // One step for each wheel event, so one notch is one step.
            if cast && response.hovered() {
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
        if cast {
            input.mouse_down = response.is_pointer_button_down_on();
            if let Some(p) = ui.input(|i| i.pointer.latest_pos()) {
                input.mouse_x = ((p.x - rect.left()) / scale).clamp(0.0, s.w as f32 - 1.0);
                input.mouse_y = ((p.y - rect.top()) / scale).clamp(0.0, s.h as f32 - 1.0);
            }
            if input.mouse_down {
                ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
            }
        }
        if puppet {
            input.mouse_down = response.is_pointer_button_down_on();
            if let Some(p) = ui.input(|i| i.pointer.latest_pos()) {
                // The mouse position in picture pixels, held to the picture.
                input.mouse_x = ((p.x - rect.left()) / scale).clamp(0.0, s.w as f32 - 1.0);
                input.mouse_y = ((p.y - rect.top()) / scale).clamp(0.0, s.h as f32 - 1.0);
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

/// The act of a key. A held key repeats only the acts that step.
fn act_of(key: egui::Key, shift: bool, repeat: bool, mode: Mode) -> Option<Act> {
    use egui::Key as K;
    let cast = mode == Mode::Cast;
    let act = match key {
        K::PageUp if cast => Act::Front,
        K::PageDown if cast => Act::Behind,
        K::Plus | K::Equals if cast => Act::Bigger,
        K::Minus if cast => Act::Smaller,
        K::Space => Act::PlayPause,
        K::Home => Act::Start,
        K::ArrowLeft => Act::Back,
        K::ArrowRight => Act::On,
        K::S => Act::Save,
        K::Tab if shift => Act::LastJoint,
        K::Tab => Act::NextJoint,
        K::H => Act::Light,
        K::OpenBracket => Act::LastKey,
        K::CloseBracket => Act::NextKey,
        K::Z => Act::Undo,
        K::K => Act::SetKey,
        K::X | K::Delete => Act::DeleteKey,
        K::L => Act::Lock,
        K::N => Act::Near,
        _ => return None,
    };
    let steps = matches!(
        act,
        Act::Back | Act::On | Act::LastKey | Act::NextKey | Act::Bigger | Act::Smaller
    );
    if repeat && !steps {
        return None;
    }
    let play = matches!(act, Act::PlayPause | Act::Start | Act::Back | Act::On);
    let cast_act = matches!(
        act,
        Act::NextJoint
            | Act::LastJoint
            | Act::Front
            | Act::Behind
            | Act::Bigger
            | Act::Smaller
            | Act::Undo
            | Act::Save
            | Act::Light
    );
    let ok = match mode {
        Mode::Play => play,
        Mode::Puppet => true,
        Mode::Cast => play || cast_act,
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
        assert_eq!(act_of(egui::Key::Minus, false, true, c), Some(Act::Smaller));
        assert_eq!(
            act_of(egui::Key::Tab, false, false, c),
            Some(Act::NextJoint)
        );
        assert_eq!(act_of(egui::Key::K, false, false, c), None);
        assert_eq!(act_of(egui::Key::PageUp, false, false, Mode::Puppet), None);
    }
}
