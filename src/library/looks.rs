//! Places where a scene breaks the lines of `assets/uses.txt` (B-041,
//! D36): it shows the edge of a cut figure, drives a vehicle across a
//! road that goes away from us, brings a figure toward us that is not
//! drawn from the front, puts feet above the land or a boat above the
//! water, or moves a figure backwards. These are places to look at, not
//! errors: `bent scene check` prints them as `look:`.
//!
//! The box of a figure is its rest pose with the move and the scale keys
//! of the whole figure. What the viewer sees goes through the camera. How
//! a figure moves is its own keys.

use super::{Library, read_uses};
use crate::format::{self, Member, Pair, Rig};
use bentfables::camera::Camera;
use std::path::Path;

const W: f32 = 2880.0;
const EDGE: &str = "its cut edge shows";
const BOTTOM: f32 = 2160.0;
/// Left, top, right, bottom.
type Box4 = [f32; 4];

/// A figure at the time of one of its own keys.
struct Place {
    t: f32,
    /// On the stage, without the camera.
    stage: Box4,
    /// In the frame.
    frame: Box4,
    scale: f32,
}

/// The width and the height of a PNG file, from its first bytes.
fn png_size(path: &Path) -> Option<[f32; 2]> {
    use std::io::Read;
    let mut b = [0u8; 24];
    std::fs::File::open(path).ok()?.read_exact(&mut b).ok()?;
    let n = |i: usize| u32::from_be_bytes([b[i], b[i + 1], b[i + 2], b[i + 3]]) as f32;
    Some([n(16), n(20)])
}

/// The box of a rig in its rest pose, in the figure's pixels.
pub fn rest_box(path: &Path, rig: &Rig) -> Option<Box4> {
    let mut out: Option<Box4> = None;
    // Where the picture of a part starts. A parent can come later in the
    // file. A circle of parents ends after as many steps as there are parts.
    let corner = |p: &format::Part| {
        let mut c = [0.0, 0.0];
        let mut now = Some(p);
        for _ in 0..=rig.parts.len() {
            let Some(q) = now else { break };
            c = [c[0] + q.at[0] - q.pin[0], c[1] + q.at[1] - q.pin[1]];
            let up = q.parent.as_ref();
            now = up.and_then(|u| rig.parts.iter().find(|r| r.name == *u));
        }
        c
    };
    for p in &rig.parts {
        let c = corner(p);
        let (lo, hi) = match (&p.file, &p.shape) {
            (Some(f), _) => ([0.0; 2], png_size(&format::beside(path, f))?),
            (_, Some(format::Shape::Polygon { points })) => {
                let of = |i: usize, f: fn(f32, f32) -> f32, s: f32| {
                    points.iter().map(|q| q[i]).fold(s, f)
                };
                let (a, b) = (f32::INFINITY, f32::NEG_INFINITY);
                (
                    [of(0, f32::min, a), of(1, f32::min, a)],
                    [of(0, f32::max, b), of(1, f32::max, b)],
                )
            }
            (_, Some(format::Shape::Rect { size } | format::Shape::Ellipse { size })) => {
                ([0.0; 2], *size)
            }
            _ => continue,
        };
        if p.hidden {
            continue;
        }
        let b = [c[0] + lo[0], c[1] + lo[1], c[0] + hi[0], c[1] + hi[1]];
        out = Some(match out {
            None => b,
            Some(o) => [
                o[0].min(b[0]),
                o[1].min(b[1]),
                o[2].max(b[2]),
                o[3].max(b[3]),
            ],
        });
    }
    out
}

/// A box of the stage in the frame.
fn in_frame(cam: &Camera, t: f32, depth: f32, b: Box4) -> Box4 {
    let v = cam.view(t, depth);
    [
        v.sx * b[0] + v.tx,
        v.sy * b[1] + v.ty,
        v.sx * b[2] + v.tx,
        v.sy * b[3] + v.ty,
    ]
}

/// The places of a member, at each key that moves or scales all of it.
fn places(m: &Member, keys: &[format::Key], b: Box4, cam: &Camera) -> Vec<Place> {
    let mut own: Vec<&format::Key> = keys
        .iter()
        .filter(|k| k.who == m.name && k.part.is_none())
        .filter(|k| k.move_.is_some() || k.scale.is_some())
        .collect();
    own.sort_by(|a, b| a.t.total_cmp(&b.t));
    let base = m.scale.unwrap_or(Pair::One(1.0)).xy();
    let (mut mv, mut s) = ([0.0, 0.0], base);
    let mut at = |t: f32, k: Option<&format::Key>| {
        if let Some(v) = k.and_then(|k| k.move_) {
            mv = v;
        }
        if let Some(v) = k.and_then(|k| k.scale) {
            let v = v.xy();
            s = [base[0] * v[0], base[1] * v[1]];
        }
        let x = |v: f32| m.at[0] + mv[0] + s[0] * (v - m.pin[0]);
        let y = |v: f32| m.at[1] + mv[1] + s[1] * (v - m.pin[1]);
        let stage = [x(b[0]).min(x(b[2])), y(b[1]), x(b[0]).max(x(b[2])), y(b[3])];
        Place {
            t,
            stage,
            frame: in_frame(cam, t, m.depth, stage),
            scale: s[0],
        }
    };
    if own.is_empty() {
        return vec![at(0.0, None)];
    }
    own.into_iter().map(|k| at(k.t, Some(k))).collect()
}

struct Figure<'a> {
    m: &'a Member,
    line: Option<&'a super::Use>,
    order: (i32, usize),
    way: Vec<Place>,
}

/// A place to look at.
pub struct Look {
    pub t: f32,
    pub who: String,
    pub text: String,
    /// It is a cut edge that shows: the viewer sees it for sure.
    pub edge: bool,
}

