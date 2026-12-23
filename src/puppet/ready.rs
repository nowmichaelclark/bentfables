//! Ready moves (B-043) and effects (B-047) in the app. The Moves window
//! tries a move on the picked figure, and the Effects window an effect: the keys go into the scene at once, a new strength or
//! length writes them again, and all of it is one change for Z.

use super::*;
use crate::effects;
use crate::moves::{self, Do};

/// What a person tries.
#[derive(Clone)]
enum What {
    /// A move of a figure.
    Move(String, Do),
    Effect(effects::Do),
}

/// What a person tries, and the scene before it.
pub struct Try {
    what: What,
    start: f32,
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

    /// What a person tries now, if nothing else changed.
    fn now(&self) -> Option<&What> {
        let t = self.trying.as_ref()?;
        (t.version == self.keys_version).then_some(&t.what)
    }

    /// The move that a person tries now.
    pub fn trying(&self) -> Option<&Do> {
        match self.now()? {
            What::Move(who, d) if self.move_figure().as_ref() == Some(who) => Some(d),
            _ => None,
        }
    }

    /// The effect that a person tries now.
    pub fn trying_effect(&self) -> Option<&effects::Do> {
        match self.now()? {
            What::Effect(d) => Some(d),
            _ => None,
        }
    }

    /// Writes move `d` of the picked figure into the scene, in place of
    /// the one that is tried now, and plays it.
    pub fn try_move(&mut self, d: Do) {
        let Some(who) = self.move_figure() else {
            self.note = "pick a figure first".into();
            return;
        };
        let again = self.trying().is_some();
        self.try_this(What::Move(who, d), again);
    }

    /// The same for an effect.
    pub fn try_effect(&mut self, d: effects::Do) {
        let again = self.trying_effect().is_some();
        self.try_this(What::Effect(d), again);
    }

    fn try_this(&mut self, what: What, again: bool) {
        if self.take.is_some() {
            return;
        }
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
        let done = match &what {
            What::Move(who, d) => {
                let target = moves::Target {
                    scene: &self.scene,
                    cast: &mut cast,
                    keys: &mut keys,
                    length: self.stage.length,
                    fps: self.fps,
                };
                moves::apply(target, who, d).map(|end| (d.t, end, format!("{who}: {}", d.word)))
            }
            What::Effect(d) => self.doc.camera().and_then(|camera| {
                let target = effects::Target {
                    root: &crate::app::root_of(&self.scene),
                    scene: &self.scene,
                    cast: &mut cast,
                    keys: &mut keys,
                    camera: &camera,
                    length: self.stage.length,
                    fps: self.fps,
                };
                effects::add(target, d).map(|l| (d.from, d.from + 3.0, format!("added {l}")))
            }),
        };
        let (start, end, note) = match done {
            Ok(done) => done,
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
            self.note = format!("it did not work: {e}");
            return;
        }
        self.picked = picked;
        self.note = format!("{note} (Z undoes it)");
        self.trying = Some(Try {
            what,
            start,
            end,
            keys: before.0,
            cast: before.1,
            version: self.keys_version,
        });
        self.play_try();
    }

    /// The effects of the scene (`effects::list`).
    pub fn effects(&self) -> Vec<String> {
        effects::list(&self.doc.cast_json())
    }

    /// Takes the effect `label` out of the scene. Z puts it back.
    pub fn remove_effect(&mut self, label: &str) {
        let (mut cast, mut keys) = (self.doc.cast_json(), self.doc.keys_json());
        if let Err(e) = effects::remove(&mut cast, &mut keys, label) {
            self.note = e;
            return;
        }
        self.undo.push(self.snap());
        self.unsaved += 1;
        self.quit_warned = false;
        self.scaling = None;
        self.trying = None;
        self.doc.set_cast_json(cast);
        self.doc.set_keys_json(keys);
        self.note = match self.sync_cast() {
            Ok(()) => format!("removed {label} (Z puts it back)"),
            Err(e) => format!("not removed: {e}"),
        };
    }

    /// Where the feet of the picked figure are now, on the stage. A new
    /// effect at one place starts there.
    pub fn feet(&self) -> [f32; 2] {
        let middle = [1440.0, 1700.0];
        let Some(mi) = self.move_figure().and_then(|w| self.stage.member(&w)) else {
            return middle;
        };
        let m = &self.stage.cast[mi];
        let Some(b) = self.stage.bounds(mi, self.t).filter(|_| m.z >= 0) else {
            return middle;
        };
        // From the frame back to the stage.
        let mut p = [tiny_skia::Point::from_xy((b[0] + b[2]) / 2.0, b[3])];
        if let Some(back) = m.cam.view(self.t, 1.0).invert() {
            back.map_points(&mut p);
        }
        [p[0].x.round(), p[0].y.round()]
    }

    /// Plays what is tried, from a little before it.
    fn play_try(&mut self) {
        let Some(m) = &self.trying else { return };
        let last = (self.stage.length * self.fps - 1.0).max(0.0) / self.fps;
        self.stop_at = Some(((m.end + 0.4).min(last), m.start));
        self.playhead = (m.start - 0.3).max(0.0);
        self.playing = true;
    }

    pub fn play_again(&mut self) {
        if self.now().is_some() {
            self.play_try();
        }
    }
}
