//! `bent puppet`: plays a scene in a window, in a loop, in real time.
//! Mikey moves one joint like a puppet while it plays. A take is saved as
//! plain `turn` keys in the scene file (`plan/format.md`, "Puppet takes").
//! When paused, a pose key sets the turn, the scale or the move of a part
//! or of the whole puppet (B-025).
//! A joint can have a limit, a range of motion (B-014, D13).

mod cast;

use cast::Snap;
pub use cast::{CAST_HELP, rig_files};

pub use crate::anim::Channel;
use crate::format::{self, Key, STAGE_W};
use crate::grain::Grain;
use crate::stage::{Live, Stage};
use minifb::{Key as K, KeyRepeat, MouseButton, MouseMode, Window, WindowOptions};
use serde_json::{Map, Value, json};
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};
use tiny_skia::Pixmap;

/// Degrees of turn for each window pixel that the mouse moves up or down.
const MOUSE_GAIN: f32 = 0.5;
/// Degrees of turn each second while an arrow key is held.
const KEY_SPEED: f32 = 90.0;
/// Scale for each window pixel of a drag (B-025): right is wider, up is
/// taller.
const SCALE_GAIN: f32 = 0.002;
/// Scale each second while Up or Down is held.
const SCALE_KEY_SPEED: f32 = 0.1;
/// A move each second while Up or Down is held, in the pixels of its
/// frame.
const MOVE_KEY_SPEED: f32 = 40.0;
/// A thinned take stays within this many degrees of what Mikey did.
const THIN_TOLERANCE: f32 = 0.5;

pub const HELP: &str = "\
Space  play or pause         Tab, Shift+Tab  the next or the last joint
Drag up or down with the left mouse button, or hold Up or Down:
  while the scene plays, a take records while the button or key is held;
  while it is paused, the part turns to a pose, and K sets a key there.
K  set a key of the pose     X  delete the key at this drawing (paused)
[ ]  the last or the next key of the joint (paused)    H  light on or off
Left, Right  one drawing back or on (when paused)      Home  the start
C  the channel that a pose sets: turn, squash and stretch, move
   (squash and stretch: drag right for wider, up for taller;
    move: the part follows the drag; Up and Down work too)
W  the whole puppet of the joint, or the joint alone
L  lock or unlock the limit of the joint
N  move the near edge of the limit to this turn, and lock it
Drag a yellow limit line, or the dot at its end, to move that edge.
Z  undo the last key change  S  save the keys into the scene, the limits into the rig
Esc  quit (press it two times if a change is not saved)
The strip at the bottom shows the keys of the joint: tall marks are pose
keys, short marks are keys of takes. The two yellow lines at the pin show the
limit: solid when it is locked, broken when it is unlocked. S saves the
edges and the lock into the rig.";

/// The `ease` of a pose key: smooth from the key before it.
const POSE_EASE: &str = "inout";
/// The tint of the picked part, as a part of 1, and its colour.
const TINT: f32 = 0.22;
const TINT_RGB: [f32; 3] = [255.0, 90.0, 60.0];

pub struct Opts {
    pub scene: PathBuf,
    pub width: u32,
    /// Draw 3 seconds without a window and print the speed.
    pub bench: bool,
}

/// The scene file as JSON. A save changes only `keys`, so each other
/// field stays as it was.
pub struct SceneDoc {
    root: Value,
}

impl SceneDoc {
    pub fn load(path: &Path) -> Result<SceneDoc, String> {
        let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
        let root: Value =
            serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
        if !root.is_object() {
            return Err(format!("{}: not a JSON object", path.display()));
        }
        Ok(SceneDoc { root })
    }

    /// A scene that is not in a file yet (Scene > New, B-027).
    pub fn from_value(root: Value) -> SceneDoc {
        SceneDoc { root }
    }

    pub fn keys_json(&self) -> Vec<Value> {
        match self.root.get("keys") {
            Some(Value::Array(a)) => a.clone(),
            _ => Vec::new(),
        }
    }

    pub fn set_keys_json(&mut self, keys: Vec<Value>) {
        self.root["keys"] = Value::Array(keys);
    }

    pub fn cast_json(&self) -> Vec<Value> {
        match self.root.get("cast") {
            Some(Value::Array(a)) => a.clone(),
            _ => Vec::new(),
        }
    }

    pub fn set_cast_json(&mut self, cast: Vec<Value>) {
        self.root["cast"] = Value::Array(cast);
    }

    /// The cast members, read as the renderer reads them.
    pub fn cast(&self) -> Result<Vec<format::Member>, String> {
        self.cast_json()
            .into_iter()
            .map(|v| serde_json::from_value(v).map_err(|e| format!("a cast member: {e}")))
            .collect()
    }

    pub fn keys(&self) -> Result<Vec<Key>, String> {
        self.keys_json()
            .into_iter()
            .map(|v| serde_json::from_value(v).map_err(|e| format!("a key: {e}")))
            .collect()
    }

    /// Writes the file with one space of indent, as the scene scripts do.
    /// It writes a new file first, then renames it, so a crash cannot
    /// leave half a scene.
    pub fn save(&self, path: &Path) -> Result<(), String> {
        let mut out = Vec::new();
        let fmt = serde_json::ser::PrettyFormatter::with_indent(b" ");
        let mut ser = serde_json::Serializer::with_formatter(&mut out, fmt);
        serde::Serialize::serialize(&self.root, &mut ser).map_err(|e| e.to_string())?;
        out.push(b'\n');
        let tmp = path.with_extension("json.tmp");
        std::fs::write(&tmp, &out).map_err(|e| format!("{}: {e}", tmp.display()))?;
        std::fs::rename(&tmp, path).map_err(|e| format!("{}: {e}", path.display()))
    }
}

/// A part that Mikey can move: a part with a parent, in a figure with
/// more than one part.
#[derive(Debug, Clone)]
pub struct Joint {
    pub member: usize,
    pub part: usize,
    pub who: String,
    pub name: String,
}

#[cfg(test)]
pub fn joints(stage: &Stage) -> Vec<Joint> {
    let mut out = Vec::new();
    for (mi, m) in stage.cast.iter().enumerate() {
        if m.parts.len() < 2 {
            continue;
        }
        for (pi, p) in m.parts.iter().enumerate() {
            if p.parent.is_some() {
                out.push(Joint {
                    member: mi,
                    part: pi,
                    who: m.name.clone(),
                    name: p.name.clone(),
                });
            }
        }
    }
    out
}

/// The parts that the puppet tools pick (B-025): each part of a figure
/// with more than one part, in rig order. A joint is one of them. A part
/// without a parent (a body) can turn, scale and move too, but it has no
/// limit.
pub fn movable(stage: &Stage) -> Vec<Joint> {
    let mut out = Vec::new();
    for (mi, m) in stage.cast.iter().enumerate() {
        if m.parts.len() < 2 {
            continue;
        }
        for (pi, p) in m.parts.iter().enumerate() {
            out.push(Joint {
                member: mi,
                part: pi,
                who: m.name.clone(),
                name: p.name.clone(),
            });
        }
    }
    out
}

/// Thins the samples (time, value) of a take to few keys with linear ease
/// (Ramer-Douglas-Peucker). The line through the keys stays within `tol`
/// of each sample. The first and the last sample always stay.
pub fn thin(samples: &[(f32, f32)], tol: f32) -> Vec<(f32, f32)> {
    if samples.len() <= 2 {
        return samples.to_vec();
    }
    let mut keep = vec![false; samples.len()];
    keep[0] = true;
    keep[samples.len() - 1] = true;
    let mut stack = vec![(0, samples.len() - 1)];
    while let Some((a, b)) = stack.pop() {
        let (ta, va) = samples[a];
        let (tb, vb) = samples[b];
        let mut worst = (0.0, a);
        for (i, &(t, v)) in samples.iter().enumerate().take(b).skip(a + 1) {
            let line = if tb > ta {
                va + (vb - va) * (t - ta) / (tb - ta)
            } else {
                va
            };
            let off = (v - line).abs();
            if off > worst.0 {
                worst = (off, i);
            }
        }
        if worst.0 > tol {
            keep[worst.1] = true;
            stack.push((a, worst.1));
            stack.push((worst.1, b));
        }
    }
    samples
        .iter()
        .zip(keep)
        .filter(|(_, k)| *k)
        .map(|(s, _)| *s)
        .collect()
}

fn round3(v: f32) -> f64 {
    (v as f64 * 1000.0).round() / 1000.0
}

/// The label of the next take of `part`: "jaw-1", then "jaw-2" and on.
pub fn next_label(keys: &[Value], part: &str) -> String {
    let prefix = format!("{part}-");
    let n = keys
        .iter()
        .filter_map(|k| k.get("take")?.as_str()?.strip_prefix(&prefix)?.parse().ok())
        .max()
        .unwrap_or(0u32);
    format!("{prefix}{}", n + 1)
}

/// Puts a take into the keys. The `turn` keys of the same part from the
/// first to the last sample go away: the take replaces them. Then the
/// thinned samples go in as `turn` keys with linear ease.
pub fn apply_take(keys: &mut Vec<Value>, who: &str, part: &str, samples: &[(f32, f32)]) {
    let Some(&(t0, _)) = samples.first() else {
        return;
    };
    let t1 = samples.last().map_or(t0, |s| s.0);
    let label = next_label(keys, part);
    let (lo, hi) = (round3(t0) - 1e-6, round3(t1) + 1e-6);
    keys.retain_mut(|k| {
        let Some(obj) = k.as_object_mut() else {
            return true;
        };
        let same = obj.get("who").and_then(Value::as_str) == Some(who)
            && obj.get("part").and_then(Value::as_str) == Some(part);
        let t = obj.get("t").and_then(Value::as_f64).unwrap_or(f64::NAN);
        if !same || !(lo..=hi).contains(&t) || !obj.contains_key("turn") {
            return true;
        }
        obj.remove("turn");
        // Keep the key only if it still sets a channel.
        ["move", "scale", "show"]
            .iter()
            .any(|c| obj.contains_key(*c))
    });
    for (t, v) in thin(samples, THIN_TOLERANCE) {
        let mut k = Map::new();
        k.insert("t".into(), json!(round3(t)));
        k.insert("who".into(), json!(who));
        k.insert("part".into(), json!(part));
        k.insert("turn".into(), json!((v as f64 * 100.0).round() / 100.0));
        k.insert("ease".into(), json!("linear"));
        k.insert("take".into(), json!(label));
        keys.push(Value::Object(k));
    }
}

#[cfg(test)]
fn same_part(k: &Map<String, Value>, who: &str, part: &str) -> bool {
    same_target(k, who, Some(part))
}

/// True if the key is of `who` and of `part`. With no part: a key of the
/// whole cast member.
fn same_target(k: &Map<String, Value>, who: &str, part: Option<&str>) -> bool {
    k.get("who").and_then(Value::as_str) == Some(who)
        && k.get("part").and_then(Value::as_str) == part
}

/// The channels a key can set.
const CHANNELS: [&str; 4] = ["turn", "move", "scale", "show"];

#[cfg(test)]
/// Takes the `turn` of `part` away from the keys at time `t`. A key that
/// still sets another channel stays. Returns true if a turn went away.
pub fn remove_turn_at(keys: &mut Vec<Value>, who: &str, part: &str, t: f32) -> bool {
    remove_channel_at(keys, who, Some(part), Channel::Turn, t)
}

/// Takes channel `ch` of `part` (no part: of the whole member) away from
/// the keys at time `t`. A key that still sets another channel stays.
/// Returns true if a value went away.
pub fn remove_channel_at(
    keys: &mut Vec<Value>,
    who: &str,
    part: Option<&str>,
    ch: Channel,
    t: f32,
) -> bool {
    let t = round3(t);
    let mut removed = false;
    keys.retain_mut(|k| {
        let Some(obj) = k.as_object_mut() else {
            return true;
        };
        let kt = obj.get("t").and_then(Value::as_f64).unwrap_or(f64::NAN);
        if !same_target(obj, who, part) || (kt - t).abs() > 1e-6 || !obj.contains_key(ch.key()) {
            return true;
        }
        obj.remove(ch.key());
        removed = true;
        CHANNELS.iter().any(|c| obj.contains_key(*c))
    });
    removed
}

#[cfg(test)]
/// Sets a pose key: a `turn` key of `part` at time `t`, with a smooth
/// ease and the label `<part>-pose`. It replaces a turn at the same time.
pub fn set_pose_key(keys: &mut Vec<Value>, who: &str, part: &str, t: f32, turn: f32) {
    set_channel_key(keys, who, Some(part), Channel::Turn, t, [turn, 0.0]);
}

/// The value of channel `ch` as JSON: a turn to 0.01 degree, a move to
/// 0.01 pixel, a scale to 0.001.
fn channel_json(ch: Channel, v: [f32; 2]) -> Value {
    let r = |v: f32, k: f64| json!((v as f64 * k).round() / k);
    match ch {
        Channel::Turn => r(v[0], 100.0),
        Channel::Move => json!([r(v[0], 100.0), r(v[1], 100.0)]),
        Channel::Scale => json!([r(v[0], 1000.0), r(v[1], 1000.0)]),
    }
}

