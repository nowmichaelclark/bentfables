//! Cast work: turn and flip the picked member (D31). R and Shift+R turn
//! the whole member on its `at`, a step at a time, as
//! `bent scene cast turn` does. F flips it left to right (a negative x
//! scale) and keeps the middle of its box in place.

use super::*;

/// Each turn step, in degrees.
pub const TURN_STEP: f32 = 5.0;

impl Session {
    /// R, Shift+R and F on the picked member.
    pub(super) fn turn_or_flip(&mut self, name: &str, input: &Input) {
        let Some(mi) = self.stage.member(name) else {
            return;
        };
        let right = input.has(Act::TurnRight);
        if right || input.has(Act::TurnLeft) {
            let step = if right { TURN_STEP } else { -TURN_STEP };
            let turn = round2(self.stage.cast[mi].turn + step);
            let turn = if turn.abs() >= 360.0 {
                turn % 360.0
            } else {
                turn
            };
            // Many steps of one turn are one change.
            let group = format!("{name} turn");
            if self.scaling.as_deref() != Some(group.as_str()) {
                self.undo.push(self.snap());
                self.unsaved += 1;
                self.quit_warned = false;
                self.scaling = Some(group);
            }
            self.set_turn_of(name, turn);
            self.note = format!("{name}: turn {turn}°");
        }
        if input.has(Act::Flip) {
            let m = &self.stage.cast[mi];
            // One that sits on another flips on its pin.
            let before = m.bounds(self.t).filter(|_| m.on.is_none());
            let s = [-m.scale[0], m.scale[1]];
            self.undo.push(self.snap());
            self.unsaved += 1;
            self.quit_warned = false;
            self.scaling = None;
            self.set_place_of(name, None, Some(s));
            // Keep the middle of the box where it was.
            let m = &self.stage.cast[mi];
            if let (Some(b), Some(a)) = (before, m.bounds(self.t)) {
                let k = 1.0 / m.cam.scale(self.t, m.depth);
                let dx = ((b[0] + b[2]) / 2.0 - (a[0] + a[2]) / 2.0) * k;
                let dy = ((b[1] + b[3]) / 2.0 - (a[1] + a[3]) / 2.0) * k;
                let at = [m.at[0] + dx, m.at[1] + dy];
                self.set_place_of(name, Some(at), None);
            }
            let side = if s[0] < 0.0 {
                "flipped"
            } else {
                "back the right way"
            };
            self.note = format!("{name}: {side}");
        }
    }

    /// Sets the `turn` of member `name` in the scene and on the stage. A
    /// turn of 0 takes the field away, as `bent scene cast turn` does.
    fn set_turn_of(&mut self, name: &str, turn: f32) {
        let mut cast = self.doc.cast_json();
        let Some(entry) = cast.iter_mut().find(|m| name_of(m) == name) else {
            return;
        };
        if let Some(obj) = entry.as_object_mut() {
            if turn == 0.0 {
                obj.remove("turn");
            } else {
                obj.insert("turn".into(), json!(turn));
            }
        }
        self.doc.set_cast_json(cast);
        if let Some(mi) = self.stage.member(name) {
            self.stage.cast[mi].turn = turn;
            if self.stage.cast[mi].is_still() {
                self.layers = layers(&self.stage, self.w, self.h);
            }
        }
        self.keys_version += 1;
    }
}

fn round2(v: f32) -> f32 {
    (v * 100.0).round() / 100.0
}
