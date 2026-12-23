//! The beat (B-044, D41): where the hits of a scene are, how far each one
//! is from a half beat of the music, and a small bend of the clock that
//! puts them there. `bent scene beat check|snap` and the timeline of the
//! app both use it.
//!
//! A hit is a sudden start or stop of a figure or of the camera, as the
//! viewer sees it: a landing, a cut, a jump. It comes from the keys, so
//! no video is needed.

use crate::format::{self, Member, Pair, Scene};
use bentfables::anim::Channels;
use bentfables::camera::Camera;
use bentfables::music::Grid;
use serde_json::{Value, json};

/// A hit may be this far from a half beat, in seconds. Less is not seen.
pub const NEAR: f64 = 0.08;
/// Hits are at least this many drawings of 1/30 s apart.
const GAP: usize = 8;
/// A change of speed below this many pixels a frame is not a hit.
const LEAST: f32 = 12.0;
const MOST: usize = 12;
/// A bigger change is as strong as this one, so that a cut does not hide
/// the landings.
const CAP: f32 = 600.0;
/// The clock may run at most this much faster or slower.
const BEND: (f64, f64) = (0.7, 1.45);

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Hit {
    pub t: f64,
    /// The change of speed, in pixels of the frame a drawing.
    pub size: f32,
}

/// What a member looks like in the frame at `t`: its place, its size and
/// its turn, all in about the same pixels.
fn look(m: &Member, ch: &Channels, cam: &Camera, t: f32) -> [f32; 5] {
    let (turn, mv, sc) = ch.pose(t);
    let v = cam.view(t, m.depth);
    let s = m.scale.unwrap_or(Pair::One(1.0)).xy();
    let ratio = |i: usize| 400.0 * v.sx * sc[i] * s[i].signum();
    [
        v.sx * (m.at[0] + mv[0]) + v.tx,
        v.sy * (m.at[1] + mv[1]) + v.ty,
        ratio(0),
        ratio(1),
        5.0 * turn,
    ]
}

/// The hits of a scene, in time order.
pub fn hits(scene: &Scene) -> Vec<Hit> {
    let fps = format::VIDEO_FPS as f32;
    let n = (scene.length * fps) as usize;
    let cam = Camera::new(&scene.camera);
    let mut most = vec![0.0f32; n];
    for m in &scene.cast {
        // A drop of rain is no hit (B-047).
        if crate::effects::effect_of(&m.name).is_some() {
            continue;
        }
        let mut ch = Channels::default();
        for k in &scene.keys {
            if k.who == m.name && k.part.is_none() {
                ch.add(k);
            }
        }
        ch.finish();
        if cam.is_empty() && ch.is_empty() {
            continue;
        }
        let at: Vec<[f32; 5]> = (0..n).map(|i| look(m, &ch, &cam, i as f32 / fps)).collect();
        for i in 1..n.saturating_sub(1) {
            // Off the picture, nobody sees it.
            let seen =
                |p: &[f32; 5]| p[0] > -600.0 && p[0] < 3480.0 && p[1] > -600.0 && p[1] < 2760.0;
            // A figure that jumps to another place out of sight is no hit.
            if !(seen(&at[i - 1]) && seen(&at[i]) && seen(&at[i + 1])) {
                continue;
            }
            let change: f32 = (0..5)
                .map(|c| (at[i + 1][c] - 2.0 * at[i][c] + at[i - 1][c]).powi(2))
                .sum();
            most[i] = most[i].max(change.sqrt());
        }
    }
    let top = most.iter().copied().fold(0.0, f32::max).min(CAP);
    let mut order: Vec<usize> = (0..n).collect();
    // A jump is as big in the drawing before it: the later one, where it
    // lands, comes first.
    order.sort_by(|&a, &b| {
        let of = |i: usize| most[i].round();
        of(b).total_cmp(&of(a)).then(b.cmp(&a))
    });
    let mut out: Vec<usize> = Vec::new();
    for i in order {
        if most[i] < (0.3 * top).max(LEAST) || out.len() == MOST {
            break;
        }
        if out.iter().all(|&o| o.abs_diff(i) >= GAP) {
            out.push(i);
        }
    }
    out.sort_unstable();
    out.into_iter()
        .map(|i| Hit {
            t: i as f64 / fps as f64,
            size: most[i].min(CAP),
        })
        .collect()
}

