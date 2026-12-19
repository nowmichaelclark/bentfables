//! Background > New from a picture (B-018). Pick a picture, crop it to 4:3
//! with the mouse, fill in its source and licence, and the app runs
//! `bent backdrop`: the same command that Claude runs. The view shows a
//! small grey, soft copy of the picture, so the lift and the soft settings
//! show before the background is made.

use super::commons::{self, Lookup};
use crate::backdrop::{self as bd, LICENCES, Spec};
use crate::commons::{Found, licence_index};
use crate::cut::decode;
use crate::cut::pil::{self, Filter, Img};
use eframe::egui;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::time::Duration;

/// The width of the small copy of the picture in the view.
const PREVIEW_W: usize = 1200;
/// The smallest crop, in source pixels.
const MIN_W: f32 = 320.0;
/// How near a corner the mouse must be to grab it, in screen pixels.
const GRAB: f32 = 14.0;

/// The file dialog of the desktop (kdialog on KDE, else zenity).
#[derive(Default)]
pub struct Picker {
    job: Option<Child>,
}

impl Picker {
    pub fn busy(&self) -> bool {
        self.job.is_some()
    }

    /// Opens the dialog; `title` is its window title.
    pub fn start(&mut self, title: &str) -> Result<(), String> {
        let home = std::env::var("HOME").unwrap_or_else(|_| ".".into());
        let filter = "*.jpg *.jpeg *.JPG *.JPEG *.png *.PNG";
        let tries: [(&str, Vec<String>); 2] = [
            (
                "kdialog",
                vec![
                    "--title".into(),
                    title.into(),
                    "--getopenfilename".into(),
                    home,
                    format!("{filter}|Pictures"),
                ],
            ),
            (
                "zenity",
                vec![
                    "--file-selection".into(),
                    format!("--title={title}"),
                    format!("--file-filter=Pictures | {filter}"),
                ],
            ),
        ];
        for (prog, args) in tries {
            if let Ok(child) = Command::new(prog)
                .args(&args)
                .stdin(Stdio::null())
                .stdout(Stdio::piped())
                .stderr(Stdio::null())
                .spawn()
            {
                self.job = Some(child);
                return Ok(());
            }
        }
        Err("no file dialog: install kdialog or zenity".into())
    }

    /// The picked file, once the dialog is closed.
    pub fn poll(&mut self, ctx: &egui::Context) -> Option<PathBuf> {
        let child = self.job.as_mut()?;
        match child.try_wait() {
            Ok(None) => {
                ctx.request_repaint_after(Duration::from_millis(200));
                None
            }
            Ok(Some(status)) => {
                let mut out = String::new();
                if let Some(mut s) = child.stdout.take() {
                    let _ = s.read_to_string(&mut out);
                }
                self.job = None;
                let path = out.trim();
                (status.success() && !path.is_empty()).then(|| PathBuf::from(path))
            }
            Err(_) => {
                self.job = None;
                None
            }
        }
    }
}

#[derive(Clone, Copy)]
enum Drag {
    /// Move the box; the mouse is this far from its top left corner.
    Move(egui::Vec2),
    /// Size the box; this corner stays.
    Corner(egui::Pos2),
}

/// What the editor asks the app to do.
pub enum Done {
    Stay,
    Close,
    /// Put this background rig into the open scene and close (D32).
    Into(PathBuf),
}

pub struct Editor {
    picture: PathBuf,
    /// The source size in pixels.
    w: f32,
    h: f32,
    /// The small RGB copy, and its width over the source width.
    small: Img,
    scale: f32,
    /// The crop box in source pixels: x0, y0, width (the height is 3/4).
    x0: f32,
    y0: f32,
    bw: f32,
    drag: Option<Drag>,
    texture: Option<egui::TextureHandle>,
    /// The texture must be made again (the look changed).
    stale: bool,
    look: bool,
    name: String,
    page: String,
    author: String,
    what: String,
    licence: usize,
    not_ai: bool,
    lift: f64,
    soft: f32,
    job: Option<Child>,
    line: Option<String>,
    error: Option<String>,
    made: Option<PathBuf>,
    /// Fill in from Commons: the `bent commons` job.
    commons: Lookup,
}

