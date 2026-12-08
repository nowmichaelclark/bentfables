//! `bent puppet`: plays a scene in a window, in a loop, in real time.
//! Mikey moves one joint like a puppet while it plays. A take is saved as
//! plain `turn` keys in the scene file (`plan/format.md`, "Puppet takes").

use crate::format::{Key, STAGE_W};
use crate::grain::Grain;
use crate::stage::Stage;
use minifb::{Key as K, KeyRepeat, MouseButton, MouseMode, Window, WindowOptions};
use serde_json::{Map, Value, json};
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};
use tiny_skia::Pixmap;

/// Degrees of turn for each window pixel that the mouse moves up or down.
const MOUSE_GAIN: f32 = 0.5;
/// Degrees of turn each second while an arrow key is held.
const KEY_SPEED: f32 = 90.0;
/// A thinned take stays within this many degrees of what Mikey did.
const THIN_TOLERANCE: f32 = 0.5;

pub const HELP: &str = "\
Space  play or pause         Tab, Shift+Tab  the next or the last joint
Drag up or down with the left mouse button, or hold Up or Down: a take.
  The take records while the scene plays and the button or key is held.
Z  undo the last take        S  save the takes into the scene file
Left, Right  one drawing back or on (when paused)      Home  the start
Esc  quit (press it two times if a take is not saved)";

pub struct Opts {
    pub scene: PathBuf,
    pub width: u32,
    /// Draw 3 seconds without a window and print the speed.
    pub bench: bool,
}

/// The scene file as JSON. A save changes only `keys`, so each other
/// field stays as it was.
pub struct SceneDoc {
    root: Value,
}

impl SceneDoc {
    pub fn load(path: &Path) -> Result<SceneDoc, String> {
        let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
        let root: Value =
            serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
        if !root.is_object() {
            return Err(format!("{}: not a JSON object", path.display()));
        }
        Ok(SceneDoc { root })
    }

    pub fn keys_json(&self) -> Vec<Value> {
        match self.root.get("keys") {
            Some(Value::Array(a)) => a.clone(),
            _ => Vec::new(),
        }
    }

    pub fn set_keys_json(&mut self, keys: Vec<Value>) {
        self.root["keys"] = Value::Array(keys);
    }

    pub fn keys(&self) -> Result<Vec<Key>, String> {
        self.keys_json()
            .into_iter()
            .map(|v| serde_json::from_value(v).map_err(|e| format!("a key: {e}")))
            .collect()
    }

    /// Writes the file with one space of indent, as the scene scripts do.
    /// It writes a new file first, then renames it, so a crash cannot
    /// leave half a scene.
    pub fn save(&self, path: &Path) -> Result<(), String> {
        let mut out = Vec::new();
        let fmt = serde_json::ser::PrettyFormatter::with_indent(b" ");
        let mut ser = serde_json::Serializer::with_formatter(&mut out, fmt);
        serde::Serialize::serialize(&self.root, &mut ser).map_err(|e| e.to_string())?;
        out.push(b'\n');
        let tmp = path.with_extension("json.tmp");
        std::fs::write(&tmp, &out).map_err(|e| format!("{}: {e}", tmp.display()))?;
        std::fs::rename(&tmp, path).map_err(|e| format!("{}: {e}", path.display()))
    }
}

/// A part that Mikey can move: a part with a parent, in a figure with
/// more than one part.
#[derive(Debug, Clone)]
pub struct Joint {
    pub member: usize,
    pub part: usize,
    pub who: String,
    pub name: String,
}

pub fn joints(stage: &Stage) -> Vec<Joint> {
    let mut out = Vec::new();
    for (mi, m) in stage.cast.iter().enumerate() {
        if m.parts.len() < 2 {
            continue;
        }
        for (pi, p) in m.parts.iter().enumerate() {
            if p.parent.is_some() {
                out.push(Joint {
                    member: mi,
                    part: pi,
                    who: m.name.clone(),
                    name: p.name.clone(),
                });
            }
        }
    }
    out
}

