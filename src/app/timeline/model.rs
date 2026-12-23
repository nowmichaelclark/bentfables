//! The timeline's model: the keys of the scene sorted into puppets,
//! tracks and lanes, and the edits that the timeline asks for.

use super::*;
use crate::beat::{self, Hit};
use crate::music::Grid;

/// A lane of one part: a channel, or show.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Lane {
    Turn,
    Scale,
    Move,
    Show,
    /// The camera (B-042). It has one row of its own.
    Camera,
}

impl Lane {
    pub(in crate::app) const ALL: [Lane; 5] = [
        Lane::Turn,
        Lane::Scale,
        Lane::Move,
        Lane::Show,
        Lane::Camera,
    ];

    /// The name of the channel in a key.
    pub(in crate::app) fn key(self) -> &'static str {
        match self {
            Lane::Turn => "turn",
            Lane::Scale => "scale",
            Lane::Move => "move",
            Lane::Show => "show",
            Lane::Camera => "camera",
        }
    }
    pub(super) fn name(self) -> &'static str {
        match self {
            Lane::Turn => "turn",
            Lane::Scale => "squash and stretch",
            Lane::Move => "move",
            Lane::Show => "show",
            Lane::Camera => "camera",
        }
    }
    pub(super) fn channel(self) -> Option<Channel> {
        match self {
            Lane::Turn => Some(Channel::Turn),
            Lane::Scale => Some(Channel::Scale),
            Lane::Move => Some(Channel::Move),
            Lane::Show | Lane::Camera => None,
        }
    }
}

/// How a key was made.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Kind {
    /// K set it on a pose (its take label ends in `-pose`).
    Pose,
    /// A take recorded it while the scene played.
    Take,
    /// No take label: a script or a hand wrote it.
    Plain,
}

impl Kind {
    pub(super) fn of(take: Option<&str>) -> Kind {
        match take {
            Some(t) if t.ends_with("-pose") => Kind::Pose,
            Some(_) => Kind::Take,
            None => Kind::Plain,
        }
    }
    pub(super) fn name(self) -> &'static str {
        match self {
            Kind::Pose => "pose",
            Kind::Take => "take",
            Kind::Plain => "key",
        }
    }
}

/// One key in one lane.
#[derive(Debug, Clone)]
pub struct Mark {
    pub id: KeyId,
    pub t: f32,
    pub lane: Lane,
    pub kind: Kind,
    /// The value and the take label, for the tip.
    pub(super) tip: String,
}

/// The keys of one part, or of a whole puppet (`part` none).
#[derive(Debug, Clone)]
pub struct Track {
    pub part: Option<String>,
    pub marks: Vec<Mark>,
}

/// One puppet and the tracks of its keys.
#[derive(Debug, Clone)]
pub struct Puppet {
    pub who: String,
    /// The whole puppet first (if it has keys), then the parts in pick
    /// order, then keyed parts that cannot be picked.
    pub tracks: Vec<Track>,
}

/// Reads the keys into puppets and tracks. `members` gives the order of
/// the puppets and `parts` the parts that can be picked, as
/// (member, part). Every part that can be picked gets a track, also with
/// no keys.
pub fn model(keys: &[Value], members: &[String], parts: &[(String, String)]) -> Vec<Puppet> {
    let mut out: Vec<Puppet> = Vec::new();
    let puppet = |out: &mut Vec<Puppet>, who: &str| -> usize {
        match out.iter().position(|p| p.who == who) {
            Some(i) => i,
            None => {
                out.push(Puppet {
                    who: who.to_string(),
                    tracks: vec![Track {
                        part: None,
                        marks: Vec::new(),
                    }],
                });
                out.len() - 1
            }
        }
    };
    // The camera is the first row, also with no keys, so that a person
    // finds it.
    puppet(&mut out, CAMERA_WHO);
    for m in members {
        if parts.iter().any(|(w, _)| w == m) {
            puppet(&mut out, m);
        }
    }
    for (who, part) in parts {
        let i = puppet(&mut out, who);
        out[i].tracks.push(Track {
            part: Some(part.clone()),
            marks: Vec::new(),
        });
    }
    for k in keys.iter().filter_map(Value::as_object) {
        let (Some(who), Some(t)) = (
            k.get("who").and_then(Value::as_str),
            k.get("t").and_then(Value::as_f64),
        ) else {
            continue;
        };
        // The pieces of an effect have no rows: there can be hundreds.
        if crate::effects::effect_of(who).is_some() {
            continue;
        }
        let part = k.get("part").and_then(Value::as_str).map(str::to_string);
        let take = k.get("take").and_then(Value::as_str);
        let i = puppet(&mut out, who);
        let tracks = &mut out[i].tracks;
        let ti = match tracks.iter().position(|tr| tr.part == part) {
            Some(ti) => ti,
            None => {
                tracks.push(Track {
                    part: part.clone(),
                    marks: Vec::new(),
                });
                tracks.len() - 1
            }
        };
        for lane in Lane::ALL {
            let Some(v) = k.get(lane.key()) else { continue };
            let mut tip = match lane {
                Lane::Camera => camera_tip(v),
                _ => format!("{} {}", lane.name(), short(v)),
            };
            if let Some(take) = take {
                tip += &format!(", {take}");
            }
            tracks[ti].marks.push(Mark {
                id: KeyId::new(who, part.as_deref(), lane, t),
                t: t as f32,
                lane,
                kind: match lane {
                    Lane::Camera => Kind::Pose,
                    _ => Kind::of(take),
                },
                tip,
            });
        }
    }
    for p in &mut out {
        // The whole puppet keeps its track only with keys.
        p.tracks
            .retain(|tr| tr.part.is_some() || !tr.marks.is_empty() || p.who == CAMERA_WHO);
        for tr in &mut p.tracks {
            tr.marks.sort_by(|a, b| a.t.total_cmp(&b.t));
        }
    }
    out
}

