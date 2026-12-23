//! Figures that belong together (B-048): one sits on a part of another
//! (`on`), one shows only through an opening (`inside`), and one changes
//! into another at a time (`change`). `bent scene cast on|inside` and
//! `bent scene change`, and the Together window of the app, use these
//! functions. The fields are in `plan/format.md`.

use crate::moves;
use bentfables::stage::Stage;
use serde_json::{Map, Value, json};
use std::path::Path;
use tiny_skia::{Point, Transform};

fn round(v: f32, k: f64) -> f64 {
    (f64::from(v) * k).round() / k
}

fn map(tr: Transform, p: [f32; 2]) -> [f32; 2] {
    let mut q = [Point::from_xy(p[0], p[1])];
    tr.map_points(&mut q);
    [q[0].x, q[0].y]
}

fn entry<'a>(cast: &'a mut [Value], who: &str) -> Result<&'a mut Map<String, Value>, String> {
    cast.iter_mut()
        .find(|m| m.get("name").and_then(Value::as_str) == Some(who))
        .and_then(Value::as_object_mut)
        .ok_or(format!("no cast member {who:?}"))
}

fn index(stage: &Stage, who: &str) -> Result<usize, String> {
    stage.member(who).ok_or(format!("no cast member {who:?}"))
}

/// Puts member `who` on the part `host` (`man/head`), or takes it off
/// (none). It looks the same at time `t` as before, and from then on it
/// moves with the part.
pub fn put_on(
    stage: &Stage,
    cast: &mut [Value],
    keys: &mut [Value],
    who: &str,
    host: Option<&str>,
    t: f32,
) -> Result<(), String> {
    let mi = index(stage, who)?;
    let new = match host {
        Some(h) => {
            let (man, part) = h
                .split_once('/')
                .ok_or("give a figure and a part: man/head")?;
            let hi = index(stage, man)?;
            let pi = stage.cast[hi]
                .part(part)
                .ok_or(format!("{man} has no part {part:?}"))?;
            // Up from the host: it must not sit on `who`.
            let mut up = Some(hi);
            while let Some(i) = up {
                if i == mi {
                    return Err(format!("{man} sits on {who} already"));
                }
                let on = stage.cast[i].on.as_ref();
                up = on.and_then(|(w, _)| stage.member(w));
            }
            stage.part_space(hi, pi, t)
        }
        None => {
            let m = &stage.cast[mi];
            if m.on.is_none() {
                return Err(format!("{who} is not on another figure"));
            }
            m.cam.view(t, m.depth)
        }
    };
    let back = new.invert().ok_or("the part has no size at this time")?;
    // From the old space to the new one.
    let go = back.pre_concat(stage.space_of(mi, t));
    let m = &stage.cast[mi];
    let (_, mv, _) = m.ch.pose(t);
    let line = |v: [f32; 2]| [go.sx * v[0] + go.kx * v[1], go.ky * v[0] + go.sy * v[1]];
    // The place at `t`, with the move of the keys, stays the same.
    let place = map(go, [m.at[0] + mv[0], m.at[1] + mv[1]]);
    let moved = line(mv);
    // Its own turn and size in the new space.
    let own = go
        .pre_concat(Transform::from_rotate(m.turn))
        .pre_scale(m.scale[0], m.scale[1]);
    let x = (own.sx * own.sx + own.ky * own.ky).sqrt();
    let flip = m.scale[0].signum();
    let turn = (own.ky * flip).atan2(own.sx * flip).to_degrees();
    let y = (own.sx * own.sy - own.kx * own.ky) / (x * flip).max(-1e9);
    let e = entry(cast, who)?;
    e.insert(
        "at".into(),
        json!([
            round(place[0] - moved[0], 100.0),
            round(place[1] - moved[1], 100.0)
        ]),
    );
    e.insert("turn".into(), json!(round(turn, 100.0)));
    e.insert("scale".into(), json!([round(x * flip, 1e5), round(y, 1e5)]));
    match host {
        Some(h) => e.insert("on".into(), json!(h)),
        None => e.shift_remove("on"),
    };
    for k in keys.iter_mut() {
        let whole = k.get("who").and_then(Value::as_str) == Some(who) && k.get("part").is_none();
        let v = k
            .get("move")
            .and_then(|v| serde_json::from_value::<[f32; 2]>(v.clone()).ok());
        if let (true, Some(v)) = (whole, v) {
            let v = line(v);
            k["move"] = json!([round(v[0], 100.0), round(v[1], 100.0)]);
        }
    }
    Ok(())
}