/// Sets a pose key of channel `ch` of `part` (no part: of the whole
/// member) at time `t` (B-025). Its ease is smooth and its label is
/// `<part>-pose` (`<who>-pose` for a whole member). It replaces a value
/// of the same channel at the same time.
pub fn set_channel_key(
    keys: &mut Vec<Value>,
    who: &str,
    part: Option<&str>,
    ch: Channel,
    t: f32,
    v: [f32; 2],
) {
    remove_channel_at(keys, who, part, ch, t);
    let mut k = Map::new();
    k.insert("t".into(), json!(round3(t)));
    k.insert("who".into(), json!(who));
    if let Some(p) = part {
        k.insert("part".into(), json!(p));
    }
    k.insert(ch.key().into(), channel_json(ch, v));
    k.insert("ease".into(), json!(POSE_EASE));
    k.insert(
        "take".into(),
        json!(format!("{}-pose", part.unwrap_or(who))),
    );
    keys.push(Value::Object(k));
}

#[cfg(test)]
/// The times of the `turn` keys of `part`, sorted, and for each one
/// whether it is a pose key.
pub fn turn_keys(keys: &[Value], who: &str, part: &str) -> Vec<(f32, bool)> {
    channel_keys(keys, who, Some(part), Channel::Turn)
}

/// The times of the keys of channel `ch` of `part` (no part: of the
/// whole member), sorted, and for each one whether it is a pose key.
pub fn channel_keys(
    keys: &[Value],
    who: &str,
    part: Option<&str>,
    ch: Channel,
) -> Vec<(f32, bool)> {
    let pose = format!("{}-pose", part.unwrap_or(who));
    let mut out: Vec<(f32, bool)> = keys
        .iter()
        .filter_map(Value::as_object)
        .filter(|k| same_target(k, who, part) && k.contains_key(ch.key()))
        .filter_map(|k| {
            let t = k.get("t")?.as_f64()? as f32;
            Some((t, k.get("take").and_then(Value::as_str) == Some(&pose)))
        })
        .collect();
    out.sort_by(|a, b| a.0.total_cmp(&b.0));
    out
}

/// The range of motion of one joint in the window (B-014, D13).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Limit {
    pub lo: f32,
    pub hi: f32,
    /// Locked: a take and a pose stop at the limit. Unlocked: the part
    /// can move past it. A save writes the lock into the rig (B-017).
    pub locked: bool,
}

/// `v` plus or minus whole turns, so that it is at most half a turn from
/// `near`. A turn of -381.8 near 0 is -21.8: the part looks the same, but
/// it does not spin a whole turn on the way from the rest turn (B-024).
pub fn wrap_near(v: f32, near: f32) -> f32 {
    v - ((v - near) / 360.0).round() * 360.0
}

impl Limit {
    /// The middle of the limit.
    pub fn mid(&self) -> f32 {
        (self.lo + self.hi) / 2.0
    }

    /// The same limit moved by whole turns, so that its middle is at most
    /// half a turn from the rest turn (0).
    pub fn normal(self) -> Limit {
        let shift = wrap_near(self.mid(), 0.0) - self.mid();
        Limit {
            lo: self.lo + shift,
            hi: self.hi + shift,
            ..self
        }
    }

    /// The turn that a pose near `v` is held to: `v` moved by whole turns
    /// to near the middle of the limit.
    pub fn near_turn(l: Option<Limit>, v: f32) -> f32 {
        wrap_near(v, l.map_or(0.0, |l| l.mid()))
    }

    /// The edge that `v` is past, if it is outside the limit.
    pub fn past(&self, v: f32) -> Option<Edge> {
        if v < self.lo {
            Some(Edge::Lo)
        } else if v > self.hi {
            Some(Edge::Hi)
        } else {
            None
        }
    }

    pub fn clamp(&self, v: f32) -> f32 {
        if self.locked {
            v.clamp(self.lo, self.hi)
        } else {
            v
        }
    }

    /// The limit after N: the edge nearer to `v` moves to `v`, and the
    /// limit locks. Without a limit, the new limit goes from the rest
    /// turn (0) to `v`. Values are rounded to 0.1 degree.
    pub fn set_near(old: Option<Limit>, v: f32) -> Limit {
        let v = (v * 10.0).round() / 10.0;
        let (lo, hi) = match old {
            None => (v.min(0.0), v.max(0.0)),
            Some(l) if v <= l.lo => (v, l.hi),
            Some(l) if v >= l.hi => (l.lo, v),
            Some(l) if v - l.lo < l.hi - v => (v, l.hi),
            Some(l) => (l.lo, v),
        };
        Limit {
            lo,
            hi,
            locked: true,
        }
    }
}

/// A number for a JSON file: a whole number has no ".0".
fn num(v: f32) -> Value {
    let v = (v as f64 * 10.0).round() / 10.0;
    if v.fract() == 0.0 {
        json!(v as i64)
    } else {
        json!(v)
    }
}

/// Sets the `limit` and the lock of named parts in a rig file's JSON.
/// `limit_unlocked` is written only when the limit is unlocked. Other
/// fields stay.
pub fn set_rig_limits(rig: &mut Value, changes: &[(String, Limit)]) {
    let Some(parts) = rig.get_mut("parts").and_then(Value::as_array_mut) else {
        return;
    };
    for part in parts.iter_mut().filter_map(Value::as_object_mut) {
        let name = part.get("name").and_then(Value::as_str).unwrap_or("");
        if let Some((_, l)) = changes.iter().find(|c| c.0 == name) {
            part.insert("limit".into(), json!([num(l.lo), num(l.hi)]));
            if l.locked {
                part.remove("limit_unlocked");
            } else {
                part.insert("limit_unlocked".into(), json!(true));
            }
        }
    }
}

/// Writes the new limits into a rig file, in the layout of `bent cut`.
fn save_rig_limits(path: &Path, changes: &[(String, Limit)]) -> Result<(), String> {
    let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
    let mut rig: Value =
        serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
    set_rig_limits(&mut rig, changes);
    let out = serde_json::to_string_pretty(&rig).map_err(|e| e.to_string())? + "\n";
    let tmp = path.with_extension("json.tmp");
    std::fs::write(&tmp, out).map_err(|e| format!("{}: {e}", tmp.display()))?;
    std::fs::rename(&tmp, path).map_err(|e| format!("{}: {e}", path.display()))
}

/// The date (year, month, day) of a day count from 1970-01-01, in the
/// proleptic Gregorian calendar (Howard Hinnant's `civil_from_days`).
pub fn civil(days: i64) -> (i64, u32, u32) {
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z.rem_euclid(146_097);
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = (doy - (153 * mp + 2) / 5 + 1) as u32;
    let m = if mp < 10 { mp + 3 } else { mp - 9 } as u32;
    (yoe + era * 400 + i64::from(m <= 2), m, d)
}

/// Today's date (UTC), as 2026-12-08.
pub(crate) fn today() -> String {
    let secs = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_secs());
    let (y, m, d) = civil((secs / 86_400) as i64);
    format!("{y}-{m:02}-{d:02}")
}

fn range(l: Option<Limit>) -> String {
    match l {
        Some(l) if l.locked => format!("{} to {}", num(l.lo), num(l.hi)),
        Some(l) => format!("{} to {}, unlocked", num(l.lo), num(l.hi)),
        None => "none".into(),
    }
}

/// One row of the table "Mikey's changes" in `plan/limits-log.md`.
pub fn log_row(date: &str, rig: &str, joint: &str, before: Option<Limit>, after: Limit) -> String {
    format!(
        "| {date} | {rig} | {joint} | {} | {} |\n",
        range(before),
        range(Some(after))
    )
}

/// `plan/limits-log.md` in the folder of the scene or a folder above it.
fn find_log(scene: &Path) -> Option<PathBuf> {
    let dir = std::fs::canonicalize(scene).ok()?;
    dir.ancestors()
        .map(|a| a.join("plan/limits-log.md"))
        .find(|p| p.is_file())
}

/// The rig file of a joint and its limit in that file.
type RigLimit = (PathBuf, Option<Limit>);
/// The new limits of the parts of one rig file.
type RigChanges = (PathBuf, Vec<(String, Limit)>);

/// The limits of the joints, as the rig files give them.
fn rig_limits(
    scene: &Path,
    cast: &[format::Member],
    stage: &Stage,
    joints: &[Joint],
) -> Result<Vec<RigLimit>, String> {
    let mut out = Vec::new();
    for j in joints {
        let m = cast
            .iter()
            .find(|m| m.name == stage.cast[j.member].name)
            .ok_or(format!("no cast member {:?}", j.who))?;
        let path = format::beside(scene, &m.rig);
        let rig = format::load_rig(&path)?;
        let limit = rig.parts.iter().find(|p| p.name == j.name).and_then(|p| {
            p.limit.map(|[lo, hi]| {
                Limit {
                    lo,
                    hi,
                    locked: !p.limit_unlocked,
                }
                .normal()
            })
        });
        out.push((path, limit));
    }
    Ok(out)
}

/// The window draws the members that never move once, into layers.
enum Layer {
    /// Still members, drawn on a clear picture (or on the paper, when it
    /// is the first layer).
    Still(Pixmap),
    Moving(usize),
}

fn layers(stage: &Stage, w: u32, h: u32) -> Vec<Layer> {
    let mut out: Vec<Layer> = Vec::new();
    for (mi, m) in stage.cast.iter().enumerate() {
        if !m.is_still() {
            out.push(Layer::Moving(mi));
            continue;
        }
        if !matches!(out.last(), Some(Layer::Still(_))) {
            let mut p = Pixmap::new(w, h).expect("non-zero size");
            if out.is_empty() {
                stage.fill_paper(&mut p);
            }
            out.push(Layer::Still(p));
        }
        if let Some(Layer::Still(p)) = out.last_mut() {
            stage.draw_member(mi, 0.0, p);
        }
    }
    out
}

/// Draws the stage at time `t` from the layers. Without grain.
fn draw_layers(stage: &Stage, layers: &[Layer], t: f32, pix: &mut Pixmap) {
    for (i, layer) in layers.iter().enumerate() {
        match layer {
            Layer::Still(p) if i == 0 => pix.data_mut().copy_from_slice(p.data()),
            Layer::Still(p) => pix.draw_pixmap(
                0,
                0,
                p.as_ref(),
                &tiny_skia::PixmapPaint::default(),
                tiny_skia::Transform::identity(),
                None,
            ),
            Layer::Moving(mi) => {
                if i == 0 {
                    stage.fill_paper(pix);
                }
                stage.draw_member(*mi, t, pix);
            }
        }
    }
    if layers.is_empty() {
        stage.fill_paper(pix);
    }
}

/// A take while Mikey records it.
struct Take {
    /// The turn of the joint when the take started.
    base: f32,
    /// The mouse height when the take started.
    press_y: f32,
    /// The turn from the arrow keys.
    keyed: f32,
    value: f32,
    samples: Vec<(f32, f32)>,
}

/// One thing that Mikey asks for, by a key or a menu. The window or the
/// app turns its keys into these (`bent puppet`: `keys_of_window`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Act {
    PlayPause,
    Start,
    /// One drawing back or on, when paused.
    Back,
    On,
    NextJoint,
    LastJoint,
    Light,
    /// The last or the next key of the joint, when paused.
    LastKey,
    NextKey,
    Undo,
    Save,
    Quit,
    SetKey,
    DeleteKey,
    Lock,
    Near,
    /// The next channel that a pose sets: turn, scale, move (B-025).
    NextChannel,
    /// The whole puppet, or the picked part alone (B-025).
    Whole,
    /// Cast work (B-019): one step to the front or to the back, a bit
    /// bigger or smaller.
    Front,
    Behind,
    Bigger,
    Smaller,
}

/// The input of one step: the acts, and what is held down now.
#[derive(Debug, Default, Clone)]
pub struct Input {
    pub acts: Vec<Act>,
    pub up: bool,
    pub down: bool,
    pub mouse_down: bool,
    /// The mouse position in picture pixels.
    pub mouse_x: f32,
    pub mouse_y: f32,
}

impl Input {
    fn has(&self, a: Act) -> bool {
        self.acts.contains(&a)
    }
}

/// What a step did.
#[derive(Debug, Default, Clone, Copy)]
pub struct Step {
    /// Quit was asked for, and nothing is unsaved (or Quit came twice).
    pub quit: bool,
    /// The picture in `buf` changed.
    pub redrawn: bool,
}

/// What the picture shows: (drawing, live value, joint, keys version,
/// light, tools, channel, whole).
type Shown = (u32, Option<Live>, usize, usize, bool, bool, Channel, bool);

/// A value of a channel as text.
pub fn value_text(ch: Channel, v: [f32; 2]) -> String {
    match ch {
        Channel::Turn => format!("{:.1}°", v[0]),
        Channel::Scale => format!("x {:.3}, y {:.3}", v[0], v[1]),
        Channel::Move => format!("x {:.1}, y {:.1}", v[0], v[1]),
    }
}

