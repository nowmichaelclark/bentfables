//! The edits of the timeline (B-035, D20): move keys to another drawing,
//! delete them, copy and paste them, and change their ease. Each edit
//! works on the keys of the scene as JSON, so that the app puts the
//! result in the scene as one change for Z.
//!
//! One key of the scene can set several channels (a move and a scale at
//! the same time). The timeline shows one mark for each channel, and an
//! edit works on marks. So an edit first takes the picked channels out
//! of their keys, as keys of one channel each. Then it changes them and
//! puts them back. A channel that goes back to a key with the same time,
//! part, ease and label joins that key again.

use super::timeline::Lane;
use crate::beat::Hit;
use crate::music::Grid;
use serde_json::{Map, Value, json};
use std::collections::{BTreeMap, HashMap, HashSet};

/// One mark of the timeline: one channel of one key of one target.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct KeyId {
    pub who: String,
    /// None: a key of the whole puppet.
    pub part: Option<String>,
    pub lane: Lane,
    /// The time in milliseconds, as the scene keeps it.
    pub ms: i64,
}

impl KeyId {
    pub fn new(who: &str, part: Option<&str>, lane: Lane, t: f64) -> KeyId {
        KeyId {
            who: who.to_string(),
            part: part.map(str::to_string),
            lane,
            ms: (t * 1000.0).round() as i64,
        }
    }
    pub fn t(&self) -> f64 {
        self.ms as f64 / 1000.0
    }
}

/// The format of keys on the clipboard: Copy writes it as text, Paste
/// reads it. Each key has one channel, and the first key is at 0 s.
const CLIP_FORMAT: &str = "bentfables-keys 1";

const CHANNELS: [Lane; 5] = Lane::ALL;

fn round3(t: f64) -> f64 {
    (t * 1000.0).round() / 1000.0
}

fn time(k: &Map<String, Value>) -> Option<f64> {
    k.get("t").and_then(Value::as_f64)
}

fn target(k: &Map<String, Value>) -> (Option<&str>, Option<&str>) {
    (
        k.get("who").and_then(Value::as_str),
        k.get("part").and_then(Value::as_str),
    )
}

/// True if key `k` sets the channel of mark `id`.
fn is(k: &Map<String, Value>, id: &KeyId) -> bool {
    let (who, part) = target(k);
    who == Some(id.who.as_str())
        && part == id.part.as_deref()
        && k.contains_key(id.lane.key())
        && time(k).is_some_and(|t| (t * 1000.0).round() as i64 == id.ms)
}

/// The mark of a key of one channel.
fn id_of(k: &Map<String, Value>) -> Option<KeyId> {
    let (who, part) = target(k);
    let lane = CHANNELS.into_iter().find(|l| k.contains_key(l.key()))?;
    Some(KeyId::new(who?, part, lane, time(k)?))
}

/// Takes the channels of the marks `ids` out of the keys. Returns them
/// as keys of one channel each, with all the other fields of their key
/// (the time, the ease, the label). A key with no channel left goes away.
pub fn take_out(keys: &mut Vec<Value>, ids: &HashSet<KeyId>) -> Vec<Map<String, Value>> {
    let mut out = Vec::new();
    keys.retain_mut(|k| {
        let Some(obj) = k.as_object_mut() else {
            return true;
        };
        let mut took = false;
        for lane in CHANNELS {
            if !ids.iter().any(|id| id.lane == lane && is(obj, id)) {
                continue;
            }
            let mut one: Map<String, Value> = obj
                .iter()
                .filter(|(f, _)| !CHANNELS.iter().any(|c| c.key() == f.as_str()))
                .map(|(f, v)| (f.clone(), v.clone()))
                .collect();
            one.insert(lane.key().into(), obj[lane.key()].clone());
            out.push(one);
            obj.remove(lane.key());
            took = true;
        }
        !took || CHANNELS.iter().any(|c| obj.contains_key(c.key()))
    });
    out
}

/// True if two keys can be one key: the same fields, but for the
/// channels.
fn fits(a: &Map<String, Value>, b: &Map<String, Value>) -> bool {
    let rest = |m: &Map<String, Value>| -> Vec<(String, Value)> {
        let mut v: Vec<(String, Value)> = m
            .iter()
            .filter(|(f, _)| f.as_str() != "t" && !CHANNELS.iter().any(|c| c.key() == f.as_str()))
            .map(|(f, v)| (f.clone(), v.clone()))
            .collect();
        v.sort_by(|x, y| x.0.cmp(&y.0));
        v
    };
    time(a).map(round3) == time(b).map(round3) && rest(a) == rest(b)
}