/// Shows member `who` only inside the opening `points`, or everywhere
/// (none). The points are places in the frame at time `t`. The opening
/// belongs to member `of` and moves with it, or to the stage.
pub fn inside(
    stage: &Stage,
    cast: &mut [Value],
    who: &str,
    opening: Option<(&[[f32; 2]], Option<&str>)>,
    t: f32,
) -> Result<(), String> {
    let mi = index(stage, who)?;
    let Some((points, of)) = opening else {
        if entry(cast, who)?.shift_remove("inside").is_none() {
            return Err(format!("{who} has no opening"));
        }
        return Ok(());
    };
    if points.len() < 3 {
        return Err("an opening needs three points or more".into());
    }
    let space = match of {
        Some(o) if o == who => return Err("the opening must be of another figure".into()),
        Some(o) => stage.figure_space(index(stage, o)?, t),
        None => stage.space_of(mi, t),
    };
    let back = space
        .invert()
        .ok_or("the figure has no size at this time")?;
    let points: Vec<Value> = points
        .iter()
        .map(|p| {
            let q = map(back, *p);
            json!([round(q[0], 10.0), round(q[1], 10.0)])
        })
        .collect();
    let mut v = Map::new();
    if let Some(o) = of {
        v.insert("of".into(), json!(o));
    }
    v.insert("points".into(), json!(points));
    entry(cast, who)?.insert("inside".into(), Value::Object(v));
    Ok(())
}

/// The points of a box, or of an oval in it, from two corners.
pub fn shape(a: [f32; 2], b: [f32; 2], oval: bool) -> Vec<[f32; 2]> {
    if !oval {
        return vec![a, [b[0], a[1]], b, [a[0], b[1]]];
    }
    let mid = [(a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0];
    (0..32)
        .map(|i| {
            let (s, c) = (i as f32 / 32.0 * std::f32::consts::TAU).sin_cos();
            [
                mid[0] + (b[0] - a[0]) / 2.0 * c,
                mid[1] + (b[1] - a[1]) / 2.0 * s,
            ]
        })
        .collect()
}

/// The scene that a change is for.
pub struct Target<'a> {
    pub stage: &'a Stage,
    pub scene: &'a Path,
    pub cast: &'a mut Vec<Value>,
    pub keys: &'a mut Vec<Value>,
}

