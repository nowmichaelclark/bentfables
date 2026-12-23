//! A background that goes on and on (B-051, D41): for a chase, it runs past
//! behind a runner who stays in the frame. The scene file has one number,
//! `run`, and the scene player draws the copies side by side. `bent scene
//! cast run` and the Run past window of the app both use `set`.

use bentfables::stage::Stage;
use serde_json::{Value, json};

/// The least width of a thing that repeats, in stage pixels.
const NARROW: f32 = 300.0;

fn is(v: &Value, field: &str, name: &str) -> bool {
    v.get(field).and_then(Value::as_str) == Some(name)
}

/// What happened, for people.
pub fn text(who: &str, speed: Option<f32>) -> String {
    match speed {
        None => format!("{who} stands still"),
        Some(v) if v < 0.0 => format!("{who} runs to the left, {} pixels a second", -v),
        Some(v) => format!("{who} runs to the right, {v} pixels a second"),
    }
}

/// Lets member `who` run past at `speed` stage pixels a second (above 0 to
/// the right), or stops it. The scripts of the first scenes made copies with
/// a number (`background1`) and moved them with keys: they go away.
pub fn set(
    stage: &Stage,
    cast: &mut Vec<Value>,
    keys: &mut Vec<Value>,
    who: &str,
    speed: Option<f32>,
) -> Result<String, String> {
    let i = stage.member(who).ok_or(format!("no cast member {who:?}"))?;
    let m = &stage.cast[i];
    if let Some(v) = speed {
        if !v.is_finite() {
            return Err("the speed is not a number".into());
        }
        if m.turn != 0.0 {
            return Err(format!("{who} is turned: turn it straight first"));
        }
        let w = m.bounds(0.0).map_or(0.0, |b| b[2] - b[0]) / m.cam.scale(0.0, m.depth);
        if w < NARROW {
            return Err(format!("{who} is too narrow to go on and on"));
        }
    }
    let mut note = text(who, speed);
    let rig = m.rig.clone();
    let old: Vec<String> = cast
        .iter()
        .filter(|c| is(c, "rig", &rig))
        .filter_map(|c| c["name"].as_str())
        .filter(|n| {
            n.strip_prefix(who)
                .is_some_and(|r| !r.is_empty() && r.bytes().all(|b| b.is_ascii_digit()))
        })
        .map(String::from)
        .collect();
    if speed.is_some() && !old.is_empty() {
        cast.retain(|c| !old.iter().any(|o| is(c, "name", o)));
        keys.retain(|k| !old.iter().any(|o| is(k, "who", o)));
        for k in keys.iter_mut().filter(|k| is(k, "who", who)) {
            if let Some(k) = k.as_object_mut().filter(|k| !k.contains_key("part")) {
                k.shift_remove("move");
            }
        }
        let says = |k: &Value| {
            ["turn", "move", "scale", "show", "fade"]
                .iter()
                .any(|c| k.get(c).is_some())
        };
        keys.retain(says);
        note += &format!(" ({} old copies went away)", old.len());
    }
    let m = cast
        .iter_mut()
        .find(|c| is(c, "name", who))
        .and_then(Value::as_object_mut)
        .ok_or(format!("no cast member {who:?}"))?;
    match speed {
        Some(v) => m.insert("run".into(), json!(v.round())),
        None => m.shift_remove("run"),
    };
    Ok(note)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::{Path, PathBuf};
    use tiny_skia::Pixmap;

    struct Dir(PathBuf);
    impl Drop for Dir {
        fn drop(&mut self) {
            let _ = std::fs::remove_dir_all(&self.0);
        }
    }

    impl Dir {
        fn new(name: &str) -> Dir {
            let dir = std::env::temp_dir().join(format!("bent-run-{name}-{}", std::process::id()));
            let _ = std::fs::remove_dir_all(&dir);
            std::fs::create_dir_all(dir.join("scenes")).unwrap();
            let repo = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets");
            std::os::unix::fs::symlink(repo, dir.join("assets")).unwrap();
            Dir(dir)
        }
        fn stage(&self, v: &Value) -> Stage {
            let p = self.0.join("scenes/s.scene.json");
            std::fs::write(&p, v.to_string()).unwrap();
            Stage::load(&p).unwrap()
        }
    }

    fn scene() -> Value {
        json!({"format": "bentfables-scene 1", "length": 8.0, "drawn_fps": 30,
            "paper": {"grey": 1.0, "grain": 0.0},
            "cast": [{"name": "background", "rig": "../assets/bg-ga-cotton/bg-quiet.rig.json",
                "at": [-200, -140], "scale": 1.12, "z": -50}],
            "keys": []})
    }

    fn list(v: &Value, f: &str) -> Vec<Value> {
        v[f].as_array().unwrap().clone()
    }

    fn greys(stage: &Stage, t: f32) -> (usize, Vec<f32>) {
        let mut p = Pixmap::new(480, 360).unwrap();
        stage.draw(t, &mut p);
        (
            480,
            p.pixels().iter().map(|p| f32::from(p.green())).collect(),
        )
    }

    /// The mean change from each column to the next.
    fn steps(stage: &Stage, t: f32) -> Vec<f32> {
        let (w, g) = greys(stage, t);
        let h = g.len() / w;
        (1..w)
            .map(|x| {
                let of = |y: usize| (g[y * w + x] - g[y * w + x - 1]).abs();
                (0..h).map(of).sum::<f32>() / h as f32
            })
            .collect()
    }

    #[test]
    fn it_fills_the_frame_all_the_time_and_no_line_shows() {
        let d = Dir::new("line");
        let mut stage = d.stage(&scene());
        stage.keep_small_levels(480);
        // Also when the camera moves and shows more than the stage.
        let far = json!([{"t": 0.0, "zoom": 0.6},
            {"t": 8.0, "at": [4000, 1080], "ease": "linear"}]);
        for camera in [json!([]), far] {
            let keys: Vec<bentfables::format::CameraKey> = serde_json::from_value(camera).unwrap();
            stage.set_camera(bentfables::camera::Camera::new(&keys));
            for speed in [-900.0, 1700.0] {
                stage.cast[0].run = Some(speed);
                for t in [0.0, 1.3, 2.9, 4.1, 5.6, 7.9] {
                    // White paper between two copies makes a big step.
                    let s = steps(&stage, t);
                    let top = s.iter().copied().fold(0.0, f32::max);
                    let mean = s.iter().sum::<f32>() / s.len() as f32;
                    assert!(top < mean * 3.0 + 4.0, "{speed} {t}: {top} {mean}");
                }
            }
        }
    }

    #[test]
    fn it_moves_by_its_speed_and_stops() {
        let d = Dir::new("speed");
        let v = scene();
        let (mut cast, mut keys) = (list(&v, "cast"), list(&v, "keys"));
        let still = d.stage(&v);
        set(&still, &mut cast, &mut keys, "background", Some(600.0)).unwrap();
        let mut w = v.clone();
        w["cast"] = json!(cast);
        let runs = d.stage(&w);
        assert_eq!(runs.cast[0].run, Some(600.0));
        // 600 stage pixels are 100 of the 480.
        let (n, a) = greys(&runs, 0.0);
        let (_, b) = greys(&runs, 1.0);
        let off: f32 = (0..a.len())
            .filter(|i| i % n < n - 101)
            .map(|i| (a[i] - b[i + 100]).abs())
            .sum::<f32>()
            / a.len() as f32;
        assert!(off < 1.0, "{off}");
        // At the start it looks as it did.
        let (_, s) = greys(&still, 0.0);
        let off: f32 = a.iter().zip(&s).map(|(a, b)| (a - b).abs()).sum::<f32>() / a.len() as f32;
        assert!(off < 2.0, "{off}");
        set(&runs, &mut cast, &mut keys, "background", None).unwrap();
        assert_eq!(json!(cast), v["cast"]);
    }

    #[test]
    fn the_copies_of_the_old_scripts_go_away() {
        let d = Dir::new("old");
        let mut v = scene();
        let mut two = v["cast"][0].clone();
        two["name"] = json!("background1");
        v["cast"].as_array_mut().unwrap().push(two);
        v["keys"] = json!([
            {"t": 1.0, "who": "background", "move": [900, 0], "ease": "linear"},
            {"t": 1.0, "who": "background1", "move": [900, 0], "ease": "linear"},
            {"t": 2.0, "who": "background", "scale": 1.1}
        ]);
        let (mut cast, mut keys) = (list(&v, "cast"), list(&v, "keys"));
        let stage = d.stage(&v);
        assert!(set(&stage, &mut cast, &mut keys, "nobody", Some(1.0)).is_err());
        set(&stage, &mut cast, &mut keys, "background", Some(-900.0)).unwrap();
        assert_eq!(cast.len(), 1);
        assert_eq!(cast[0]["run"], json!(-900.0));
        assert_eq!(keys, [json!({"t": 2.0, "who": "background", "scale": 1.1})]);
    }
}