/// A scene open for play and puppet work: the scene, the keys, the limits
/// and the picture. `bent puppet` and `bent app` both drive it.
pub struct Session {
    pub scene: PathBuf,
    doc: SceneDoc,
    stage: Stage,
    grain: Grain,
    pix: Pixmap,
    mask: Pixmap,
    layers: Vec<Layer>,
    joints: Vec<Joint>,
    ji: usize,
    /// The rig file and the saved limit of each joint.
    saved: Vec<RigLimit>,
    /// The limit of each joint in the window, at first as the rig saves it.
    limits: Vec<Option<Limit>>,
    /// Where the limit lines are on the picture, from the last drawing.
    edges: Option<Edges>,
    /// A drag of a limit edge: the edge, and the limit when it started.
    edge_drag: Option<(Edge, Limit)>,
    /// The mouse button was down in the last step.
    was_down: bool,
    pub w: u32,
    pub h: u32,
    /// The picture as 0RGB pixels.
    pub buf: Vec<u32>,
    fps: f32,
    playing: bool,
    playhead: f32,
    take: Option<Take>,
    /// The keys and the cast before each change, for Z.
    undo: Vec<Snap>,
    unsaved: usize,
    /// A pose while paused, before K sets it as a key: the value of the
    /// channel (a turn is `[turn, 0]`), and the part and the drawing that
    /// it belongs to.
    pose: Option<[f32; 2]>,
    pose_at: (usize, u32),
    /// A drag while paused: the mouse (x, y) and the value when it started.
    pose_drag: Option<(f32, f32, [f32; 2])>,
    /// The channel that a pose sets (B-025): turn, scale or move.
    channel: Channel,
    /// On: a pose moves the whole puppet of the picked part (B-025).
    whole: bool,
    /// A value typed in the app, for the next step.
    typed: Option<[f32; 2]>,
    light: bool,
    /// Show the puppet tools on the picture: the ring on the pin, the
    /// limit lines and the key strip. Off, the picture is the scene.
    tools: bool,
    /// Goes up each time the keys change, so that the picture draws again.
    keys_version: usize,
    quit_warned: bool,
    note: String,
    /// Cast work (B-019): on, the mouse picks, moves and scales the cast
    /// members, and the picture lights the picked one.
    place: bool,
    /// The picked cast member, by name.
    picked: Option<String>,
    place_drag: Option<cast::Drag>,
    /// The member that the last change scaled, so that many small steps
    /// of one scale are one change for Z.
    scaling: Option<String>,
    drawn: Option<Shown>,
    redraws: u32,
    rate: f32,
    rate_since: Instant,
    /// The turn of the joint on the picture now.
    cur: f32,
    t: f32,
    /// The edge of the limit that stopped the pose or the take, while it
    /// holds the part there (B-024).
    stopped: Option<Edge>,
    /// The joint view (B-024): the picture of the picked part up close,
    /// and what it showed.
    closeup: Option<(Shown, Closeup)>,
}

/// The picked part and its children alone and large, at the pose on the
/// stage (B-024, D19). The joint view of the app shows it.
pub struct Closeup {
    pub w: u32,
    pub h: u32,
    /// The picture as 0RGB pixels.
    pub buf: Vec<u32>,
    /// The pin on the picture.
    pub pin: (f32, f32),
    /// The radius of a circle around the pin that the parts fit in.
    pub radius: f32,
    /// The screen angle (radians, clockwise from the right) in which the
    /// part points at the turn `Dial::cur`.
    pub now: f32,
    /// -1 for a mirrored part: a larger turn goes counterclockwise.
    pub sign: f32,
    /// Goes up by one for each new picture.
    pub serial: u64,
}

/// What the limit dial of the joint view shows.
pub struct Dial {
    pub cur: f32,
    pub limit: Option<Limit>,
    pub stopped: Option<Edge>,
}

impl Closeup {
    /// The screen angle of the part at the turn `v`.
    pub fn angle(&self, v: f32, cur: f32) -> f32 {
        self.now + self.sign * (v - cur).to_radians()
    }
}

impl Session {
    /// Opens `scene` with a picture `width` pixels wide (4:3).
    pub fn open(scene: &Path, width: u32) -> Result<Session, String> {
        let w = width.clamp(160, 2880);
        let h = w * 3 / 4;
        let doc = SceneDoc::load(scene)?;
        let mut stage = Stage::load(scene)?;
        stage.keep_small_levels(w);
        stage.quality = tiny_skia::FilterQuality::Bilinear;
        let grain = Grain::new(stage.seed, stage.grain, w, h);
        let joints = movable(&stage);
        let layers = layers(&stage, w, h);
        let ji = joints.iter().position(|j| j.name == "jaw").unwrap_or(0);
        let saved = rig_limits(scene, &doc.cast()?, &stage, &joints)?;
        let limits = saved.iter().map(|(_, l)| *l).collect();
        let fps = stage.drawn_fps as f32;
        Ok(Session {
            scene: scene.to_path_buf(),
            doc,
            stage,
            grain,
            pix: Pixmap::new(w, h).expect("non-zero size"),
            mask: Pixmap::new(w, h).expect("non-zero size"),
            layers,
            joints,
            ji,
            saved,
            limits,
            edges: None,
            edge_drag: None,
            was_down: false,
            w,
            h,
            buf: vec![0u32; (w * h) as usize],
            fps,
            playing: true,
            playhead: 0.0,
            take: None,
            undo: Vec::new(),
            unsaved: 0,
            pose: None,
            pose_at: (usize::MAX, u32::MAX),
            pose_drag: None,
            channel: Channel::Turn,
            whole: false,
            typed: None,
            light: true,
            tools: true,
            keys_version: 0,
            quit_warned: false,
            note: String::new(),
            place: false,
            picked: None,
            place_drag: None,
            scaling: None,
            drawn: None,
            redraws: 0,
            rate: 0.0,
            rate_since: Instant::now(),
            cur: 0.0,
            t: 0.0,
            stopped: None,
            closeup: None,
        })
    }

