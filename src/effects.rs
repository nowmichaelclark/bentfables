//! Effects (B-047, D41): rain, snow, leaves, feathers, smoke, dust and
//! splashes, made of the real cut pictures (D39). Each drop or flake is a
//! cast member with plain keys, so the game needs nothing new. `bent
//! scene effect` and the Effects window of the app both use `add`.
//!
//! The members of one effect are `<effect>-<number>-<number>`, such as
//! `snow-1-07`. `remove` takes them all out. The same seed gives the same
//! effect.

use crate::format::{self, CameraKey};
use crate::library::rest_box;
use bentfables::camera::{Camera, MIDDLE};
use serde_json::{Map, Value, json};
use std::f32::consts::TAU;
use std::path::Path;

/// One effect: its word for the command, its name on the button, what it
/// does, and whether it is at one place.
pub struct Kind {
    pub word: &'static str,
    pub name: &'static str,
    pub tip: &'static str,
    /// It happens at a point. The others fill the picture.
    pub place: bool,
    /// It goes on from one time to another. The others happen once.
    pub lasts: bool,
}

const fn kind(
    word: &'static str,
    name: &'static str,
    tip: &'static str,
    place: bool,
    lasts: bool,
) -> Kind {
    Kind {
        word,
        name,
        tip,
        place,
        lasts,
    }
}

pub const EFFECTS: [Kind; 7] = [
    kind(
        "rain",
        "Rain",
        "Fast drops over the whole picture",
        false,
        true,
    ),
    kind(
        "snow",
        "Snow",
        "Slow flakes over the whole picture",
        false,
        true,
    ),
    kind(
        "leaves",
        "Leaves",
        "Leaves that swing as they fall",
        false,
        true,
    ),
    kind(
        "feathers",
        "Feathers",
        "Feathers that float down",
        false,
        true,
    ),
    kind(
        "smoke",
        "Smoke",
        "Clouds that rise from one place",
        true,
        true,
    ),
    kind(
        "dust",
        "Dust",
        "One puff to both sides, for a landing",
        true,
        false,
    ),
    kind(
        "splash",
        "Splash",
        "One splash of water, with drops",
        true,
        false,
    ),
];

/// What to add.
#[derive(Debug, Clone, PartialEq)]
pub struct Do {
    pub word: String,
    pub from: f32,
    /// The end of an effect that lasts.
    pub until: f32,
    /// 1 is normal.
    pub amount: f32,
    pub size: f32,
    /// The place on the stage, for an effect at one place.
    pub at: [f32; 2],
    pub seed: u32,
}

/// The effect that a cast member belongs to: `snow-1` of `snow-1-07`.
pub fn effect_of(member: &str) -> Option<&str> {
    let (label, n) = member.rsplit_once('-')?;
    let (word, k) = label.rsplit_once('-')?;
    let number = |s: &str| !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit());
    (number(n) && number(k) && EFFECTS.iter().any(|e| e.word == word)).then_some(label)
}

fn name_of(m: &Value) -> &str {
    m.get("name").and_then(Value::as_str).unwrap_or("")
}

/// The effects of a scene, in the order of its cast.
pub fn list(cast: &[Value]) -> Vec<String> {
    let mut out: Vec<String> = Vec::new();
    for l in cast.iter().filter_map(|m| effect_of(name_of(m))) {
        if !out.iter().any(|o| o == l) {
            out.push(l.to_string());
        }
    }
    out
}

/// Takes the effect `label` out, with its keys. Returns how many members
/// went.
pub fn remove(cast: &mut Vec<Value>, keys: &mut Vec<Value>, label: &str) -> Result<usize, String> {
    let n = cast.len();
    cast.retain(|m| effect_of(name_of(m)) != Some(label));
    if cast.len() == n {
        return Err(format!("no effect {label:?} in the scene"));
    }
    keys.retain(|k| {
        let who = k.get("who").and_then(Value::as_str).unwrap_or("");
        effect_of(who) != Some(label)
    });
    Ok(n - cast.len())
}

/// Numbers that look random and are the same for the same seed.
struct Dice(u64);

impl Dice {
    /// From 0 to 1.
    fn roll(&mut self) -> f32 {
        // SplitMix64.
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        ((z ^ (z >> 31)) >> 40) as f32 / (1u64 << 24) as f32
    }
    fn between(&mut self, a: f32, b: f32) -> f32 {
        a + (b - a) * self.roll()
    }
}