impl Editor {
    pub fn open(picture: &Path) -> Result<Editor, String> {
        let bytes = std::fs::read(picture).map_err(|e| format!("{}: {e}", picture.display()))?;
        let rgb = decode(&bytes).map_err(|e| format!("{}: {e}", picture.display()))?;
        let (w, h) = (rgb.w, rgb.h);
        if w < 640 || h < 480 {
            return Err(format!(
                "the picture is {w} x {h}: too small for a background"
            ));
        }
        let sw = PREVIEW_W.min(w);
        let sh = (h * sw / w).max(1);
        let small = pil::resize(&rgb, sw, sh, Filter::Bilinear);
        drop(rgb);
        let [x0, y0, x1, _] = bd::largest_box(w, h);
        let name = name_from(picture);
        let stem = picture
            .file_stem()
            .map_or(String::new(), |s| s.to_string_lossy().to_lowercase());
        let licence = if stem.contains("pexels") {
            0
        } else if stem.contains("unsplash") {
            1
        } else {
            LICENCES.len()
        };
        Ok(Editor {
            picture: picture.to_path_buf(),
            w: w as f32,
            h: h as f32,
            scale: sw as f32 / w as f32,
            small,
            x0: x0 as f32,
            y0: y0 as f32,
            bw: (x1 - x0) as f32,
            drag: None,
            texture: None,
            stale: true,
            look: true,
            name,
            page: String::new(),
            author: String::new(),
            what: String::new(),
            licence,
            not_ai: false,
            lift: bd::LIFT,
            soft: bd::SOFT,
            job: None,
            line: None,
            error: None,
            made: None,
            commons: Lookup::default(),
        })
    }

    /// Fill in from Commons is done: fill in the source, and open the
    /// largest copy in place of the picked picture.
    fn take_commons(&mut self, f: Found) {
        self.error = None;
        if let Some(path) = commons::picture(&f) {
            match Editor::open(&path) {
                Ok(mut ed) => {
                    // Keep a name that Mikey typed, and the look.
                    if self.name.trim() != name_from(&self.picture) {
                        ed.name = self.name.clone();
                    }
                    ed.page = self.page.clone();
                    ed.author = self.author.clone();
                    ed.what = self.what.clone();
                    ed.lift = self.lift;
                    ed.soft = self.soft;
                    ed.look = self.look;
                    // A new picture: Mikey checks it again (D6).
                    ed.not_ai = false;
                    *self = ed;
                }
                Err(e) => {
                    self.error = Some(e);
                    return;
                }
            }
        }
        self.page = f.page.clone();
        if !f.author.is_empty() {
            self.author = f.author.clone();
        }
        self.what = f.what.clone();
        self.licence = licence_index(&f);
        self.line = Some(commons::line(&f));
    }

    fn bh(&self) -> f32 {
        self.bw * 0.75
    }

    /// The crop box in whole source pixels, exactly 4:3 within a pixel.
    fn crop(&self) -> [usize; 4] {
        let bw = (self.bw.round() as usize).min(self.w as usize);
        let bh = ((bw * 3 + 2) / 4).min(self.h as usize);
        let x0 = (self.x0.round() as usize).min(self.w as usize - bw);
        let y0 = (self.y0.round() as usize).min(self.h as usize - bh);
        [x0, y0, x0 + bw, y0 + bh]
    }

    fn spec(&self) -> Spec {
        Spec {
            picture: self.picture.clone(),
            name: self.name.trim().to_string(),
            crop: self.crop(),
            licence: LICENCES.get(self.licence).map_or("", |l| l).to_string(),
            page: self.page.trim().to_string(),
            author: self.author.trim().to_string(),
            what: self.what.trim().to_string(),
            not_ai: self.not_ai,
            lift: self.lift,
            soft: self.soft,
        }
    }

    /// Holds the box inside the picture.
    fn hold(&mut self) {
        let max = self.w.min(self.h * 4.0 / 3.0);
        self.bw = self.bw.clamp(MIN_W.min(max), max);
        self.x0 = self.x0.clamp(0.0, self.w - self.bw);
        self.y0 = self.y0.clamp(0.0, self.h - self.bh());
    }

    /// The small copy as the view shows it: grey, lifted and soft as the
    /// result will be, or the photo itself.
    fn image(&self) -> egui::ColorImage {
        let size = [self.small.w, self.small.h];
        if !self.look {
            let px = self.small.data.chunks_exact(3);
            let pixels = px
                .map(|p| egui::Color32::from_rgb(p[0], p[1], p[2]))
                .collect();
            return egui::ColorImage::new(size, pixels);
        }
        // The blur radius is in stage pixels (2880 across the crop).
        let r = self.soft * self.bw / bd::SIZE.0 as f32 * self.scale;
        let soft = bd::quiet(&self.small.to_l(), self.lift, r);
        let pixels = soft
            .data
            .iter()
            .map(|&v| egui::Color32::from_gray(v))
            .collect();
        egui::ColorImage::new(size, pixels)
    }