    pub fn has_joints(&self) -> bool {
        !self.joints.is_empty()
    }
    pub fn playing(&self) -> bool {
        self.playing
    }
    pub fn recording(&self) -> bool {
        self.take.is_some()
    }
    /// The number of changes that are not saved.
    pub fn unsaved(&self) -> usize {
        self.unsaved
    }
    pub fn set_tools(&mut self, on: bool) {
        self.tools = on;
    }
    /// The time of the drawing on the picture, and the length of the scene.
    pub fn time(&self) -> (f32, f32) {
        (self.t, self.stage.length)
    }
    /// Pictures drawn each second.
    pub fn rate(&self) -> f32 {
        self.rate
    }
    pub fn note(&self) -> &str {
        &self.note
    }
    /// The name of the picked joint, its number and the number of joints.
    pub fn joint(&self) -> (String, usize, usize) {
        match self.joints.get(self.ji) {
            Some(j) => (j.name.clone(), self.ji + 1, self.joints.len()),
            None => (String::new(), 0, 0),
        }
    }
    /// The channel that a pose sets, and whether it moves the whole
    /// puppet (B-025).
    pub fn channel(&self) -> (Channel, bool) {
        (self.channel, self.whole)
    }
    pub fn set_channel(&mut self, ch: Channel, whole: bool) {
        if (ch, whole) != (self.channel, self.whole) && self.take.is_none() {
            self.keep_pose_or_say();
            self.channel = ch;
            self.whole = whole;
            self.drop_pose();
        }
    }
    /// The channel in words.
    pub fn channel_name(&self) -> &'static str {
        match self.channel {
            Channel::Turn => "turn",
            Channel::Scale => "squash and stretch",
            Channel::Move => "move",
        }
    }
    /// The part that a pose sets (none: the whole puppet), as an index
    /// and as a name.
    fn target_part(&self) -> (Option<usize>, Option<String>) {
        match self.joints.get(self.ji) {
            Some(j) if !self.whole => (Some(j.part), Some(j.name.clone())),
            _ => (None, None),
        }
    }
    /// The name of what a pose sets: the part, or the whole puppet.
    pub fn target_name(&self) -> String {
        match self.joints.get(self.ji) {
            Some(j) if self.whole => format!("all of {}", j.who),
            Some(j) => j.name.clone(),
            None => String::new(),
        }
    }
    /// The value of the channel on the picture now: the pose, or the keys.
    pub fn value(&self) -> [f32; 2] {
        let ch = self.channel;
        if let Some(l) = self.stage.live
            && let Some(j) = self.joints.get(self.ji)
            && l.member == j.member
            && l.part == self.target_part().0
            && l.channel == ch
        {
            return l.v;
        }
        match self.joints.get(self.ji) {
            Some(j) => self.stage.keyed(j.member, self.target_part().0, ch, self.t),
            None => ch.start(),
        }
    }
    /// The value of the channel as text.
    pub fn value_text(&self) -> String {
        value_text(self.channel, self.value())
    }
    /// Poses the channel to `v`, as a drag does, for the next step. Only
    /// when paused; K then sets the key.
    pub fn set_value(&mut self, v: [f32; 2]) {
        if !self.playing && self.take.is_none() {
            self.typed = Some(v);
        }
    }
    /// Forgets a pose that is not a key.
    fn drop_pose(&mut self) {
        self.pose = None;
        self.pose_drag = None;
        self.typed = None;
        self.stopped = None;
        self.stage.live = None;
    }
    /// Sets the key of a pose that waits for K, at its drawing, before
    /// the pick changes or the scene saves (B-030). Mikey's bug: a turn or
    /// a move of the whole puppet snapped back when he picked a part.
    fn keep_pose(&mut self) -> Result<(), String> {
        let Some(v) = self.pose else { return Ok(()) };
        let (ji, d) = self.pose_at;
        if self.take.is_some() || self.playing || ji != self.ji {
            return Ok(());
        }
        let j = self.joints[ji].clone();
        let (_, part) = self.target_part();
        let ch = self.channel;
        let t = d as f32 / self.fps;
        let mut keys = self.doc.keys_json();
        let before = keys.clone();
        set_channel_key(&mut keys, &j.who, part.as_deref(), ch, t, v);
        self.set_keys(before, keys)?;
        self.note = format!(
            "kept the {} pose of {} at {t:.2} s as a key: {} (Z undoes it)",
            self.channel_name(),
            self.target_name(),
            value_text(ch, v)
        );
        self.drop_pose();
        Ok(())
    }
    /// `keep_pose` for a caller that cannot return an error: the note
    /// says it.
    fn keep_pose_or_say(&mut self) {
        if let Err(e) = self.keep_pose() {
            self.note = format!("the pose was not kept: {e}");
        }
    }
    /// Puts `keys` in the scene and on the stage, as one change for Z.
    fn set_keys(&mut self, before: Vec<Value>, keys: Vec<Value>) -> Result<(), String> {
        self.undo.push(Snap {
            keys: before,
            cast: self.doc.cast_json(),
        });
        self.doc.set_keys_json(keys);
        self.stage.set_keys(&self.doc.keys()?)?;
        self.keys_version += 1;
        self.unsaved += 1;
        self.quit_warned = false;
        Ok(())
    }
    /// The value after a drag of (dx, dy) picture pixels from `base`.
    fn dragged(&self, base: [f32; 2], dx: f32, dy: f32, t: f32) -> [f32; 2] {
        match self.channel {
            // Up turns counterclockwise (a negative angle).
            Channel::Turn => [base[0] + dy * MOUSE_GAIN, 0.0],
            Channel::Scale => [base[0] + dx * SCALE_GAIN, base[1] - dy * SCALE_GAIN],
            Channel::Move => {
                // The drag in the frame of the move: the part follows the
                // mouse.
                let j = &self.joints[self.ji];
                let f = self
                    .stage
                    .move_frame(j.member, self.target_part().0, t, self.w);
                let det = f.sx * f.sy - f.kx * f.ky;
                if det.abs() < 1e-9 {
                    return base;
                }
                [
                    base[0] + (f.sy * dx - f.kx * dy) / det,
                    base[1] + (-f.ky * dx + f.sx * dy) / det,
                ]
            }
        }
    }

    /// The limit dial of the picked joint (B-024).
    pub fn dial(&self) -> Dial {
        Dial {
            cur: self.cur,
            limit: self.limits.get(self.ji).copied().flatten(),
            stopped: self.stopped,
        }
    }

    /// The picked part and its children up close, in a picture of at most
    /// `w` by `h` pixels (B-024). It draws again only when the picture
    /// of the stage changed, or the size.
    pub fn closeup(&mut self, w: u32, h: u32) -> Option<&Closeup> {
        let j = self.joints.get(self.ji)?;
        let state = self.drawn?;
        let (w, h) = (w.clamp(16, 1600), h.clamp(16, 1600));
        let fresh = matches!(&self.closeup, Some((s, c)) if *s == state && c.w == w && c.h == h);
        if !fresh {
            let t = self.t;
            let (pin, reach, centre) = self.stage.branch_reach(j.member, j.part, t);
            let mut pix = Pixmap::new(w, h)?;
            self.stage.fill_paper(&mut pix);
            let radius = w.min(h) as f32 / 2.0 * 0.92;
            let k = radius / reach;
            let (cx, cy) = (w as f32 / 2.0, h as f32 / 2.0);
            let view = tiny_skia::Transform::from_translate(cx, cy)
                .pre_scale(k, k)
                .pre_translate(-pin[0], -pin[1]);
            self.stage.draw_branch(j.member, j.part, t, view, &mut pix);
            let mut buf = vec![0u32; (w * h) as usize];
            to_buffer(&pix, &mut buf);
            let sign = if self.stage.is_mirrored(j.member, j.part, t) {
                -1.0
            } else {
                1.0
            };
            let now = (centre[1] - pin[1]).atan2(centre[0] - pin[0]);
            let serial = self.closeup.as_ref().map_or(0, |(_, c)| c.serial + 1);
            let c = Closeup {
                serial,
                w,
                h,
                buf,
                pin: (cx, cy),
                radius,
                now,
                sign,
            };
            self.closeup = Some((state, c));
        }
        self.closeup.as_ref().map(|(_, c)| c)
    }

    /// The limit of the picked joint, as text.
    pub fn limit_text(&self) -> String {
        let text = match self.limits.get(self.ji).copied().flatten() {
            Some(l) if l.locked => format!("limit {} to {}", num(l.lo), num(l.hi)),
            Some(l) => format!("limit {} to {} UNLOCKED", num(l.lo), num(l.hi)),
            None => "no limit".into(),
        };
        if self.stopped.is_some() {
            text + ", STOPPED at the limit"
        } else {
            text
        }
    }
    /// The turn of the picked joint on the picture, in degrees.
    pub fn turn(&self) -> f32 {
        self.cur
    }
    pub fn state_text(&self) -> &'static str {
        match (&self.take, self.playing, self.pose) {
            (Some(_), _, _) => "RECORDING",
            (None, true, _) => "playing",
            (None, false, None) => "paused",
            (None, false, Some(_)) => "paused, pose not keyed",
        }
    }

    /// One line of state, for the title of the `bent puppet` window.
    pub fn status(&self) -> String {
        let (name, n, of) = self.joint();
        let (t, length) = self.time();
        let unsaved = if self.unsaved > 0 { ", not saved" } else { "" };
        format!(
            "bent puppet: {name} ({n}/{of}) {:.1} deg, {} | {} {t:.2}/{length:.1} s | {:.0} fps | {} changes{unsaved} | {}",
            self.cur,
            self.limit_text(),
            self.state_text(),
            self.rate,
            self.undo.len(),
            self.note,
        )
    }

    /// Saves the keys into the scene and the changed limits into the
    /// rigs. Returns what it did, as a note.
    pub fn save(&mut self) -> Result<String, String> {
        self.keep_pose()?;
        self.doc.save(&self.scene)?;
        let n = save_limits(&self.scene, &self.joints, &mut self.saved, &self.limits)?;
        self.unsaved = 0;
        let mut note = format!("saved {}", self.scene.display());
        if n > 0 {
            note += &format!(" and {n} limits");
        }
        eprintln!("bent: {note}");
        self.note = note.clone();
        Ok(note)
    }

    /// Moves the scene on by `dt` seconds and acts on `input`. Draws the
    /// picture into `buf` again if it changed.
    pub fn step(&mut self, dt: f32, input: &Input) -> Result<Step, String> {
        let mut out = Step::default();
        let fps = self.fps;
        let length = self.stage.length;
        let mut wrapped = false;
        if self.playing {
            self.playhead += dt;
            if self.playhead >= length {
                self.playhead %= length;
                wrapped = true;
            }
        }

        // Acts that act once.
        if input.has(Act::PlayPause) {
            self.playing = !self.playing;
        }
        if input.has(Act::Start) {
            self.playhead = 0.0;
            wrapped = true;
        }
        if !self.playing {
            if input.has(Act::Back) {
                self.playhead = ((self.playhead * fps).round() - 1.0).max(0.0) / fps;
            }
            if input.has(Act::On) {
                self.playhead = ((self.playhead * fps).round() + 1.0).min(length * fps - 1.0) / fps;
            }
        }
        if input.has(Act::Light) {
            self.light = !self.light;
        }
        if self.place {
            return self.step_place(input);
        }
        if self.joints.is_empty() {
            // A scene without joints only plays.
            if input.has(Act::Quit) {
                out.quit = true;
            }
            let d = ((self.playhead * fps + 1e-3).floor() as u32).min((length * fps) as u32 - 1);
            self.t = d as f32 / fps;
            out.redrawn = self.draw(d);
            self.count_rate(out.redrawn);
            return Ok(out);
        }
        let n = self.joints.len();
        let repick = [Act::NextJoint, Act::LastJoint, Act::NextChannel, Act::Whole];
        if self.take.is_none() && repick.iter().any(|&a| input.has(a)) {
            self.keep_pose()?;
        }
        if self.take.is_none() && input.has(Act::NextJoint) {
            self.ji = (self.ji + 1) % n;
        }
        if self.take.is_none() && input.has(Act::LastJoint) {
            self.ji = (self.ji + n - 1) % n;
        }
        if self.take.is_none() && input.has(Act::NextChannel) {
            self.channel = self.channel.next();
            self.drop_pose();
            self.note = format!("a pose sets {}", self.channel_name());
        }
        if self.take.is_none() && input.has(Act::Whole) {
            self.whole = !self.whole;
            self.drop_pose();
            self.note = if self.whole {
                "a pose moves the whole puppet".into()
            } else {
                "a pose moves the picked part".into()
            };
        }
        let ji = self.ji;
        let j = self.joints[ji].clone();
        let (part_ix, part_name) = self.target_part();
        let ch = self.channel;
        // Takes and limits are of the turn of a part (B-025).
        let turning = ch == Channel::Turn && !self.whole;
        let back = input.has(Act::LastKey);
        let on = input.has(Act::NextKey);
        if !self.playing && (back || on) {
            let now_d = (self.playhead * fps + 1e-3).floor();
            let ds = channel_keys(&self.doc.keys_json(), &j.who, part_name.as_deref(), ch)
                .into_iter()
                .map(|k| (k.0 * fps).round());
            let to = if on {
                ds.into_iter().find(|&kd| kd > now_d)
            } else {
                ds.rev().find(|&kd| kd < now_d)
            };
            match to {
                Some(kd) => self.playhead = kd / fps,
                None => self.note = format!("no more {} keys of {}", ch.key(), self.target_name()),
            }
        }
        if self.take.is_none() && input.has(Act::Undo) {
            self.undo_once()?;
        }
        if self.take.is_none() && input.has(Act::Save) {
            self.save()?;
        }
        if input.has(Act::Quit) {
            if self.unsaved == 0 || self.quit_warned {
                out.quit = true;
                return Ok(out);
            }
            self.quit_warned = true;
            self.note = "not saved: S saves, Esc again quits".into();
        }

        // The take.
        let d = ((self.playhead * fps + 1e-3).floor() as u32).min((length * fps) as u32 - 1);
        let t = d as f32 / fps;
        self.t = t;
        // A pose that is not a key goes away when the scene plays, or
        // when the drawing or the joint changes.
        if self.pose.is_some() && (self.playing || self.pose_at != (ji, d)) {
            self.pose = None;
            self.pose_drag = None;
            self.stage.live = None;
            self.note = "the pose was not keyed (K sets a key)".into();
        }
        if self.stopped.is_some() && self.pose.is_none() && self.take.is_none() {
            self.stopped = None;
        }
        let mouse_y = input.mouse_y;
        // A press on a limit line drags that edge of the limit (B-017).
        // While it drags, the mouse does not turn the part.
        let press = input.mouse_down && !self.was_down;
        self.was_down = input.mouse_down;
        if press
            && self.take.is_none()
            && turning
            && let (Some(l), Some(e)) = (self.limits[ji], self.edge_at(input.mouse_x, mouse_y))
        {
            self.edge_drag = Some((e, l));
        }
        if let Some((edge, before)) = self.edge_drag {
            if input.mouse_down {
                let geo = self.edges.expect("a drag starts on the lines");
                if let Some(v) = geo.turn_at(input.mouse_x, mouse_y)
                    && let Some(l) = self.limits[ji]
                {
                    // The edge moves by the short way from where it is,
                    // not a whole turn away (B-024).
                    let old = match edge {
                        Edge::Lo => l.lo,
                        Edge::Hi => l.hi,
                    };
                    let l = l.with_edge(edge, wrap_near(v, old)).normal();
                    if Some(l) != self.limits[ji] {
                        self.set_limit(ji, l);
                    }
                }
            } else {
                self.edge_drag = None;
                if self.limits[ji] != Some(before) {
                    self.unsaved += 1;
                    self.quit_warned = false;
                }
            }
        }
        let mouse_down = input.mouse_down && self.edge_drag.is_none();
        let (up, down) = (input.up, input.down);
        let held = mouse_down || up || down;
        if !turning && held && self.playing && self.take.is_none() {
            self.note = format!(
                "pause first (Space): {} is set pose by pose",
                self.channel_name()
            );
        }
        let held = held && turning;
        if let Some(tk) = &mut self.take
            && (wrapped || !held || !self.playing)
        {
            // The take ends at the end of the loop too, so that it does
            // not run on over the start.
            let samples = std::mem::take(&mut tk.samples);
            self.take = None;
            self.stage.live = None;
            if !samples.is_empty() {
                let mut keys = self.doc.keys_json();
                self.undo.push(self.snap());
                apply_take(&mut keys, &j.who, &j.name, &samples);
                self.doc.set_keys_json(keys);
                self.stage.set_keys(&self.doc.keys()?)?;
                self.keys_version += 1;
                self.unsaved += 1;
                self.quit_warned = false;
                self.note = format!("take of {}: {:.2} s to {:.2} s", j.name, samples[0].0, t);
            }
        } else if self.take.is_none() && held && self.playing && !wrapped {
            let base = self.stage.cast[j.member].parts[j.part]
                .ch
                .turn
                .at(t, [0.0, 0.0])[0];
            let base = Limit::near_turn(self.limits[ji], base);
            self.take = Some(Take {
                base,
                press_y: mouse_y,
                keyed: 0.0,
                value: base,
                samples: Vec::new(),
            });
        }
        if let Some(tk) = &mut self.take {
            if up {
                tk.keyed -= KEY_SPEED * dt;
            }
            if down {
                tk.keyed += KEY_SPEED * dt;
            }
            // Up turns counterclockwise (a negative angle).
            let raw = tk.base - (tk.press_y - mouse_y) * MOUSE_GAIN + tk.keyed;
            let v = self.limits[ji].map_or(raw, |l| l.clamp(raw));
            self.stopped = self.limits[ji]
                .filter(|_| v != raw)
                .and_then(|l| l.past(raw));
            if v != raw {
                // At the limit: the part stops, and a move back turns it
                // back at once.
                tk.base = v;
                tk.press_y = mouse_y;
                tk.keyed = 0.0;
            }
            tk.value = v;
            if tk.samples.last().is_none_or(|s| s.0 != t) {
                tk.samples.push((t, tk.value));
            }
            self.stage.live = Some(Live::turn(j.member, j.part, tk.value));
        }

        // Pose by pose, while paused (D12). The pose sets one channel of
        // the part or of the whole puppet (B-025).
        if !self.playing && self.take.is_none() {
            let now_value = self
                .pose
                .unwrap_or_else(|| self.stage.keyed(j.member, part_ix, ch, t));
            // A turn starts within half a turn of the limit, so that a
            // turn a whole turn off (Mikey's larm, B-024) comes back.
            let limit = if turning { self.limits[ji] } else { None };
            let start = match ch {
                Channel::Turn => [Limit::near_turn(limit, now_value[0]), 0.0],
                _ => now_value,
            };
            let mut v = start;
            if mouse_down {
                let (px, py, base) = *self
                    .pose_drag
                    .get_or_insert((input.mouse_x, mouse_y, start));
                v = self.dragged(base, input.mouse_x - px, mouse_y - py, t);
            } else {
                self.pose_drag = None;
            }
            // Up turns counterclockwise, stretches up and moves up.
            let k = dt
                * match ch {
                    Channel::Turn => -KEY_SPEED,
                    Channel::Scale => SCALE_KEY_SPEED,
                    Channel::Move => -MOVE_KEY_SPEED,
                };
            let i = if ch == Channel::Turn { 0 } else { 1 };
            if up {
                v[i] += k;
            }
            if down {
                v[i] -= k;
            }
            if let Some(typed) = self.typed.take() {
                v = typed;
            }
            if v != start && ch == Channel::Turn {
                let c = limit.map_or(v[0], |l| l.clamp(v[0]));
                if c != v[0]
                    && let Some(d) = &mut self.pose_drag
                {
                    *d = (input.mouse_x, mouse_y, [c, 0.0]);
                }
                self.stopped = if c != v[0] {
                    limit.and_then(|l| l.past(v[0]))
                } else {
                    None
                };
                v[0] = c;
            }
            if v != start {
                self.pose = Some(v);
                self.pose_at = (ji, d);
            }
            let set = input.has(Act::SetKey);
            let del = input.has(Act::DeleteKey);
            if set || del {
                let mut keys = self.doc.keys_json();
                let before = keys.clone();
                let name = self.target_name();
                let what = self.channel_name();
                let changed = if set {
                    let fresh = self.pose.is_some();
                    set_channel_key(&mut keys, &j.who, part_name.as_deref(), ch, t, v);
                    self.note = format!("{what} key of {name} at {t:.2} s: {}", value_text(ch, v));
                    if !fresh {
                        // Mikey's note (B-024): a key without a new pose
                        // keeps the value that was already here.
                        self.note += " (no new pose here: the key keeps the value that was here)";
                    }
                    true
                } else if remove_channel_at(&mut keys, &j.who, part_name.as_deref(), ch, t) {
                    self.note = format!("deleted the {what} key of {name} at {t:.2} s");
                    true
                } else {
                    self.note = format!("no {what} key of {name} at {t:.2} s");
                    false
                };
                if changed {
                    self.set_keys(before, keys)?;
                    self.pose = None;
                    self.pose_drag = None;
                }
            }
            self.stage.live = self.pose.map(|v| Live {
                member: j.member,
                part: part_ix,
                channel: ch,
                v,
            });
        } else if self.playing && input.has(Act::SetKey) {
            self.note = "pause first (Space): K sets a key at a drawing".into();
        }

        // The limit of the joint (B-014).
        self.cur = match self.stage.live {
            Some(l) if (l.member, l.part, l.channel) == (j.member, Some(j.part), Channel::Turn) => {
                l.v[0]
            }
            _ => self.stage.keyed(j.member, Some(j.part), Channel::Turn, t)[0],
        };
        let cur = self.cur;
        let lock = turning && input.has(Act::Lock);
        let near = turning && self.take.is_none() && input.has(Act::Near);
        if !turning && (input.has(Act::Lock) || input.has(Act::Near)) {
            self.note = "a limit is of the turn of a part (C picks turn, W the part)".into();
        }
        if lock || near {
            let new = match self.limits[ji] {
                Some(mut l) if lock => {
                    l.locked = !l.locked;
                    Some(l)
                }
                None if lock => {
                    self.note = format!("{} has no limit: N sets one", j.name);
                    None
                }
                old => Some(Limit::set_near(old, Limit::near_turn(old, cur)).normal()),
            };
            if let Some(l) = new {
                self.set_limit(ji, l);
                // A save writes the edges and the lock (B-017).
                self.unsaved += 1;
                self.quit_warned = false;
            }
        }

        out.redrawn = self.draw(d);
        self.count_rate(out.redrawn);
        Ok(out)
    }

    /// Sets the limit of joint `ji` in the window. The same part of the
    /// same rig in another cast member gets the same limit.
    fn set_limit(&mut self, ji: usize, l: Limit) {
        let name = self.joints[ji].name.clone();
        for (k, other) in self.joints.iter().enumerate() {
            if other.name == name && self.saved[k].0 == self.saved[ji].0 {
                self.limits[k] = Some(l);
            }
        }
        let state = if l.locked { "locked" } else { "unlocked" };
        self.note = format!(
            "limit of {name}: {} to {} degrees, {state}",
            num(l.lo),
            num(l.hi)
        );
        self.keys_version += 1;
    }

    /// The edge of the limit of the picked joint near the picture point
    /// (x, y), if the limit lines show and the point is on one of them.
    /// The app uses it to show a hand over a line.
    pub fn edge_at(&self, x: f32, y: f32) -> Option<Edge> {
        if !self.tools || self.limits.get(self.ji).copied().flatten().is_none() {
            return None;
        }
        self.edges?.hit(x, y)
    }

    /// True while Mikey drags an edge of a limit.
    pub fn dragging_edge(&self) -> bool {
        self.edge_drag.is_some()
    }

    fn count_rate(&mut self, redrawn: bool) {
        if redrawn {
            self.redraws += 1;
        }
        let since = self.rate_since.elapsed().as_secs_f32();
        if since >= 1.0 {
            self.rate = self.redraws as f32 / since;
            self.redraws = 0;
            self.rate_since = Instant::now();
        }
    }

    /// Draws drawing `d` into `buf`, only if the picture changes.
    fn draw(&mut self, d: u32) -> bool {
        let state = (
            d,
            self.stage.live,
            self.ji,
            self.keys_version,
            self.light,
            self.tools,
            self.channel,
            self.whole,
        );
        if self.drawn == Some(state) {
            return false;
        }
        let (w, h, t) = (self.w, self.h, self.t);
        draw_layers(&self.stage, &self.layers, t, &mut self.pix);
        self.grain.apply(&mut self.pix);
        to_buffer(&self.pix, &mut self.buf);
        self.edges = None;
        if self.place {
            self.light_member(t);
        }
        if let Some(j) = self
            .joints
            .get(self.ji)
            .filter(|_| self.tools && !self.place)
        {
            let (px, py) = if self.whole {
                self.stage.origin_at(j.member, t, w)
            } else {
                self.stage.pin_at(j.member, j.part, t, w)
            };
            // Limit lines only for the turn of a part (B-025).
            let turning = self.channel == Channel::Turn && !self.whole;
            let limit = self.limits[self.ji].filter(|_| turning);
            if self.light || limit.is_some() {
                self.mask.fill(tiny_skia::Color::TRANSPARENT);
                let drawn = if self.whole {
                    self.stage.draw_member(j.member, t, &mut self.mask);
                    true
                } else {
                    self.stage.draw_part(j.member, j.part, t, &mut self.mask)
                };
                if drawn {
                    if self.light {
                        highlight(&mut self.buf, w, h, &self.mask);
                    }
                    if let (Some(l), Some(c)) = (limit, centre(&self.mask)) {
                        let sign = if self.stage.is_mirrored(j.member, j.part, t) {
                            -1.0
                        } else {
                            1.0
                        };
                        let e = Edges::new((px, py), c, self.cur, l, sign);
                        limit_lines(&mut self.buf, w, h, &e, l.locked);
                        self.edges = Some(e);
                    }
                }
            }
            mark(&mut self.buf, w, h, px, py, self.take.is_some());
            let part = (!self.whole).then_some(j.name.as_str());
            let keys = channel_keys(&self.doc.keys_json(), &j.who, part, self.channel);
            key_strip(&mut self.buf, w, h, &keys, self.stage.length, self.fps, d);
        }
        time_bar(&mut self.buf, w, h, t / self.stage.length);
        self.drawn = Some(state);
        true
    }
}

