//! `bent cut bigger` (B-029): moves a figure to a bigger copy of its
//! source picture. Mikey's brush strokes, the part outlines, the pins and
//! the trims are in picture pixels, so they all scale to the new size. The
//! model's mask (mask.png) scales too: the model does not run again, so
//! the strokes still fix the same mask. Then `parts` cuts the parts again.
//! The limits stay (`keep_limits`). A patch with a grey in cut.json keeps
//! it; a picked grey is picked again from the bigger picture.
//!
//! A scene in `scenes/` that uses the figure is fitted, so it looks the
//! same: the member's scale is divided by the size step, and the `move`
//! of each part key (in the parent's picture pixels) is multiplied by it.
//! `bent cut fit` does the same for one scene later.

use super::pil::{self, Filter};
use super::{brush, cmd_parts, cmd_preview, decode, load_source, read_json, read_png_file};
use crate::puppet::SceneDoc;
use serde_json::{Value, json};
use std::path::{Path, PathBuf};

/// The largest difference between the x step and the y step.
const SAME_SHAPE: f64 = 0.01;
/// The largest mean difference (0 to 255) between the new picture made
/// small and the old picture: more is another picture.
const SAME_PICTURE: f64 = 12.0;

/// `bent cut bigger <figure> --picture FILE`.
pub(super) fn cmd_bigger(figure_dir: &Path, picture: &Path, grid: usize) -> Result<(), String> {
    let cut_path = figure_dir.join("cut.json");
    let mut cut = read_json(&cut_path)?;
    let old = load_source(&cut, figure_dir)?;
    let bytes = std::fs::read(picture).map_err(|e| format!("{}: {e}", picture.display()))?;
    let new = decode(&bytes).map_err(|e| format!("{}: {e}", picture.display()))?;
    let (ow, oh) = (old.w, old.h);
    let k = step(ow, oh, new.w, new.h)?;
    let diff = mean_diff(&pil::resize(&new, old.w, old.h, Filter::Bilinear), &old);
    drop(old);
    println!("the new picture made small differs by {diff:.1} of 255 on the mean");
    if diff > SAME_PICTURE {
        return Err(format!(
            "{} does not look like the same picture (mean difference {diff:.1}, \
             more than {SAME_PICTURE})",
            picture.display()
        ));
    }
    let old_size = format!("{ow} x {oh} px");
    let new_size = format!("{} x {} px", new.w, new.h);

    // The mask first: if it does not fit the old picture, change nothing.
    let mask = read_png_file(&figure_dir.join("mask.png"))?;
    if (mask.w, mask.h) != (ow, oh) {
        return Err("mask.png does not fit the old picture: run mask".into());
    }
    let mask = pil::resize(&mask, new.w, new.h, Filter::Bicubic);
    let strokes: Vec<brush::Stroke> = brush::read(figure_dir)?
        .iter()
        .map(|s| s.scaled_xy(k[0], k[1]))
        .collect();
    scale_cut(&mut cut, k);
    let kept = crate::backdrop::keep_source(picture, &bytes, &super::sha256(&bytes))?;
    cut["source"]["path"] = json!(kept);
    cut["source"]["sha256"] = json!(super::sha256(&bytes));
    drop(new);

    super::write_png(&figure_dir.join("mask.png"), &mask)?;
    drop(mask);
    if figure_dir.join(brush::FILE).exists() {
        brush::write(figure_dir, &strokes)?;
    }
    crate::backdrop::write_json(&cut_path, &cut)?;
    println!("bigger: {} {} (from {old_size} to {new_size})", k[0], k[1]);
    note_size(Path::new("."), figure_dir, &old_size, &new_size)?;
    cmd_parts(figure_dir)?;
    cmd_preview(figure_dir, grid)?;

    let figure = cut["figure"].as_str().ok_or("cut.json: no figure")?;
    let rig = figure_dir.join(format!("{figure}.rig.json"));
    for scene in scene_files(Path::new("scenes")) {
        let names = fit(&scene, &rig, k)?;
        if !names.is_empty() {
            println!("fitted {}: {}", scene.display(), names.join(", "));
        }
    }
    Ok(())
}

