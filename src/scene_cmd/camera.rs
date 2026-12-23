//! `bent scene camera ...` and `bent scene cast depth`: the camera keys
//! of a scene, and how far away a member is (B-042).

use super::*;
use crate::camera::{self, CHANNELS as CAMERA};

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
        let ease = match a.opt("ease") {
            Some(e) if !["step", "linear", "inout"].contains(&e) => {
                return Err(format!("--ease: give step, linear or inout, not {e:?}"));
            }
            e => e.unwrap_or("inout"),
        };
        camera::set_key(self.list("camera"), t, at, zoom, ease)?;
        Ok(format!("camera: set at {t} s ({ease})"))
    }

    pub(super) fn camera_move(&mut self, t: &str, to: &str) -> Result<String, String> {
        let (t, to) = (num_or_drawing(self, t)?, self.time(to)?);
        camera::move_key(self.list("camera"), t, to)?;
        Ok(format!("camera: the key at {t} s is now at {to} s"))
    }

    pub(super) fn camera_delete(&mut self, t: &str) -> Result<String, String> {
        let t = num_or_drawing(self, t)?;
        let keys = self.list("camera");
        camera::delete_key(keys, t)?;
        if keys.is_empty()
            && let Some(o) = self.root.as_object_mut()
        {
            o.remove("camera");
        }
        Ok(format!("camera: deleted the key at {t} s"))
    }

    pub(super) fn cast_depth(&mut self, name: &str, depth: &str) -> Result<String, String> {
        let d = camera::set_depth(self.list("cast"), name, num(depth, "depth")?)?;
        Ok(format!("cast: {name} depth {d}"))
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
