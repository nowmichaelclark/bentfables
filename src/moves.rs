//! Ready moves (B-043, D41): hop, land, look twice and others, as plain
//! keys of one figure. `bent scene do` and the Moves window of the app both
//! call `apply`. The keys can be changed by hand after it, and the game
//! needs nothing new.
//!
//! A move is a list of poses in time (`beats`). Each pose is the
//! difference from the pose that the figure has when the move starts. A
//! figure squashes and turns on its feet (`foot`), or on its top if it
//! hangs.

use crate::format::{self, Ease, Key, Member, Pair};
use crate::library::rest_box;
use crate::puppet::next_label;
use bentfables::anim::Channels;
use serde_json::{Map, Value, json};
use std::f32::consts::TAU;
use std::path::Path;

/// One ready move: its word for the command, its name on the button, what
/// it does and its normal length in seconds.
pub struct Ready {
    pub word: &'static str,
    pub name: &'static str,
    pub tip: &'static str,
    pub length: f32,
    /// It can go to another place.
    pub goes: bool,
}

const fn ready(
    word: &'static str,
    name: &'static str,
    tip: &'static str,
    length: f32,
    goes: bool,
) -> Ready {
    Ready {
        word,
        name,
        tip,
        length,
        goes,
    }
}

pub const MOVES: [Ready; 10] = [
    ready(
        "hop",
        "Hop",
        "Crouches, jumps and lands with a squash",
        0.9,
        true,
    ),
    ready(
        "land",
        "Land",
        "Drops in from above and lands with a squash",
        0.8,
        false,
    ),
    ready(
        "ready",
        "Get ready",
        "Crouches for a moment, as before a jump",
        0.6,
        false,
    ),
    ready(
        "twice",
        "Look twice",
        "Looks a little, stops, then looks fast. It turns the head if there is one",
        1.4,
        false,
    ),
    ready("shake", "Shake", "Shakes fast and calms down", 0.7, false),
    ready("sway", "Sway", "Leans slowly from side to side", 4.0, false),
    ready(
        "drift",
        "Drift",
        "Goes slowly to one side and floats a little",
        4.0,
        true,
    ),
    ready(
        "fall",
        "Fall over",
        "Tips over, bounces once and stays down",
        1.0,
        false,
    ),
    ready(
        "slide",
        "Slide in",
        "Comes in fast from the side and stops with a lean",
        0.8,
        false,
    ),
    ready(
        "breathe",
        "Breathe",
        "Grows and shrinks a little, again and again",
        6.0,
        false,
    ),
];

/// The two halves of a change (`together::change`). They are not on the
/// list of moves.
const HALVES: [Ready; 2] = [
    ready("out", "", "", 0.2, false),
    ready("in", "", "", 0.3, false),
];

/// What to do: which move, when, how long, how strong and how far.
#[derive(Debug, Clone, PartialEq)]
pub struct Do {
    pub word: String,
    pub t: f32,
    pub length: f32,
    /// 1 is normal.
    pub strength: f32,
    /// How far it goes, in stage pixels (`goes`).
    pub far: [f32; 2],
}

/// One pose of a move: when (0 to 1 of the move), how it gets there, and
/// the difference: stage pixels, times the scale, degrees.
#[derive(Debug, Clone, Copy)]
struct Beat {
    u: f32,
    ease: Ease,
    mv: [f32; 2],
    sc: [f32; 2],
    turn: f32,
}

const REST: Beat = Beat {
    u: 0.0,
    ease: Ease::Linear,
    mv: [0.0, 0.0],
    sc: [1.0, 1.0],
    turn: 0.0,
};

/// A squash of `v` (0.1 is a tenth lower), with the paper going wider.
fn squash(v: f32) -> [f32; 2] {
    [1.0 + 0.6 * v, 1.0 - v]
}

/// The figure at the start of the move, on the stage.
struct Body {
    /// Its size in stage pixels.
    w: f32,
    h: f32,
    /// The middle of its feet.
    foot: [f32; 2],
    /// The side that it faces: -1 is left, 1 is right.
    side: f32,
}