/// `bent cut fit <figure> <scene> --was WxH`: fits one scene that was made
/// when the figure's picture was W x H px.
pub(super) fn cmd_fit(figure_dir: &Path, scene: &Path, was: &str) -> Result<(), String> {
    let (w, h) = was
        .split_once(['x', 'X'])
        .and_then(|(a, b)| Some((a.trim().parse().ok()?, b.trim().parse().ok()?)))
        .ok_or("--was needs W x H, for example 500x819")?;
    let cut = read_json(&figure_dir.join("cut.json"))?;
    let (nw, nh) = cut_size(&cut, figure_dir)?;
    let k = step(w, h, nw, nh)?;
    let figure = cut["figure"].as_str().ok_or("cut.json: no figure")?;
    let rig = figure_dir.join(format!("{figure}.rig.json"));
    let names = fit(scene, &rig, k)?;
    if names.is_empty() {
        return Err(format!(
            "{} does not use {}",
            scene.display(),
            rig.display()
        ));
    }
    println!("fitted {}: {}", scene.display(), names.join(", "));
    Ok(())
}

/// The size of the source picture of cut.json.
fn cut_size(cut: &Value, figure_dir: &Path) -> Result<(usize, usize), String> {
    let img = load_source(cut, figure_dir)?;
    Ok((img.w, img.h))
}

/// The size step from `w` x `h` to `nw` x `nh`, for x and for y. The
/// new picture must be bigger and of the same shape.
pub(crate) fn step(w: usize, h: usize, nw: usize, nh: usize) -> Result<[f64; 2], String> {
    if w == 0 || h == 0 {
        return Err("the old picture has no size".into());
    }
    let k = [nw as f64 / w as f64, nh as f64 / h as f64];
    if (k[0] - k[1]).abs() > SAME_SHAPE * k[0] {
        return Err(format!(
            "the new picture is {nw} x {nh}, the old one {w} x {h}: not the same shape"
        ));
    }
    if nw <= w || nh <= h {
        return Err(format!(
            "the new picture is {nw} x {nh}, the old one {w} x {h}: not bigger"
        ));
    }
    Ok(k)
}

/// The mean difference of two RGB pictures of the same size, 0 to 255.
fn mean_diff(a: &pil::Img, b: &pil::Img) -> f64 {
    let sum: u64 = a
        .data
        .iter()
        .zip(&b.data)
        .map(|(&x, &y)| x.abs_diff(y) as u64)
        .sum();
    sum as f64 / a.data.len().max(1) as f64
}

/// A point in picture pixels, `k` times the size, to a whole pixel.
fn point(p: &Value, k: [f64; 2]) -> Value {
    match (p[0].as_f64(), p[1].as_f64()) {
        (Some(x), Some(y)) => json!([(x * k[0]).round() as i64, (y * k[1]).round() as i64]),
        _ => p.clone(),
    }
}

fn points(v: &mut Value, k: [f64; 2]) {
    if let Some(list) = v.as_array_mut() {
        for p in list {
            *p = point(p, k);
        }
    }
}

/// A length in picture pixels, `k` times the size.
fn length(v: &mut Value, k: f64, whole: bool) {
    if let Some(x) = v.as_f64() {
        *v = if whole {
            json!((x * k).round() as i64)
        } else {
            json!((x * k * 100.0).round() / 100.0)
        };
    }
}

/// cut.json for a picture `k` times the size: the outlines, the pins,
/// the paper shapes, the trims and the lengths in pixels.
pub(crate) fn scale_cut(cut: &mut Value, k: [f64; 2]) {
    let km = (k[0] * k[1]).sqrt();
    if let Some(parts) = cut["parts"].as_array_mut() {
        for p in parts {
            if p["polygon"].is_array() {
                points(&mut p["polygon"], k);
            }
            if p["hole"].is_array() {
                points(&mut p["hole"], k);
            }
            if p["shape"].is_array() {
                points(&mut p["shape"], k);
            }
            if p["pin"].is_array() {
                p["pin"] = point(&p["pin"], k);
            }
            if p.get("pad_px").is_some() {
                length(&mut p["pad_px"], km, true);
            }
        }
    }
    if let Some(trims) = cut["trim"].as_array_mut() {
        for t in trims {
            points(t, k);
        }
    }
    if let Some(opt) = cut["options"].as_object_mut() {
        if let Some(r) = opt.get_mut("rim") {
            length(r, km, true);
        }
        if let Some(s) = opt.get_mut("smooth") {
            length(s, km, false);
        }
        if let Some(b) = opt.get_mut("fringe").and_then(|f| f.get_mut("band")) {
            length(b, km, false);
        }
    }
}