/// Puts keys of one channel each into the keys. Each one replaces the
/// value of the same channel of the same target at the same time. It
/// joins a key that fits it (`fits`), or it goes in as a new key.
/// Returns the marks of the keys.
pub fn put_in(keys: &mut Vec<Value>, items: Vec<Map<String, Value>>) -> Vec<KeyId> {
    let mut ids = Vec::new();
    for mut item in items {
        let Some(t) = time(&item) else { continue };
        item.insert("t".into(), json!(round3(t)));
        let Some(id) = id_of(&item) else { continue };
        let ch = id.lane.key();
        // The value that was here goes away.
        let one: HashSet<KeyId> = [id.clone()].into();
        take_out(keys, &one);
        let join = keys
            .iter_mut()
            .filter_map(Value::as_object_mut)
            .find(|k| !k.contains_key(ch) && target(k) == target(&item) && fits(k, &item));
        match join {
            Some(k) => {
                k.insert(ch.into(), item[ch].clone());
            }
            None => keys.push(Value::Object(item)),
        }
        ids.push(id);
    }
    ids
}

/// The marks `ids` that are in the keys.
#[cfg(test)]
pub fn present(keys: &[Value], ids: &HashSet<KeyId>) -> usize {
    ids.iter()
        .filter(|id| keys.iter().filter_map(Value::as_object).any(|k| is(k, id)))
        .count()
}

/// Moves the marks `ids` by `dt` seconds. The caller keeps them between
/// 0 s and the end. A value of the same channel at the new time goes
/// away. Returns the new marks.
pub fn retime(keys: &mut Vec<Value>, ids: &HashSet<KeyId>, dt: f64) -> Vec<KeyId> {
    let mut items = take_out(keys, ids);
    for k in &mut items {
        let t = time(k).unwrap_or(0.0);
        k.insert("t".into(), json!(round3(t + dt)));
    }
    put_in(keys, items)
}

/// Puts the marks `ids` on the half beats of the music (B-044). The keys
/// of one take or one ready move go together: their biggest hit goes on
/// the beat. Other keys go alone, with the keys of the same time. A key
/// stays where it is if a key that is not with it is there already.
/// Returns the marks, and how many keys or groups moved.
pub fn on_beat(
    keys: &mut Vec<Value>,
    ids: &HashSet<KeyId>,
    grid: &Grid,
    hits: &[Hit],
    end: f64,
) -> (Vec<KeyId>, usize) {
    // The groups, in time order: a take by its label, or a time.
    let mut groups: BTreeMap<(i64, String), HashSet<KeyId>> = BTreeMap::new();
    let mut takes: HashMap<String, i64> = HashMap::new();
    let mut sorted: Vec<&KeyId> = ids.iter().collect();
    sorted.sort_by_key(|i| i.ms);
    for id in sorted {
        let take = keys
            .iter()
            .filter_map(Value::as_object)
            .find(|k| is(k, id))
            .and_then(|k| k.get("take")?.as_str())
            .filter(|t| !t.ends_with("-pose"))
            .map(|t| format!("{}/{t}", id.who));
        let group = match take {
            Some(t) => (*takes.entry(t.clone()).or_insert(id.ms), t),
            None => (id.ms, String::new()),
        };
        groups.entry(group).or_default().insert(id.clone());
    }
    let mut out = Vec::new();
    let mut moved = 0;
    for ids in groups.into_values() {
        let (lo, hi) = ids
            .iter()
            .fold((f64::MAX, 0.0f64), |(a, b), i| (a.min(i.t()), b.max(i.t())));
        let hit = hits
            .iter()
            .filter(|h| h.t >= lo - 0.02 && h.t <= hi + 0.02)
            .max_by(|a, b| a.size.total_cmp(&b.size))
            .filter(|_| hi > lo);
        let at = hit.map_or(lo, |h| h.t);
        let dt = grid.nearest_half(at) - at;
        let there: HashSet<KeyId> = ids
            .iter()
            .map(|i| KeyId {
                ms: ((i.t() + dt) * 1000.0).round() as i64,
                ..i.clone()
            })
            .collect();
        let taken = keys
            .iter()
            .filter_map(Value::as_object)
            .any(|k| there.iter().any(|i| !ids.contains(i) && is(k, i)));
        if taken || dt.abs() < 0.001 || lo + dt < 0.0 || hi + dt > end {
            out.extend(ids);
            continue;
        }
        moved += 1;
        out.extend(retime(keys, &ids, dt));
    }
    (out, moved)
}

/// Deletes the marks `ids`. Returns how many went away.
pub fn delete(keys: &mut Vec<Value>, ids: &HashSet<KeyId>) -> usize {
    take_out(keys, ids).len()
}