/// The poses of move `d` for `body`. The first is at 0 and the last at 1.
fn beats(d: &Do, body: &Body) -> Vec<Beat> {
    use Ease::{Inout, Linear};
    let s = d.strength;
    let q = 0.14 * s;
    let [fx, fy] = d.far;
    let mut first = REST;
    let mut out = Vec::new();
    let mut to = |u: f32, ease, mv, sc, turn| {
        out.push(Beat {
            u,
            ease,
            mv,
            sc,
            turn,
        });
    };
    let still = [1.0, 1.0];
    let zero = [0.0, 0.0];
    match d.word.as_str() {
        "hop" => {
            let up = 0.35 * body.h * s;
            to(0.22, Inout, zero, squash(q), 0.0);
            // In the air: a thrown thing goes up and down in a curve, so a
            // smooth ease does not fit it.
            const AIR: [f32; 2] = [0.32, 0.74];
            for i in 0..=6 {
                let a = i as f32 / 6.0;
                let high = -4.0 * a * (1.0 - a) * up;
                let stretch = -0.6 * q * (2.0 * a - 1.0).abs();
                let u = AIR[0] + (AIR[1] - AIR[0]) * a;
                to(u, Linear, [fx * a, fy * a + high], squash(stretch), 0.0);
            }
            to(0.82, Linear, d.far, squash(1.2 * q), 0.0);
            to(0.92, Inout, d.far, squash(-0.3 * q), 0.0);
            to(1.0, Inout, d.far, still, 0.0);
        }
        "land" => {
            // It is above the picture first.
            let up = (body.foot[1] + 60.0).max(body.h);
            // It jumps there: it does not travel there before the move.
            first.ease = Ease::Step;
            first.mv = [0.0, -up];
            for a in [0.3f32, 0.55, 0.78, 1.0] {
                to(
                    0.45 * a,
                    Linear,
                    [0.0, -up * (1.0 - a * a)],
                    squash(-0.5 * q),
                    0.0,
                );
            }
            to(0.55, Linear, zero, squash(1.6 * q), 0.0);
            to(0.72, Inout, zero, squash(-0.4 * q), 0.0);
            to(0.86, Inout, zero, squash(0.2 * q), 0.0);
            to(1.0, Inout, zero, still, 0.0);
        }
        "out" => {
            to(1.0, Inout, zero, [1.25, 0.5], 0.0);
            // It is hidden now: back to its size, for a change back.
            to(1.0 + 0.04 / d.length, Ease::Step, zero, still, 0.0);
        }
        "in" => {
            first.sc = [1.25, 0.5];
            first.ease = Ease::Step;
            to(0.45, Inout, zero, squash(-0.7 * q), 0.0);
            to(0.75, Inout, zero, squash(0.25 * q), 0.0);
            to(1.0, Inout, zero, still, 0.0);
        }
        "ready" => {
            let lean = -4.0 * s * body.side;
            to(0.45, Inout, zero, squash(1.2 * q), lean);
            to(0.75, Inout, zero, squash(1.3 * q), lean);
            to(1.0, Inout, zero, still, 0.0);
        }
        "twice" => {
            let a = 7.0 * s * body.side;
            to(0.15, Inout, zero, still, a);
            to(0.3, Inout, zero, still, 0.0);
            to(0.45, Inout, zero, still, -0.3 * a);
            to(0.53, Linear, zero, squash(-0.4 * q), 2.3 * a);
            to(0.6, Inout, zero, still, 2.0 * a);
            to(0.85, Linear, zero, still, 2.0 * a);
            to(1.0, Inout, zero, still, 0.0);
        }
        "shake" => {
            let n = (d.length * 20.0).round().max(4.0) as i32;
            for i in 1..n {
                let a = i as f32 / n as f32;
                let k = (1.0 - a) * if i % 2 == 0 { 1.0 } else { -1.0 };
                to(a, Linear, [0.03 * body.w * s * k, 0.0], still, 2.5 * s * k);
            }
            to(1.0, Linear, zero, still, 0.0);
        }
        "sway" | "breathe" => {
            let sway = d.word == "sway";
            let one = if sway { 2.0 } else { 3.0 };
            let n = (d.length / one).round().max(1.0) as i32;
            for i in 0..n {
                let at = |a: f32| (i as f32 + a) / n as f32;
                if sway {
                    to(at(0.25), Inout, zero, still, 3.5 * s);
                    to(at(0.75), Inout, zero, still, -3.5 * s);
                } else {
                    to(at(0.4), Inout, zero, squash(-0.025 * s), 0.0);
                    to(at(1.0), Inout, zero, still, 0.0);
                }
            }
            if sway {
                to(1.0, Inout, zero, still, 0.0);
            }
        }
        "drift" => {
            // It bobs one time each 2 seconds.
            let n = (d.length / 2.0).round().max(1.0);
            let steps = (8.0 * n) as i32;
            for i in 1..=steps {
                let a = i as f32 / steps as f32;
                let along = a * a * (3.0 - 2.0 * a);
                let wave = (TAU * n * a).sin();
                let mv = [fx * along, fy * along - 0.03 * body.h * s * wave];
                to(a, Linear, mv, still, 1.5 * s * (TAU * n * a).sin());
            }
        }
        "fall" => {
            let side = body.side;
            // It lies on its side: half of its width is above the ground.
            let down = |k: f32| [0.0, -body.w / 2.0 * k];
            to(0.25, Inout, zero, still, -6.0 * s * side);
            for a in [0.35f32, 0.6, 0.8, 1.0] {
                to(
                    0.25 + 0.4 * a,
                    Linear,
                    down(a * a),
                    still,
                    90.0 * a * a * side,
                );
            }
            to(0.78, Inout, down(1.0), still, (90.0 - 9.0 * s) * side);
            to(1.0, Inout, down(1.0), still, 90.0 * side);
        }
        "slide" => {
            // From outside of the picture, behind it.
            let from = if body.side > 0.0 {
                -(body.foot[0] + body.w / 2.0 + 60.0)
            } else {
                2880.0 - body.foot[0] + body.w / 2.0 + 60.0
            };
            // It jumps there: it does not travel there before the move.
            first.ease = Ease::Step;
            first.mv = [from, 0.0];
            first.turn = 5.0 * s * body.side;
            for a in [0.3f32, 0.6, 0.85, 1.0] {
                let left = (1.0 - a) * (1.0 - a);
                let lean = 5.0 * s * body.side;
                to(0.65 * a, Linear, [from * left, 0.0], still, lean);
            }
            to(0.8, Inout, zero, squash(-0.3 * q), -5.0 * s * body.side);
            to(1.0, Inout, zero, still, 0.0);
        }
        _ => {}
    }
    out.insert(0, first);
    out
}

