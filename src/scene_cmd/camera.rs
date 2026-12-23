//! `bent scene camera ...` and `bent scene cast depth`: the camera keys
//! of a scene, and how far away a member is (B-042).

use super::*;

/// The channels of a camera key.
const CAMERA: [&str; 2] = ["at", "zoom"];

impl Edit {
    /// Sets the camera at a time: `--at X,Y`, `--zoom Z` or both. A value
    /// that is there already at that time is replaced.
    pub(super) fn camera_add(&mut self, t: &str, a: &Args) -> Result<String, String> {
        let t = self.time(t)?;
        let at = a.opt("at").map(|v| pair(v, "--at")).transpose()?;
        let zoom = a.opt("zoom").map(|v| num(v, "--zoom")).transpose()?;
        if at.is_none() && zoom.is_none() {
            return Err("give --at X,Y, --zoom Z or both".into());
        }
        if zoom.is_some_and(|z| z <= 0.0) {
            return Err("--zoom must be above 0".into());
        }
        let ease = match a.opt("ease") {
            Some(e) if !["step", "linear", "inout"].contains(&e) => {
                return Err(format!("--ease: give step, linear or inout, not {e:?}"));
            }
            e => e.unwrap_or("inout"),
        };
        let mut new = Map::new();
        new.insert("t".into(), json!(t));
        if let Some([x, y]) = at {
            new.insert("at".into(), json!([round_to(x, 100.0), round_to(y, 100.0)]));
        }
        if let Some(z) = zoom {
            new.insert("zoom".into(), json!(round_to(z, 10000.0)));
        }
        new.insert("ease".into(), json!(ease));
        let keys = self.list("camera");
        for k in keys.iter_mut().filter_map(Value::as_object_mut) {
            if (key_t(k) - t).abs() <= SAME_T {
                k.retain(|f, _| !(CAMERA.contains(&f.as_str()) && new.contains_key(f)));
            }
        }
        keys.retain(|k| CAMERA.iter().any(|c| k.get(*c).is_some()));
        keys.push(Value::Object(new));
        self.sort_camera();
        Ok(format!("camera: set at {t} s ({ease})"))
    }

    pub(super) fn camera_move(&mut self, t: &str, to: &str) -> Result<String, String> {
        let (t, to) = (num_or_drawing(self, t)?, self.time(to)?);
        let keys = self.list("camera");
        let near = |k: &Value, t: f64| k["t"].as_f64().is_some_and(|x| (x - t).abs() <= SAME_T);
        if (t - to).abs() > SAME_T && keys.iter().any(|k| near(k, to)) {
            return Err(format!("there is a camera key at {to} s already"));
        }
        let mut n = 0;
        for k in keys.iter_mut().filter(|k| near(k, t)) {
            k["t"] = json!(to);
            n += 1;
        }
        if n == 0 {
            return Err(format!("no camera key at {t} s"));
        }
        self.sort_camera();
        Ok(format!("camera: the key at {t} s is now at {to} s"))
    }

    pub(super) fn camera_delete(&mut self, t: &str) -> Result<String, String> {
        let t = num_or_drawing(self, t)?;
        let keys = self.list("camera");
        let before = keys.len();
        keys.retain(|k| k["t"].as_f64().is_none_or(|x| (x - t).abs() > SAME_T));
        if keys.len() == before {
            return Err(format!("no camera key at {t} s"));
        }
        if keys.is_empty()
            && let Some(o) = self.root.as_object_mut()
        {
            o.remove("camera");
        }
        Ok(format!("camera: deleted the key at {t} s"))
    }

    pub(super) fn cast_depth(&mut self, name: &str, depth: &str) -> Result<String, String> {
        let d = round_to(num(depth, "depth")?, 1000.0);
        let m = self
            .list("cast")
            .iter_mut()
            .find(|m| m["name"].as_str() == Some(name))
            .and_then(Value::as_object_mut)
            .ok_or(format!("no cast member {name:?}"))?;
        if d == 1.0 {
            m.remove("depth");
        } else {
            m.insert("depth".into(), json!(d));
        }
        Ok(format!("cast: {name} depth {d}"))
    }

    fn sort_camera(&mut self) {
        self.list("camera").sort_by(|a, b| {
            let t = |k: &Value| k["t"].as_f64().unwrap_or(0.0);
            t(a).total_cmp(&t(b))
        });
    }
}

/// The camera keys for `show`.
pub(super) fn show_camera(root: &Value) -> String {
    let keys = root["camera"].as_array().cloned().unwrap_or_default();
    if keys.is_empty() {
        return String::new();
    }
    let mut out = format!("\ncamera ({} keys):\n", keys.len());
    for k in &keys {
        out += &format!("  {:>7.3} s", k["t"].as_f64().unwrap_or(f64::NAN));
        for c in CAMERA {
            if let Some(v) = k.get(c) {
                out += &format!("  {c} {v}");
            }
        }
        out += &format!("  {}\n", k["ease"].as_str().unwrap_or("step"));
    }
    out
}

/// The problems of the camera keys, for `check`.
pub(super) fn check_camera(root: &Value, length: f64) -> Vec<String> {
    let mut out = Vec::new();
    let keys = root["camera"].as_array().cloned().unwrap_or_default();
    for (i, k) in keys.iter().enumerate() {
        let t = k["t"].as_f64().unwrap_or(f64::NAN);
        let here = format!("camera key {} (t {t})", i + 1);
        if !(0.0..=length + 1e-6).contains(&t) {
            out.push(format!(
                "{here}: the time is outside the scene (0 to {length} s)"
            ));
        }
        if CAMERA.iter().all(|c| k.get(*c).is_none()) {
            out.push(format!("{here}: the key sets no at and no zoom"));
        }
    }
    out
}

/// `bent scene list [WORD ...]`: each scene of the folder `scenes`, with
/// its length and its cast. A word keeps the scenes that have it in the
/// name or in the cast.
pub fn list(folder: &Path, words: &[&str]) -> Result<String, String> {
    let dir = std::fs::read_dir(folder).map_err(|e| format!("{}: {e}", folder.display()))?;
    let mut files: Vec<PathBuf> = dir
        .filter_map(|e| Some(e.ok()?.path()))
        .filter(|p| p.to_string_lossy().ends_with(".scene.json"))
        .collect();
    files.sort();
    let mut out = String::new();
    let mut n = 0;
    for f in &files {
        let s = match format::load_scene(f) {
            Ok(s) => s,
            Err(e) => {
                out += &format!("does not load: {e}\n");
                continue;
            }
        };
        let mut cast: Vec<&str> = Vec::new();
        for m in &s.cast {
            // Copies of a member have `_` or a number at the end.
            let name = m
                .name
                .trim_end_matches(|c: char| c == '_' || c == '-' || c.is_ascii_digit());
            if !name.is_empty() && !cast.contains(&name) {
                cast.push(name);
            }
        }
        let line = format!("{}  {} s  {}\n", f.display(), s.length, cast.join(", "));
        if words.iter().all(|w| line.contains(w)) {
            out += &line;
            n += 1;
        }
    }
    out += &format!("{n} scenes\n");
    Ok(out)
}