/// Sets the ease of the marks `ids`: "step", "linear" or "inout".
/// Returns the marks.
pub fn set_ease(keys: &mut Vec<Value>, ids: &HashSet<KeyId>, ease: &str) -> Vec<KeyId> {
    let mut items = take_out(keys, ids);
    for k in &mut items {
        k.insert("ease".into(), json!(ease));
    }
    put_in(keys, items)
}

/// The ease of the marks `ids`, if they all have the same one. A key
/// with no ease is a step (`plan/format.md`).
pub fn ease_of(keys: &[Value], ids: &HashSet<KeyId>) -> Option<String> {
    let mut eases = keys
        .iter()
        .filter_map(Value::as_object)
        .filter(|k| ids.iter().any(|id| is(k, id)))
        .map(|k| k.get("ease").and_then(Value::as_str).unwrap_or("step"));
    let first = eases.next()?;
    eases.all(|e| e == first).then(|| first.to_string())
}

/// The marks `ids` as clipboard text. The first one is at 0 s.
pub fn copy(keys: &[Value], ids: &HashSet<KeyId>) -> String {
    let mut items = take_out(&mut keys.to_vec(), ids);
    let t0 = items.iter().filter_map(time).fold(f64::INFINITY, f64::min);
    items.sort_by(|a, b| time(a).unwrap_or(0.0).total_cmp(&time(b).unwrap_or(0.0)));
    for k in &mut items {
        let t = time(k).unwrap_or(t0);
        k.insert("t".into(), json!(round3(t - t0)));
    }
    let clip = json!({"format": CLIP_FORMAT, "keys": items});
    serde_json::to_string_pretty(&clip).unwrap_or_default()
}

/// The keys of clipboard text, or none if it is not keys.
pub fn read_clip(text: &str) -> Option<Vec<Map<String, Value>>> {
    let v: Value = serde_json::from_str(text).ok()?;
    if v.get("format")?.as_str()? != CLIP_FORMAT {
        return None;
    }
    let keys = v
        .get("keys")?
        .as_array()?
        .iter()
        .filter_map(|k| k.as_object().cloned())
        .collect();
    Some(keys)
}