/// Thins the samples (time, value) of a take to few keys with linear ease
/// (Ramer-Douglas-Peucker). The line through the keys stays within `tol`
/// of each sample. The first and the last sample always stay.
pub fn thin(samples: &[(f32, f32)], tol: f32) -> Vec<(f32, f32)> {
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
            let line = if tb > ta {
                va + (vb - va) * (t - ta) / (tb - ta)
            } else {
                va
            };
            let off = (v - line).abs();
            if off > worst.0 {
                worst = (off, i);
            }
        }
        if worst.0 > tol {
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

fn round3(v: f32) -> f64 {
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

/// Puts a take into the keys. The `turn` keys of the same part from the
/// first to the last sample go away: the take replaces them. Then the
/// thinned samples go in as `turn` keys with linear ease.
pub fn apply_take(keys: &mut Vec<Value>, who: &str, part: &str, samples: &[(f32, f32)]) {
    let Some(&(t0, _)) = samples.first() else {
        return;
    };
    let t1 = samples.last().map_or(t0, |s| s.0);
    let label = next_label(keys, part);
    let (lo, hi) = (round3(t0) - 1e-6, round3(t1) + 1e-6);
    keys.retain_mut(|k| {
        let Some(obj) = k.as_object_mut() else {
            return true;
        };
        let same = obj.get("who").and_then(Value::as_str) == Some(who)
            && obj.get("part").and_then(Value::as_str) == Some(part);
        let t = obj.get("t").and_then(Value::as_f64).unwrap_or(f64::NAN);
        if !same || !(lo..=hi).contains(&t) || !obj.contains_key("turn") {
            return true;
        }
        obj.remove("turn");
        // Keep the key only if it still sets a channel.
        ["move", "scale", "show"]
            .iter()
            .any(|c| obj.contains_key(*c))
    });
    for (t, v) in thin(samples, THIN_TOLERANCE) {
        let mut k = Map::new();
        k.insert("t".into(), json!(round3(t)));
        k.insert("who".into(), json!(who));
        k.insert("part".into(), json!(part));
        k.insert("turn".into(), json!((v as f64 * 100.0).round() / 100.0));
        k.insert("ease".into(), json!("linear"));
        k.insert("take".into(), json!(label));
        keys.push(Value::Object(k));
    }
}

/// The window draws the members that never move once, into layers.
enum Layer {
    /// Still members, drawn on a clear picture (or on the paper, when it
    /// is the first layer).
    Still(Pixmap),
    Moving(usize),
}

fn layers(stage: &Stage, w: u32, h: u32) -> Vec<Layer> {
    let mut out: Vec<Layer> = Vec::new();
    for (mi, m) in stage.cast.iter().enumerate() {
        if !m.is_still() {
            out.push(Layer::Moving(mi));
            continue;
        }
        if !matches!(out.last(), Some(Layer::Still(_))) {
            let mut p = Pixmap::new(w, h).expect("non-zero size");
            if out.is_empty() {
                stage.fill_paper(&mut p);
            }
            out.push(Layer::Still(p));
        }
        if let Some(Layer::Still(p)) = out.last_mut() {
            stage.draw_member(mi, 0.0, p);
        }
    }
    out
}

/// Draws the stage at time `t` from the layers. Without grain.
fn draw_layers(stage: &Stage, layers: &[Layer], t: f32, pix: &mut Pixmap) {
    for (i, layer) in layers.iter().enumerate() {
        match layer {
            Layer::Still(p) if i == 0 => pix.data_mut().copy_from_slice(p.data()),
            Layer::Still(p) => pix.draw_pixmap(
                0,
                0,
                p.as_ref(),
                &tiny_skia::PixmapPaint::default(),
                tiny_skia::Transform::identity(),
                None,
            ),
            Layer::Moving(mi) => {
                if i == 0 {
                    stage.fill_paper(pix);
                }
                stage.draw_member(*mi, t, pix);
            }
        }
    }
    if layers.is_empty() {
        stage.fill_paper(pix);
    }
}

/// A take while Mikey records it.
struct Take {
    /// The turn of the joint when the take started.
    base: f32,
    /// The mouse height when the take started.
    press_y: f32,
    /// The turn from the arrow keys.
    keyed: f32,
    value: f32,
    samples: Vec<(f32, f32)>,
}

pub fn run(opts: &Opts) -> Result<(), String> {
    let w = opts.width.clamp(160, 2880);
    let h = w * 3 / 4;
    let mut doc = SceneDoc::load(&opts.scene)?;
    let mut stage = Stage::load(&opts.scene)?;
    stage.keep_small_levels(w);
    stage.quality = tiny_skia::FilterQuality::Bilinear;
    let grain = Grain::new(stage.seed, stage.grain, w, h);
    let mut pix = Pixmap::new(w, h).expect("non-zero size");
    let joints = joints(&stage);
    let layers = layers(&stage, w, h);
    if opts.bench {
        return bench(&stage, &layers, &grain, &mut pix);
    }
    if joints.is_empty() {
        return Err("the scene has no joints to move".into());
    }
    let mut ji = joints.iter().position(|j| j.name == "jaw").unwrap_or(0);

    let mut window = Window::new(
        "bent puppet",
        w as usize,
        h as usize,
        WindowOptions::default(),
    )
    .map_err(|e| format!("cannot open the window: {e}"))?;
    window.set_target_fps(120);
    let mut buf = vec![0u32; (w * h) as usize];
    eprintln!("{HELP}");

    let fps = stage.drawn_fps as f32;
    let mut playing = true;
    let mut playhead = 0.0f32;
    let mut last = Instant::now();
    let mut take: Option<Take> = None;
    let mut undo: Vec<Vec<Value>> = Vec::new();
    let mut takes_unsaved = 0;
    // Goes up each time the keys change, so that the window draws again.
    let mut keys_version = 0usize;
    let mut quit_warned = false;
    let mut note = String::new();
    // What the window shows: (drawing, live value, joint, keys version).
    type Shown = (u32, Option<(usize, usize, f32)>, usize, usize);
    let mut drawn: Option<Shown> = None;
    let mut redraws = 0u32;
    let mut rate = 0.0f32;
    let mut rate_since = Instant::now();
    let mut log_at = Instant::now();
    let mut title_at = Instant::now() - Duration::from_secs(1);

    while window.is_open() {
        let now = Instant::now();
        let dt = (now - last).as_secs_f32();
        last = now;
        let mut wrapped = false;
        if playing {
            playhead += dt;
            if playhead >= stage.length {
                playhead %= stage.length;
                wrapped = true;
            }
        }

        // Keys that act once.
        if window.is_key_pressed(K::Space, KeyRepeat::No) {
            playing = !playing;
        }
        if window.is_key_pressed(K::Home, KeyRepeat::No) {
            playhead = 0.0;
            wrapped = true;
        }
        if !playing {
            if window.is_key_pressed(K::Left, KeyRepeat::Yes) {
                playhead = ((playhead * fps).round() - 1.0).max(0.0) / fps;
            }
            if window.is_key_pressed(K::Right, KeyRepeat::Yes) {
                playhead = ((playhead * fps).round() + 1.0).min(stage.length * fps - 1.0) / fps;
            }
        }
        if take.is_none() && window.is_key_pressed(K::Tab, KeyRepeat::No) {
            let back = window.is_key_down(K::LeftShift) || window.is_key_down(K::RightShift);
            ji = if back {
                (ji + joints.len() - 1) % joints.len()
            } else {
                (ji + 1) % joints.len()
            };
        }
        if take.is_none() && window.is_key_pressed(K::Z, KeyRepeat::No) {
            if let Some(keys) = undo.pop() {
                doc.set_keys_json(keys);
                stage.set_keys(&doc.keys()?)?;
                keys_version += 1;
                takes_unsaved += 1;
                note = "undone".into();
            } else {
                note = "nothing to undo".into();
            }
        }
        if take.is_none() && window.is_key_pressed(K::S, KeyRepeat::No) {
            doc.save(&opts.scene)?;
            takes_unsaved = 0;
            note = format!("saved {}", opts.scene.display());
            eprintln!("bent: {note}");
        }
        if window.is_key_pressed(K::Escape, KeyRepeat::No) {
            if takes_unsaved == 0 || quit_warned {
                break;
            }
            quit_warned = true;
            note = "not saved: S saves, Esc again quits".into();
        }

        // The take.
        let j = &joints[ji];
        let d = ((playhead * fps).floor() as u32).min((stage.length * fps) as u32 - 1);
        let t = d as f32 / fps;
        let mouse_y = window
            .get_mouse_pos(MouseMode::Clamp)
            .map_or(0.0, |(_, y)| y);
        let up = window.is_key_down(K::Up);
        let down = window.is_key_down(K::Down);
        let held = window.get_mouse_down(MouseButton::Left) || up || down;
        if let Some(tk) = &mut take
            && (wrapped || !held || !playing)
        {
            // The take ends at the end of the loop too, so that it does
            // not run on over the start.
            let samples = std::mem::take(&mut tk.samples);
            take = None;
            stage.live = None;
            if !samples.is_empty() {
                let mut keys = doc.keys_json();
                undo.push(keys.clone());
                apply_take(&mut keys, &j.who, &j.name, &samples);
                doc.set_keys_json(keys);
                stage.set_keys(&doc.keys()?)?;
                keys_version += 1;
                takes_unsaved += 1;
                quit_warned = false;
                note = format!("take of {}: {:.2} s to {:.2} s", j.name, samples[0].0, t);
            }
        } else if take.is_none() && held && playing && !wrapped {
            let base = stage.cast[j.member].parts[j.part].ch.turn.at(t, [0.0, 0.0])[0];
            take = Some(Take {
                base,
                press_y: mouse_y,
                keyed: 0.0,
                value: base,
                samples: Vec::new(),
            });
        }
        if let Some(tk) = &mut take {
            if up {
                tk.keyed -= KEY_SPEED * dt;
            }
            if down {
                tk.keyed += KEY_SPEED * dt;
            }
            // Up turns counterclockwise (a negative angle).
            tk.value = tk.base - (tk.press_y - mouse_y) * MOUSE_GAIN + tk.keyed;
            if tk.samples.last().is_none_or(|s| s.0 != t) {
                tk.samples.push((t, tk.value));
            }
            stage.live = Some((j.member, j.part, tk.value));
        }

        // Draw only when the picture changes.
        let state = (d, stage.live, ji, keys_version);
        if drawn != Some(state) {
            draw_layers(&stage, &layers, t, &mut pix);
            grain.apply(&mut pix);
            to_buffer(&pix, &mut buf);
            let (px, py) = stage.pin_at(j.member, j.part, t, w);
            mark(&mut buf, w, h, px, py, take.is_some());
            time_bar(&mut buf, w, h, t / stage.length);
            drawn = Some(state);
            redraws += 1;
        }
        window
            .update_with_buffer(&buf, w as usize, h as usize)
            .map_err(|e| e.to_string())?;

        let since = rate_since.elapsed().as_secs_f32();
        if since >= 1.0 {
            rate = redraws as f32 / since;
            redraws = 0;
            rate_since = Instant::now();
        }
        if log_at.elapsed() >= Duration::from_secs(10) {
            log_at = Instant::now();
            eprintln!("bent: the window draws {rate:.0} pictures each second");
        }
        if title_at.elapsed() >= Duration::from_millis(250) {
            title_at = Instant::now();
            let state = match (&take, playing) {
                (Some(_), _) => "RECORDING",
                (None, true) => "playing",
                (None, false) => "paused",
            };
            let unsaved = if takes_unsaved > 0 { ", not saved" } else { "" };
            window.set_title(&format!(
                "bent puppet: {} ({}/{}) | {state} {:.2}/{:.1} s | {rate:.0} fps | {} takes{unsaved} | {note}",
                j.name,
                ji + 1,
                joints.len(),
                t,
                stage.length,
                undo.len(),
            ));
        }
    }
    if takes_unsaved > 0 {
        eprintln!("bent: quit without saving the last takes");
    }
    Ok(())
}

/// Draws 3 seconds of drawings without a window and prints the speed.
/// It also checks that the layers draw what the renderer draws.
fn bench(stage: &Stage, layers: &[Layer], grain: &Grain, pix: &mut Pixmap) -> Result<(), String> {
    let n = (3.0 * stage.drawn_fps as f32) as u32;
    let start = Instant::now();
    for d in 0..n {
        draw_layers(stage, layers, d as f32 / stage.drawn_fps as f32, pix);
        grain.apply(pix);
    }
    let s = start.elapsed().as_secs_f32();
    let mut full = Pixmap::new(pix.width(), pix.height()).expect("non-zero size");
    let t = (n - 1) as f32 / stage.drawn_fps as f32;
    stage.draw(t, &mut full);
    draw_layers(stage, layers, t, pix);
    let most = full
        .data()
        .iter()
        .zip(pix.data())
        .map(|(a, b)| a.abs_diff(*b))
        .max()
        .unwrap_or(0);
    eprintln!(
        "bent: {} layers; the largest difference from the renderer is {most} of 255",
        layers.len()
    );
    eprintln!(
        "bent: {n} drawings at {} x {} in {s:.2} s: {:.1} drawings each second ({:.0} for 1:1 time; the stage is {STAGE_W} wide)",
        pix.width(),
        pix.height(),
        n as f32 / s,
        stage.drawn_fps
    );
    Ok(())
}

/// The pixmap to the window's 0RGB buffer. The paper is opaque, so the
/// premultiplied colours are the colours.
fn to_buffer(pix: &Pixmap, buf: &mut [u32]) {
    for (o, p) in buf.iter_mut().zip(pix.pixels()) {
        *o = (p.red() as u32) << 16 | (p.green() as u32) << 8 | p.blue() as u32;
    }
}

const RED: u32 = 0xE0_2020;

/// A red ring on the pin of the joint. A filled dot while recording.
fn mark(buf: &mut [u32], w: u32, h: u32, x: f32, y: f32, filled: bool) {
    let r = 7.0f32;
    for dy in -9..=9 {
        for dx in -9..=9 {
            let (px, py) = (x as i32 + dx, y as i32 + dy);
            if px < 0 || py < 0 || px >= w as i32 || py >= h as i32 {
                continue;
            }
            let dist = ((dx * dx + dy * dy) as f32).sqrt();
            if (filled && dist <= r) || (dist - r).abs() < 1.2 {
                buf[(py as u32 * w + px as u32) as usize] = RED;
            }
        }
    }
}

/// A thin bar on the bottom edge: how far the scene has played.
fn time_bar(buf: &mut [u32], w: u32, h: u32, p: f32) {
    let end = (p.clamp(0.0, 1.0) * w as f32) as u32;
    for y in h.saturating_sub(4)..h {
        for x in 0..end {
            buf[(y * w + x) as usize] = RED;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn repo(rel: &str) -> PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR")).join(rel)
    }

    #[test]
    fn a_save_without_takes_keeps_the_file() {
        // A scene that a script wrote. A save writes a hand-written scene
        // in the same layout as the scripts.
        let scene = "scenes/skunk.scene.json";
        let path = repo(scene);
        let doc = SceneDoc::load(&path).unwrap();
        let out =
            std::env::temp_dir().join(format!("bent-puppet-test-{}.json", std::process::id()));
        doc.save(&out).unwrap();
        let same = std::fs::read(&out).unwrap() == std::fs::read(&path).unwrap();
        std::fs::remove_file(&out).unwrap();
        assert!(same, "{scene} changed");
    }

    #[test]
    fn a_take_changes_the_drawing() {
        let path = repo("scenes/shapes.scene.json");
        let mut doc = SceneDoc::load(&path).unwrap();
        let mut stage = Stage::load(&path).unwrap();
        let j = joints(&stage).into_iter().next().expect("a joint");
        let draw = |stage: &Stage| {
            let mut pix = Pixmap::new(160, 120).unwrap();
            stage.draw(0.5, &mut pix);
            pix.data().to_vec()
        };
        let before = draw(&stage);
        let mut keys = doc.keys_json();
        let samples: Vec<(f32, f32)> = (0..10).map(|i| (i as f32 * 0.1, i as f32 * 8.0)).collect();
        apply_take(&mut keys, &j.who, &j.name, &samples);
        doc.set_keys_json(keys);
        stage.set_keys(&doc.keys().unwrap()).unwrap();
        assert_ne!(before, draw(&stage));
    }

    #[test]
    fn thin_keeps_corners_and_drops_lines() {
        let s: Vec<(f32, f32)> = (0..=20)
            .map(|i| {
                let t = i as f32 / 10.0;
                (t, if t <= 1.0 { t * 30.0 } else { 30.0 })
            })
            .collect();
        let k = thin(&s, 0.5);
        assert_eq!(k, vec![(0.0, 0.0), (1.0, 30.0), (2.0, 30.0)]);
    }

    #[test]
    fn a_take_replaces_the_old_turn_keys_in_its_time() {
        let mut keys = vec![
            json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 5}),
            json!({"t": 2.0, "who": "s", "part": "jaw", "turn": 9, "scale": 1.1}),
            json!({"t": 2.0, "who": "s", "part": "tail", "turn": 9}),
            json!({"t": 4.0, "who": "s", "part": "jaw", "turn": 0}),
        ];
        apply_take(
            &mut keys,
            "s",
            "jaw",
            &[(1.5, 0.0), (2.0, 10.0), (2.5, 20.0)],
        );
        // The jaw key at 1.0 and 4.0 stay; the one at 2.0 keeps its scale.
        assert_eq!(keys[0]["t"], json!(1.0));
        assert_eq!(
            keys[1],
            json!({"t": 2.0, "who": "s", "part": "jaw", "scale": 1.1})
        );
        assert_eq!(keys[2]["part"], json!("tail"));
        assert_eq!(keys[3]["t"], json!(4.0));
        // A straight line thins to two keys.
        assert_eq!(keys.len(), 6);
        assert_eq!(keys[4]["take"], json!("jaw-1"));
        assert_eq!(keys[5]["turn"], json!(20.0));
        apply_take(&mut keys, "s", "jaw", &[(3.0, 1.0)]);
        assert_eq!(keys.last().unwrap()["take"], json!("jaw-2"));
    }
}