    /// The side panel: the source, the licence and the look.
    /// `open`: a scene is open, so the made background can go into it.
    pub fn form(&mut self, ui: &mut egui::Ui, root: &Path, open: bool) -> Done {
        let mut done = Done::Stay;
        ui.heading("Background from a picture");
        ui.label(
            self.picture
                .file_name()
                .map_or(String::new(), |f| f.to_string_lossy().into_owned()),
        );
        let [x0, y0, x1, y1] = self.crop();
        ui.label(format!(
            "{} x {} px, crop {} x {} at ({x0}, {y0})",
            self.w,
            self.h,
            x1 - x0,
            y1 - y0
        ));
        ui.small("Drag the box to move it. Drag a corner or turn the wheel to size it.");
        ui.separator();

        ui.label("The look");
        let mut look = self.look;
        ui.checkbox(&mut look, "Show it grey and soft");
        let lift = ui.add(
            egui::Slider::new(&mut self.lift, 0.2..=1.0)
                .text("lift")
                .fixed_decimals(2),
        );
        let soft = ui.add(egui::Slider::new(&mut self.soft, 0.0..=12.0).text("soft"));
        ui.small("Lift 1 keeps the grey photo; less makes it lighter. B-010 used 0.42 and 5.");
        if look != self.look || lift.changed() || soft.changed() {
            self.look = look;
            self.stale = true;
        }
        ui.separator();

        ui.label("The source (it goes in THIRD-PARTY-NOTICES.md)");
        egui::Grid::new("source").num_columns(2).show(ui, |ui| {
            ui.label("Name");
            ui.text_edit_singleline(&mut self.name);
            ui.end_row();
            ui.label("Page");
            ui.text_edit_singleline(&mut self.page)
                .on_hover_text("the web page of the picture, where its licence shows");
            ui.end_row();
            ui.label("Author");
            ui.text_edit_singleline(&mut self.author);
            ui.end_row();
            ui.label("What it shows");
            ui.text_edit_singleline(&mut self.what);
            ui.end_row();
            ui.label("Licence");
            let text = LICENCES.get(self.licence).map_or("pick one", |l| l);
            egui::ComboBox::from_id_salt("licence")
                .selected_text(text)
                .show_ui(ui, |ui| {
                    for (i, l) in LICENCES.iter().enumerate() {
                        ui.selectable_value(&mut self.licence, i, *l);
                    }
                });
            ui.end_row();
        });
        if commons::button(ui, &self.commons, &self.page, self.job.is_none()) {
            self.error = None;
            if let Err(e) = self.commons.start(root, &self.page) {
                self.error = Some(e);
            }
        }
        ui.small("Not here: NC, ND (never), CC BY-SA (ask in a Claude session first).");
        ui.checkbox(
            &mut self.not_ai,
            "I checked: the picture is not AI-made (D6)",
        );
        let dir = root.join("assets").join(format!("bg-{}", self.name.trim()));
        if bd::good_name(self.name.trim()) {
            ui.small(format!("Makes assets/bg-{}/", self.name.trim()));
            if dir.exists() {
                ui.colored_label(
                    egui::Color32::from_rgb(230, 120, 40),
                    "That folder exists: Make replaces its pictures.",
                );
            }
        }
        ui.separator();

        ui.horizontal(|ui| {
            let busy = self.job.is_some() || self.commons.busy();
            if ui
                .add_enabled(!busy, egui::Button::new("Make the background"))
                .clicked()
            {
                self.make(root);
            }
            if ui.add_enabled(!busy, egui::Button::new("Close")).clicked() {
                done = Done::Close;
            }
        });
        if let Some(l) = &self.line {
            ui.label(l);
        }
        if let Some(dir) = &self.made {
            if ui.button("Show the folder").clicked() {
                super::video::watch(dir);
            }
            if let Some(rigs) = made_rigs(dir) {
                ui.horizontal(|ui| {
                    if ui
                        .add_enabled(open, egui::Button::new("Put it into the open scene"))
                        .clicked()
                    {
                        done = Done::Into(rigs.0.clone());
                    }
                    if ui
                        .add_enabled(open, egui::Button::new("Put the quiet one in"))
                        .clicked()
                    {
                        done = Done::Into(rigs.1.clone());
                    }
                });
                if !open {
                    ui.small("Open a scene to put the background into it.");
                }
            }
        }
        if let Some(e) = &self.error {
            ui.colored_label(egui::Color32::from_rgb(230, 40, 40), e);
        }
        done
    }

