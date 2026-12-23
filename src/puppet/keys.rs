//! Keys and takes: thin a take to few keys, and add, change, find and
//! remove the keys of one channel of a part.

use super::*;

#[cfg(test)]
/// Thins the samples (time, value) of a take to few keys with linear ease
/// (Ramer-Douglas-Peucker). The line through the keys stays within `tol`
/// of each sample. The first and the last sample always stay.
pub fn thin(samples: &[(f32, f32)], tol: f32) -> Vec<(f32, f32)> {
    let two: Vec<(f32, [f32; 2])> = samples.iter().map(|&(t, v)| (t, [v, 0.0])).collect();
    thin2(&two, [tol, f32::INFINITY])
        .into_iter()
        .map(|(t, v)| (t, v[0]))
        .collect()
}

/// `thin` for a value of two numbers (a move or a scale, B-031). The
/// line stays within `tol[0]` of the first number and `tol[1]` of the
/// second.
pub fn thin2(samples: &[(f32, [f32; 2])], tol: [f32; 2]) -> Vec<(f32, [f32; 2])> {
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
            let f = if tb > ta { (t - ta) / (tb - ta) } else { 0.0 };
            // The offset in steps of the tolerance: above 1 is too far.
            let off = (0..2)
                .map(|n| (v[n] - (va[n] + (vb[n] - va[n]) * f)).abs() / tol[n])
                .fold(0.0, f32::max);
            if off > worst.0 {
                worst = (off, i);
            }
        }
        if worst.0 > 1.0 {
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

pub(super) fn round3(v: f32) -> f64 {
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

#[cfg(test)]
/// Puts a take of the turn of `part` into the keys (`apply_channel_take`).
pub fn apply_take(keys: &mut Vec<Value>, who: &str, part: &str, samples: &[(f32, f32)]) {
    let two: Vec<(f32, [f32; 2])> = samples.iter().map(|&(t, v)| (t, [v, 0.0])).collect();
    apply_channel_take(keys, who, Some(part), Channel::Turn, &two);
}

/// How near the keys of a take stay to what Mikey did: 0.5 degree of a
/// turn, 1 pixel of a move, 0.005 of a scale (B-031).
fn take_tolerance(ch: Channel) -> [f32; 2] {
    match ch {
        Channel::Turn => [THIN_TOLERANCE, f32::INFINITY],
        Channel::Move => [1.0, 1.0],
        Channel::Scale => [0.005, 0.005],
    }
}

/// Puts a take into the keys: channel `ch` of `part` (no part: of the
/// whole member, B-031). The keys of that channel from the first to the
/// last sample go away: the take replaces them. Then the thinned samples
/// go in as keys with linear ease, labelled `<part>-1`, `<part>-2` and on
/// (`<who>-1` for the whole member).
pub fn apply_channel_take(
    keys: &mut Vec<Value>,
    who: &str,
    part: Option<&str>,
    ch: Channel,
    samples: &[(f32, [f32; 2])],
) {
    let Some(&(t0, _)) = samples.first() else {
        return;
    };
    let t1 = samples.last().map_or(t0, |s| s.0);
    let label = next_label(keys, part.unwrap_or(who));
    let (lo, hi) = (round3(t0) - 1e-6, round3(t1) + 1e-6);
    keys.retain_mut(|k| {
        let Some(obj) = k.as_object_mut() else {
            return true;
        };
        let t = obj.get("t").and_then(Value::as_f64).unwrap_or(f64::NAN);
        if !same_target(obj, who, part) || !(lo..=hi).contains(&t) || !obj.contains_key(ch.key()) {
            return true;
        }
        obj.remove(ch.key());
        // Keep the key only if it still sets a channel.
        CHANNELS.iter().any(|c| obj.contains_key(*c))
    });
    for (t, v) in thin2(samples, take_tolerance(ch)) {
        let mut k = Map::new();
        k.insert("t".into(), json!(round3(t)));
        k.insert("who".into(), json!(who));
        if let Some(p) = part {
            k.insert("part".into(), json!(p));
        }
        k.insert(ch.key().into(), channel_json(ch, v));
        k.insert("ease".into(), json!("linear"));
        k.insert("take".into(), json!(label));
        keys.push(Value::Object(k));
    }
}

#[cfg(test)]
pub(super) fn same_part(k: &Map<String, Value>, who: &str, part: &str) -> bool {
    same_target(k, who, Some(part))
}

/// True if the key is of `who` and of `part`. With no part: a key of the
/// whole cast member.
pub(super) fn same_target(k: &Map<String, Value>, who: &str, part: Option<&str>) -> bool {
    k.get("who").and_then(Value::as_str) == Some(who)
        && k.get("part").and_then(Value::as_str) == part
}

/// The channels a key can set.
pub(super) const CHANNELS: [&str; 5] = ["turn", "move", "scale", "show", "fade"];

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
pub(super) fn channel_json(ch: Channel, v: [f32; 2]) -> Value {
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