/// Pastes the keys of the clipboard with the first one at `at` seconds.
/// Keys after `end` are left out. Returns the new marks and how many
/// were left out.
pub fn paste(
    keys: &mut Vec<Value>,
    clip: &[Map<String, Value>],
    at: f64,
    end: f64,
) -> (Vec<KeyId>, usize) {
    let mut items = Vec::new();
    let mut left_out = 0;
    for k in clip {
        let t = round3(time(k).unwrap_or(0.0) + at);
        if t > end + 1e-6 {
            left_out += 1;
            continue;
        }
        let mut k = k.clone();
        k.insert("t".into(), json!(t));
        items.push(k);
    }
    (put_in(keys, items), left_out)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn keys() -> Vec<Value> {
        vec![
            json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 5.0, "ease": "inout", "take": "jaw-pose"}),
            json!({"t": 2.0, "who": "s", "part": "jaw", "turn": 9.0, "ease": "inout", "take": "jaw-pose"}),
            json!({"t": 1.0, "who": "s", "part": "body", "move": [1, 2], "scale": [1.1, 1.0]}),
            json!({"t": 3.0, "who": "s", "move": [4, 0], "ease": "inout", "take": "s-pose"}),
        ]
    }

    fn ids(v: &[KeyId]) -> HashSet<KeyId> {
        v.iter().cloned().collect()
    }

    #[test]
    fn a_retime_moves_one_channel_and_keeps_the_rest_of_its_key() {
        let mut k = keys();
        let scale = KeyId::new("s", Some("body"), Lane::Scale, 1.0);
        let got = retime(&mut k, &ids(&[scale]), 0.5);
        assert_eq!(got, [KeyId::new("s", Some("body"), Lane::Scale, 1.5)]);
        assert_eq!(
            k[2],
            json!({"t": 1.0, "who": "s", "part": "body", "move": [1, 2]})
        );
        assert_eq!(
            k[4],
            json!({"t": 1.5, "who": "s", "part": "body", "scale": [1.1, 1.0]})
        );
        // Back again: it joins its old key.
        retime(&mut k, &ids(&got), -0.5);
        assert_eq!(k.len(), 4);
        assert_eq!(
            k[2],
            json!({"t": 1.0, "who": "s", "part": "body", "move": [1, 2], "scale": [1.1, 1.0]})
        );
    }

    #[test]
    fn a_move_goes_on_the_beat_as_one_and_a_key_goes_alone() {
        let grid = Grid {
            bpm: 120.0,
            beats_per_bar: 4.0,
        };
        // Half beats: 0.085, 0.335, 0.585, 0.835, 1.085 ...
        let mut k = vec![
            json!({"t": 0.4, "who": "s", "move": [0, 0], "take": "hop-1"}),
            json!({"t": 0.7, "who": "s", "move": [0, -9], "take": "hop-1"}),
            json!({"t": 0.9, "who": "s", "move": [0, 0], "take": "hop-1"}),
            json!({"t": 2.0, "who": "s", "turn": 5, "take": "s-pose"}),
            json!({"t": 2.1, "who": "s", "turn": 7, "take": "s-pose"}),
        ];
        let mut all: HashSet<KeyId> = [0.4, 0.7, 0.9]
            .map(|t| KeyId::new("s", None, Lane::Move, t))
            .into();
        all.extend([2.0, 2.1].map(|t| KeyId::new("s", None, Lane::Turn, t)));
        let hits = [Hit { t: 0.9, size: 50.0 }];
        let (marks, moved) = on_beat(&mut k, &all, &grid, &hits, 5.0);
        let mut t: Vec<f64> = k.iter().map(|k| k["t"].as_f64().unwrap()).collect();
        t.sort_by(f64::total_cmp);
        // The landing at 0.9 goes to 0.835 with its move. The key at 2.1
        // stays: the key at 2.0 took its half beat.
        assert_eq!(t, [0.335, 0.635, 0.835, 2.085, 2.1]);
        assert_eq!((marks.len(), moved), (5, 2));
    }

    #[test]
    fn a_retime_onto_a_key_replaces_it() {
        let mut k = keys();
        let first = KeyId::new("s", Some("jaw"), Lane::Turn, 1.0);
        retime(&mut k, &ids(&[first]), 1.0);
        let jaw: Vec<_> = k.iter().filter(|k| k["part"] == "jaw").collect();
        assert_eq!(jaw.len(), 1);
        assert_eq!(jaw[0]["turn"], 5.0);
        assert_eq!(jaw[0]["t"], 2.0);
    }

    #[test]
    fn delete_takes_only_the_marked_channels() {
        let mut k = keys();
        let marks = [
            KeyId::new("s", Some("body"), Lane::Move, 1.0),
            KeyId::new("s", None, Lane::Move, 3.0),
            KeyId::new("s", None, Lane::Turn, 3.0),
        ];
        assert_eq!(delete(&mut k, &ids(&marks)), 2);
        assert_eq!(k.len(), 3);
        assert_eq!(
            k[2],
            json!({"t": 1.0, "who": "s", "part": "body", "scale": [1.1, 1.0]})
        );
    }

    #[test]
    fn copy_and_paste_puts_the_keys_at_the_playhead() {
        let mut k = keys();
        let marks = [
            KeyId::new("s", Some("jaw"), Lane::Turn, 1.0),
            KeyId::new("s", Some("jaw"), Lane::Turn, 2.0),
        ];
        let text = copy(&k, &ids(&marks));
        assert_eq!(k, keys(), "copy changes nothing");
        let clip = read_clip(&text).unwrap();
        assert_eq!(clip.len(), 2);
        let (got, out) = paste(&mut k, &clip, 5.0, 5.5);
        assert_eq!(out, 1, "the key at 6 s is after the end");
        assert_eq!(got, [KeyId::new("s", Some("jaw"), Lane::Turn, 5.0)]);
        let last = k.last().unwrap();
        assert_eq!(last["turn"], 5.0);
        assert_eq!(last["take"], "jaw-pose");
        assert!(read_clip("hello").is_none());
    }

    #[test]
    fn ease_changes_and_a_key_with_no_ease_is_a_step() {
        let mut k = keys();
        let both = ids(&[
            KeyId::new("s", Some("body"), Lane::Move, 1.0),
            KeyId::new("s", Some("body"), Lane::Scale, 1.0),
        ]);
        assert_eq!(ease_of(&k, &both).as_deref(), Some("step"));
        set_ease(&mut k, &both, "linear");
        assert_eq!(ease_of(&k, &both).as_deref(), Some("linear"));
        // Both channels go back into one key.
        assert_eq!(k.len(), 4);
        let jaw = ids(&[
            KeyId::new("s", Some("jaw"), Lane::Turn, 1.0),
            KeyId::new("s", Some("body"), Lane::Move, 1.0),
        ]);
        assert_eq!(ease_of(&k, &jaw), None, "two eases");
        assert_eq!(present(&k, &jaw), 2);
    }
}