/// The scene that gets the effect.
pub struct Target<'a> {
    pub root: &'a Path,
    pub scene: &'a Path,
    pub cast: &'a mut Vec<Value>,
    pub keys: &'a mut Vec<Value>,
    pub camera: &'a [CameraKey],
    pub length: f32,
    pub fps: f32,
}

/// One pose of a piece: time, place on the stage, scale and turn.
struct Pose {
    t: f32,
    at: [f32; 2],
    scale: [f32; 2],
    turn: f32,
    /// It jumps here, and does not travel.
    jump: bool,
}

/// One drop, flake or cloud.
struct Piece {
    rig: String,
    /// Its height on the stage at scale 1.
    height: f32,
    depth: f32,
    /// In front of the figures, or behind them.
    front: bool,
    /// It stands on its foot. The others turn on their middle.
    foot: bool,
    poses: Vec<Pose>,
    /// It shows only from and to these times.
    shows: Option<(f32, f32)>,
}

const SNOW: [&str; 4] = ["snowflake-1", "snowflake-3", "snowflake-5", "snowflake-6"];
const LEAVES: [&str; 6] = [
    "leaves-maple/props/m1",
    "leaves-maple/props/m2",
    "leaves-scarlet-oak/props/o1",
    "leaves-sweetgum/props/g1",
    "leaves-birch/props/b2",
    "leaves-tulip-poplar/props/t1",
];

/// The rig file of `name` in `assets/`: a figure, or a path in it.
fn rig(name: &str) -> String {
    match name.contains('/') {
        true => format!("assets/{name}.rig.json"),
        false => format!("assets/{name}/{name}.rig.json"),
    }
}

/// The part of the stage that the camera ever shows at `depth`: left,
/// top, right, bottom.
fn seen(cam: &Camera, depth: f32, from: f32, until: f32) -> [f32; 4] {
    let mut out = [f32::MAX, f32::MAX, f32::MIN, f32::MIN];
    for i in 0..=60 {
        let t = from + (until - from) * i as f32 / 60.0;
        let (at, _) = cam.at(t);
        let z = cam.scale(t, depth);
        for a in 0..2 {
            let mid = MIDDLE[a] + (at[a] - MIDDLE[a]) * depth;
            out[a] = out[a].min(mid - MIDDLE[a] / z);
            out[a + 2] = out[a + 2].max(mid + MIDDLE[a] / z);
        }
    }
    out
}

/// Pieces that fall over the whole picture, again and again.
fn falling(d: &Do, cam: &Camera, length: f32, dice: &mut Dice) -> Vec<Piece> {
    // Pieces, the seconds of one fall, the height of a piece, how far it
    // swings and turns, and the side that the wind blows it to.
    let (count, fall, size, swing, spin, wind) = match d.word.as_str() {
        "rain" => (48.0, 0.6, 130.0, 0.0, 0.0, -0.16),
        "snow" => (40.0, 6.0, 75.0, 90.0, 60.0, 0.05),
        "leaves" => (16.0, 5.0, 170.0, 220.0, 50.0, 0.12),
        _ => (12.0, 7.0, 240.0, 260.0, 35.0, 0.06),
    };
    // Far, middle and near: the size, the speed and the depth.
    const LAYERS: [(f32, f32); 3] = [(0.6, 0.7), (1.0, 1.0), (1.6, 1.2)];
    let mut out = Vec::new();
    for (l, &(big, depth)) in LAYERS.iter().enumerate() {
        let [x0, y0, x1, y1] = seen(cam, depth, d.from, d.until);
        let area = (x1 - x0) * (y1 - y0) / (2880.0 * 2160.0);
        // A camera that goes far away does not get thousands of drops.
        let n = (count / 3.0 * d.amount * area.min(3.0)).round().max(1.0) as usize;
        let h = size * d.size * big;
        let (top, bottom) = (y0 - h, y1 + h);
        let period = fall * (bottom - top) / 2160.0 / big.sqrt();
        for i in 0..n {
            let picture = match d.word.as_str() {
                "rain" => "rain-drop",
                "snow" => SNOW[(i + l) % SNOW.len()],
                "leaves" => LEAVES[(i * 2 + l) % LEAVES.len()],
                _ => ["feather", "feather-owl"][(i + l) % 2],
            };
            let slant = -f32::atan(wind).to_degrees();
            let speed = dice.between(0.85, 1.2);
            let period = period / speed;
            // At the start of the scene it falls already. Later, the first
            // pieces come in from above.
            let mut t0 = match d.from <= 0.0 {
                true => -period * (i as f32 + dice.roll()) / n as f32,
                false => d.from + period * (i as f32 + dice.roll()) / n as f32,
            };
            let mut poses = Vec::new();
            while t0 < d.until {
                let x = dice.between(x0, x1) - wind * (bottom - top) / 2.0;
                let phase = dice.roll();
                let way = if dice.roll() < 0.5 { -1.0 } else { 1.0 };
                let steps = if swing > 0.0 { 8 } else { 1 };
                let pose = |a: f32| {
                    let s = (TAU * (a * 1.5 + phase)).sin();
                    [
                        x + wind * (bottom - top) * a + swing * d.size * s * way,
                        top + (bottom - top) * a,
                        if swing > 0.0 {
                            spin * s * way + 360.0 * phase
                        } else {
                            slant
                        },
                    ]
                };
                for k in 0..=steps {
                    let a = k as f32 / steps as f32;
                    let t = t0 + period * a;
                    let next = t0 + period * (k + 1) as f32 / steps as f32;
                    if (t < 0.0 && (next <= 0.0 || k == steps)) || t > length + period {
                        continue;
                    }
                    // It is on its way when the scene starts.
                    let a = if t < 0.0 { -t0 / period } else { a };
                    let [px, py, turn] = pose(a);
                    poses.push(Pose {
                        t: t.max(0.0),
                        at: [px, py],
                        scale: [1.0, 1.0],
                        turn,
                        jump: k == 0 || t < 0.0,
                    });
                }
                t0 += period;
            }
            if poses.is_empty() {
                continue;
            }
            out.push(Piece {
                rig: rig(picture),
                height: h * dice.between(0.85, 1.15),
                depth,
                front: l > 0,
                foot: false,
                poses,
                shows: None,
            });
        }
    }
    out
}