fn ease_word(e: Ease) -> &'static str {
    match e {
        Ease::Step => "step",
        Ease::Linear => "linear",
        Ease::Inout => "inout",
    }
}

fn round(v: f32, k: f64) -> f64 {
    (v as f64 * k).round() / k
}

/// `v` turned by `deg` degrees.
fn rotate(v: [f32; 2], deg: f32) -> [f32; 2] {
    let (s, c) = deg.to_radians().sin_cos();
    [v[0] * c - v[1] * s, v[0] * s + v[1] * c]
}

/// The scene that a move changes.
pub struct Target<'a> {
    pub scene: &'a Path,
    pub cast: &'a mut [Value],
    pub keys: &'a mut Vec<Value>,
    pub length: f32,
    pub fps: f32,
}

/// Writes move `d` of member `who` as keys, from `d.t` on. The keys of
/// the same channels of the figure in that time go away. Returns the end
/// of the move, in seconds.
pub fn apply(s: Target, who: &str, d: &Do) -> Result<f32, String> {
    let Some(ready) = MOVES.iter().chain(&HALVES).find(|m| m.word == d.word) else {
        let words: Vec<&str> = MOVES.iter().map(|m| m.word).collect();
        return Err(format!("no move {:?}: give {}", d.word, words.join(", ")));
    };
    let last = (s.length * s.fps - 1.0).max(0.0) / s.fps;
    let t0 = (d.t * s.fps).round() / s.fps;
    let length = d.length.min(last - t0);
    if length < 0.2 {
        return Err(format!("no time for a move: {:.2} s are left", last - t0));
    }
    let mut d = d.clone();
    d.length = length;
    if !ready.goes {
        d.far = [0.0, 0.0];
    }
    let entry = s
        .cast
        .iter_mut()
        .find(|m| m.get("name").and_then(Value::as_str) == Some(who))
        .ok_or(format!("no cast member {who:?}"))?;
    let mut m: Member = serde_json::from_value(entry.clone()).map_err(|e| format!("{who}: {e}"))?;
    let path = format::beside(s.scene, &m.rig);
    let rig = format::load_rig(&path)?;
    let line = crate::library::line_of(&path);
    let b = rest_box(&path, &rig).ok_or(format!("{who} has no picture"))?;
    let hangs = line.as_ref().is_some_and(|u| u.kind == "hang");
    let foot = [(b[0] + b[2]) / 2.0, if hangs { b[1] } else { b[3] }];

    // The keys of this figure, as the renderer reads them.
    let mut whole = Channels::default();
    let head = rig.parts.iter().find(|p| p.name == "head").map(|p| {
        let limit = p.limit.filter(|_| !p.limit_unlocked);
        (p.name.clone(), limit)
    });
    let head = head.filter(|_| d.word == "twice");
    let mut neck = Channels::default();
    for k in s.keys.iter() {
        if k.get("who").and_then(Value::as_str) != Some(who) {
            continue;
        }
        let k: Key = serde_json::from_value(k.clone()).map_err(|e| format!("a key: {e}"))?;
        match (&k.part, &head) {
            (None, _) => whole.add(&k),
            (Some(p), Some((h, _))) if p == h => neck.add(&k),
            _ => {}
        }
    }
    whole.finish();
    neck.finish();
    let base = m.scale.unwrap_or(Pair::One(1.0)).xy();
    if whole.turn.is_empty() && whole.scale.is_empty() && m.pin != foot && head.is_none() {
        // Nothing turns or scales the figure yet: it can stand on its feet
        // without a change of the picture.
        let v = [
            (foot[0] - m.pin[0]) * base[0],
            (foot[1] - m.pin[1]) * base[1],
        ];
        let v = rotate(v, m.turn);
        m.at = [m.at[0] + v[0], m.at[1] + v[1]];
        m.pin = foot;
        entry["at"] = json!([round(m.at[0], 100.0), round(m.at[1], 100.0)]);
        entry["pin"] = json!([round(foot[0], 100.0), round(foot[1], 100.0)]);
    }
    let (turn0, mv0, sc0) = whole.pose(t0);
    let size = [base[0] * sc0[0], base[1] * sc0[1]];
    // From the pin to the feet, in the figure before its turn.
    let arm = [
        (foot[0] - m.pin[0]) * size[0],
        (foot[1] - m.pin[1]) * size[1],
    ];
    let to_foot = rotate(arm, m.turn + turn0);
    let faces = line.map_or(String::new(), |u| u.faces);
    let looks_left = faces.ends_with("left") != (size[0] < 0.0) && !faces.is_empty();
    let body = Body {
        w: ((b[2] - b[0]) * size[0]).abs(),
        h: ((b[3] - b[1]) * size[1]).abs(),
        foot: [m.at[0] + mv0[0] + to_foot[0], m.at[1] + mv0[1] + to_foot[1]],
        side: if looks_left { -1.0 } else { 1.0 },
    };

    let label = next_label(s.keys, &d.word);
    let mut new: Vec<(Option<&str>, &str, f32, Value, Ease)> = Vec::new();
    let beats = beats(&d, &body);
    let time = |u: f32| ((t0 + u * length) * s.fps).round() / s.fps;
    if let Some((h, limit)) = &head {
        let now = neck.turn.at(t0, [0.0, 0.0])[0];
        // A flipped figure turns its head the other way.
        let way = if size[0] < 0.0 { -1.0 } else { 1.0 };
        for b in &beats {
            let mut v = now + b.turn * way;
            if let Some([lo, hi]) = limit {
                v = v.clamp(lo.min(now), hi.max(now));
            }
            new.push((Some(h), "turn", time(b.u), json!(round(v, 100.0)), b.ease));
        }
    } else {
        let moves = |f: fn(&Beat) -> bool| beats.iter().any(f);
        let squashes = moves(|b| b.sc != [1.0, 1.0]);
        let turns = moves(|b| b.turn != 0.0);
        let goes = moves(|b| b.mv != [0.0, 0.0]) || (arm != [0.0, 0.0] && (squashes || turns));
        for b in &beats {
            let t = time(b.u);
            if goes {
                // The feet stay where the pose puts them, also when the
                // figure turns on another point.
                let a = rotate(
                    [arm[0] * b.sc[0], arm[1] * b.sc[1]],
                    m.turn + turn0 + b.turn,
                );
                let x = mv0[0] + b.mv[0] + to_foot[0] - a[0];
                let y = mv0[1] + b.mv[1] + to_foot[1] - a[1];
                let v = json!([round(x, 100.0), round(y, 100.0)]);
                new.push((None, "move", t, v, b.ease));
            }
            if squashes {
                let v = [sc0[0] * b.sc[0], sc0[1] * b.sc[1]];
                let v = json!([round(v[0], 1000.0), round(v[1], 1000.0)]);
                new.push((None, "scale", t, v, b.ease));
            }
            if turns {
                new.push((None, "turn", t, json!(round(turn0 + b.turn, 100.0)), b.ease));
            }
        }
    }

    // A figure that comes in is out of sight before the move.
    if beats[0].ease == Ease::Step && d.word != "in" && whole.mov.is_empty() && t0 > 0.0 {
        let away: Vec<_> = new.iter().filter(|k| k.2 == time(0.0)).cloned().collect();
        new.extend(away.into_iter().map(|k| (k.0, k.1, 0.0, k.3, k.4)));
    }

    // The keys that the move replaces.
    let (lo, hi) = (t0 as f64 - 1e-3, time(1.0) as f64 + 1e-3);
    let mut out: Vec<(Option<&str>, &str)> = new.iter().map(|k| (k.0, k.1)).collect();
    out.dedup();
    s.keys.retain_mut(|k| {
        let Some(o) = k.as_object_mut() else {
            return true;
        };
        let t = o.get("t").and_then(Value::as_f64).unwrap_or(f64::NAN);
        if o.get("who").and_then(Value::as_str) != Some(who) || !(lo..=hi).contains(&t) {
            return true;
        }
        let part = o.get("part").and_then(Value::as_str).map(str::to_string);
        for (p, ch) in &out {
            if *p == part.as_deref() {
                o.shift_remove(*ch);
            }
        }
        ["turn", "move", "scale", "show", "fade"]
            .iter()
            .any(|c| o.contains_key(*c))
    });
    // One key for each time, with all its channels.
    let mut made: Vec<Map<String, Value>> = Vec::new();
    for (part, ch, t, v, ease) in new {
        let t = json!(round(t, 1000.0));
        let at = made.iter().position(|k| k["t"] == t);
        let i = at.unwrap_or_else(|| {
            let mut k = Map::new();
            k.insert("t".into(), t);
            k.insert("who".into(), json!(who));
            if let Some(p) = part {
                k.insert("part".into(), json!(p));
            }
            made.push(k);
            made.len() - 1
        });
        made[i].insert(ch.into(), v);
        made[i].insert("ease".into(), json!(ease_word(ease)));
        made[i].insert("take".into(), json!(label));
    }
    s.keys.extend(made.into_iter().map(Value::Object));
    Ok(time(1.0))
}

