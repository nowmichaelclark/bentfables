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
//! The view works on a small copy of the photo (at most `VIEW_MAX` px on
//! the long side). The strokes are kept in picture pixels.

use super::parts::Parts;
use crate::backdrop::{LICENCES, Source, good_name, write_json};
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
    Preview,
    Parts,
    Limits,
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
        let stem = picture
            .file_stem()
            .map_or(String::new(), |s| s.to_string_lossy().to_lowercase());
        ed.name = stem
            .chars()
            .map(|c| if c.is_ascii_alphanumeric() { c } else { '-' })
            .collect::<String>()
            .split('-')
            .filter(|p| !p.is_empty() && p.chars().any(|c| !c.is_ascii_digit()))
            .filter(|p| *p != "pexels" && *p != "unsplash")
            .take(3)
            .collect::<Vec<_>>()
            .join("-");
        ed.licence = if stem.contains("pexels") {
            0
        } else if stem.contains("unsplash") {
            1
        } else {
            LICENCES.len()
        };
        Ok(ed)
    }

    /// A figure folder that has a cut.json: its photo, mask and strokes.
    pub fn open(root: &Path, dir: &Path) -> Result<Editor, String> {
        let cut = read_json(&dir.join("cut.json"))?;
        let rgb = load_source(&cut, dir)?;
        let mut ed = Editor::blank(dir, &rgb);
        drop(rgb);
        ed.fringe = Fringe::from_json(&cut["options"]["fringe"], ed.w.max(ed.h));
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
                        Kind::Mask => "finding the figure (about 10 s) ...",
                        Kind::Preview => "writing preview.png ...",
                        Kind::Parts => "cutting the parts (about 10 s) ...",
                        Kind::Limits => "setting the first limits ...",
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

    /// Checks the `bent cut` job.
    pub fn poll(&mut self, ctx: &egui::Context, root: &Path) {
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
        self.line = None;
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
            Kind::Mask => {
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
            }
        }
    }

    // ------------------------------------------------------------ form

    /// The side panel.
    pub fn form(&mut self, ui: &mut egui::Ui, root: &Path) -> Done {
        let mut done = Done::Stay;
        ui.heading("Cut out a puppet");
        ui.label(format!("{} x {} px", self.w, self.h));
        if self.rel.is_none() {
            self.source_form(ui, root);
        } else {
            ui.horizontal(|ui| {
                let mut step = self.step;
                ui.selectable_value(&mut step, Step::Edge, "1. The edge");
                ui.selectable_value(&mut step, Step::Parts, "2. The parts");
                if step != self.step && self.current.is_none() {
                    self.step = step;
                }
            });
            ui.separator();
            match self.step {
                Step::Edge => self.brush_form(ui, root),
                Step::Parts => {
                    if let Some(rig) = self.parts_form(ui, root) {
                        done = Done::AddPuppet(rig);
                    }
                }
            }
        }
        ui.separator();
        ui.horizontal(|ui| {
            let close = egui::Button::new("Close");
            if ui.add_enabled(self.job.is_none(), close).clicked() {
                if self.unsaved() && !self.asked_close {
                    self.asked_close = true;
                } else {
                    done = Done::Close;
                }
            }
        });
        if self.asked_close && self.unsaved() {
            ui.colored_label(
                egui::Color32::from_rgb(230, 120, 40),
                "Not saved. Save, or press Close again to drop the changes.",
            );
        }
        if let Some(l) = &self.line {
            ui.label(l);
        }
        if let Some(e) = &self.error {
            ui.colored_label(egui::Color32::from_rgb(230, 40, 40), e);
        }
        done
    }

    fn source_form(&mut self, ui: &mut egui::Ui, root: &Path) {
        ui.label(
            self.picture
                .file_name()
                .map_or(String::new(), |f| f.to_string_lossy().into_owned()),
        );
        ui.separator();
        ui.label("The source (it goes in THIRD-PARTY-NOTICES.md)");
        egui::Grid::new("cut-source").num_columns(2).show(ui, |ui| {
            ui.label("Puppet name");
            ui.text_edit_singleline(&mut self.name);
            ui.end_row();
            ui.label("Page");
            ui.text_edit_singleline(&mut self.source.page)
                .on_hover_text("the web page of the photo, where its licence shows");
            ui.end_row();
            ui.label("Author");
            ui.text_edit_singleline(&mut self.source.author);
            ui.end_row();
            ui.label("What it shows");
            ui.text_edit_singleline(&mut self.source.what);
            ui.end_row();
            ui.label("Licence");
            let text = LICENCES.get(self.licence).map_or("pick one", |l| l);
            egui::ComboBox::from_id_salt("cut-licence")
                .selected_text(text)
                .show_ui(ui, |ui| {
                    for (i, l) in LICENCES.iter().enumerate() {
                        ui.selectable_value(&mut self.licence, i, *l);
                    }
                });
            ui.end_row();
        });
        ui.small("Not here: NC, ND (never), CC BY-SA (ask in a Claude session first).");
        ui.checkbox(
            &mut self.source.not_ai,
            "I checked: the photo is not AI-made (D6)",
        );
        let name = self.name.trim();
        if good_name(name) {
            ui.small(format!("Makes assets/{name}/"));
            if root.join("assets").join(name).join("cut.json").exists() {
                ui.colored_label(
                    egui::Color32::from_rgb(230, 120, 40),
                    "That figure exists. If it has the same photo, its strokes stay.",
                );
            }
        }
        ui.separator();
        let b = egui::Button::new("Make the folder and find the figure");
        if ui.add_enabled(self.job.is_none(), b).clicked() {
            self.make(root);
        }
    }

    fn brush_form(&mut self, ui: &mut egui::Ui, root: &Path) {
        ui.label(format!("assets/{}/", self.name));
        ui.separator();
        ui.horizontal(|ui| {
            let mut show = self.show;
            ui.radio_value(&mut show, Show::Mask, "Mask over the photo");
            ui.radio_value(&mut show, Show::Cut, "Cut-out on dark");
            if show != self.show {
                self.show = show;
                self.stale = true;
            }
        });
        if self.show == Show::Cut {
            ui.small(match &self.fringe {
                Some(f) => format!(
                    "With the fringe step (band {} px), as bent cut parts does it. \
                     The colours are the photo's: the parts are black and white later.",
                    f.band
                ),
                None => "The fringe step is off in cut.json.".into(),
            });
        }
        ui.separator();
        let long = self.w.max(self.h) as f64;
        ui.add(
            egui::Slider::new(&mut self.r, 1.0..=(long * 0.05).round())
                .logarithmic(true)
                .text("brush (px)")
                .fixed_decimals(0),
        );
        ui.small(
            "Left button: add to the figure. Right button: take away.\n\
             Wheel: zoom. Middle button: move the view.\n\
             [ and ]: brush size. Z: undo. 0: fit the photo.",
        );
        ui.separator();
        let n = self.strokes.len();
        ui.label(match (n, self.unsaved()) {
            (0, false) => "No strokes.".to_string(),
            (n, false) => format!("{n} strokes, saved."),
            (n, true) => format!("{n} strokes, not saved."),
        });
        ui.horizontal(|ui| {
            let idle = self.job.is_none();
            if ui
                .add_enabled(idle && n > 0, egui::Button::new("Undo").shortcut_text("Z"))
                .clicked()
            {
                self.undo();
            }
            if ui
                .add_enabled(idle && self.unsaved(), egui::Button::new("Save"))
                .clicked()
            {
                self.save(root);
            }
        });
        ui.separator();
        let again = if self.model.is_some() {
            "Find the figure again (the strokes stay)"
        } else {
            "Find the figure"
        };
        if ui
            .add_enabled(self.job.is_none(), egui::Button::new(again))
            .clicked()
        {
            self.find(root);
        }
        ui.small("Next: 2. The parts.");
    }

    /// The side panel of the parts step. Returns the rig to add to the
    /// scene, if Mikey asks for that.
    fn parts_form(&mut self, ui: &mut egui::Ui, root: &Path) -> Option<PathBuf> {
        let idle = self.job.is_none();
        let Some(parts) = &mut self.parts else {
            ui.label("No cut.json.");
            return None;
        };
        parts.form(ui, idle);
        let ok = parts.problems().is_empty();
        let unsaved = parts.unsaved();
        ui.separator();
        ui.horizontal(|ui| {
            if ui
                .add_enabled(idle && unsaved, egui::Button::new("Save"))
                .on_hover_text("write the parts into cut.json")
                .clicked()
            {
                self.save(root);
            }
            let cut = egui::Button::new("Cut the parts");
            if ui
                .add_enabled(idle && ok && self.model.is_some(), cut)
                .on_hover_text(
                    "save, run bent cut parts, and let Claude's rules set the first limits",
                )
                .clicked()
            {
                self.cut_parts(root);
            }
        });
        let rig = self.rig(root)?;
        let add = egui::Button::new("Add the puppet to the scene");
        if ui.add_enabled(idle, add).clicked() {
            return Some(rig);
        }
        None
    }

    fn undo(&mut self) {
        if self.strokes.pop().is_some() {
            self.dirty = true;
            self.redo_mask();
        }
    }

    // ------------------------------------------------------------ view

    /// The texture of the view.
    fn image(&self) -> egui::ColorImage {
        let size = [self.small.w, self.small.h];
        let rgb = &self.small.data;
        let Some(mask) = &self.mask else {
            let px = rgb.chunks_exact(3);
            let pixels = px
                .map(|p| egui::Color32::from_rgb(p[0], p[1], p[2]))
                .collect();
            return egui::ColorImage::new(size, pixels);
        };
        match self.show {
            Show::Mask => {
                // The background goes towards red, by how sure the mask is.
                let pixels = rgb
                    .chunks_exact(3)
                    .zip(&mask.data)
                    .map(|(p, &m)| {
                        let t = (255 - m) as u32 * 150 / 255;
                        let mix = |v: u8, to: u32| ((v as u32 * (255 - t) + to * t) / 255) as u8;
                        egui::Color32::from_rgb(mix(p[0], 230), mix(p[1], 30), mix(p[2], 30))
                    })
                    .collect();
                egui::ColorImage::new(size, pixels)
            }
            Show::Cut => {
                let (img, alpha) = self.cut_look(mask);
                let ground = 34u32;
                let pixels = img
                    .data
                    .chunks_exact(3)
                    .zip(&alpha.data)
                    .map(|(p, &a)| {
                        let a = a as u32;
                        let mix = |v: u8| ((v as u32 * a + ground * (255 - a)) / 255) as u8;
                        egui::Color32::from_rgb(mix(p[0]), mix(p[1]), mix(p[2]))
                    })
                    .collect();
                egui::ColorImage::new(size, pixels)
            }
        }
    }

    /// The small copy as `bent cut parts` cuts it: the smoothed hard edge
    /// (`smooth` 2 px, scaled) and the fringe step, at the view's scale.
    fn cut_look(&self, mask: &Img) -> (Img, Img) {
        let mut rgb = self.small.clone();
        let mut hard = mask.clone();
        let smooth = (2.0 * self.k) as f32;
        if smooth > 0.2 {
            pil::gaussian_blur(&mut hard, smooth);
        }
        hard.threshold(128);
        let mut alpha = hard.clone();
        if let Some(f) = &self.fringe {
            let small = Fringe {
                band: (f.band as f64 * self.k).max(1.0) as f32,
                chroma: f.chroma,
            };
            let edge = fringe::apply(&mut rgb, mask, &hard, &small);
            for (a, e) in alpha.data.iter_mut().zip(&edge.data) {
                *a = ((*a as u32 * *e as u32) / 255) as u8;
            }
        }
        (rgb, alpha)
    }

    /// The photo, the mask and the brush. The mouse paints here.
    pub fn view(&mut self, ui: &mut egui::Ui) {
        // While a stroke is drawn, the cut-out look waits for its end.
        let drawing = self.current.is_some() && self.show == Show::Cut;
        if (self.stale && !drawing) || self.texture.is_none() {
            let image = self.image();
            match &mut self.texture {
                Some(t) => t.set(image, egui::TextureOptions::LINEAR),
                None => {
                    self.texture = Some(ui.ctx().load_texture(
                        "cutout",
                        image,
                        egui::TextureOptions::LINEAR,
                    ))
                }
            }
            self.stale = false;
        }
        let room = ui.available_size();
        let (space, response) = ui.allocate_exact_size(room, egui::Sense::click_and_drag());
        let (sw, sh) = (self.small.w as f32, self.small.h as f32);
        let fit = (room.x / sw).min(room.y / sh).max(0.01);
        let scale = fit * self.zoom;
        // Small px to the screen and back.
        let origin = space.center() - self.centre.to_vec2() * scale;
        let to_screen = |p: egui::Pos2| origin + p.to_vec2() * scale;
        let to_small = |s: egui::Pos2| ((s - origin) / scale).to_pos2();
        let rect = egui::Rect::from_min_max(
            to_screen(egui::pos2(0.0, 0.0)),
            to_screen(egui::pos2(sw, sh)),
        );
        let p = ui.painter_at(space);
        p.rect_filled(space, 0.0, egui::Color32::from_gray(20));
        if let Some(t) = &self.texture {
            let uv = egui::Rect::from_min_max(egui::pos2(0.0, 0.0), egui::pos2(1.0, 1.0));
            p.image(t.id(), rect, uv, egui::Color32::WHITE);
        }

        let mouse = ui.input(|i| i.pointer.latest_pos());
        let keys = !ui.ctx().egui_wants_keyboard_input();
        // The wheel zooms around the mouse.
        if response.hovered()
            && let Some(m) = mouse
        {
            let wheel = ui.input(|i| i.smooth_scroll_delta.y);
            if wheel != 0.0 {
                let at = to_small(m);
                let z = self.zoom * (1.0 + wheel * 0.003).clamp(0.5, 2.0);
                self.zoom = z.min(ZOOM_MAX / fit).max(1.0);
                // Keep the point under the mouse in place.
                let s = fit * self.zoom;
                self.centre = at - (m - space.center()) / s;
            }
        }
        if keys {
            ui.input(|i| {
                if i.key_pressed(egui::Key::OpenBracket) {
                    self.r = (self.r / 1.25).round().max(1.0);
                }
                if i.key_pressed(egui::Key::CloseBracket) {
                    self.r = (self.r * 1.25).round().max(self.r + 1.0);
                }
                if i.key_pressed(egui::Key::Num0) {
                    self.zoom = 1.0;
                    self.centre = egui::pos2(sw / 2.0, sh / 2.0);
                }
            });
            if self.step == Step::Parts {
                if let Some(parts) = &mut self.parts {
                    parts.keys(ui);
                }
            } else if ui.input(|i| i.key_pressed(egui::Key::Z)) && self.current.is_none() {
                self.undo();
            }
        }
        // The middle button moves the view.
        let (primary, secondary, middle) = ui.input(|i| {
            (
                i.pointer.primary_down(),
                i.pointer.secondary_down(),
                i.pointer.middle_down(),
            )
        });
        let on = response.is_pointer_button_down_on();
        if middle && on {
            if let (Some(last), Some(m)) = (self.pan, mouse) {
                self.centre -= (m - last) / scale;
            }
            self.pan = mouse;
        } else {
            self.pan = None;
        }
        self.centre.x = self.centre.x.clamp(0.0, sw);
        self.centre.y = self.centre.y.clamp(0.0, sh);

        let k = self.k;
        let to_picture = |s: egui::Pos2| {
            let q = to_small(s);
            ((q.x as f64 / k).round(), (q.y as f64 / k).round())
        };
        if self.step == Step::Parts {
            let pic_to_screen =
                |q: (f64, f64)| to_screen(egui::pos2((q.0 * k) as f32, (q.1 * k) as f32));
            let idle = self.job.is_none();
            if let Some(parts) = &mut self.parts {
                if !middle {
                    parts.mouse(ui, on, idle, &pic_to_screen, &to_picture);
                }
                parts.paint(&p, &pic_to_screen);
            }
            if self.pan.is_some() {
                ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
            } else if response.hovered() {
                ui.ctx().set_cursor_icon(egui::CursorIcon::Crosshair);
            }
            return;
        }
        // The brush paints only on a mask, and not while a job runs.
        let can = self.mask.is_some() && self.job.is_none();
        if can && on && (primary || secondary) && !middle && self.current.is_none() {
            let start = ui.input(|i| i.pointer.press_origin()).or(mouse);
            if let Some(s) = start {
                let st = Stroke {
                    add: primary,
                    r: self.r,
                    points: vec![to_picture(s)],
                };
                self.paint(&st, 0);
                self.current = Some(st);
            }
        }
        if let (Some(st), Some(m)) = (&mut self.current, mouse)
            && (primary || secondary)
        {
            let pt = to_picture(m);
            let last = *st.points.last().unwrap_or(&pt);
            let step = (st.r * 0.25).max(1.0);
            if (pt.0 - last.0).hypot(pt.1 - last.1) >= step {
                st.points.push(pt);
                let st = st.clone();
                let n = st.points.len();
                self.paint(&st, n - 2);
            }
        }
        if !primary
            && !secondary
            && let Some(st) = self.current.take()
        {
            self.strokes.push(st);
            self.asked_close = false;
            if self.show == Show::Cut {
                self.stale = true;
            }
        }

        // The brush: a ring at the mouse.
        if let Some(m) = mouse
            && space.contains(m)
            && self.mask.is_some()
        {
            let r = (self.r * self.k) as f32 * scale;
            let add = !secondary;
            let c = if add {
                egui::Color32::from_rgb(60, 220, 90)
            } else {
                egui::Color32::from_rgb(240, 60, 60)
            };
            p.circle_stroke(m, r.max(1.5), egui::Stroke::new(1.5, c));
            p.circle_stroke(
                m,
                r.max(1.5) + 1.5,
                egui::Stroke::new(1.0, egui::Color32::BLACK),
            );
            ui.ctx().set_cursor_icon(egui::CursorIcon::Crosshair);
        }
        if self.pan.is_some() {
            ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
        }
    }

    /// Paints the part of the stroke from point `from` on the small mask.
    fn paint(&mut self, st: &Stroke, from: usize) {
        let Some(mask) = &mut self.mask else { return };
        let part = Stroke {
            add: st.add,
            r: st.r,
            points: st.points[from..].to_vec(),
        };
        if brush::paint(mask, &part.scaled(self.k)).is_some() {
            self.stale = true;
        }
    }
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

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_name_comes_from_the_file_name() {
        let dir = std::env::temp_dir().join(format!("bent-cutout-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let file = dir.join("pexels-1234567-red-fox-in-snow.png");
        crate::cut::write_png(&file, &Img::filled(300, 240, 3, 200)).unwrap();
        let ed = Editor::new_from(&file).unwrap();
        assert_eq!(ed.name, "red-fox-in");
        assert_eq!(ed.licence, 0, "a Pexels file name picks the Pexels licence");
        assert_eq!((ed.w, ed.h, ed.small.w), (300, 240, 300));
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn the_cut_view_shows_the_figure_and_not_the_background() {
        // A light photo with a dark square; the model found the square.
        let (w, h) = (120, 100);
        let mut rgb = Img::filled(w, h, 3, 235);
        let mut model = Img::new(w, h, 1);
        for y in 30..70 {
            for x in 40..80 {
                rgb.data[(y * w + x) * 3..(y * w + x) * 3 + 3].copy_from_slice(&[30, 30, 30]);
                model.data[y * w + x] = 255;
            }
        }
        let mut ed = Editor::blank(Path::new("x.png"), &rgb);
        ed.model = Some(model);
        // A stroke takes away a corner of the square.
        ed.strokes.push(Stroke {
            add: false,
            r: 6.0,
            points: vec![(40.0, 30.0)],
        });
        ed.redo_mask();
        ed.show = Show::Cut;
        let (_, alpha) = ed.cut_look(ed.mask.as_ref().unwrap());
        assert_eq!(alpha.data[50 * w + 60], 255, "the middle of the figure");
        assert_eq!(alpha.data[10 * w + 10], 0, "the background");
        assert_eq!(alpha.data[31 * w + 41], 0, "the corner the brush took away");
        let img = ed.image();
        assert_eq!(img.resolution(), [w, h]);
    }

    #[test]
    fn the_parts_step_writes_cut_json_and_the_cut_sets_first_limits() {
        use super::super::parts::Outline;
        // A made-up figure: a dark body with a leg below it.
        let root = std::env::temp_dir().join(format!("bent-parts-{}", std::process::id()));
        let dir = root.join("assets/fox");
        std::fs::create_dir_all(&dir).unwrap();
        std::fs::create_dir_all(root.join("plan")).unwrap();
        std::fs::write(
            root.join("plan/limits-log.md"),
            "# Log\n\n## Claude's first limits\n\n## Mikey's changes\n\n| a |\n",
        )
        .unwrap();
        let (w, h) = (300, 240);
        let mut rgb = Img::filled(w, h, 3, 235);
        let mut mask = Img::new(w, h, 1);
        for y in 0..h {
            for x in 0..w {
                let body = (60..240).contains(&x) && (60..140).contains(&y);
                let leg = (80..110).contains(&x) && (140..210).contains(&y);
                if body || leg {
                    rgb.data[(y * w + x) * 3..(y * w + x) * 3 + 3].copy_from_slice(&[40, 30, 20]);
                    mask.data[y * w + x] = 255;
                }
            }
        }
        crate::cut::write_png(&dir.join("photo.png"), &rgb).unwrap();
        crate::cut::write_png(&dir.join("mask.png"), &mask).unwrap();
        std::fs::write(
            dir.join("cut.json"),
            r#"{"figure": "fox", "source": {"path": "photo.png"}, "options": {}, "parts": []}"#,
        )
        .unwrap();

        let mut ed = Editor::open(&root, &dir).unwrap();
        let parts = ed.parts.as_mut().unwrap();
        assert_eq!(parts.list[0].outline, Outline::Rest, "the body is the rest");
        parts.list.push(super::super::parts::Part {
            name: "front_leg".into(),
            parent: Some("body".into()),
            pin: Some((95.0, 140.0)),
            outline: Outline::Points(vec![
                (70.0, 135.0),
                (120.0, 135.0),
                (120.0, 220.0),
                (70.0, 220.0),
            ]),
            z: 1.0,
            patch: Default::default(),
            kept: serde_json::Map::new(),
        });
        assert!(ed.unsaved());
        ed.write_parts(&root).unwrap();
        assert!(!ed.unsaved());
        let cut = read_json(&dir.join("cut.json")).unwrap();
        assert_eq!(cut["parts"][1]["pin"], serde_json::json!([95, 140]));
        assert_eq!(cut["source"]["path"], "photo.png", "the other fields stay");

        let d = dir.display().to_string();
        crate::cut::main(vec!["parts".into(), d.clone()]).unwrap();
        crate::cut::main(vec!["limits".into(), d.clone()]).unwrap();
        ed.read_limits(&root);
        let rig = read_json(&dir.join("fox.rig.json")).unwrap();
        assert_eq!(rig["parts"][1]["name"], "front_leg");
        assert_eq!(rig["parts"][1]["limit"], serde_json::json!([-25, 25]));
        assert!(rig["parts"][0].get("limit").is_none());
        let shown = &ed.parts.as_ref().unwrap().limits;
        assert_eq!(
            shown,
            &vec![("front_leg".to_string(), "-25 to 25".to_string())]
        );
        let log = std::fs::read_to_string(root.join("plan/limits-log.md")).unwrap();
        assert!(log.contains("| front_leg | -25 to 25 |"), "{log}");
        // A second run keeps the limit, and the log does not grow.
        crate::cut::main(vec!["limits".into(), d]).unwrap();
        assert_eq!(
            std::fs::read_to_string(root.join("plan/limits-log.md")).unwrap(),
            log
        );
        std::fs::remove_dir_all(&root).unwrap();
    }

    #[test]
    fn the_patch_lines_of_a_cut_give_the_grey_of_each_patch() {
        let out = "parts/body.png: 304x762, pad 8 px\n\
                   patch under larm: grey 0.31 (picked from around the hole), 9000 px\n\
                   no patch under rfoot: its hole stays open\n";
        assert_eq!(patch_lines(out), vec![("larm".to_string(), 0.31)]);
    }

    #[test]
    fn undo_takes_the_last_stroke_off_the_mask() {
        let mut ed = Editor::blank(Path::new("x.png"), &Img::new(100, 80, 3));
        ed.model = Some(Img::new(100, 80, 1));
        ed.redo_mask();
        let st = Stroke {
            add: true,
            r: 5.0,
            points: vec![(50.0, 40.0)],
        };
        ed.paint(&st, 0);
        ed.strokes.push(st);
        assert_eq!(ed.mask.as_ref().unwrap().data[40 * 100 + 50], 255);
        assert!(ed.unsaved());
        ed.undo();
        assert_eq!(ed.mask.as_ref().unwrap().data[40 * 100 + 50], 0);
        assert!(ed.unsaved(), "an undo after a save is a change too");
    }
}