/// A thing that is thrown from `at`: its poses until it is gone.
fn thrown(at: [f32; 2], v: [f32; 2], t: f32, life: f32, turn: f32) -> Vec<Pose> {
    const G: f32 = 4200.0;
    (0..=6)
        .map(|k| {
            let u = life * k as f32 / 6.0;
            Pose {
                t: t + u,
                at: [at[0] + v[0] * u, at[1] + v[1] * u + G / 2.0 * u * u],
                scale: [1.0, 1.0],
                turn: turn * u,
                jump: k == 0,
            }
        })
        .collect()
}

/// Pieces at one place.
fn placed(d: &Do, dice: &mut Dice) -> Vec<Piece> {
    let s = d.size;
    let pose = |t: f32, at: [f32; 2], x: f32, y: f32, turn: f32, jump: bool| Pose {
        t,
        at,
        scale: [x, y],
        turn,
        jump,
    };
    let mut out = Vec::new();
    match d.word.as_str() {
        "smoke" => {
            let every = 0.4 / d.amount.max(0.1);
            let mut t = d.from;
            while t < d.until {
                let life = dice.between(2.2, 3.0);
                let side = dice.between(-1.0, 1.0);
                let turn = dice.between(-25.0, 25.0);
                let up = dice.between(700.0, 950.0) * s;
                let mut poses = Vec::new();
                for (a, big) in [
                    (0.0f32, 0.12),
                    (0.25, 0.5),
                    (0.6, 0.9),
                    (0.85, 1.0),
                    (1.0, 0.03),
                ] {
                    let x = d.at[0] + side * 170.0 * s * a;
                    let y = d.at[1] - up * a;
                    poses.push(pose(t + life * a, [x, y], big, big, turn * a, a == 0.0));
                }
                out.push(Piece {
                    rig: rig(["photo-smoke-billow", "puff-ink"][usize::from(dice.roll() < 0.3)]),
                    height: 430.0 * s,
                    depth: 1.0,
                    front: true,
                    foot: false,
                    shows: Some((t, t + life)),
                    poses,
                });
                t += every;
            }
        }
        "dust" => {
            let n = (4.0 * d.amount).round().clamp(2.0, 16.0) as i32;
            for i in 0..n {
                let way = if i % 2 == 0 { -1.0 } else { 1.0 };
                let far = dice.between(180.0, 460.0) * s * way;
                let up = dice.between(0.0, 60.0) * s;
                let life = dice.between(0.6, 0.9);
                let mut poses = Vec::new();
                for (a, go, big) in [
                    (0.0f32, 0.0, 0.3),
                    (0.3, 0.6, 0.9),
                    (0.7, 0.9, 1.1),
                    (1.0, 1.0, 0.05),
                ] {
                    let at = [d.at[0] + far * go, d.at[1] - up * go];
                    poses.push(pose(d.from + life * a, at, big * way, big, 0.0, a == 0.0));
                }
                out.push(Piece {
                    rig: rig("photo-smoke-low"),
                    height: 130.0 * s,
                    depth: 1.0,
                    front: true,
                    foot: true,
                    shows: Some((d.from, d.from + life)),
                    poses,
                });
            }
        }
        _ => {
            let t = d.from;
            out.push(Piece {
                rig: rig("splash-crown"),
                height: 380.0 * s,
                depth: 1.0,
                front: true,
                foot: true,
                shows: Some((t, t + 0.6)),
                poses: vec![
                    pose(t, d.at, 0.5, 0.05, 0.0, true),
                    pose(t + 0.12, d.at, 0.9, 1.05, 0.0, false),
                    pose(t + 0.25, d.at, 1.05, 1.0, 0.0, false),
                    pose(t + 0.6, d.at, 1.4, 0.05, 0.0, false),
                ],
            });
            for i in 0..(9.0 * d.amount).round().clamp(1.0, 60.0) as i32 {
                let way = if i % 2 == 0 { -1.0 } else { 1.0 };
                let v = [
                    dice.between(80.0, 620.0) * s * way,
                    -dice.between(900.0, 1900.0) * s.sqrt(),
                ];
                // Until it is back at the water.
                let life = -2.0 * v[1] / 4200.0;
                let from = [d.at[0] + way * dice.between(0.0, 150.0) * s, d.at[1]];
                out.push(Piece {
                    rig: rig("rain-drop"),
                    height: dice.between(50.0, 110.0) * s,
                    depth: 1.0,
                    front: true,
                    foot: false,
                    shows: Some((t + 0.05, t + 0.05 + life)),
                    poses: thrown(from, v, t + 0.05, life, dice.between(-160.0, 160.0)),
                });
            }
        }
    }
    out
}