/// The bend of the clock that puts `hits` on half beats: pairs of an old
/// and a new time, from the start to the end of the scene. A hit that
/// needs too much of a bend stays out.
pub fn bend(hits: &[f64], grid: &Grid, length: f64) -> Vec<(f64, f64)> {
    let fits = |(a, b): (f64, f64), (t, n): (f64, f64)| {
        t > a && n > b && (BEND.0..=BEND.1).contains(&((n - b) / (t - a)))
    };
    let mut out = vec![(0.0, 0.0)];
    for &t in hits {
        let p = (t, grid.nearest_half(t));
        let last = out[out.len() - 1];
        // The rest of the scene must fit too: the end does not move.
        if t > last.0 + 0.05 && fits(last, p) && fits(p, (length, length)) {
            out.push(p);
        }
    }
    out.push((length, length));
    out
}

/// The new time of `t`.
fn bent(points: &[(f64, f64)], t: f64) -> f64 {
    for w in points.windows(2) {
        let ((a, b), (c, d)) = (w[0], w[1]);
        if t <= c {
            return b + (d - b) * (t - a) / (c - a);
        }
    }
    t
}

/// Moves the time of each key of `keys` through the bend.
pub fn bend_keys(keys: &mut [Value], points: &[(f64, f64)]) {
    if points.iter().all(|p| (p.0 - p.1).abs() < 1e-9) {
        return;
    }
    for k in keys {
        if let Some(t) = k.get("t").and_then(Value::as_f64) {
            // To 0.0001 s, so that keys close together stay apart.
            k["t"] = json!((bent(points, t) * 10000.0).round() / 10000.0);
        }
    }
}

/// How far `t` is from its half beat: below 0 is too early.
pub fn off(grid: &Grid, t: f64) -> f64 {
    t - grid.nearest_half(t)
}

#[cfg(test)]
mod tests {
    use super::*;

    const GRID: Grid = Grid {
        bpm: 120.0,
        beats_per_bar: 4.0,
    };

    fn scene() -> Value {
        // It falls and stops at 1.2 s, and the camera cuts at 3 s.
        json!({
            "format": "bentfables-scene 1", "length": 5.0, "drawn_fps": 30,
            "camera": [{"t": 0, "zoom": 1.0}, {"t": 3.0, "zoom": 1.5}],
            "cast": [{"name": "a", "rig": "a.rig.json", "at": [1200, 1000]}],
            "keys": [
                {"t": 0.6, "who": "a", "move": [0, -500], "ease": "step"},
                {"t": 1.2, "who": "a", "move": [0, 0], "ease": "linear"},
                {"t": 1.2, "who": "a", "part": "p", "turn": 3}
            ]
        })
    }

    fn read(v: &Value) -> Scene {
        serde_json::from_value(v.clone()).unwrap()
    }

    #[test]
    fn a_landing_and_a_cut_are_hits() {
        let h: Vec<f64> = hits(&read(&scene())).iter().map(|h| h.t).collect();
        let near = |t: f64| h.iter().any(|x| (x - t).abs() < 0.05);
        assert!(near(0.6) && near(3.0), "{h:?}");
        // A still scene has none.
        let mut s = scene();
        s["keys"] = json!([]);
        s["camera"] = json!([]);
        assert!(hits(&read(&s)).is_empty());
    }

    #[test]
    fn a_bend_puts_the_hits_on_half_beats_and_keeps_the_order_and_the_end() {
        let points = bend(&[0.6, 1.2, 3.0], &GRID, 5.0);
        assert_eq!(points.len(), 5);
        let mut keys = vec![
            json!({"t": 0.0}),
            json!({"t": 0.6}),
            json!({"t": 0.9}),
            json!({"t": 1.2}),
            json!({"t": 3.0}),
            json!({"t": 5.0}),
        ];
        bend_keys(&mut keys, &points);
        let t: Vec<f64> = keys.iter().map(|k| k["t"].as_f64().unwrap()).collect();
        assert!(t.is_sorted());
        assert_eq!((t[0], t[5]), (0.0, 5.0));
        for i in [1, 3, 4] {
            assert!(off(&GRID, t[i]).abs() < 1e-3, "{t:?}");
        }
        // Two hits of the same half beat: only one goes there.
        assert_eq!(bend(&[1.0, 1.1], &GRID, 5.0).len(), 3);
    }
}