    fn make(&mut self, root: &Path) {
        let spec = self.spec();
        self.error = None;
        if let Err(e) = spec.check(self.w as usize, self.h as usize) {
            self.error = Some(e);
            return;
        }
        let exe = std::env::current_exe().unwrap_or_else(|_| PathBuf::from("bent"));
        let args = spec.args();
        eprintln!("bent: bent backdrop {}", args.join(" "));
        match Command::new(exe)
            .arg("backdrop")
            .args(&args)
            .current_dir(root)
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::piped())
            .spawn()
        {
            Ok(child) => {
                self.job = Some(child);
                self.made = None;
                self.line = Some(format!("making assets/bg-{} ...", spec.name));
            }
            Err(e) => self.error = Some(format!("cannot start bent backdrop: {e}")),
        }
    }

    /// Checks the `bent backdrop` job.
    pub fn poll(&mut self, ctx: &egui::Context, root: &Path) {
        match self.commons.poll(ctx) {
            Some(Ok(f)) => self.take_commons(f),
            Some(Err(e)) => self.error = Some(e),
            None => {}
        }
        let Some(child) = &mut self.job else { return };
        match child.try_wait() {
            Ok(None) => ctx.request_repaint_after(Duration::from_millis(300)),
            Ok(Some(status)) => {
                let mut err = String::new();
                if let Some(mut s) = child.stderr.take() {
                    let _ = s.read_to_string(&mut err);
                }
                self.job = None;
                if status.success() {
                    let dir = root.join("assets").join(format!("bg-{}", self.name.trim()));
                    self.line = Some(format!(
                        "made {}: bg.png and bg-quiet.png, with a rig for each",
                        dir.display()
                    ));
                    self.made = Some(dir);
                } else {
                    self.line = None;
                    let first = err
                        .lines()
                        .find(|l| l.starts_with("bent backdrop:"))
                        .unwrap_or(err.lines().next().unwrap_or(""));
                    self.error = Some(format!("not made: {first}"));
                }
            }
            Err(e) => {
                self.job = None;
                self.error = Some(format!("not made: {e}"));
            }
        }
    }

    /// The picture and the crop box. Returns nothing: the box changes here.
    pub fn view(&mut self, ui: &mut egui::Ui) {
        if self.stale || self.texture.is_none() {
            let image = self.image();
            match &mut self.texture {
                Some(t) => t.set(image, egui::TextureOptions::LINEAR),
                None => {
                    self.texture = Some(ui.ctx().load_texture(
                        "backdrop",
                        image,
                        egui::TextureOptions::LINEAR,
                    ))
                }
            }
            self.stale = false;
        }
        let room = ui.available_size();
        let k = (room.x / self.w).min(room.y / self.h).max(0.01);
        let (space, response) = ui.allocate_exact_size(room, egui::Sense::click_and_drag());
        let rect = egui::Rect::from_center_size(space.center(), egui::vec2(self.w, self.h) * k);
        let p = ui.painter_at(space);
        if let Some(t) = &self.texture {
            let uv = egui::Rect::from_min_max(egui::pos2(0.0, 0.0), egui::pos2(1.0, 1.0));
            p.image(t.id(), rect, uv, egui::Color32::WHITE);
        }
        // Source pixels to the screen and back.
        let to_screen = |x: f32, y: f32| rect.min + egui::vec2(x, y) * k;
        let to_source = |s: egui::Pos2| ((s - rect.min) / k).to_pos2();
        let old_w = self.bw;

        let mouse = ui.input(|i| i.pointer.latest_pos());
        let corners = [
            (self.x0, self.y0),
            (self.x0 + self.bw, self.y0),
            (self.x0, self.y0 + self.bh()),
            (self.x0 + self.bw, self.y0 + self.bh()),
        ];
        let near = mouse.and_then(|m| {
            corners
                .iter()
                .position(|&(x, y)| to_screen(x, y).distance(m) < GRAB)
        });
        if response.drag_started()
            && let Some(m) = ui.input(|i| i.pointer.press_origin())
        {
            self.drag = Some(match near {
                Some(i) => {
                    let (ax, ay) = corners[3 - i];
                    Drag::Corner(egui::pos2(ax, ay))
                }
                None => Drag::Move(to_source(m) - egui::pos2(self.x0, self.y0)),
            });
        }
        if response.drag_stopped() {
            self.drag = None;
        }
        if let (Some(drag), Some(m)) = (self.drag, mouse)
            && response.dragged()
        {
            let s = to_source(m);
            match drag {
                Drag::Move(off) => {
                    self.x0 = s.x - off.x;
                    self.y0 = s.y - off.y;
                }
                Drag::Corner(a) => {
                    // The box grows from the fixed corner towards the mouse.
                    let (sx, sy) = (s.x >= a.x, s.y >= a.y);
                    let room_x = if sx { self.w - a.x } else { a.x };
                    let room_y = if sy { self.h - a.y } else { a.y };
                    let want = (s.x - a.x).abs().max((s.y - a.y).abs() * 4.0 / 3.0);
                    let bw = want.min(room_x).min(room_y * 4.0 / 3.0).max(MIN_W);
                    self.bw = bw;
                    self.x0 = if sx { a.x } else { a.x - bw };
                    self.y0 = if sy { a.y } else { a.y - bw * 0.75 };
                }
            }
            self.hold();
        }
        // The wheel sizes the box around its middle.
        if response.hovered() {
            let wheel = ui.input(|i| i.smooth_scroll_delta.y);
            if wheel != 0.0 {
                let (cx, cy) = (self.x0 + self.bw / 2.0, self.y0 + self.bh() / 2.0);
                self.bw *= (1.0 + wheel * 0.002).clamp(0.5, 2.0);
                self.hold();
                self.x0 = cx - self.bw / 2.0;
                self.y0 = cy - self.bh() / 2.0;
                self.hold();
            }
        }
        // A new box size changes the blur radius of the view; make the
        // texture again when the mouse lets go.
        if self.look && (self.bw - old_w).abs() > 0.5 && self.drag.is_none() {
            self.stale = true;
        }
        if response.drag_stopped() && self.look {
            self.stale = true;
        }

        // Dim the picture outside the box, and draw the box.
        let b = egui::Rect::from_min_max(
            to_screen(self.x0, self.y0),
            to_screen(self.x0 + self.bw, self.y0 + self.bh()),
        );
        let dim = egui::Color32::from_black_alpha(150);
        for r in [
            egui::Rect::from_min_max(rect.min, egui::pos2(rect.max.x, b.min.y)),
            egui::Rect::from_min_max(egui::pos2(rect.min.x, b.max.y), rect.max),
            egui::Rect::from_min_max(
                egui::pos2(rect.min.x, b.min.y),
                egui::pos2(b.min.x, b.max.y),
            ),
            egui::Rect::from_min_max(
                egui::pos2(b.max.x, b.min.y),
                egui::pos2(rect.max.x, b.max.y),
            ),
        ] {
            p.rect_filled(r, 0.0, dim);
        }
        let gold = egui::Color32::from_rgb(240, 200, 40);
        p.rect_stroke(
            b,
            0.0,
            egui::Stroke::new(2.0, gold),
            egui::StrokeKind::Middle,
        );
        // Thirds, to help place the subject.
        let thin = egui::Stroke::new(1.0, gold.gamma_multiply(0.4));
        for t in [1.0 / 3.0, 2.0 / 3.0] {
            p.line_segment(
                [
                    egui::pos2(b.min.x + b.width() * t, b.min.y),
                    egui::pos2(b.min.x + b.width() * t, b.max.y),
                ],
                thin,
            );
            p.line_segment(
                [
                    egui::pos2(b.min.x, b.min.y + b.height() * t),
                    egui::pos2(b.max.x, b.min.y + b.height() * t),
                ],
                thin,
            );
        }
        for c in [
            b.left_top(),
            b.right_top(),
            b.left_bottom(),
            b.right_bottom(),
        ] {
            p.circle_filled(c, 5.0, gold);
        }
        if near.is_some() || matches!(self.drag, Some(Drag::Corner(_))) {
            ui.ctx().set_cursor_icon(egui::CursorIcon::ResizeNwSe);
        } else if matches!(self.drag, Some(Drag::Move(_))) {
            ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
        } else if mouse.is_some_and(|m| b.contains(m)) && response.hovered() {
            ui.ctx().set_cursor_icon(egui::CursorIcon::Grab);
        }
    }

    pub fn busy(&self) -> bool {
        self.job.is_some() || self.drag.is_some()
    }

    #[cfg(test)]
    fn set_box(&mut self, x0: f32, y0: f32, bw: f32) {
        (self.x0, self.y0, self.bw) = (x0, y0, bw);
        self.hold();
    }
}