/// The poses with their times on drawings, each on another one. A piece
/// lands one drawing before it jumps back, so that both have a key.
fn on_drawings(poses: &[Pose], fps: f32) -> Vec<(f32, &Pose)> {
    let mut out: Vec<(i32, &Pose)> = Vec::new();
    for q in poses {
        let d = (q.t * fps).round() as i32;
        if let Some(&(before, o)) = out.last().filter(|o| o.0 >= d) {
            if !q.jump {
                continue;
            }
            out.pop();
            // No free drawing: only the jump stays.
            if before > 0 && out.last().is_none_or(|o| o.0 < before - 1) {
                out.push((before - 1, o));
            }
        }
        out.push((d, q));
    }
    out.into_iter().map(|(d, q)| (d as f32 / fps, q)).collect()
}

fn round(v: f32, k: f64) -> f64 {
    (f64::from(v) * k).round() / k
}

/// Adds effect `d` to the scene. Returns its name, such as `rain-1`.
pub fn add(s: Target, d: &Do) -> Result<String, String> {
    let Some(kind) = EFFECTS.iter().find(|e| e.word == d.word) else {
        let words: Vec<&str> = EFFECTS.iter().map(|e| e.word).collect();
        return Err(format!("no effect {:?}: give {}", d.word, words.join(", ")));
    };
    if !(0.0..s.length).contains(&d.from) || (kind.lasts && d.until <= d.from) {
        return Err("the times of the effect are not in the scene".into());
    }
    let mut d = d.clone();
    d.until = d.until.min(s.length);
    d.amount = d.amount.clamp(0.1, 6.0);
    d.size = d.size.clamp(0.1, 6.0);
    let mut dice = Dice(u64::from(d.seed).wrapping_mul(7919) + d.word.len() as u64);
    let pieces = match kind.place {
        true => placed(&d, &mut dice),
        false => falling(&d, &Camera::new(s.camera), s.length, &mut dice),
    };
    let label = (1..)
        .map(|k| format!("{}-{k}", d.word))
        .find(|l| s.cast.iter().all(|m| effect_of(name_of(m)) != Some(l)))
        .expect("a free number");
    let z = |m: &Value| m.get("z").and_then(Value::as_i64).unwrap_or(0);
    let front = s.cast.iter().map(z).max().unwrap_or(0) + 1;
    // Just before the background, behind the figures.
    let back = s.cast.iter().map(z).filter(|z| *z < 0).max().unwrap_or(-1);
    let dir = s.scene.parent().unwrap_or(Path::new("."));
    let last = (s.length * s.fps - 1.0).max(0.0) / s.fps;
    for (i, p) in pieces.iter().enumerate() {
        let file = s.root.join(&p.rig);
        let r = format::load_rig(&file)?;
        let b = rest_box(&file, &r).ok_or(format!("{} has no picture", p.rig))?;
        let pin = [
            (b[0] + b[2]) / 2.0,
            if p.foot { b[3] } else { (b[1] + b[3]) / 2.0 },
        ];
        let scale = p.height / (b[3] - b[1]).max(1.0);
        let name = format!("{label}-{:02}", i + 1);
        let first = &p.poses[0];
        s.cast.push(json!({
            "name": name,
            "rig": crate::puppet::relative(dir, &file),
            "at": [round(first.at[0], 10.0), round(first.at[1], 10.0)],
            "scale": match p.rig.contains("rain-drop") {
                // A drop that falls looks thin and long.
                true => json!([round(scale * 0.45, 10000.0), round(scale * 1.25, 10000.0)]),
                false => json!(round(scale, 10000.0)),
            },
            "z": if p.front { front } else { back },
            "pin": [round(pin[0], 10.0), round(pin[1], 10.0)],
            "depth": round(p.depth, 100.0),
        }));
        let still = |f: fn(&Pose) -> [f32; 2]| p.poses.iter().all(|q| f(q) == f(first));
        let scales = !still(|q| q.scale) || first.scale != [1.0, 1.0];
        let turns = p.poses.iter().any(|q| q.turn != 0.0);
        let key = |t: f32| {
            let mut k = Map::new();
            // Not after its drawing, so that a jump shows at once.
            k.insert("t".into(), json!((f64::from(t) * 1000.0).floor() / 1000.0));
            k.insert("who".into(), json!(name));
            k
        };
        let mut old: Option<&Pose> = None;
        for (t, q) in on_drawings(&p.poses, s.fps) {
            if t > last {
                // The keys end with the scene: this pose, on the way.
                if let Some(o) = old.filter(|o| (o.t * s.fps).round() / s.fps < last && !q.jump) {
                    let a = (last - o.t) / (q.t - o.t);
                    let mix = |a0: f32, a1: f32| a0 + (a1 - a0) * a;
                    let mut k = key(last);
                    let at = [mix(o.at[0], q.at[0]), mix(o.at[1], q.at[1])];
                    let go = [at[0] - first.at[0], at[1] - first.at[1]];
                    k.insert(
                        "move".into(),
                        json!([round(go[0], 10.0), round(go[1], 10.0)]),
                    );
                    k.insert("ease".into(), json!("linear"));
                    k.insert("take".into(), json!(label));
                    s.keys.push(Value::Object(k));
                }
                break;
            }
            let mut k = key(t);
            let go = [q.at[0] - first.at[0], q.at[1] - first.at[1]];
            k.insert(
                "move".into(),
                json!([round(go[0], 10.0), round(go[1], 10.0)]),
            );
            if scales {
                let v = [round(q.scale[0], 1000.0), round(q.scale[1], 1000.0)];
                k.insert("scale".into(), json!(v));
            }
            if turns {
                k.insert("turn".into(), json!(round(q.turn, 10.0)));
            }
            k.insert("ease".into(), json!(if q.jump { "step" } else { "linear" }));
            k.insert("take".into(), json!(label));
            s.keys.push(Value::Object(k));
            old = Some(q);
        }
        if let Some((a, b)) = p.shows {
            let part = &r.parts[0].name;
            for (t, on) in [(0.0, false), (a, true), (b, false)] {
                let t = (t * s.fps).round() / s.fps;
                if t > last || (t == 0.0 && !on && a <= 0.0) {
                    continue;
                }
                let mut k = key(t);
                k.insert("part".into(), json!(part));
                k.insert("show".into(), json!(on));
                k.insert("take".into(), json!(label));
                s.keys.push(Value::Object(k));
            }
        }
    }
    Ok(label)
}