/// At time `t`, member or part `from` (`owl` or `man/head`) changes into
/// member `into`, with a squash that hides the change. `into` gets the
/// place and the height of what it replaces. For a part, it sits on the
/// part above it, so a new head moves with the body.
pub fn change(mut s: Target, from: &str, into: &str, t: f32) -> Result<(), String> {
    let fps = s.stage.drawn_fps as f32;
    let t = (t * fps).round() / fps;
    let last = s.stage.length - 1.0 / fps;
    if t < 0.25 || t > last - 0.35 {
        return Err("a change needs 0.25 s before it and 0.35 s after it".into());
    }
    let (who, part) = match from.split_once('/') {
        Some((w, p)) => (w, Some(p)),
        None => (from, None),
    };
    if who == into {
        return Err("a figure cannot change into itself".into());
    }
    let (a, b) = (index(s.stage, who)?, index(s.stage, into)?);
    let old = &s.stage.cast[a];
    let pi = match part {
        Some(p) => Some(old.part(p).ok_or(format!("{who} has no part {p:?}"))?),
        None => None,
    };
    let place = match pi {
        Some(p) => s.stage.part_bounds(a, p, t),
        None => s.stage.bounds(a, t),
    };
    let place = place.ok_or(format!("{from} does not show at {t:.2} s"))?;
    // The new one: as high as the old one, on the same foot.
    let m: crate::format::Member =
        serde_json::from_value(Value::Object(entry(s.cast, into)?.clone()))
            .map_err(|e| format!("{into}: {e}"))?;
    let file = crate::format::beside(s.scene, &m.rig);
    let rig = crate::format::load_rig(&file)?;
    let r = crate::library::rest_box(&file, &rig).ok_or(format!("{into} has no picture"))?;
    let z = old.z;
    let on = match pi {
        // The part above it, or the figure's own place.
        Some(p) => {
            let up = old.parts[p].parent.ok_or(format!(
                "{from} is not on another part: change the whole figure"
            ))?;
            Some(format!("{who}/{}", old.parts[up].name))
        }
        None => old.on.as_ref().map(|(w, p)| format!("{w}/{p}")),
    };
    if s.keys.iter().any(|k| {
        k.get("who").and_then(Value::as_str) == Some(into)
            && (k.get("move").is_some() || k.get("scale").is_some())
            && k.get("part").is_none()
    }) {
        return Err(format!(
            "{into} moves already: change into a figure that has no moves yet"
        ));
    }
    let space = match &on {
        Some(h) => {
            let (w, p) = h.split_once('/').expect("made above");
            let hi = index(s.stage, w)?;
            let p = s.stage.cast[hi].part(p).ok_or("the part is gone")?;
            s.stage.part_space(hi, p, t)
        }
        None => old.cam.view(t, old.depth),
    };
    let back = space
        .invert()
        .ok_or("the figure has no size at this time")?;
    let foot = map(back, [(place[0] + place[2]) / 2.0, place[3]]);
    let k = (space.sx * space.sy - space.kx * space.ky).abs().sqrt();
    let size = (place[3] - place[1]) / k / (r[3] - r[1]).max(1.0);
    let flip = if m.scale.map_or(1.0, |v| v.xy()[0]) < 0.0 {
        -1.0
    } else {
        1.0
    };
    // Upright in the frame, also on a part that is turned now.
    let turn = -space.ky.atan2(space.sx).to_degrees();
    {
        let e = entry(s.cast, into)?;
        e.insert(
            "at".into(),
            json!([round(foot[0], 100.0), round(foot[1], 100.0)]),
        );
        e.insert(
            "scale".into(),
            json!([round(size * flip, 1e5), round(size, 1e5)]),
        );
        e.insert(
            "pin".into(),
            json!([round((r[0] + r[2]) / 2.0, 100.0), round(r[3], 100.0)]),
        );
        e.insert("z".into(), json!(z));
        e.shift_remove("turn");
        if on.is_some() {
            e.insert("turn".into(), json!(round(turn, 100.0)));
        }
        e.shift_remove("depth");
        if old.depth != 1.0 {
            e.insert("depth".into(), json!(round(old.depth, 1000.0)));
        }
        e.shift_remove("on");
        if let Some(h) = &on {
            e.insert("on".into(), json!(h));
        }
    }
    // Just after the old one in the list, so that it draws in its place.
    let at = |cast: &[Value], w: &str| {
        cast.iter()
            .position(|m| m.get("name").and_then(Value::as_str) == Some(w))
    };
    if let Some(i) = at(s.cast, into) {
        let e = s.cast.remove(i);
        let j = at(s.cast, who).map_or(s.cast.len(), |j| j + 1);
        s.cast.insert(j, e);
    }

    let label = crate::puppet::next_label(s.keys, "change");
    let ms = |t: f32| json!((f64::from(t) * 1000.0 + 0.01).floor() / 1000.0);
    // The old one squashes and goes.
    match part {
        Some(p) => {
            let sc = old.parts[pi.expect("a part")].ch.pose(t - 0.2).2;
            for (dt, f, ease) in [
                (-0.2, [1.0, 1.0], "linear"),
                (0.0, [1.25, 0.5], "inout"),
                (1.0 / fps, [1.0, 1.0], "step"),
            ] {
                let v = json!([round(sc[0] * f[0], 1000.0), round(sc[1] * f[1], 1000.0)]);
                s.keys
                    .push(json!({"t": ms(t + dt), "who": who, "part": p, "scale": v,
                    "ease": ease, "take": label}));
            }
            s.keys
                .push(json!({"t": ms(t), "who": who, "part": p, "show": false, "take": label}));
        }
        None => {
            squash(&mut s, who, "out", t - 0.2, 0.2)?;
            show(s.keys, old, &[(t, false)], &label);
        }
    }
    // The new one comes up.
    show(s.keys, &s.stage.cast[b], &[(0.0, false), (t, true)], &label);
    squash(&mut s, into, "in", t, 0.3)
}