/// The places to look at in the scene file at `path`.
pub fn looks(path: &Path) -> Result<Vec<Look>, String> {
    looks_of(path, &format::load_scene(path)?)
}

/// The same for a scene that is not saved yet. A scene outside a repo
/// with an `assets/uses.txt` has none.
pub fn looks_of(path: &Path, scene: &format::Scene) -> Result<Vec<Look>, String> {
    let root = crate::app::root();
    let Ok(text) = std::fs::read_to_string(root.join("assets/uses.txt")) else {
        return Ok(Vec::new());
    };
    let lib = Library {
        entries: Vec::new(),
        lines: read_uses(&text)?,
    };
    let cam = Camera::new(&scene.camera);
    let mut ground: Option<(&super::Ground, &Member)> = None;
    let mut cast = Vec::new();
    for (i, m) in scene.cast.iter().enumerate() {
        let file = format::beside(path, &m.rig);
        let line = lib.line(&file);
        if let Some(g) = line.and_then(|u| u.ground.as_ref()) {
            ground = Some((g, m));
            continue;
        }
        // The place of one that sits on another is in that one's pixels.
        if m.on.is_some() {
            continue;
        }
        let Some(b) = format::load_rig(&file)
            .ok()
            .and_then(|r| rest_box(&file, &r))
        else {
            continue;
        };
        cast.push(Figure {
            m,
            line,
            order: (m.z, i),
            way: places(m, &scene.keys, b, &cam),
        });
    }
    let mut out = Vec::new();
    for f in &cast {
        // Cameras of the old form are in the keys of each figure, so its
        // keys say nothing about how it moves.
        let old_camera = scene
            .keys
            .iter()
            .any(|k| k.who == f.m.name && k.take.as_deref() == Some("camera"));
        if let (Some(u), false) = (f.line, old_camera) {
            look_at(f, u, &cast, ground, &cam, &mut out);
        }
    }
    Ok(out)
}

fn look_at(
    f: &Figure,
    u: &super::Use,
    cast: &[Figure],
    ground: Option<(&super::Ground, &Member)>,
    cam: &Camera,
    out: &mut Vec<Look>,
) {
    let kind = u.kind.as_str();
    let mut say = |t: f32, text: String| {
        out.push(Look {
            t,
            who: f.m.name.clone(),
            edge: text.starts_with(EDGE),
            text,
        })
    };
    let on = |b: &Box4| b[2] > 0.0 && b[0] < W && b[3] > 0.0 && b[1] < BOTTOM;
    let seen: Vec<&Place> = f.way.iter().filter(|p| on(&p.frame)).collect();
    if kind == "cut" {
        // The edge is below the frame, or behind something nearer.
        let open = seen.iter().find(|p| {
            let b = &p.frame;
            let covers =
                |c: &Box4| c[0] <= b[0] && c[2] >= b[2] && c[1] < b[3] && b[3] <= c[3] + 5.0;
            let behind = cast
                .iter()
                .any(|o| o.order > f.order && o.way.iter().any(|q| covers(&q.frame)));
            b[3] < BOTTOM && !behind
        });
        if let Some(p) = open {
            say(p.t, format!("{EDGE} at y {:.0}", p.frame[3]));
        }
    }
    let (Some(first), Some(last)) = (f.way.first(), f.way.last()) else {
        return;
    };
    if let Some((g, bg)) = ground {
        let run = last.stage[0] - first.stage[0];
        if kind == "wheels" && g.lane != "across" && run.abs() > 600.0 {
            let has = match g.lane.as_str() {
                "none" => "no lane",
                _ => "a road that goes away from us",
            };
            say(
                first.t,
                format!("it drives across, but this background has {has}"),
            );
        }
        let (line, word) = match kind {
            "ground" | "wheels" | "plant" => (g.land, "land"),
            "float" => (g.water, "water"),
            _ => (None, ""),
        };
        if let Some(y) = line {
            let s = bg.scale.unwrap_or(Pair::One(1.0)).xy()[1];
            let y = bg.at[1] + s * (y - bg.pin[1]);
            let above = |p: &Place| {
                let edge = in_frame(cam, p.t, bg.depth, [0.0, 0.0, 0.0, y])[3];
                p.frame[3] < edge - 60.0
            };
            if let Some(p) = seen.first()
                && seen.iter().all(|p| above(p))
            {
                say(p.t, format!("it is above the {word}"));
            }
        }
        if matches!(kind, "float" | "water") && g.water.is_none() {
            say(first.t, "this background has no water".into());
        }
    }
    let sizes = f.way.iter().map(|p| p.scale.abs());
    let (lo, hi) = sizes.fold((f32::INFINITY, 0.0f32), |(a, b), s| (a.min(s), b.max(s)));
    if !u.faces.is_empty() && u.faces != "front" && hi > 1.5 * lo {
        let faces = &u.faces;
        say(
            first.t,
            format!("it comes toward us or goes away, but it is drawn facing {faces}"),
        );
    }
    let side = u.faces.trim_start_matches("front-");
    if matches!(side, "left" | "right")
        && matches!(kind, "ground" | "wheels" | "air" | "water" | "float")
    {
        // How far it goes against the side that it faces now.
        let (mut left, mut right) = (0.0f32, 0.0f32);
        for w in f.way.windows(2) {
            let d = w[1].stage[0] - w[0].stage[0];
            let faces_left = (side == "left") == (w[1].scale > 0.0);
            if d > 0.0 && faces_left {
                right += d;
            } else if d < 0.0 && !faces_left {
                left -= d;
            }
        }
        if left > 500.0 || right > 500.0 {
            say(first.t, "it moves backwards".into());
        }
    }
}
