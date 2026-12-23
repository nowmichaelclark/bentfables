//! Keys to values: the channels of each part at a time.

use crate::format::{Ease, Key};

/// The keys of one channel of one part, sorted by time.
#[derive(Debug, Default, Clone)]
pub struct Track {
    keys: Vec<(f32, Ease, [f32; 2])>,
}

impl Track {
    pub fn is_empty(&self) -> bool {
        self.keys.is_empty()
    }

    pub fn push(&mut self, t: f32, ease: Ease, v: [f32; 2]) {
        self.keys.push((t, ease, v));
    }

    /// Sort by time. The sort is stable, so keys at the same time keep the
    /// order of the file, and the last one wins.
    pub fn finish(&mut self) {
        self.keys.sort_by(|a, b| a.0.total_cmp(&b.0));
    }

    /// The value at time `t`. `start` is the value before the first key.
    pub fn at(&self, t: f32, start: [f32; 2]) -> [f32; 2] {
        // The index of the first key after `t`.
        let next = self.keys.partition_point(|k| k.0 <= t);
        let (t0, v0) = if next == 0 {
            (0.0, start)
        } else {
            (self.keys[next - 1].0, self.keys[next - 1].2)
        };
        let Some(&(t1, ease, v1)) = self.keys.get(next) else {
            return v0;
        };
        let span = t1 - t0;
        if span <= 0.0 {
            return v0;
        }
        let p = ((t - t0) / span).clamp(0.0, 1.0);
        let k = match ease {
            Ease::Step => return v0,
            Ease::Linear => p,
            Ease::Inout => p * p * (3.0 - 2.0 * p),
        };
        [v0[0] + (v1[0] - v0[0]) * k, v0[1] + (v1[1] - v0[1]) * k]
    }
}

/// A channel that a pose key sets (B-025). `show` is not one: it is not
/// posed.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum Channel {
    #[default]
    Turn,
    Scale,
    Move,
}

impl Channel {
    /// The name of the channel in a key.
    pub fn key(self) -> &'static str {
        match self {
            Channel::Turn => "turn",
            Channel::Scale => "scale",
            Channel::Move => "move",
        }
    }

    /// The value before the first key.
    pub fn start(self) -> [f32; 2] {
        match self {
            Channel::Scale => [1.0, 1.0],
            _ => [0.0, 0.0],
        }
    }

    pub fn next(self) -> Channel {
        match self {
            Channel::Turn => Channel::Scale,
            Channel::Scale => Channel::Move,
            Channel::Move => Channel::Turn,
        }
    }
}

/// The animated channels of one part (or of a whole cast member).
#[derive(Debug, Default, Clone)]
pub struct Channels {
    pub turn: Track,
    pub mov: Track,
    pub scale: Track,
    /// `show` keys in time order: (time, show).
    pub show: Vec<(f32, bool)>,
    /// How much of a whole member shows, 0 to 1 (B-057).
    pub fade: Track,
}

impl Channels {
    pub fn is_empty(&self) -> bool {
        self.turn.is_empty()
            && self.mov.is_empty()
            && self.scale.is_empty()
            && self.show.is_empty()
            && self.fade.is_empty()
    }

    pub fn add(&mut self, k: &Key) {
        if let Some(v) = k.turn {
            self.turn.push(k.t, k.ease, [v, 0.0]);
        }
        if let Some(v) = k.move_ {
            self.mov.push(k.t, k.ease, v);
        }
        if let Some(v) = k.scale {
            self.scale.push(k.t, k.ease, v.xy());
        }
        if let Some(v) = k.show {
            self.show.push((k.t, v));
        }
        if let Some(v) = k.fade {
            self.fade.push(k.t, k.ease, [v, 0.0]);
        }
    }

    pub fn finish(&mut self) {
        self.turn.finish();
        self.mov.finish();
        self.scale.finish();
        self.fade.finish();
        self.show.sort_by(|a, b| a.0.total_cmp(&b.0));
    }

    /// The value of one channel at time `t`. A turn is `[turn, 0]`.
    pub fn value(&self, ch: Channel, t: f32) -> [f32; 2] {
        let track = match ch {
            Channel::Turn => &self.turn,
            Channel::Scale => &self.scale,
            Channel::Move => &self.mov,
        };
        track.at(t, ch.start())
    }

    /// How much shows at time `t`, 0 to 1. All of it before the first key.
    pub fn fade_at(&self, t: f32) -> f32 {
        self.fade.at(t, [1.0, 0.0])[0].clamp(0.0, 1.0)
    }

    /// (turn, move, scale) at time `t`.
    pub fn pose(&self, t: f32) -> (f32, [f32; 2], [f32; 2]) {
        (
            self.turn.at(t, [0.0, 0.0])[0],
            self.mov.at(t, [0.0, 0.0]),
            self.scale.at(t, [1.0, 1.0]),
        )
    }
}

/// The drawing that video frame `n` shows, and its time.
pub fn drawing_of_frame(n: u32, drawn_fps: u32) -> (u32, f32) {
    let d = n * drawn_fps / crate::format::VIDEO_FPS;
    (d, d as f32 / drawn_fps as f32)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn track(keys: &[(f32, Ease, f32)]) -> Track {
        let mut tr = Track::default();
        for &(t, e, v) in keys {
            tr.push(t, e, [v, 0.0]);
        }
        tr.finish();
        tr
    }

    #[test]
    fn step_holds_until_the_key() {
        let tr = track(&[(1.0, Ease::Step, 10.0), (2.0, Ease::Step, 20.0)]);
        assert_eq!(tr.at(0.5, [0.0; 2])[0], 0.0);
        assert_eq!(tr.at(1.0, [0.0; 2])[0], 10.0);
        assert_eq!(tr.at(1.99, [0.0; 2])[0], 10.0);
        assert_eq!(tr.at(2.0, [0.0; 2])[0], 20.0);
        assert_eq!(tr.at(9.0, [0.0; 2])[0], 20.0);
    }

    #[test]
    fn linear_and_inout_meet_in_the_middle() {
        let tr = track(&[(1.0, Ease::Step, 0.0), (3.0, Ease::Linear, 10.0)]);
        assert_eq!(tr.at(2.0, [0.0; 2])[0], 5.0);
        let tr = track(&[(1.0, Ease::Step, 0.0), (3.0, Ease::Inout, 10.0)]);
        assert_eq!(tr.at(2.0, [0.0; 2])[0], 5.0);
        // Slow at the start: below the linear value of 1.0.
        assert!(tr.at(1.2, [0.0; 2])[0] < 0.5);
    }

    #[test]
    fn first_key_can_ease_from_the_start_value() {
        let tr = track(&[(2.0, Ease::Linear, 10.0)]);
        assert_eq!(tr.at(1.0, [0.0; 2])[0], 5.0);
    }

    #[test]
    fn drawings_hold_on_twos() {
        assert_eq!(drawing_of_frame(0, 15), (0, 0.0));
        assert_eq!(drawing_of_frame(1, 15), (0, 0.0));
        assert_eq!(drawing_of_frame(2, 15).0, 1);
        assert_eq!(drawing_of_frame(5, 10).0, 1);
        assert_eq!(drawing_of_frame(7, 30).0, 7);
    }
}