/// The scene files in `dir`.
fn scene_files(dir: &Path) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = std::fs::read_dir(dir)
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.to_string_lossy().ends_with(".scene.json"))
        .collect();
    v.sort();
    v
}

/// Fits a scene file to a rig that is now `k` times the size, and writes
/// it if a member uses the rig. Returns the names of those members.
pub fn fit(scene: &Path, rig: &Path, k: [f64; 2]) -> Result<Vec<String>, String> {
    let mut doc = SceneDoc::load(scene)?;
    let names = fit_doc(&mut doc, scene, rig, k);
    if !names.is_empty() {
        doc.save(scene)?;
    }
    Ok(names)
}

/// Fits the cast and the keys of a scene to a rig that is now `k` times
/// the size, so the scene looks the same. Returns the members it changed.
pub fn fit_doc(doc: &mut SceneDoc, scene: &Path, rig: &Path, k: [f64; 2]) -> Vec<String> {
    let abs = |p: &Path| p.canonicalize().unwrap_or_else(|_| p.to_path_buf());
    let dir = scene.parent().unwrap_or(Path::new("."));
    let target = abs(rig);
    let mut cast = doc.cast_json();
    let mut names = Vec::new();
    let km = (k[0] * k[1]).sqrt();
    for m in &mut cast {
        let Some(r) = m["rig"].as_str() else { continue };
        if abs(&dir.join(r)) != target {
            continue;
        }
        let Some(name) = m["name"].as_str() else {
            continue;
        };
        names.push(name.to_string());
        let four = |v: f64| json!((v / km * 10000.0).round() / 10000.0);
        m["scale"] = match &m["scale"] {
            Value::Array(a) if a.len() == 2 => json!([
                four(a[0].as_f64().unwrap_or(1.0)),
                four(a[1].as_f64().unwrap_or(1.0))
            ]),
            v => four(v.as_f64().unwrap_or(1.0)),
        };
    }
    if names.is_empty() {
        return names;
    }
    doc.set_cast_json(cast);
    let mut keys = doc.keys_json();
    for key in &mut keys {
        let mine = key["who"]
            .as_str()
            .is_some_and(|w| names.iter().any(|n| n == w));
        // A part's move is in the parent's picture pixels; a whole
        // member's move is in stage pixels and stays.
        if !mine || key["part"].as_str().is_none() {
            continue;
        }
        if let Some(mv) = key.get_mut("move").and_then(Value::as_array_mut)
            && mv.len() == 2
        {
            for (v, kk) in mv.iter_mut().zip(k) {
                if let Some(x) = v.as_f64() {
                    *v = json!((x * kk * 100.0).round() / 100.0);
                }
            }
        }
    }
    doc.set_keys_json(keys);
    names
}