#[cfg(test)]
mod tests {
    use super::*;
    use bentfables::stage::Stage;

    fn a(word: &str, from: f32) -> Do {
        Do {
            word: word.into(),
            from,
            until: 6.0,
            amount: 1.0,
            size: 1.0,
            at: [1400.0, 1500.0],
            seed: 3,
        }
    }

    fn make(d: &Do, camera: &[CameraKey]) -> (Vec<Value>, Vec<Value>) {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let mut cast = vec![
            json!({"name": "background", "rig": "x", "z": -50}),
            json!({"name": "owl", "rig": "x", "z": 4}),
        ];
        let mut keys = vec![json!({"t": 1.0, "who": "owl", "turn": 3})];
        let label = add(
            Target {
                root,
                scene: &root.join("scenes/zz.scene.json"),
                cast: &mut cast,
                keys: &mut keys,
                camera,
                length: 6.0,
                fps: 30.0,
            },
            d,
        )
        .unwrap();
        assert_eq!(label, format!("{}-1", d.word));
        (cast, keys)
    }

    #[test]
    fn each_effect_reads_ends_with_the_scene_and_goes_away_whole() {
        for e in &EFFECTS {
            let (mut cast, mut keys) = make(&a(e.word, 1.0), &[]);
            assert_eq!(
                make(&a(e.word, 1.0), &[]),
                (cast.clone(), keys.clone()),
                "the same seed"
            );
            assert!(
                cast.len() > 5 && cast.len() < 80,
                "{}: {}",
                e.word,
                cast.len()
            );
            assert!(keys.len() < 1500, "{}: {}", e.word, keys.len());
            for k in &keys {
                let k: format::Key = serde_json::from_value(k.clone()).unwrap();
                assert!((0.0..=6.0).contains(&k.t));
            }
            assert_eq!(list(&cast), [format!("{}-1", e.word)]);
            remove(&mut cast, &mut keys, &format!("{}-1", e.word)).unwrap();
            assert_eq!((cast.len(), keys.len()), (2, 1));
        }
        assert!(effect_of("snow-bunting-2").is_none());
    }