/// The acts of the keys pressed in a minifb window, the same keys as in
/// `HELP`.
fn keys_of_window(window: &Window) -> Input {
    let mut acts = Vec::new();
    let once = |k| window.is_key_pressed(k, KeyRepeat::No);
    let again = |k| window.is_key_pressed(k, KeyRepeat::Yes);
    let shift = window.is_key_down(K::LeftShift) || window.is_key_down(K::RightShift);
    for (pressed, act) in [
        (once(K::Space), Act::PlayPause),
        (once(K::Home), Act::Start),
        (again(K::Left), Act::Back),
        (again(K::Right), Act::On),
        (once(K::Tab) && !shift, Act::NextJoint),
        (once(K::Tab) && shift, Act::LastJoint),
        (once(K::H), Act::Light),
        (again(K::LeftBracket), Act::LastKey),
        (again(K::RightBracket), Act::NextKey),
        (once(K::Z), Act::Undo),
        (once(K::S), Act::Save),
        (once(K::Escape), Act::Quit),
        (once(K::K), Act::SetKey),
        (once(K::X) || once(K::Delete), Act::DeleteKey),
        (once(K::L), Act::Lock),
        (once(K::N), Act::Near),
        (once(K::C), Act::NextChannel),
        (once(K::W), Act::Whole),
    ] {
        if pressed {
            acts.push(act);
        }
    }
    Input {
        acts,
        up: window.is_key_down(K::Up),
        down: window.is_key_down(K::Down),
        mouse_down: window.get_mouse_down(MouseButton::Left),
        mouse_x: window
            .get_mouse_pos(MouseMode::Clamp)
            .map_or(0.0, |(x, _)| x),
        mouse_y: window
            .get_mouse_pos(MouseMode::Clamp)
            .map_or(0.0, |(_, y)| y),
    }
}

pub fn run(opts: &Opts) -> Result<(), String> {
    let mut s = Session::open(&opts.scene, opts.width)?;
    if opts.bench {
        return bench(&s.stage, &s.layers, &s.grain, &mut s.pix);
    }
    if !s.has_joints() {
        return Err("the scene has no joints to move".into());
    }
    let (w, h) = (s.w as usize, s.h as usize);
    let mut window = Window::new("bent puppet", w, h, WindowOptions::default())
        .map_err(|e| format!("cannot open the window: {e}"))?;
    window.set_target_fps(120);
    eprintln!("{HELP}");
    let mut last = Instant::now();
    let mut log_at = Instant::now();
    let mut title_at = Instant::now() - Duration::from_secs(1);
    while window.is_open() {
        let now = Instant::now();
        let dt = (now - last).as_secs_f32();
        last = now;
        let input = keys_of_window(&window);
        if s.step(dt, &input)?.quit {
            break;
        }
        window
            .update_with_buffer(&s.buf, w, h)
            .map_err(|e| e.to_string())?;
        if log_at.elapsed() >= Duration::from_secs(10) {
            log_at = Instant::now();
            eprintln!(
                "bent: the window draws {:.0} pictures each second",
                s.rate()
            );
        }
        if title_at.elapsed() >= Duration::from_millis(250) {
            title_at = Instant::now();
            window.set_title(&s.status());
        }
    }
    if s.unsaved() > 0 {
        eprintln!("bent: quit without saving the last changes");
    }
    Ok(())
}

/// Writes each limit that changed into its rig file and adds a row to
/// `plan/limits-log.md` for it. Returns the number of changed limits.
fn save_limits(
    scene: &Path,
    joints: &[Joint],
    saved: &mut [RigLimit],
    limits: &[Option<Limit>],
) -> Result<usize, String> {
    let mut by_rig: Vec<RigChanges> = Vec::new();
    let mut rows = String::new();
    let date = today();
    for (k, j) in joints.iter().enumerate() {
        let Some(now) = limits[k] else { continue };
        let (path, before) = &saved[k];
        if *before == Some(now)
            || by_rig
                .iter()
                .any(|(p, c)| p == path && c.iter().any(|c| c.0 == j.name))
        {
            continue;
        }
        let rig = path.file_name().map_or(String::new(), |f| {
            f.to_string_lossy()
                .trim_end_matches(".rig.json")
                .to_string()
        });
        rows += &log_row(&date, &rig, &j.name, *before, now);
        match by_rig.iter_mut().find(|(p, _)| p == path) {
            Some((_, c)) => c.push((j.name.clone(), now)),
            None => by_rig.push((path.clone(), vec![(j.name.clone(), now)])),
        }
    }
    let n = by_rig.iter().map(|(_, c)| c.len()).sum();
    for (path, changes) in &by_rig {
        save_rig_limits(path, changes)?;
        for (k, j) in joints.iter().enumerate() {
            if &saved[k].0 == path
                && let Some((_, now)) = changes.iter().find(|c| c.0 == j.name)
            {
                saved[k].1 = Some(*now);
            }
        }
    }
    if !rows.is_empty() {
        match find_log(scene) {
            Some(log) => {
                use std::io::Write;
                let mut f = std::fs::OpenOptions::new()
                    .append(true)
                    .open(&log)
                    .map_err(|e| format!("{}: {e}", log.display()))?;
                f.write_all(rows.as_bytes())
                    .map_err(|e| format!("{}: {e}", log.display()))?;
            }
            None => eprint!("bent: no plan/limits-log.md; the changes:\n{rows}"),
        }
    }
    Ok(n)
}

/// The centre of the part in the mask (the mean of its pixels), or None
/// if the part has no pixels.
fn centre(mask: &Pixmap) -> Option<(f32, f32)> {
    let w = mask.width();
    let (mut sx, mut sy, mut n) = (0.0f64, 0.0f64, 0.0f64);
    for (i, p) in mask.pixels().iter().enumerate() {
        let a = p.alpha() as f64;
        if a > 0.0 {
            sx += a * (i as u32 % w) as f64;
            sy += a * (i as u32 / w) as f64;
            n += a;
        }
    }
    (n > 0.0).then(|| ((sx / n) as f32, (sy / n) as f32))
}

/// One edge of a limit: the lowest or the highest turn.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Edge {
    Lo,
    Hi,
}

impl Limit {
    /// The limit with `edge` moved to the turn `v`, rounded to a whole
    /// degree. An edge cannot pass the other edge. The lock stays.
    pub fn with_edge(self, edge: Edge, v: f32) -> Limit {
        let v = v.round();
        match edge {
            Edge::Lo => Limit {
                lo: v.min(self.hi),
                ..self
            },
            Edge::Hi => Limit {
                hi: v.max(self.lo),
                ..self
            },
        }
    }
}