/// What a camera mark sets, as text.
fn camera_tip(v: &Value) -> String {
    let mut out = Vec::new();
    for k in v.as_array().into_iter().flatten() {
        if let Some(at) = k.get("at") {
            out.push(format!("looks at {}", short(at)));
        }
        if let Some(z) = k.get("zoom") {
            out.push(format!("zoom {}", short(z)));
        }
    }
    out.join(", ")
}

/// A value of a key as short text.
pub(super) fn short(v: &Value) -> String {
    match v {
        Value::Array(a) => {
            let n: Vec<String> = a.iter().map(short).collect();
            format!("[{}]", n.join(", "))
        }
        Value::Number(n) => n.to_string(),
        other => other.to_string(),
    }
}

/// The name of a track: the part, or "all of" the puppet.
pub(super) fn track_name(who: &str, part: Option<&str>) -> String {
    match part {
        None if who == CAMERA_WHO => who.to_string(),
        Some(p) => p.to_string(),
        None => format!("all of {who}"),
    }
}

/// The name of a key for the window tests and for screen readers, such
/// as "larm of kurd-man, turn key at 1.93 s (pose)".
pub fn key_label(who: &str, part: Option<&str>, m: &Mark) -> String {
    if m.lane == Lane::Camera {
        return format!("camera mark at {:.2} s", m.t);
    }
    let target = match part {
        Some(p) => format!("{p} of {who}"),
        None => format!("all of {who}"),
    };
    format!(
        "{target}, {} key at {:.2} s ({})",
        m.lane.key(),
        m.t,
        m.kind.name()
    )
}

/// A click on a key: go to its drawing, and pick its part and channel.
pub struct GoTo {
    pub t: f32,
    pub who: String,
    pub part: Option<String>,
    pub ch: Option<Channel>,
}

impl GoTo {
    pub fn apply(&self, s: &mut Session) {
        if self.who == CAMERA_WHO {
            return s.go_to(self.t);
        }
        s.go_to_key(self.t, &self.who, self.part.as_deref(), self.ch);
    }
}

/// An edit of the picked keys (B-035).
pub enum Edit {
    /// Move the keys by some seconds.
    Retime(HashSet<KeyId>, f64),
    Delete(HashSet<KeyId>),
    /// Paste the keys of the clipboard at the playhead.
    Paste(Vec<Map<String, Value>>),
    Ease(HashSet<KeyId>, &'static str),
    /// Put the keys on the half beats of the music (B-044). With no keys:
    /// bend the time of the whole scene, so that its hits are there.
    Beat(HashSet<KeyId>, Grid, Vec<Hit>),
}

/// "1 key" or "3 keys".
pub(super) fn n_keys(n: usize) -> String {
    if n == 1 {
        "1 key".into()
    } else {
        format!("{n} keys")
    }
}

impl Edit {
    /// Does the edit on `keys`. `at` is the time of the playhead and
    /// `end` the time of the last drawing. Returns the note and the keys
    /// that are picked after it.
    pub(super) fn run(&self, keys: &mut Vec<Value>, at: f64, end: f64) -> (String, Vec<KeyId>) {
        match self {
            Edit::Retime(ids, dt) => {
                let new = key_edit::retime(keys, ids, *dt);
                (format!("moved {} by {dt:+.2} s", n_keys(new.len())), new)
            }
            Edit::Delete(ids) => {
                let n = key_edit::delete(keys, ids);
                (format!("deleted {}", n_keys(n)), Vec::new())
            }
            Edit::Paste(clip) => {
                let (new, out) = key_edit::paste(keys, clip, at, end);
                let mut note = format!("pasted {} at {at:.2} s", n_keys(new.len()));
                if out > 0 {
                    note += &format!(", {} after the end left out", n_keys(out));
                }
                (note, new)
            }
            Edit::Beat(ids, grid, hits) if ids.is_empty() => {
                let t: Vec<f64> = hits.iter().map(|h| h.t).collect();
                let points = beat::bend(&t, grid, end);
                beat::bend_keys(keys, &points);
                let n = points.len() - 2;
                (
                    format!("put {n} of {} hits on the beat", t.len()),
                    Vec::new(),
                )
            }
            Edit::Beat(ids, grid, hits) => {
                let (new, moved) = key_edit::on_beat(keys, ids, grid, hits, end);
                let left = match moved {
                    0 => "they are there, or a key is in the way".to_string(),
                    n => format!("{n} moved"),
                };
                (
                    format!("put {} on the beat: {left}", n_keys(ids.len())),
                    new,
                )
            }
            Edit::Ease(ids, ease) => {
                let new = key_edit::set_ease(keys, ids, ease);
                let word = EASES.iter().find(|e| e.0 == *ease).map_or(*ease, |e| e.1);
                (format!("the ease of {} is {word}", n_keys(new.len())), new)
            }
        }
    }
}
