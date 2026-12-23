//! Ready moves in the app (B-043). The Moves window tries a move on the
//! picked figure: the keys go into the scene at once, a new strength or
//! length writes them again, and all of it is one change for Z.

use super::*;
use crate::moves::{self, Do};

/// A move that a person tries: what it is, and the scene before it.
pub struct Try {
    who: String,
    what: Do,
    end: f32,
    keys: Vec<Value>,
    cast: Vec<Value>,
    /// The keys version after the last write: another change ends the try.
    version: usize,
}

impl Session {
    /// The figure that a ready move is for: the picked one.
    pub fn move_figure(&self) -> Option<String> {
        if self.place || self.camera_on {
            return self.picked.clone();
        }
        self.joints.get(self.ji).map(|j| j.who.clone())
    }

    /// The move that a person tries now, if nothing else changed.
    pub fn trying(&self) -> Option<&Do> {
        let t = self.trying.as_ref()?;
        (t.version == self.keys_version && self.move_figure().as_ref() == Some(&t.who))
            .then_some(&t.what)
    }

    /// Writes move `d` of the picked figure into the scene, in place of
    /// the one that is tried now, and plays it.
    pub fn try_move(&mut self, d: Do) {
        if self.take.is_some() {
            return;
        }
        let Some(who) = self.move_figure() else {
            self.note = "pick a figure first".into();
            return;
        };
        let again = self.trying().is_some();
        if !again {
            self.trying = None;
            self.keep_pose_or_say();
            self.drop_pose();
        }
        let old = self.trying.take();
        let (mut keys, mut cast) = match &old {
            Some(t) => (t.keys.clone(), t.cast.clone()),
            None => (self.doc.keys_json(), self.doc.cast_json()),
        };
        let before = (keys.clone(), cast.clone());
        let target = moves::Target {
            scene: &self.scene,
            cast: &mut cast,
            keys: &mut keys,
            length: self.stage.length,
            fps: self.fps,
        };
        let end = match moves::apply(target, &who, &d) {
            Ok(end) => end,
            Err(e) => {
                self.trying = old;
                self.note = e;
                return;
            }
        };
        if !again {
            self.undo.push(self.snap());
            self.unsaved += 1;
        }
        self.quit_warned = false;
        self.scaling = None;
        self.doc.set_keys_json(keys);
        self.doc.set_cast_json(cast);
        let picked = self.picked.clone();
        if let Err(e) = self.sync_cast() {
            self.note = format!("the move did not work: {e}");
            return;
        }
        self.picked = picked;
        self.note = format!("{who}: {} (Z undoes it)", d.word);
        let t = d.t;
        self.trying = Some(Try {
            who,
            what: d,
            end,
            keys: before.0,
            cast: before.1,
            version: self.keys_version,
        });
        self.play_move(t);
    }

    /// Plays the move that is tried, from a little before it.
    fn play_move(&mut self, t: f32) {
        let Some(m) = &self.trying else { return };
        let last = (self.stage.length * self.fps - 1.0).max(0.0) / self.fps;
        self.stop_at = Some(((m.end + 0.4).min(last), t));
        self.playhead = (t - 0.3).max(0.0);
        self.playing = true;
    }

    pub fn play_again(&mut self) {
        if let Some(t) = self.trying().map(|d| d.t) {
            self.play_move(t);
        }
    }
}
