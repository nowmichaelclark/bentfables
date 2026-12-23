//! Cut out > New puppet from a photo (B-020). Pick a photo, fill in its
//! source and licence, and the app runs `bent cut new` and `bent cut mask`:
//! the same commands that Claude runs. The view shows the model's mask
//! over the photo. Mikey fixes the edge with a brush: the left button adds
//! to the figure, the right button takes away. Save writes the strokes to
//! `brush.json` and runs `bent cut preview`. The second view shows the
//! cut-out on a dark ground with the fringe step of `bent cut parts`
//! (B-015), so a white rim shows before the parts are cut.
//!
//! The second step, The parts (B-021, `parts.rs`): Mikey draws the outline
//! of each part and places the pin of its joint. Cut the parts writes the
//! `parts` of `cut.json` and runs `bent cut parts`, then `bent cut limits`:
//! Claude's first limits (D16). Mikey changes them later in Puppet mode.
//!
//! Move to a bigger copy (B-029) picks a bigger copy of the same photo and
//! runs `bent cut bigger`: the strokes, the outlines and the pins scale to
//! it, and the parts are cut again. The scenes that use the figure are
//! fitted, so they look the same; the app opens the open scene again.
//!
//! The view works on a small copy of the photo (at most `VIEW_MAX` px on
//! the long side). The strokes are kept in picture pixels.

mod form;
#[cfg(test)]
mod tests;
mod view;

use super::commons;
use super::parts::Parts;
use crate::backdrop::{LICENCES, Source, good_name, write_json};
use crate::commons::{Found, licence_index};
use crate::cut::brush::{self, Stroke};
use crate::cut::fringe::{self, Fringe};
use crate::cut::pil::{self, Filter, Img};
use crate::cut::{decode, load_source, read_json, read_png_file};
use eframe::egui;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::time::Duration;

/// The long side of the small copy in the view.
const VIEW_MAX: usize = 2048;
/// The brush radius at the start, as a part of the photo's long side.
const BRUSH_OF_SIDE: f64 = 0.006;
/// The largest zoom, in screen px for each px of the small copy.
const ZOOM_MAX: f32 = 8.0;