/// The places of the two limit lines on the picture. The part points
/// from its pin to its centre at the turn `cur`, at the angle `now`.
#[derive(Debug, Clone, Copy)]
pub struct Edges {
    pin: (f32, f32),
    now: f32,
    cur: f32,
    /// -1 for a mirrored part.
    sign: f32,
    len: f32,
    lo: f32,
    hi: f32,
}

/// A press this near a limit line (in picture pixels) takes the line.
const EDGE_REACH: f32 = 8.0;
/// The lines start this far from the pin, so the pin ring stays clear.
const EDGE_GAP: f32 = 6.0;

impl Edges {
    fn new(pin: (f32, f32), c: (f32, f32), cur: f32, l: Limit, sign: f32) -> Edges {
        let (dx, dy) = (c.0 - pin.0, c.1 - pin.1);
        Edges {
            pin,
            now: dy.atan2(dx),
            cur,
            sign,
            len: (dx * dx + dy * dy).sqrt().max(60.0) * 1.2,
            lo: l.lo,
            hi: l.hi,
        }
    }

    /// The screen angle of the line at the turn `v`. y goes down, so a
    /// larger angle turns clockwise on the screen.
    fn angle(&self, v: f32) -> f32 {
        self.now + self.sign * (v - self.cur).to_radians()
    }

    /// The turn at which the part points at (x, y), or None at the pin.
    fn turn_at(&self, x: f32, y: f32) -> Option<f32> {
        let (dx, dy) = (x - self.pin.0, y - self.pin.1);
        if dx * dx + dy * dy < EDGE_GAP * EDGE_GAP {
            return None;
        }
        let mut d = dy.atan2(dx) - self.now;
        d = (d + std::f32::consts::PI).rem_euclid(std::f32::consts::TAU) - std::f32::consts::PI;
        Some(self.cur + self.sign * d.to_degrees())
    }

    /// The edge whose line (or the dot at its end) is near (x, y).
    fn hit(&self, x: f32, y: f32) -> Option<Edge> {
        let dist = |v: f32| {
            let a = self.angle(v);
            let (ux, uy) = (a.cos(), a.sin());
            let (dx, dy) = (x - self.pin.0, y - self.pin.1);
            let along = (dx * ux + dy * uy).clamp(EDGE_GAP, self.len);
            let (ex, ey) = (dx - along * ux, dy - along * uy);
            (ex * ex + ey * ey).sqrt()
        };
        let (dlo, dhi) = (dist(self.lo), dist(self.hi));
        let (e, d) = if dlo <= dhi {
            (Edge::Lo, dlo)
        } else {
            (Edge::Hi, dhi)
        };
        (d <= EDGE_REACH).then_some(e)
    }
}

/// Two yellow lines from the pin: where the part points at the lowest and
/// the highest turn of the limit, with a dot at the end to drag. Solid
/// lines: locked. Broken: unlocked.
fn limit_lines(buf: &mut [u32], w: u32, h: u32, e: &Edges, locked: bool) {
    let mut put = |x: i32, y: i32| {
        if x >= 0 && y >= 0 && x < w as i32 && y < h as i32 {
            buf[(y as u32 * w + x as u32) as usize] = LIMIT;
        }
    };
    for edge in [e.lo, e.hi] {
        let a = e.angle(edge);
        let steps = e.len as i32;
        for s in EDGE_GAP as i32..steps {
            if !locked && (s / 6) % 2 == 1 {
                continue;
            }
            let x = e.pin.0 + a.cos() * s as f32;
            let y = e.pin.1 + a.sin() * s as f32;
            for (ox, oy) in [(0, 0), (1, 0), (0, 1), (1, 1)] {
                put(x as i32 + ox, y as i32 + oy);
            }
        }
        let (x, y) = (e.pin.0 + a.cos() * e.len, e.pin.1 + a.sin() * e.len);
        for oy in -4..=4 {
            for ox in -4..=4 {
                if ox * ox + oy * oy <= 16 {
                    put(x as i32 + ox, y as i32 + oy);
                }
            }
        }
    }
}

/// Draws 3 seconds of drawings without a window and prints the speed.
/// It also checks that the layers draw what the renderer draws.
fn bench(stage: &Stage, layers: &[Layer], grain: &Grain, pix: &mut Pixmap) -> Result<(), String> {
    let n = (3.0 * stage.drawn_fps as f32) as u32;
    let start = Instant::now();
    for d in 0..n {
        draw_layers(stage, layers, d as f32 / stage.drawn_fps as f32, pix);
        grain.apply(pix);
    }
    let s = start.elapsed().as_secs_f32();
    let mut full = Pixmap::new(pix.width(), pix.height()).expect("non-zero size");
    let t = (n - 1) as f32 / stage.drawn_fps as f32;
    stage.draw(t, &mut full);
    draw_layers(stage, layers, t, pix);
    let most = full
        .data()
        .iter()
        .zip(pix.data())
        .map(|(a, b)| a.abs_diff(*b))
        .max()
        .unwrap_or(0);
    eprintln!(
        "bent: {} layers; the largest difference from the renderer is {most} of 255",
        layers.len()
    );
    eprintln!(
        "bent: {n} drawings at {} x {} in {s:.2} s: {:.1} drawings each second ({:.0} for 1:1 time; the stage is {STAGE_W} wide)",
        pix.width(),
        pix.height(),
        n as f32 / s,
        stage.drawn_fps
    );
    Ok(())
}

/// The pixmap to the window's 0RGB buffer. The paper is opaque, so the
/// premultiplied colours are the colours.
fn to_buffer(pix: &Pixmap, buf: &mut [u32]) {
    for (o, p) in buf.iter_mut().zip(pix.pixels()) {
        *o = (p.red() as u32) << 16 | (p.green() as u32) << 8 | p.blue() as u32;
    }
}

const RED: u32 = 0xE0_2020;

/// A red ring on the pin of the joint. A filled dot while recording.
fn mark(buf: &mut [u32], w: u32, h: u32, x: f32, y: f32, filled: bool) {
    let r = 7.0f32;
    for dy in -9..=9 {
        for dx in -9..=9 {
            let (px, py) = (x as i32 + dx, y as i32 + dy);
            if px < 0 || py < 0 || px >= w as i32 || py >= h as i32 {
                continue;
            }
            let dist = ((dx * dx + dy * dy) as f32).sqrt();
            if (filled && dist <= r) || (dist - r).abs() < 1.2 {
                buf[(py as u32 * w + px as u32) as usize] = RED;
            }
        }
    }
}

const OUTLINE: u32 = 0xFF_6A50;
/// The colour of the limit lines: yellow, so that it shows on the red light.
const LIMIT: u32 = 0xFF_D400;

/// Lights the picked part: a soft tint inside it and a thin line on its
/// edge. `mask` holds only that part, on a clear picture. The window only:
/// the video does not change.
fn highlight(buf: &mut [u32], w: u32, h: u32, mask: &Pixmap) {
    let a: Vec<u8> = mask.pixels().iter().map(|p| p.alpha()).collect();
    let inside = |x: i32, y: i32| {
        x >= 0
            && y >= 0
            && x < w as i32
            && y < h as i32
            && a[(y as u32 * w + x as u32) as usize] >= 128
    };
    for y in 0..h as i32 {
        for x in 0..w as i32 {
            let i = (y as u32 * w + x as u32) as usize;
            if a[i] == 0 {
                continue;
            }
            if inside(x, y)
                && !(inside(x - 1, y) && inside(x + 1, y) && inside(x, y - 1) && inside(x, y + 1))
            {
                buf[i] = OUTLINE;
                continue;
            }
            let k = TINT * a[i] as f32 / 255.0;
            let p = buf[i];
            let ch = |shift: u32, c: f32| {
                let v = ((p >> shift) & 0xFF) as f32;
                ((v + (c - v) * k).round() as u32) << shift
            };
            buf[i] = ch(16, TINT_RGB[0]) | ch(8, TINT_RGB[1]) | ch(0, TINT_RGB[2]);
        }
    }
}

/// The height of the key strip, in pixels.
const STRIP: u32 = 14;

/// A dark strip above the time bar with a mark for each turn key of the
/// picked part. Pose keys are tall marks, keys of takes are short. The
/// key at the drawing on the screen is white.
fn key_strip(buf: &mut [u32], w: u32, h: u32, keys: &[(f32, bool)], length: f32, fps: f32, d: u32) {
    let bottom = h.saturating_sub(4);
    let top = bottom.saturating_sub(STRIP);
    for y in top..bottom {
        for x in 0..w {
            let p = &mut buf[(y * w + x) as usize];
            *p = (*p >> 1) & 0x7F_7F7F;
        }
    }
    for &(kt, pose) in keys {
        let x = ((kt / length).clamp(0.0, 1.0) * (w - 1) as f32) as u32;
        let colour = if (kt * fps).round() as u32 == d {
            0xFF_FFFF
        } else {
            RED
        };
        let (y0, width) = if pose {
            (top + 1, 3)
        } else {
            (top + STRIP / 2, 1)
        };
        for y in y0..bottom.saturating_sub(1) {
            for xx in x.saturating_sub(width / 2)..(x + width / 2 + 1).min(w) {
                buf[(y * w + xx) as usize] = colour;
            }
        }
    }
}