/// The two halves of the squash, as ready moves (`moves::apply`).
fn squash(s: &mut Target, who: &str, word: &str, t: f32, length: f32) -> Result<(), String> {
    let target = moves::Target {
        scene: s.scene,
        cast: s.cast,
        keys: s.keys,
        length: s.stage.length,
        fps: s.stage.drawn_fps as f32,
    };
    let d = moves::Do {
        word: word.into(),
        t,
        length,
        strength: 1.0,
        far: [0.0, 0.0],
    };
    moves::apply(target, who, &d).map(|_| ())
}

/// Shows or hides a whole figure at some times: its parts with no parent.
fn show(
    keys: &mut Vec<Value>,
    m: &bentfables::stage::StageMember,
    times: &[(f32, bool)],
    label: &str,
) {
    for p in m
        .parts
        .iter()
        .filter(|p| p.parent.is_none() && p.shown_at_start)
    {
        for (t, on) in times {
            let t = (f64::from(*t) * 1000.0 + 0.01).floor() / 1000.0;
            keys.push(json!({"t": t, "who": m.name, "part": p.name, "show": on, "take": label}));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use tiny_skia::Pixmap;

    /// A scene file in a temp folder with a link to the assets.
    struct Scene {
        dir: std::path::PathBuf,
        path: std::path::PathBuf,
        v: Value,
    }

    impl Drop for Scene {
        fn drop(&mut self) {
            let _ = std::fs::remove_dir_all(&self.dir);
        }
    }

    impl Scene {
        fn new(name: &str) -> Scene {
            let dir =
                std::env::temp_dir().join(format!("bent-together-{name}-{}", std::process::id()));
            std::fs::create_dir_all(dir.join("scenes")).unwrap();
            let repo = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets");
            let _ = std::os::unix::fs::symlink(repo, dir.join("assets"));
            let rig = |n: &str| format!("../assets/{n}/{n}.rig.json");
            Scene {
                path: dir.join("scenes/s.scene.json"),
                dir,
                v: json!({"format": "bentfables-scene 1", "length": 4.0, "drawn_fps": 30,
                "camera": [{"t": 0, "at": [1300, 1000], "zoom": 1.3}],
                "cast": [
                    {"name": "man", "rig": rig("banjo-player"), "at": [1400, 900], "turn": 8, "z": 1},
                    {"name": "owl", "rig": rig("great-horned-owl"), "at": [500, 300], "scale": [-0.3, 0.3], "z": 2},
                    {"name": "cat", "rig": rig("cat-face-black"), "at": [100, 100], "scale": 0.4, "z": 0}
                ],
                "keys": [
                    {"t": 0, "who": "man", "part": "head", "turn": 0},
                    {"t": 3, "who": "man", "part": "head", "turn": 25, "ease": "linear"},
                    {"t": 0, "who": "owl", "move": [0, 0]},
                    {"t": 2, "who": "owl", "move": [90, 40], "ease": "linear"}
                ]}),
            }
        }
        fn stage(&self) -> Stage {
            std::fs::write(&self.path, self.v.to_string()).unwrap();
            Stage::load(&self.path).unwrap()
        }
        fn with(
            &mut self,
            f: impl FnOnce(&Stage, &Path, &mut Vec<Value>, &mut Vec<Value>) -> Result<(), String>,
        ) -> Result<(), String> {
            let stage = self.stage();
            let mut cast = self.v["cast"].as_array().unwrap().clone();
            let mut keys = self.v["keys"].as_array().unwrap().clone();
            f(&stage, &self.path, &mut cast, &mut keys)?;
            self.v["cast"] = json!(cast);
            self.v["keys"] = json!(keys);
            Ok(())
        }
        fn bounds(&self, who: &str, t: f32) -> Option<[f32; 4]> {
            let s = self.stage();
            s.bounds(s.member(who).unwrap(), t)
        }
    }

    fn near(a: [f32; 4], b: [f32; 4], by: f32) -> bool {
        (0..4).all(|i| (a[i] - b[i]).abs() < by)
    }

    #[test]
    fn a_figure_on_a_head_does_not_jump_and_then_moves_with_it() {
        let mut s = Scene::new("on");
        let before = s.bounds("owl", 1.0).unwrap();
        let later = s.bounds("owl", 3.0).unwrap();
        s.with(|st, _, c, k| put_on(st, c, k, "owl", Some("man/head"), 1.0))
            .unwrap();
        assert!(near(s.bounds("owl", 1.0).unwrap(), before, 2.0));
        // The head turns until 3 s, and the owl goes with it.
        assert!(!near(s.bounds("owl", 3.0).unwrap(), later, 15.0));
        // Not in a circle, and not on a part that is not there.
        assert!(
            s.with(|st, _, c, k| put_on(st, c, k, "man", Some("owl/body"), 1.0))
                .is_err()
        );
        assert!(
            s.with(|st, _, c, k| put_on(st, c, k, "owl", Some("man/wing"), 1.0))
                .is_err()
        );
        s.with(|st, _, c, k| put_on(st, c, k, "owl", None, 1.0))
            .unwrap();
        assert!(near(s.bounds("owl", 1.0).unwrap(), before, 2.0));
        assert!(s.v["cast"][1].get("on").is_none());
        s.v["cast"][1]["on"] = json!("man/wing");
        std::fs::write(&s.path, s.v.to_string()).unwrap();
        assert!(Stage::load(&s.path).is_err());
    }

    #[test]
    fn a_figure_shows_only_in_its_opening() {
        let mut s = Scene::new("inside");
        let b = s.bounds("owl", 0.0).unwrap();
        let mid = (b[0] + b[2]) / 2.0;
        let left = shape([b[0], b[1]], [mid, b[3]], false);
        let count = |s: &Scene| {
            let stage = s.stage();
            let mut pix = Pixmap::new(720, 540).unwrap();
            stage.draw_member(stage.member("owl").unwrap(), 0.0, &mut pix);
            let on = |x: usize| pix.pixels()[x].alpha() > 100;
            let all: Vec<usize> = (0..720 * 540).filter(|&i| on(i)).collect();
            let right = all
                .iter()
                .filter(|&&i| (i % 720) as f32 > mid / 4.0 + 1.0)
                .count();
            (all.len(), right)
        };
        let (all, right) = count(&s);
        assert!(right > 100);
        for of in [None, Some("man")] {
            s.with(|st, _, c, _| inside(st, c, "owl", Some((&left, of)), 0.0))
                .unwrap();
            let (now, hidden) = count(&s);
            assert_eq!(hidden, 0, "{of:?}");
            assert!(now > 100 && now < all);
        }
        s.with(|st, _, c, _| inside(st, c, "owl", None, 0.0))
            .unwrap();
        assert_eq!(count(&s), (all, right));
        assert_eq!(shape([0.0, 0.0], [10.0, 20.0], true).len(), 32);
    }

    #[test]
    fn a_change_keeps_the_place_and_the_height() {
        let run = |from: &str| {
            let mut s = Scene::new(&from.replace('/', "-"));
            let stage = s.stage();
            let i = stage.member("man").unwrap();
            let old = match from {
                "man" => stage.bounds(i, 1.5),
                _ => stage.part_bounds(i, stage.cast[i].part("head").unwrap(), 1.5),
            };
            let change = |st: &Stage, p: &Path, c: &mut Vec<Value>, k: &mut Vec<Value>| {
                let t = Target {
                    stage: st,
                    scene: p,
                    cast: c,
                    keys: k,
                };
                change(t, from, "cat", 1.5)
            };
            s.with(change).unwrap();
            assert!(s.with(change).is_err(), "the cat moves already");
            (s, old.unwrap())
        };
        let (s, old) = run("man");
        assert!(s.bounds("cat", 1.0).is_none() && s.bounds("man", 1.0).is_some());
        assert!(s.bounds("cat", 2.5).is_some() && s.bounds("man", 2.5).is_none());
        let new = s.bounds("cat", 2.5).unwrap();
        assert!((new[3] - old[3]).abs() < 6.0, "{old:?} {new:?}");
        assert!(
            (new[3] - new[1] - old[3] + old[1]).abs() < 12.0,
            "{old:?} {new:?}"
        );

        let (s, old) = run("man/head");
        let new = s.bounds("cat", 1.9).unwrap();
        let mid = |b: [f32; 4]| [(b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0];
        assert!((mid(new)[0] - mid(old)[0]).abs() < 25.0, "{old:?} {new:?}");
        assert!((mid(new)[1] - mid(old)[1]).abs() < 25.0, "{old:?} {new:?}");
        assert!(s.bounds("man", 2.5).is_some(), "the body stays");
        assert_eq!(
            s.v["keys"]
                .as_array()
                .unwrap()
                .iter()
                .filter(|k| k["part"] == "head" && k["show"] == false)
                .count(),
            1
        );
    }
}