#[cfg(test)]
mod tests {
    use super::*;
    use bentfables::stage::Stage;

    /// The box of the owl in the frame at each time, after `d`.
    fn play(d: &Do, extra: Value) -> (Vec<[f32; 4]>, Vec<Value>, f32) {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let scene = root.join(format!("scenes/zz-{}.scene.json", d.word));
        let mut cast = vec![json!({
            "name": "owl", "rig": "../assets/great-horned-owl/great-horned-owl.rig.json",
            "at": [1000, 700], "scale": 0.5
        })];
        let mut keys = extra.as_array().cloned().unwrap();
        let t = Target {
            scene: &scene,
            cast: &mut cast,
            keys: &mut keys,
            length: 10.0,
            fps: 30.0,
        };
        let end = apply(t, "owl", d).unwrap();
        let m: Member = serde_json::from_value(cast[0].clone()).unwrap();
        let mut sm = Stage::load_member(&scene, &m).unwrap();
        for k in &keys {
            let k: Key = serde_json::from_value(k.clone()).unwrap();
            match k.part.as_deref().and_then(|p| sm.part(p)) {
                Some(i) => sm.parts[i].ch.add(&k),
                None => sm.ch.add(&k),
            }
        }
        sm.ch.finish();
        for p in &mut sm.parts {
            p.ch.finish();
        }
        let b = (0..300)
            .map(|f| sm.bounds(f as f32 / 30.0).unwrap())
            .collect();
        (b, keys, end)
    }