/// A thin bar on the bottom edge: how far the scene has played.
fn time_bar(buf: &mut [u32], w: u32, h: u32, p: f32) {
    let end = (p.clamp(0.0, 1.0) * w as f32) as u32;
    for y in h.saturating_sub(4)..h {
        for x in 0..end {
            buf[(y * w + x) as usize] = RED;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn repo(rel: &str) -> PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR")).join(rel)
    }

    #[test]
    fn a_save_without_takes_keeps_the_file() {
        // A scene that a script wrote. A save writes a hand-written scene
        // in the same layout as the scripts.
        let scene = "scenes/skunk.scene.json";
        let path = repo(scene);
        let doc = SceneDoc::load(&path).unwrap();
        let out =
            std::env::temp_dir().join(format!("bent-puppet-test-{}.json", std::process::id()));
        doc.save(&out).unwrap();
        let same = std::fs::read(&out).unwrap() == std::fs::read(&path).unwrap();
        std::fs::remove_file(&out).unwrap();
        assert!(same, "{scene} changed");
    }

    #[test]
    fn a_take_changes_the_drawing() {
        let path = repo("scenes/shapes.scene.json");
        let mut doc = SceneDoc::load(&path).unwrap();
        let mut stage = Stage::load(&path).unwrap();
        let j = joints(&stage).into_iter().next().expect("a joint");
        let draw = |stage: &Stage| {
            let mut pix = Pixmap::new(160, 120).unwrap();
            stage.draw(0.5, &mut pix);
            pix.data().to_vec()
        };
        let before = draw(&stage);
        let mut keys = doc.keys_json();
        let samples: Vec<(f32, f32)> = (0..10).map(|i| (i as f32 * 0.1, i as f32 * 8.0)).collect();
        apply_take(&mut keys, &j.who, &j.name, &samples);
        doc.set_keys_json(keys);
        stage.set_keys(&doc.keys().unwrap()).unwrap();
        assert_ne!(before, draw(&stage));
    }

    #[test]
    fn a_pose_key_replaces_the_turn_at_its_time() {
        let mut keys = vec![
            json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 5, "scale": 1.1}),
            json!({"t": 2.0, "who": "s", "part": "jaw", "turn": 9, "take": "jaw-1"}),
            json!({"t": 1.0, "who": "s", "part": "tail", "turn": 3}),
        ];
        set_pose_key(&mut keys, "s", "jaw", 1.0, 12.345);
        assert_eq!(
            keys[0],
            json!({"t": 1.0, "who": "s", "part": "jaw", "scale": 1.1})
        );
        assert_eq!(
            keys.last().unwrap(),
            &json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 12.35,
                    "ease": "inout", "take": "jaw-pose"})
        );
        // The new key parses as a plain key.
        let _: Key = serde_json::from_value(keys.last().unwrap().clone()).unwrap();
        assert_eq!(
            turn_keys(&keys, "s", "jaw"),
            vec![(1.0, true), (2.0, false)]
        );
        assert!(remove_turn_at(&mut keys, "s", "jaw", 2.0));
        assert!(!remove_turn_at(&mut keys, "s", "jaw", 2.0));
        assert_eq!(turn_keys(&keys, "s", "jaw"), vec![(1.0, true)]);
        assert_eq!(turn_keys(&keys, "s", "tail"), vec![(1.0, false)]);
    }

    #[test]
    fn the_light_draws_only_the_picked_part() {
        let path = repo("scenes/shapes.scene.json");
        let stage = Stage::load(&path).unwrap();
        let j = joints(&stage).into_iter().next().expect("a joint");
        let mut mask = Pixmap::new(160, 120).unwrap();
        assert!(stage.draw_part(j.member, j.part, 0.5, &mut mask));
        let lit = mask.pixels().iter().filter(|p| p.alpha() > 0).count();
        assert!(lit > 0 && lit < 160 * 120 / 2, "{lit} pixels");
        // The light is in the window only: the stage draws as before.
        let mut a = Pixmap::new(160, 120).unwrap();
        let mut b = Pixmap::new(160, 120).unwrap();
        stage.draw(0.5, &mut a);
        let mut buf = vec![0x80_8080u32; 160 * 120];
        highlight(&mut buf, 160, 120, &mask);
        stage.draw(0.5, &mut b);
        assert_eq!(a.data(), b.data());
        assert!(buf.contains(&OUTLINE));
    }

    #[test]
    fn a_locked_limit_stops_the_turn() {
        let mut l = Limit {
            lo: -30.0,
            hi: 30.0,
            locked: true,
        };
        assert_eq!(l.clamp(45.0), 30.0);
        assert_eq!(l.clamp(-50.0), -30.0);
        assert_eq!(l.clamp(10.0), 10.0);
        l.locked = false;
        assert_eq!(l.clamp(45.0), 45.0);
    }

    #[test]
    fn n_moves_the_near_edge_and_locks() {
        let l = Limit {
            lo: -30.0,
            hi: 30.0,
            locked: false,
        };
        let n = Limit::set_near(Some(l), 41.26);
        assert_eq!((n.lo, n.hi, n.locked), (-30.0, 41.3, true));
        // Inside: the nearer edge moves in.
        assert_eq!(Limit::set_near(Some(l), -10.0).lo, -10.0);
        assert_eq!(Limit::set_near(Some(l), 12.0).hi, 12.0);
        // No limit: from the rest turn to the value.
        let n = Limit::set_near(None, -15.0);
        assert_eq!((n.lo, n.hi), (-15.0, 0.0));
    }

    /// Mikey's kurd-man try (B-024): his larm limit was -392 to -304 and
    /// his two keys -381.78. That is a whole turn from the rest turn, so
    /// the arm spun once around before the first key.
    #[test]
    fn turns_stay_within_half_a_turn() {
        assert!((wrap_near(-381.78, 0.0) - -21.78).abs() < 1e-3);
        assert_eq!(wrap_near(170.0, 0.0), 170.0);
        assert_eq!(wrap_near(-190.0, 0.0), 170.0);
        assert_eq!(wrap_near(200.0, 150.0), 200.0);
        let l = Limit {
            lo: -392.0,
            hi: -304.0,
            locked: true,
        }
        .normal();
        assert_eq!((l.lo, l.hi, l.locked), (-32.0, 56.0, true));
        // A limit near the rest turn stays.
        let k = Limit {
            lo: -25.0,
            hi: 25.0,
            locked: true,
        };
        assert_eq!(k.normal(), k);
        assert!((Limit::near_turn(Some(l), -381.78) - -21.78).abs() < 1e-3);
        assert_eq!(l.past(-40.0), Some(Edge::Lo));
        assert_eq!(l.past(60.0), Some(Edge::Hi));
        assert_eq!(l.past(0.0), None);
    }

    #[test]
    fn the_skunk_has_limits_and_its_keys_are_inside() {
        let path = repo("scenes/skunk.scene.json");
        let stage = Stage::load(&path).unwrap();
        let js = joints(&stage);
        let cast = format::load_scene(&path).unwrap().cast;
        let lims = rig_limits(&path, &cast, &stage, &js).unwrap();
        for (j, (_, l)) in js.iter().zip(&lims) {
            let l = l.unwrap_or_else(|| panic!("{} has no limit", j.name));
            let (lo, hi) = (l.lo, l.hi);
            let ch = &stage.cast[j.member].parts[j.part].ch.turn;
            for d in 0..(stage.length * 15.0) as u32 {
                let v = ch.at(d as f32 / 15.0, [0.0, 0.0])[0];
                assert!(lo - 1e-3 <= v && v <= hi + 1e-3, "{} turns to {v}", j.name);
            }
        }
    }

    #[test]
    fn a_save_writes_limits_and_keeps_the_rest_of_the_rig() {
        let path = repo("assets/skunk/skunk.rig.json");
        let text = std::fs::read_to_string(&path).unwrap();
        let mut rig: Value = serde_json::from_str(&text).unwrap();
        let lim = |lo, hi, locked| Limit { lo, hi, locked };
        // The same limits again: the same bytes as the file.
        set_rig_limits(&mut rig, &[("tail".into(), lim(-30.0, 30.0, true))]);
        assert_eq!(serde_json::to_string_pretty(&rig).unwrap() + "\n", text);
        set_rig_limits(&mut rig, &[("tail".into(), lim(-40.0, 25.5, false))]);
        let tail = rig["parts"]
            .as_array()
            .unwrap()
            .iter()
            .find(|p| p["name"] == "tail")
            .unwrap();
        assert_eq!(tail["limit"], json!([-40, 25.5]));
        assert_eq!(tail["limit_unlocked"], json!(true));
        assert_eq!(tail["pin"], json!([506, 806]));
        // The rig reads again, with the lock.
        let tmp = std::env::temp_dir().join(format!("bent-lock-{}.rig.json", std::process::id()));
        std::fs::write(&tmp, serde_json::to_string_pretty(&rig).unwrap()).unwrap();
        let back = format::load_rig(&tmp);
        std::fs::remove_file(&tmp).unwrap();
        let back = back.unwrap();
        let p = back.parts.iter().find(|p| p.name == "tail").unwrap();
        assert!(p.limit_unlocked);
        // A lock again takes the field away.
        set_rig_limits(&mut rig, &[("tail".into(), lim(-30.0, 30.0, true))]);
        assert_eq!(serde_json::to_string_pretty(&rig).unwrap() + "\n", text);
        assert_eq!(
            log_row(
                "2026-12-08",
                "skunk",
                "tail",
                Some(lim(-30.0, 30.0, true)),
                lim(-40.0, 25.5, false)
            ),
            "| 2026-12-08 | skunk | tail | -30 to 30 | -40 to 25.5, unlocked |\n"
        );
    }

    #[test]
    fn channel_keys_set_and_delete_one_channel() {
        let mut keys = vec![json!({"t": 1.0, "who": "s", "part": "body", "turn": 5.0})];
        set_channel_key(
            &mut keys,
            "s",
            Some("body"),
            Channel::Scale,
            1.0,
            [1.0, 1.0204],
        );
        set_channel_key(&mut keys, "s", None, Channel::Move, 1.0, [-18.0, 4.0]);
        assert_eq!(
            keys[1],
            json!({"t": 1.0, "who": "s", "part": "body", "scale": [1.0, 1.02],
                    "ease": "inout", "take": "body-pose"})
        );
        assert_eq!(
            keys[2],
            json!({"t": 1.0, "who": "s", "move": [-18.0, 4.0],
                    "ease": "inout", "take": "s-pose"})
        );
        assert_eq!(
            channel_keys(&keys, "s", Some("body"), Channel::Scale),
            vec![(1.0, true)]
        );
        assert_eq!(
            channel_keys(&keys, "s", None, Channel::Move),
            vec![(1.0, true)]
        );
        // A key of the whole member is not a key of a part.
        assert!(channel_keys(&keys, "s", None, Channel::Scale).is_empty());
        // X takes away only its channel: the turn stays.
        assert!(remove_channel_at(
            &mut keys,
            "s",
            Some("body"),
            Channel::Scale,
            1.0
        ));
        assert!(!remove_channel_at(
            &mut keys,
            "s",
            Some("body"),
            Channel::Scale,
            1.0
        ));
        assert_eq!(keys.len(), 2);
        assert_eq!(keys[0]["turn"], json!(5.0));
    }

    /// A copy of the shapes scene for one test, and a session on it.
    fn shapes_session(tag: &str) -> (PathBuf, Session) {
        let path = repo(&format!(
            "scenes/test-{tag}-{}.scene.json",
            std::process::id()
        ));
        std::fs::copy(repo("scenes/shapes.scene.json"), &path).unwrap();
        let s = Session::open(&path, 320).unwrap();
        (path, s)
    }

    fn at(acts: &[Act], mouse_down: bool, mouse_x: f32, mouse_y: f32) -> Input {
        Input {
            acts: acts.to_vec(),
            mouse_down,
            mouse_x,
            mouse_y,
            ..Default::default()
        }
    }

    #[test]
    fn a_part_without_a_parent_breathes() {
        // B-025: pick the body, squash and stretch, type a value, K.
        let (path, mut s) = shapes_session("breathe");
        let root = s
            .joints
            .iter()
            .position(|j| s.stage.cast[j.member].parts[j.part].parent.is_none())
            .expect("a figure has a part without a parent");
        s.ji = root;
        s.step(0.02, &at(&[Act::PlayPause], false, 0.0, 0.0))
            .unwrap();
        s.set_channel(Channel::Scale, false);
        assert_eq!(s.value(), [1.0, 1.0]);
        s.set_value([1.0, 1.02]);
        s.step(0.02, &at(&[], false, 0.0, 0.0)).unwrap();
        assert_eq!(s.value(), [1.0, 1.02]);
        s.step(0.02, &at(&[Act::SetKey], false, 0.0, 0.0)).unwrap();
        let keys = s.doc.keys_json();
        std::fs::remove_file(&path).unwrap();
        let j = &s.joints[root];
        let k = keys
            .iter()
            .find(|k| k["part"] == json!(j.name) && k["take"] == json!(format!("{}-pose", j.name)))
            .expect("a scale key");
        assert_eq!(k["scale"], json!([1.0, 1.02]));
        assert_eq!(k["ease"], json!("inout"));
        // The key plays.
        assert_eq!(
            s.stage.keyed(j.member, Some(j.part), Channel::Scale, s.t),
            [1.0, 1.02]
        );
    }

    #[test]
    fn the_skunk_can_breathe() {
        // B-025, "Done when": the skunk's body is a pick, and two scale
        // keys make it breathe.
        let path = repo(&format!(
            "scenes/test-skunk-{}.scene.json",
            std::process::id()
        ));
        std::fs::copy(repo("scenes/skunk.scene.json"), &path).unwrap();
        let mut s = Session::open(&path, 320).unwrap();
        std::fs::remove_file(&path).unwrap();
        s.ji = s
            .joints
            .iter()
            .position(|j| j.who == "skunk" && j.name == "body")
            .expect("the skunk's body is a pick");
        s.step(0.02, &at(&[Act::PlayPause], false, 0.0, 0.0))
            .unwrap();
        s.set_channel(Channel::Scale, false);
        s.playhead = 1.0;
        s.set_value([1.0, 1.03]);
        s.step(0.0, &at(&[], false, 0.0, 0.0)).unwrap();
        s.step(0.0, &at(&[Act::SetKey], false, 0.0, 0.0)).unwrap();
        let j = s.joints[s.ji].clone();
        assert_eq!(
            s.stage.keyed(j.member, Some(j.part), Channel::Scale, 1.0),
            [1.0, 1.03]
        );
        let keys = s.doc.keys_json();
        assert!(keys.iter().any(|k| k["part"] == json!("body")
            && k["t"] == json!(1.0)
            && k["scale"] == json!([1.0, 1.03])));
    }

    #[test]
    fn a_drag_moves_the_whole_puppet_in_stage_pixels() {
        let (path, mut s) = shapes_session("move");
        s.step(0.02, &at(&[Act::PlayPause], false, 0.0, 0.0))
            .unwrap();
        for act in [Act::NextChannel, Act::NextChannel, Act::Whole] {
            s.step(0.02, &at(&[act], false, 0.0, 0.0)).unwrap();
        }
        assert_eq!(s.channel(), (Channel::Move, true));
        let j = s.joints[s.ji].clone();
        let (x0, y0) = s.stage.origin_at(j.member, s.t, s.w);
        s.step(0.02, &at(&[], true, 100.0, 100.0)).unwrap();
        s.step(0.02, &at(&[], true, 110.0, 95.0)).unwrap();
        // The puppet follows the mouse on the picture.
        let (x1, y1) = s.stage.origin_at(j.member, s.t, s.w);
        assert!((x1 - x0 - 10.0).abs() < 1e-3 && (y1 - y0 + 5.0).abs() < 1e-3);
        s.step(0.02, &at(&[Act::SetKey], false, 110.0, 95.0))
            .unwrap();
        let keys = s.doc.keys_json();
        std::fs::remove_file(&path).unwrap();
        // 10 picture pixels of 320 are 90 stage pixels of 2880.
        let k = keys
            .iter()
            .find(|k| k.get("part").is_none() && k["take"] == json!(format!("{}-pose", j.who)))
            .expect("a move key of the whole member");
        assert_eq!(k["who"], json!(j.who));
        assert_eq!(k["move"], json!([90.0, -45.0]));
        // No turn key came with it, and no limit changed.
        assert!(k.get("turn").is_none());
        assert_eq!(s.unsaved(), 1);
    }

    #[test]
    fn a_session_keys_a_pose_and_saves_it() {
        // What the app does: pause, drag the joint up, set a key, save.
        let path = repo(&format!(
            "scenes/test-session-{}.scene.json",
            std::process::id()
        ));
        std::fs::copy(repo("scenes/shapes.scene.json"), &path).unwrap();
        let mut s = Session::open(&path, 320).unwrap();
        let mut step = |acts: &[Act], mouse_down: bool, mouse_y: f32| {
            let input = Input {
                acts: acts.to_vec(),
                mouse_down,
                mouse_y,
                ..Default::default()
            };
            s.step(0.02, &input).unwrap();
        };
        step(&[Act::PlayPause], false, 100.0);
        step(&[], true, 100.0);
        step(&[], true, 90.0);
        step(&[Act::SetKey], false, 90.0);
        let (unsaved, playing, turn) = (s.unsaved(), s.playing(), s.turn());
        s.save().unwrap();
        let saved = std::fs::read_to_string(&path).unwrap();
        let src = std::fs::read_to_string(repo("scenes/shapes.scene.json")).unwrap();
        let keys = SceneDoc::load(&path).unwrap().keys_json();
        std::fs::remove_file(&path).unwrap();
        assert!(!playing);
        assert_eq!(unsaved, 1);
        assert_eq!(s.unsaved(), 0);
        assert_ne!(saved, src);
        let (name, _, _) = s.joint();
        let who = &s.joints[s.ji].who;
        let t = s.time().0;
        assert!(
            turn_keys(&keys, who, &name)
                .iter()
                .any(|k| (k.0 - t).abs() < 1e-3 && k.1),
            "no pose key of {name} at {t} (turn {turn})"
        );
    }

    #[test]
    fn an_edge_moves_to_a_whole_degree_and_not_past_the_other() {
        let l = Limit {
            lo: -30.0,
            hi: 30.0,
            locked: false,
        };
        assert_eq!(l.with_edge(Edge::Hi, 41.6).hi, 42.0);
        assert_eq!(l.with_edge(Edge::Lo, -12.2).lo, -12.0);
        assert_eq!(l.with_edge(Edge::Lo, 50.0).lo, 30.0);
        assert_eq!(l.with_edge(Edge::Hi, -50.0).hi, -30.0);
        assert!(!l.with_edge(Edge::Hi, 10.0).locked);
    }

    #[test]
    fn the_lines_point_where_the_turn_says() {
        // The part points right (angle 0) at turn 10. Mirrored: -1.
        for sign in [1.0, -1.0] {
            let l = Limit {
                lo: -20.0,
                hi: 40.0,
                locked: true,
            };
            let e = Edges::new((100.0, 100.0), (200.0, 100.0), 10.0, l, sign);
            for v in [l.lo, l.hi] {
                let a = e.angle(v);
                let (x, y) = (100.0 + a.cos() * 80.0, 100.0 + a.sin() * 80.0);
                assert!((e.turn_at(x, y).unwrap() - v).abs() < 1e-3);
            }
            let a = e.angle(l.hi);
            let (x, y) = (100.0 + a.cos() * 80.0, 100.0 + a.sin() * 80.0);
            assert_eq!(e.hit(x + 3.0, y), Some(Edge::Hi));
            let a = e.angle(l.lo);
            assert_eq!(
                e.hit(100.0 + a.cos() * 50.0, 100.0 + a.sin() * 50.0),
                Some(Edge::Lo)
            );
            // Far from both lines, and at the pin.
            assert_eq!(e.hit(100.0, 20.0 + 160.0 * (sign + 1.0) / 2.0), None);
            assert_eq!(e.turn_at(101.0, 100.0), None);
        }
    }

    #[test]
    fn a_drag_on_a_limit_line_moves_the_edge_not_the_part() {
        let path = repo("scenes/skunk.scene.json");
        let mut s = Session::open(&path, 320).unwrap();
        let input = |acts: &[Act], down: bool, (x, y): (f32, f32)| Input {
            acts: acts.to_vec(),
            mouse_down: down,
            mouse_x: x,
            mouse_y: y,
            ..Default::default()
        };
        s.step(0.02, &input(&[Act::PlayPause], false, (0.0, 0.0)))
            .unwrap();
        let ji = s.ji;
        let before = s.limits[ji].unwrap();
        let turn = s.turn();
        let e = s.edges.expect("the jaw shows its limit lines");
        let dot = |v: f32| {
            let a = e.angle(v);
            (e.pin.0 + a.cos() * e.len, e.pin.1 + a.sin() * e.len)
        };
        let (from, to) = (dot(before.hi), dot(before.hi - 10.0));
        assert_eq!(s.edge_at(from.0, from.1), Some(Edge::Hi));
        s.step(0.02, &input(&[], true, from)).unwrap();
        s.step(0.02, &input(&[], true, to)).unwrap();
        assert!(s.dragging_edge());
        s.step(0.02, &input(&[], false, to)).unwrap();
        let after = s.limits[ji].unwrap();
        assert_eq!(after.hi, (before.hi - 10.0).round());
        assert_eq!(after.lo, before.lo);
        assert_eq!(s.unsaved(), 1);
        assert_eq!(s.turn(), turn, "the part must not turn");
        assert!(s.pose.is_none());
        // L unlocks: a change to save too.
        s.step(0.02, &input(&[Act::Lock], false, to)).unwrap();
        assert!(!s.limits[ji].unwrap().locked);
        assert_eq!(s.unsaved(), 2);
    }

    /// Mikey's kurd-man try (B-024): a key a whole turn off. A small drag
    /// and K put it back near the limit; a long drag stops at the limit and
    /// says so; the joint view draws.
    #[test]
    fn a_pose_a_whole_turn_off_comes_back_and_stops_at_the_limit() {
        let path = repo("scenes/skunk.scene.json");
        let mut s = Session::open(&path, 320).unwrap();
        let input = |acts: &[Act], down: bool, y: f32| Input {
            acts: acts.to_vec(),
            mouse_down: down,
            mouse_x: 5.0,
            mouse_y: y,
            ..Default::default()
        };
        s.step(0.02, &input(&[Act::PlayPause], false, 100.0))
            .unwrap();
        let ji = s.ji;
        let l = s.limits[ji].unwrap();
        assert!(l.locked);
        let j = &s.joints[ji];
        let (who, name) = (j.who.clone(), j.name.clone());
        // Only one key of the joint, a whole turn below the middle.
        let mut keys: Vec<Value> = s
            .doc
            .keys_json()
            .into_iter()
            .filter(|k| {
                !(same_part(k.as_object().unwrap(), &who, &name) && k.get("turn").is_some())
            })
            .collect();
        set_pose_key(&mut keys, &who, &name, 0.0, l.mid() - 360.0);
        s.doc.set_keys_json(keys);
        s.stage.set_keys(&s.doc.keys().unwrap()).unwrap();
        s.keys_version += 1;
        // A small drag: the pose comes back near the limit.
        s.step(0.02, &input(&[], true, 100.0)).unwrap();
        s.step(0.02, &input(&[], true, 98.0)).unwrap();
        let v = s.pose.expect("the drag poses")[0];
        assert!((v - (l.mid() - 1.0)).abs() < 0.01, "{v}");
        assert!(s.dial().stopped.is_none());
        // A long drag up stops at the low edge.
        s.step(0.02, &input(&[], true, -2000.0)).unwrap();
        assert_eq!(s.pose, Some([l.lo, 0.0]));
        assert_eq!(s.dial().stopped, Some(Edge::Lo));
        s.step(0.02, &input(&[Act::SetKey], false, -2000.0))
            .unwrap();
        let t = s.t;
        assert_eq!(
            s.stage.cast[s.joints[ji].member].parts[s.joints[ji].part]
                .ch
                .turn
                .at(t, [0.0; 2])[0],
            l.lo
        );
        // The joint view draws the part on the paper.
        let c = s.closeup(120, 120).expect("a joint view");
        assert_eq!((c.w, c.h, c.buf.len()), (120, 120, 14_400));
        assert!(c.buf.iter().any(|&p| p != c.buf[0]), "the part shows");
    }

    #[test]
    fn civil_gives_the_date() {
        assert_eq!(civil(0), (1970, 1, 1));
        assert_eq!(civil(11_017), (2000, 3, 1));
        assert_eq!(civil(11_016), (2000, 2, 29));
    }

    #[test]
    fn thin_keeps_corners_and_drops_lines() {
        let s: Vec<(f32, f32)> = (0..=20)
            .map(|i| {
                let t = i as f32 / 10.0;
                (t, if t <= 1.0 { t * 30.0 } else { 30.0 })
            })
            .collect();
        let k = thin(&s, 0.5);
        assert_eq!(k, vec![(0.0, 0.0), (1.0, 30.0), (2.0, 30.0)]);
    }

    #[test]
    fn a_take_replaces_the_old_turn_keys_in_its_time() {
        let mut keys = vec![
            json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 5}),
            json!({"t": 2.0, "who": "s", "part": "jaw", "turn": 9, "scale": 1.1}),
            json!({"t": 2.0, "who": "s", "part": "tail", "turn": 9}),
            json!({"t": 4.0, "who": "s", "part": "jaw", "turn": 0}),
        ];
        apply_take(
            &mut keys,
            "s",
            "jaw",
            &[(1.5, 0.0), (2.0, 10.0), (2.5, 20.0)],
        );
        // The jaw key at 1.0 and 4.0 stay; the one at 2.0 keeps its scale.
        assert_eq!(keys[0]["t"], json!(1.0));
        assert_eq!(
            keys[1],
            json!({"t": 2.0, "who": "s", "part": "jaw", "scale": 1.1})
        );
        assert_eq!(keys[2]["part"], json!("tail"));
        assert_eq!(keys[3]["t"], json!(4.0));
        // A straight line thins to two keys.
        assert_eq!(keys.len(), 6);
        assert_eq!(keys[4]["take"], json!("jaw-1"));
        assert_eq!(keys[5]["turn"], json!(20.0));
        apply_take(&mut keys, "s", "jaw", &[(3.0, 1.0)]);
        assert_eq!(keys.last().unwrap()["take"], json!("jaw-2"));
    }

    /// B-030, Mikey's steps with the kurd-man: pause, tick the whole
    /// puppet, turn him, pick a part; then move him, untick the whole
    /// puppet; save. He stays where Mikey put him each time.
    #[test]
    fn a_whole_puppet_pose_stays_when_a_part_is_picked() {
        let path = repo(&format!(
            "scenes/test-kurd-{}.scene.json",
            std::process::id()
        ));
        let scene = json!({
            "format": "bentfables-scene 1",
            "length": 10.0,
            "drawn_fps": 30,
            "seed": 1,
            "paper": {"grey": 0.92, "grain": 0.05},
            "cast": [{
                "name": "kurd-man",
                "rig": "../assets/kurd-man/kurd-man.rig.json",
                "at": [1915, 855],
                "z": 0
            }],
            "keys": []
        });
        std::fs::write(&path, serde_json::to_string_pretty(&scene).unwrap()).unwrap();
        let mut s = Session::open(&path, 320).unwrap();
        let m = s.joints[s.ji].member;
        s.step(0.02, &at(&[Act::PlayPause], false, 0.0, 0.0))
            .unwrap();
        s.playhead = 1.0;
        // Turn the whole body with a drag.
        s.set_channel(Channel::Turn, true);
        s.step(0.0, &at(&[], true, 100.0, 100.0)).unwrap();
        s.step(0.0, &at(&[], true, 100.0, 80.0)).unwrap();
        s.step(0.0, &at(&[], false, 100.0, 80.0)).unwrap();
        let turned = s.value();
        assert_ne!(turned, [0.0, 0.0]);
        // Tab picks the next part: the body keeps its turn.
        s.step(0.0, &at(&[Act::NextJoint], false, 100.0, 80.0))
            .unwrap();
        assert_eq!(s.stage.keyed(m, None, Channel::Turn, s.t), turned);
        // Move the whole body, then untick the whole puppet.
        s.set_channel(Channel::Move, true);
        s.step(0.0, &at(&[], true, 100.0, 100.0)).unwrap();
        s.step(0.0, &at(&[], true, 120.0, 90.0)).unwrap();
        s.step(0.0, &at(&[], false, 120.0, 90.0)).unwrap();
        let moved = s.value();
        assert_ne!(moved, [0.0, 0.0]);
        s.set_channel(Channel::Move, false);
        s.step(0.0, &at(&[], false, 120.0, 90.0)).unwrap();
        assert_eq!(s.stage.keyed(m, None, Channel::Move, s.t), moved);
        assert_eq!(s.stage.keyed(m, None, Channel::Turn, s.t), turned);
        // A pose that waits for K is kept by Scene > Save too.
        s.set_channel(Channel::Turn, true);
        s.set_value([turned[0] + 5.0, 0.0]);
        s.step(0.0, &at(&[], false, 120.0, 90.0)).unwrap();
        s.save().unwrap();
        let saved = Session::open(&path, 320).unwrap();
        std::fs::remove_file(&path).unwrap();
        assert_eq!(
            saved.stage.keyed(m, None, Channel::Turn, 1.0),
            [turned[0] + 5.0, 0.0]
        );
        assert_eq!(saved.stage.keyed(m, None, Channel::Move, 1.0), moved);
        // Z undoes each kept pose, as it undoes a key.
        assert_eq!(s.undo.len(), 3);
    }
}