/// What the editor asks the app to do.
pub enum Done {
    Stay,
    Close,
    /// Close, and add the rig to the open scene.
    AddPuppet(PathBuf),
    /// The figure moved to a bigger copy (B-029): open the scene again.
    Moved,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Step {
    /// The edge: the mask and the brush (B-020).
    Edge,
    /// The parts and the pins (B-021).
    Parts,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Show {
    /// The photo, with the background in red.
    Mask,
    /// The cut-out on a dark ground, with the fringe step.
    Cut,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Kind {
    New,
    Mask,
    Ink,
    Poses,
    Preview,
    Parts,
    Limits,
    Bigger,
}

struct Job {
    child: Child,
    kind: Kind,
}

pub struct Editor {
    /// The figure folder, relative to the repo (`assets/<name>`), once it
    /// is made. None while the source form is open.
    rel: Option<String>,
    /// The picked photo (for `bent cut new`).
    picture: PathBuf,
    name: String,
    source: Source,
    licence: usize,
    /// The full size of the photo in px.
    w: usize,
    h: usize,
    /// The small RGB copy, and its size over the full size.
    small: Img,
    k: f64,
    /// The model's mask on the small copy, and the same with the strokes.
    model: Option<Img>,
    mask: Option<Img>,
    strokes: Vec<Stroke>,
    /// The number of strokes in brush.json.
    saved: usize,
    /// The strokes were changed after the last save (an undo too).
    dirty: bool,
    /// The stroke that the mouse draws now.
    current: Option<Stroke>,
    /// The brush radius in picture px.
    r: f64,
    show: Show,
    fringe: Option<Fringe>,
    /// An ink drawing on clear paper: no model (B-049). With the gap in
    /// its outline that is closed.
    ink: bool,
    gap: usize,
    /// The puppet at its limits, and its faults (B-049).
    poses: Option<(egui::TextureHandle, Vec<String>)>,
    /// 1 fits the photo in the view. The centre of the view in small px.
    zoom: f32,
    centre: egui::Pos2,
    pan: Option<egui::Pos2>,
    texture: Option<egui::TextureHandle>,
    stale: bool,
    job: Option<Job>,
    line: Option<String>,
    error: Option<String>,
    /// A Close with unsaved strokes asks once.
    asked_close: bool,
    step: Step,
    /// The parts of cut.json, once the figure folder is made.
    parts: Option<Parts>,
    /// The dialog that picks a bigger copy of the photo (B-029).
    bigger: crate::app::backdrop::Picker,
    /// Why Move to a bigger copy is off now (the app sets it each frame:
    /// a scene with changes that are not saved).
    pub no_bigger: Option<String>,
    /// The move is done: the app opens the scene again.
    moved: bool,
    /// Fill in from Commons: the `bent commons` job.
    commons: crate::app::commons::Lookup,
}

impl Editor {
    fn blank(picture: &Path, rgb: &Img) -> Editor {
        let (w, h) = (rgb.w, rgb.h);
        let long = w.max(h);
        let k = (VIEW_MAX as f64 / long as f64).min(1.0);
        let (sw, sh) = (
            ((w as f64 * k).round() as usize).max(1),
            ((h as f64 * k).round() as usize).max(1),
        );
        let small = if k < 1.0 {
            pil::resize(rgb, sw, sh, Filter::Bilinear)
        } else {
            rgb.clone()
        };
        Editor {
            rel: None,
            picture: picture.to_path_buf(),
            name: String::new(),
            source: Source::default(),
            licence: LICENCES.len(),
            w,
            h,
            k: small.w as f64 / w as f64,
            centre: egui::pos2(small.w as f32 / 2.0, small.h as f32 / 2.0),
            small,
            model: None,
            mask: None,
            strokes: Vec::new(),
            saved: 0,
            dirty: false,
            current: None,
            r: (long as f64 * BRUSH_OF_SIDE).round().max(2.0),
            show: Show::Mask,
            fringe: Fringe::from_json(&serde_json::Value::Null, long),
            ink: false,
            gap: 4,
            poses: None,
            zoom: 1.0,
            pan: None,
            texture: None,
            stale: true,
            job: None,
            line: None,
            error: None,
            asked_close: false,
            step: Step::Edge,
            parts: None,
            bigger: Default::default(),
            no_bigger: None,
            moved: false,
            commons: Default::default(),
        }
    }

    /// A new figure from a photo: the source form comes first.
    pub fn new_from(picture: &Path) -> Result<Editor, String> {
        let bytes = std::fs::read(picture).map_err(|e| format!("{}: {e}", picture.display()))?;
        let rgb = decode(&bytes).map_err(|e| format!("{}: {e}", picture.display()))?;
        if rgb.w < 200 || rgb.h < 200 {
            return Err(format!(
                "the photo is {} x {}: too small for a puppet",
                rgb.w, rgb.h
            ));
        }
        let mut ed = Editor::blank(picture, &rgb);
        ed.name = name_from(picture);
        let stem = picture
            .file_stem()
            .map_or(String::new(), |s| s.to_string_lossy().to_lowercase());
        ed.licence = if stem.contains("pexels") {
            0
        } else if stem.contains("unsplash") {
            1
        } else {
            LICENCES.len()
        };
        Ok(ed)
    }

    /// Fill in from Commons is done: fill in the source, and open the
    /// largest copy in place of the picked photo.
    pub(super) fn take_commons(&mut self, f: Found) {
        self.error = None;
        if let Some(path) = commons::picture(&f) {
            match Editor::new_from(&path) {
                Ok(mut ed) => {
                    // Keep a name that Mikey typed.
                    if self.name.trim() != name_from(&self.picture) {
                        ed.name = self.name.clone();
                    }
                    ed.source = self.source.clone();
                    // A new picture: Mikey checks it again (D6).
                    ed.source.not_ai = false;
                    *self = ed;
                }
                Err(e) => {
                    self.error = Some(e);
                    return;
                }
            }
        }
        self.source.page = f.page.clone();
        if !f.author.is_empty() {
            self.source.author = f.author.clone();
        }
        self.source.what = f.what.clone();
        self.licence = licence_index(&f);
        self.line = Some(commons::line(&f));
    }

    /// A figure folder that has a cut.json: its photo, mask and strokes.
    pub fn open(root: &Path, dir: &Path) -> Result<Editor, String> {
        let cut = read_json(&dir.join("cut.json"))?;
        let rgb = load_source(&cut, dir)?;
        let mut ed = Editor::blank(dir, &rgb);
        drop(rgb);
        ed.fringe = Fringe::from_json(&cut["options"]["fringe"], ed.w.max(ed.h));
        ed.ink = cut["options"]["mask"]
            .as_str()
            .is_some_and(|m| m.starts_with("fill"));
        let rel = dir.strip_prefix(root).unwrap_or(dir);
        ed.rel = Some(rel.display().to_string());
        ed.name = dir
            .file_name()
            .map_or(String::new(), |n| n.to_string_lossy().into_owned());
        ed.strokes = brush::read(dir)?;
        ed.saved = ed.strokes.len();
        ed.parts = Some(Parts::from_cut(&cut));
        ed.read_limits(root);
        if dir.join("mask.png").exists() {
            ed.load_mask(root)?;
        } else {
            ed.line = Some("No mask yet: press Find the figure.".into());
        }
        Ok(ed)
    }

    fn dir(&self, root: &Path) -> Option<PathBuf> {
        self.rel.as_ref().map(|r| root.join(r))
    }

    /// Reads mask.png into the small copy, and puts the strokes on it.
    fn load_mask(&mut self, root: &Path) -> Result<(), String> {
        let dir = self.dir(root).ok_or("no figure folder")?;
        let m = read_png_file(&dir.join("mask.png"))?;
        if (m.w, m.h, m.ch) != (self.w, self.h, 1) {
            return Err("mask.png does not fit the photo: Find the figure again".into());
        }
        let small = pil::resize(&m, self.small.w, self.small.h, Filter::Bilinear);
        drop(m);
        self.model = Some(small);
        self.redo_mask();
        Ok(())
    }

    /// Repairs the joints of the parts, with the mask at full size.
    fn repair_joints(&mut self, root: &Path) -> Result<(), String> {
        let dir = self.dir(root).ok_or("no figure folder")?;
        let mut mask = read_png_file(&dir.join("mask.png"))?;
        if (mask.w, mask.h, mask.ch) != (self.w, self.h, 1) {
            return Err("mask.png does not fit the photo: Find the figure again".into());
        }
        brush::apply(&mut mask, &self.strokes);
        let n = self.parts.as_mut().map_or(0, |p| p.repair(&mask));
        self.line = Some(match n {
            0 => "No new joint to repair. Make joints with the Joint tool (J) first.".into(),
            n => format!("Repaired {n} joints. Z undoes it. Next: Cut the parts."),
        });
        Ok(())
    }

    /// The small mask again, from the model's mask and all strokes.
    fn redo_mask(&mut self) {
        let Some(model) = &self.model else { return };
        let mut m = model.clone();
        for s in &self.strokes {
            brush::paint(&mut m, &s.scaled(self.k));
        }
        self.mask = Some(m);
        self.stale = true;
    }

    /// True if the strokes changed after the last save.
    fn strokes_unsaved(&self) -> bool {
        self.dirty || self.strokes.len() != self.saved
    }

    /// True if the strokes or the parts changed after the last save.
    pub fn unsaved(&self) -> bool {
        self.strokes_unsaved() || self.parts.as_ref().is_some_and(Parts::unsaved)
    }

    pub fn busy(&self) -> bool {
        self.job.is_some()
            || self.current.is_some()
            || self.pan.is_some()
            || self.parts.as_ref().is_some_and(Parts::busy)
    }

    /// The rig file of the figure, if `bent cut parts` wrote it.
    fn rig(&self, root: &Path) -> Option<PathBuf> {
        let dir = self.dir(root)?;
        let figure = read_json(&dir.join("cut.json")).ok()?["figure"]
            .as_str()?
            .to_string();
        Some(dir.join(format!("{figure}.rig.json"))).filter(|p| p.exists())
    }

    /// The limits in the rig, to show them next to the parts.
    fn read_limits(&mut self, root: &Path) {
        let rig = self.rig(root).and_then(|r| read_json(&r).ok());
        let Some(parts) = &mut self.parts else { return };
        parts.limits = rig
            .as_ref()
            .and_then(|r| r["parts"].as_array())
            .into_iter()
            .flatten()
            .filter_map(|p| {
                let l = p["limit"].as_array()?;
                let n = |v: &serde_json::Value| v.as_f64().map_or("?".into(), |f| format!("{f}"));
                let open = if p["limit_unlocked"] == true {
                    ", unlocked"
                } else {
                    ""
                };
                Some((
                    p["name"].as_str()?.to_string(),
                    format!("{} to {}{open}", n(&l[0]), n(&l[1])),
                ))
            })
            .collect();
    }

    /// Writes the parts into cut.json. The other fields stay.
    fn write_parts(&mut self, root: &Path) -> Result<(), String> {
        let dir = self.dir(root).ok_or("no figure folder")?;
        let Some(parts) = &mut self.parts else {
            return Ok(());
        };
        let path = dir.join("cut.json");
        let mut cut = read_json(&path)?;
        cut["parts"] = parts.to_json();
        write_json(&path, &cut)?;
        parts.mark_saved();
        Ok(())
    }

    /// Cut the parts: save the strokes and the parts, then run
    /// `bent cut parts` and `bent cut limits`.
    fn cut_parts(&mut self, root: &Path) {
        let Some(dir) = self.dir(root) else { return };
        self.error = None;
        if self.strokes_unsaved() {
            if let Err(e) = brush::write(&dir, &self.strokes) {
                self.error = Some(format!("not saved: {e}"));
                return;
            }
            self.saved = self.strokes.len();
            self.dirty = false;
        }
        if let Err(e) = self.write_parts(root) {
            self.error = Some(format!("not saved: {e}"));
            return;
        }
        let rel = self.rel.clone().unwrap_or_default();
        self.run(root, Kind::Parts, vec!["parts".into(), rel]);
    }

    // ------------------------------------------------------------ jobs

    fn run(&mut self, root: &Path, kind: Kind, args: Vec<String>) {
        let exe = std::env::current_exe().unwrap_or_else(|_| PathBuf::from("bent"));
        eprintln!("bent: bent cut {}", args.join(" "));
        match Command::new(exe)
            .arg("cut")
            .args(&args)
            .current_dir(root)
            .stdin(Stdio::null())
            // Only `parts` prints much: a few lines, far below a pipe's size.
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
        {
            Ok(child) => {
                self.job = Some(Job { child, kind });
                self.line = Some(
                    match kind {
                        Kind::New => "making the figure folder ...",
                        Kind::Ink => "taking the paper away ...",
                        Kind::Poses => "testing the joints ...",
                        Kind::Mask => "finding the figure (about 10 s) ...",
                        Kind::Preview => "writing preview.png ...",
                        Kind::Parts => "cutting the parts (about 10 s) ...",
                        Kind::Limits => "setting the first limits ...",
                        Kind::Bigger => "moving to the bigger copy (about 10 s) ...",
                    }
                    .into(),
                );
            }
            Err(e) => self.error = Some(format!("cannot start bent cut: {e}")),
        }
    }

    fn make(&mut self, root: &Path) {
        self.error = None;
        self.source.licence = LICENCES.get(self.licence).map_or("", |l| l).to_string();
        let name = self.name.trim().to_string();
        if !good_name(&name) {
            self.error = Some("the name: use only a to z, 0 to 9 and '-'".into());
            return;
        }
        if let Err(e) = self.source.check() {
            self.error = Some(e);
            return;
        }
        let rel = format!("assets/{name}");
        let mut args = vec![
            "new".into(),
            rel,
            "--picture".into(),
            self.picture.display().to_string(),
        ];
        args.extend(self.source.args());
        self.run(root, Kind::New, args);
    }

    fn find(&mut self, root: &Path) {
        let Some(rel) = self.rel.clone() else { return };
        self.error = None;
        if self.ink {
            let gap = self.gap.to_string();
            let args = vec!["ink".into(), rel, "--gap".into(), gap];
            return self.run(root, Kind::Ink, args);
        }
        self.run(root, Kind::Mask, vec!["mask".into(), rel]);
    }

    pub fn save(&mut self, root: &Path) {
        let Some(dir) = self.dir(root) else { return };
        self.error = None;
        if self.parts.as_ref().is_some_and(Parts::unsaved) {
            match self.write_parts(root) {
                Ok(()) => self.line = Some("saved the parts in cut.json".into()),
                Err(e) => {
                    self.error = Some(format!("not saved: {e}"));
                    return;
                }
            }
        }
        if !self.strokes_unsaved() {
            return;
        }
        match brush::write(&dir, &self.strokes) {
            Ok(()) => {
                self.saved = self.strokes.len();
                self.dirty = false;
                let rel = self.rel.clone().unwrap_or_default();
                if dir.join("mask.png").exists() {
                    self.run(root, Kind::Preview, vec!["preview".into(), rel]);
                }
            }
            Err(e) => self.error = Some(format!("not saved: {e}")),
        }
    }

    /// Opens the dialog for a bigger copy of the photo (B-029).
    pub(super) fn pick_bigger(&mut self) {
        self.error = None;
        if let Err(e) = self.bigger.start("A bigger copy of the same photo") {
            self.error = Some(e);
        }
    }

    /// True once after the move to a bigger copy.
    pub(super) fn take_moved(&mut self) -> bool {
        std::mem::take(&mut self.moved)
    }

    /// Checks the dialog and the `bent cut` job.
    pub fn poll(&mut self, ctx: &egui::Context, root: &Path) {
        match self.commons.poll(ctx) {
            Some(Ok(f)) => self.take_commons(f),
            Some(Err(e)) => self.error = Some(e),
            None => {}
        }
        if let Some(picture) = self.bigger.poll(ctx)
            && let Some(rel) = self.rel.clone()
        {
            let args = vec![
                "bigger".into(),
                rel,
                "--picture".into(),
                picture.display().to_string(),
            ];
            self.run(root, Kind::Bigger, args);
        }
        let Some(job) = &mut self.job else { return };
        let status = match job.child.try_wait() {
            Ok(None) => {
                ctx.request_repaint_after(Duration::from_millis(300));
                return;
            }
            Ok(Some(s)) => s,
            Err(e) => {
                self.job = None;
                self.line = None;
                self.error = Some(format!("bent cut: {e}"));
                return;
            }
        };
        let mut err = String::new();
        if let Some(mut s) = job.child.stderr.take() {
            let _ = s.read_to_string(&mut err);
        }
        let mut out = String::new();
        if let Some(mut s) = job.child.stdout.take() {
            let _ = s.read_to_string(&mut out);
        }
        let kind = job.kind;
        self.job = None;
        let line = self.line.take();
        if !status.success() {
            let first = err
                .lines()
                .find(|l| l.starts_with("bent cut:"))
                .or(err.lines().find(|l| !l.trim().is_empty()))
                .unwrap_or("it stopped");
            self.error = Some(format!("not done: {first}"));
            return;
        }
        match kind {
            Kind::New => {
                self.rel = Some(format!("assets/{}", self.name.trim()));
                if let Some(dir) = self.dir(root) {
                    // A folder of the same photo may have strokes already.
                    match brush::read(&dir) {
                        Ok(s) => {
                            self.saved = s.len();
                            self.strokes = s;
                        }
                        Err(e) => self.error = Some(e),
                    }
                    match read_json(&dir.join("cut.json")) {
                        Ok(cut) => self.parts = Some(Parts::from_cut(&cut)),
                        Err(e) => self.error = Some(e),
                    }
                    self.read_limits(root);
                }
                self.find(root);
            }
            Kind::Mask | Kind::Ink => {
                // An ink drawing has no fringe step.
                self.fringe = match self.ink {
                    true => None,
                    false => Fringe::from_json(&serde_json::Value::Null, self.w.max(self.h)),
                };
                match self.load_mask(root) {
                    Ok(()) => self.line = Some(
                        "The red part is not the figure. Fix the edge with the brush, then Save."
                            .into(),
                    ),
                    Err(e) => self.error = Some(e),
                }
            }
            Kind::Preview => {
                self.line = Some(format!(
                    "saved {} strokes in {}/brush.json, and preview.png",
                    self.strokes.len(),
                    self.rel.as_deref().unwrap_or("")
                ))
            }
            Kind::Parts => {
                if let Some(parts) = &mut self.parts {
                    parts.patches = patch_lines(&out);
                }
                let rel = self.rel.clone().unwrap_or_default();
                self.run(root, Kind::Limits, vec!["limits".into(), rel]);
            }
            Kind::Bigger => {
                let Some(dir) = self.dir(root) else { return };
                match Editor::open(root, &dir) {
                    Ok(mut ed) => {
                        ed.step = self.step;
                        ed.moved = true;
                        ed.line = Some(bigger_line(&out));
                        *self = ed;
                    }
                    Err(e) => self.error = Some(e),
                }
            }
            Kind::Limits => {
                self.read_limits(root);
                let n = self.parts.as_ref().map_or(0, |p| p.list.len());
                let patches = match self.parts.as_ref().map_or(0, |p| p.patches.len()) {
                    0 => String::new(),
                    1 => " One hole has a paper patch.".into(),
                    k => format!(" {k} holes have a paper patch."),
                };
                self.line = Some(format!(
                    "Cut {n} parts into {}/. Each joint has a limit: Claude's first \
                     guess (D16). Change it in Puppet mode: drag a yellow line.{patches}",
                    self.rel.as_deref().unwrap_or("")
                ));
                let rel = self.rel.clone().unwrap_or_default();
                let line = self.line.take();
                self.run(root, Kind::Poses, vec!["poses".into(), rel]);
                self.line = line;
            }
            Kind::Poses => {
                let png = self.dir(root).map(|d| d.join("poses.png"));
                let img = png.and_then(|p| picture_of(&p));
                let faults = out
                    .lines()
                    .filter_map(|l| l.strip_prefix("fault: "))
                    .map(String::from)
                    .collect();
                self.poses = img.map(|i| {
                    let t = ctx.load_texture("poses", i, egui::TextureOptions::LINEAR);
                    (t, faults)
                });
                // The line of the cut stays.
                self.line = line;
            }
        }
    }
}

/// A PNG file as a picture for the panel.
fn picture_of(png: &Path) -> Option<egui::ColorImage> {
    let i = decode(&std::fs::read(png).ok()?).ok()?;
    Some(egui::ColorImage::from_rgb([i.w, i.h], &i.data))
}

/// The figure name from a file name: up to three words, no numbers alone,
/// no "pexels" or "unsplash".
fn name_from(picture: &Path) -> String {
    let stem = picture
        .file_stem()
        .map_or(String::new(), |s| s.to_string_lossy().to_lowercase());
    stem.chars()
        .map(|c| if c.is_ascii_alphanumeric() { c } else { '-' })
        .collect::<String>()
        .split('-')
        .filter(|p| !p.is_empty() && p.chars().any(|c| !c.is_ascii_digit()))
        .filter(|p| *p != "pexels" && *p != "unsplash")
        .take(3)
        .collect::<Vec<_>>()
        .join("-")
}

/// What `bent cut bigger` did, in one line for the side panel.
fn bigger_line(out: &str) -> String {
    let size = out
        .lines()
        .find_map(|l| l.strip_prefix("bigger: ")?.split_once("(from "))
        .map_or(String::new(), |(_, s)| s.trim_end_matches(')').to_string());
    let fitted: Vec<&str> = out
        .lines()
        .filter_map(|l| l.strip_prefix("fitted "))
        .collect();
    let scenes = match fitted.len() {
        0 => " No scene in scenes/ uses it.".to_string(),
        n => format!(
            " Fitted {n} scene{} so {} looks the same: {}.",
            if n == 1 { "" } else { "s" },
            if n == 1 { "it" } else { "they" },
            fitted.join("; ")
        ),
    };
    format!("Moved {size}, and cut the parts again. The limits stayed.{scenes}")
}

/// The patches that `bent cut parts` printed (B-026): lines
/// `patch under <part>: grey <g> (...)`.
fn patch_lines(out: &str) -> Vec<(String, f64)> {
    out.lines()
        .filter_map(|l| {
            let (name, rest) = l.strip_prefix("patch under ")?.split_once(": grey ")?;
            let g = rest.split_whitespace().next()?.parse().ok()?;
            Some((name.to_string(), g))
        })
        .collect()
}