/// The background name from a file name: up to four words.
/// The two rigs that `bent backdrop` made in `dir`: the background and
/// its quiet copy. None if either is missing.
pub fn made_rigs(dir: &Path) -> Option<(PathBuf, PathBuf)> {
    let name = dir.file_name()?.to_str()?;
    let plain = dir.join(format!("{name}.rig.json"));
    let quiet = dir.join("bg-quiet.rig.json");
    (plain.is_file() && quiet.is_file()).then_some((plain, quiet))
}

fn name_from(picture: &Path) -> String {
    let stem = picture
        .file_stem()
        .map_or(String::new(), |s| s.to_string_lossy().to_lowercase());
    stem.chars()
        .map(|c| if c.is_ascii_alphanumeric() { c } else { '-' })
        .collect::<String>()
        .split('-')
        .filter(|p| !p.is_empty())
        .take(4)
        .collect::<Vec<_>>()
        .join("-")
}

#[cfg(test)]
mod tests {
    use super::*;

    fn editor(w: f32, h: f32) -> Editor {
        Editor {
            picture: PathBuf::from("x.jpg"),
            w,
            h,
            small: Img::new(4, 3, 3),
            scale: 1.0,
            x0: 0.0,
            y0: 0.0,
            bw: 400.0,
            drag: None,
            texture: None,
            stale: true,
            look: true,
            name: "x".into(),
            page: String::new(),
            author: String::new(),
            what: String::new(),
            licence: 0,
            not_ai: false,
            lift: bd::LIFT,
            soft: bd::SOFT,
            job: None,
            line: None,
            error: None,
            made: None,
            commons: Lookup::default(),
        }
    }