    /// `bent scene check` refuses two keys of one channel at one time.
    #[test]
    fn no_two_keys_of_a_piece_have_the_same_time() {
        for e in &EFFECTS {
            for (from, seed) in [(0.0, 1), (0.0, 2), (1.0, 3), (2.5, 4)] {
                let d = Do {
                    seed,
                    ..a(e.word, from)
                };
                let mut seen = std::collections::HashSet::new();
                for k in make(&d, &[]).1 {
                    for c in ["move", "scale", "turn", "show"] {
                        if k.get(c).is_some() {
                            let ms = (k["t"].as_f64().unwrap() * 1000.0).round() as i64;
                            let slot = (k["who"].to_string(), c, ms);
                            assert!(seen.insert(slot), "{} from {from}: {c} of {k}", e.word);
                        }
                    }
                }
            }
        }
    }

    /// Some pieces are in the frame in each second, also when the camera
    /// is close and looks at a corner, and none hangs still in it.
    #[test]
    fn it_falls_all_the_time_where_the_camera_looks() {
        let dir = std::env::temp_dir().join(format!("bent-effects-{}", std::process::id()));
        std::fs::create_dir_all(dir.join("scenes")).unwrap();
        let repo = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets");
        std::os::unix::fs::symlink(repo, dir.join("assets")).unwrap();
        let cam = json!([{"t": 0.0, "at": [2300, 1700], "zoom": 2.0}]);
        let camera: Vec<CameraKey> = serde_json::from_value(cam.clone()).unwrap();
        for word in ["rain", "snow", "leaves", "feathers"] {
            let (cast, keys) = make(&a(word, 0.0), &camera);
            let pieces: Vec<Value> = cast.into_iter().skip(2).collect();
            let v = json!({"format": "bentfables-scene 1", "length": 6.0, "drawn_fps": 30,
                "camera": cam, "cast": pieces, "keys": keys[1..]});
            let path = dir.join("scenes/s.scene.json");
            std::fs::write(&path, v.to_string()).unwrap();
            let stage = Stage::load(&path).unwrap();
            for i in 0..12 {
                let t = i as f32 / 2.0;
                let on = stage.cast.iter().filter(|m| {
                    m.bounds(t)
                        .is_some_and(|b| b[2] > 0.0 && b[0] < 2880.0 && b[3] > 0.0 && b[1] < 2160.0)
                });
                assert!(on.count() >= 2, "{word} at {t}");
            }
        }
        std::fs::remove_dir_all(dir).unwrap();
    }
}