    fn a(word: &str) -> Do {
        let r = MOVES.iter().find(|m| m.word == word).unwrap();
        Do {
            word: word.into(),
            t: 1.0,
            length: r.length,
            strength: 1.0,
            far: [0.0, 0.0],
        }
    }

    #[test]
    fn each_move_starts_from_the_pose_and_comes_back_to_it() {
        for m in &MOVES {
            let (b, keys, end) = play(&a(m.word), json!([]));
            assert!((end - 1.0 - m.length).abs() < 0.04, "{}: {end}", m.word);
            assert!(keys.len() <= 70, "{}: {} keys", m.word, keys.len());
            let near = |x: [f32; 4], y: [f32; 4]| (0..4).all(|i| (x[i] - y[i]).abs() < 1.5);
            // The owl at rest, before any move.
            let rest = [1016.5, 704.0, 1459.0, 1440.5];
            let (first, last) = (b[0], b[299]);
            if !["land", "slide"].contains(&m.word) {
                assert!(near(first, rest), "{}: {first:?}", m.word);
                assert!(near(b[29], first), "{}: it waits for its time", m.word);
            }
            if m.word != "fall" {
                assert!(near(last, rest), "{}: {last:?}", m.word);
            }
            let most = b
                .iter()
                .map(|x| (x[1] - last[1]).abs() + (x[0] - last[0]).abs());
            assert!(most.fold(0.0, f32::max) > 3.0, "{}: it moves", m.word);
        }
    }