    #[test]
    fn fill_in_from_commons_opens_the_largest_copy() {
        let dir = std::env::temp_dir().join(format!("bent-bg-commons-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let small = dir.join("small-falls.png");
        let big = dir.join("Georgia_Falls.png");
        crate::cut::write_png(&small, &Img::filled(800, 600, 3, 90)).unwrap();
        crate::cut::write_png(&big, &Img::filled(1600, 1200, 3, 90)).unwrap();
        let mut e = Editor::open(&small).unwrap();
        e.name = "falls".into();
        e.not_ai = true;
        e.lift = 0.5;
        e.take_commons(Found {
            page: "https://commons.wikimedia.org/wiki/File:Georgia_Falls.png".into(),
            author: "Ann Lee".into(),
            what: "Georgia Falls".into(),
            licence: "CC BY 4.0".into(),
            picture: big.display().to_string(),
            width: 1600,
            height: 1200,
            ..Found::default()
        });
        assert_eq!((e.w, e.h), (1600.0, 1200.0), "the bigger copy is open");
        assert_eq!(e.picture, big);
        assert_eq!(e.name, "falls", "Mikey's name stays");
        assert_eq!(
            (e.author.as_str(), e.what.as_str()),
            ("Ann Lee", "Georgia Falls")
        );
        assert_eq!(LICENCES[e.licence], "CC BY 4.0");
        assert_eq!(e.lift, 0.5);
        assert!(!e.not_ai, "a new picture is checked again (D6)");
        assert_eq!(e.spec().crop, [0, 0, 1600, 1200]);
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn the_made_rigs_are_the_background_and_its_quiet_copy() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let dir = root.join("assets/bg-georgia-woods");
        let (plain, quiet) = made_rigs(&dir).unwrap();
        assert!(plain.ends_with("bg-georgia-woods.rig.json"));
        assert!(quiet.ends_with("bg-quiet.rig.json"));
        assert!(made_rigs(&root.join("assets")).is_none());
    }

    #[test]
    fn the_crop_is_always_4_3_and_inside() {
        let mut e = editor(4000.0, 2667.0);
        for (x, y, bw) in [
            (0.0, 0.0, 5000.0),
            (3900.0, 2600.0, 1001.3),
            (-50.0, 10.0, 333.3),
            (17.6, 4.4, 2049.9),
        ] {
            e.set_box(x, y, bw);
            let [x0, y0, x1, y1] = e.crop();
            assert!(bd::is_4_3(x1 - x0, y1 - y0), "{:?}", e.crop());
            assert!(x1 <= 4000 && y1 <= 2667, "{:?}", e.crop());
        }
    }
}