/// Puts the new size in the figure's row of THIRD-PARTY-NOTICES.md.
fn note_size(root: &Path, figure_dir: &Path, old: &str, new: &str) -> Result<(), String> {
    let path = root.join("THIRD-PARTY-NOTICES.md");
    let Ok(text) = std::fs::read_to_string(&path) else {
        println!("no THIRD-PARTY-NOTICES.md: put the new size in its row by hand");
        return Ok(());
    };
    let key = format!(
        "`{}/` |",
        figure_dir.display().to_string().trim_end_matches('/')
    );
    let mut done = false;
    let out: Vec<String> = text
        .lines()
        .map(|l| {
            if l.starts_with('|') && l.trim_end().ends_with(&key) && l.contains(old) {
                done = true;
                l.replacen(old, new, 1)
            } else {
                l.to_string()
            }
        })
        .collect();
    if !done {
        println!("THIRD-PARTY-NOTICES.md: no row with {old} for {key}: change it by hand");
        return Ok(());
    }
    let mut out = out.join("\n");
    if text.ends_with('\n') {
        out.push('\n');
    }
    std::fs::write(&path, out).map_err(|e| format!("{}: {e}", path.display()))?;
    println!("THIRD-PARTY-NOTICES.md: {old} is now {new}");
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_step_needs_a_bigger_copy_of_the_same_shape() {
        let k = step(500, 819, 538, 881).unwrap();
        assert!((k[0] - 1.076).abs() < 1e-9 && (k[1] - 881.0 / 819.0).abs() < 1e-9);
        assert!(step(500, 819, 500, 819).is_err());
        assert!(step(500, 819, 400, 655).is_err());
        assert!(step(500, 819, 1000, 1000).is_err());
    }

    #[test]
    fn the_outlines_and_pins_scale_and_the_rest_stays() {
        let mut cut = json!({
            "figure": "f",
            "parts": [
                {"name": "body", "polygon": "rest", "z": 0},
                {"name": "arm", "parent": "body", "pin": [100, 200],
                 "polygon": [[0, 0], [50, 100]], "hole": [[0, 0], [50, 80]],
                 "pad_px": 4, "patch": 0.3, "z": 1},
                {"name": "mouth", "parent": "body", "shape": [[10, 10]], "grey": 0.1}
            ],
            "trim": [[[20, 40]]],
            "options": {"rim": 2, "fringe": {"band": 5.0, "chroma": 15}, "pad": 0.01}
        });
        scale_cut(&mut cut, [2.0, 2.0]);
        assert_eq!(cut["parts"][0]["polygon"], "rest");
        assert_eq!(cut["parts"][1]["pin"], json!([200, 400]));
        assert_eq!(cut["parts"][1]["polygon"], json!([[0, 0], [100, 200]]));
        assert_eq!(cut["parts"][1]["hole"], json!([[0, 0], [100, 160]]));
        assert_eq!(cut["parts"][1]["pad_px"], json!(8));
        assert_eq!(cut["parts"][1]["patch"], json!(0.3));
        assert_eq!(cut["parts"][2]["shape"], json!([[20, 20]]));
        assert_eq!(cut["trim"], json!([[[40, 80]]]));
        assert_eq!(cut["options"]["rim"], json!(4));
        assert_eq!(cut["options"]["fringe"]["band"], json!(10.0));
        assert_eq!(cut["options"]["fringe"]["chroma"], json!(15));
        assert_eq!(cut["options"]["pad"], json!(0.01));
    }

    #[test]
    fn a_fitted_scene_scales_the_member_and_the_part_moves_only() {
        let dir = std::env::temp_dir().join(format!("bent-fit-{}", std::process::id()));
        std::fs::create_dir_all(dir.join("a")).unwrap();
        std::fs::write(dir.join("a/man.rig.json"), "{}").unwrap();
        let scene = dir.join("s.scene.json");
        let mut doc = SceneDoc::from_value(json!({
            "cast": [
                {"name": "man", "rig": "a/man.rig.json", "at": [10, 20], "scale": 0.5},
                {"name": "tree", "rig": "a/tree.rig.json", "at": [0, 0]}
            ],
            "keys": [
                {"t": 0.0, "who": "man", "part": "brow", "move": [1.0, -2.0]},
                {"t": 0.0, "who": "man", "part": "arm", "turn": 30.0},
                {"t": 0.0, "who": "man", "move": [5.0, 5.0]},
                {"t": 0.0, "who": "tree", "part": "leaf", "move": [1.0, 1.0]}
            ]
        }));
        let names = fit_doc(&mut doc, &scene, &dir.join("a/man.rig.json"), [2.0, 2.0]);
        std::fs::remove_dir_all(&dir).unwrap();
        assert_eq!(names, vec!["man".to_string()]);
        let cast = doc.cast_json();
        assert_eq!(cast[0]["scale"], json!(0.25));
        assert_eq!(cast[0]["at"], json!([10, 20]));
        assert!(cast[1].get("scale").is_none());
        let keys = doc.keys_json();
        assert_eq!(keys[0]["move"], json!([2.0, -4.0]));
        assert_eq!(keys[1]["turn"], json!(30.0));
        assert_eq!(keys[2]["move"], json!([5.0, 5.0]));
        assert_eq!(keys[3]["move"], json!([1.0, 1.0]));
    }
}