    #[test]
    fn a_hop_goes_to_its_place_and_squashes_on_its_feet() {
        let mut d = a("hop");
        d.far = [400.0, -100.0];
        // A scale key of its own: the figure cannot get a new pin, so the
        // move keys hold the feet.
        for extra in [json!([]), json!([{"t": 0.0, "who": "owl", "scale": 1.0}])] {
            let (b, _, _) = play(&d, extra);
            let (first, last) = (b[0], b[299]);
            assert!(
                (last[0] - first[0] - 400.0).abs() < 1.5,
                "{first:?} {last:?}"
            );
            assert!(
                (last[3] - first[3] + 100.0).abs() < 1.5,
                "{first:?} {last:?}"
            );
            // The crouch, at 0.2 s: lower, but the feet stay.
            let low = b[36];
            assert!(low[1] > first[1] + 30.0, "{first:?} {low:?}");
            assert!((low[3] - first[3]).abs() < 2.0, "{first:?} {low:?}");
            let top = b.iter().map(|x| x[3]).fold(f32::INFINITY, f32::min);
            assert!(top < last[3] - 100.0);
        }
    }

    #[test]
    fn a_move_replaces_only_its_own_time_and_look_twice_turns_the_head() {
        let old = json!([
            {"t": 0.5, "who": "owl", "part": "head", "turn": 0},
            {"t": 1.2, "who": "owl", "part": "head", "turn": 9, "scale": 1.1},
            {"t": 1.2, "who": "owl", "move": [5, 5]},
            {"t": 5.0, "who": "owl", "part": "head", "turn": 3}
        ]);
        let (_, keys, _) = play(&a("twice"), old);
        assert_eq!(
            keys[1],
            json!({"t": 1.2, "who": "owl", "part": "head", "scale": 1.1})
        );
        assert_eq!(keys[2]["move"], json!([5, 5]));
        assert_eq!(keys[3]["t"], 5.0);
        assert!(
            keys[4..]
                .iter()
                .all(|k| k["part"] == "head" && k["take"] == "twice-1")
        );
    }
}
