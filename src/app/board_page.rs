//! The Board page (B-046): every scene as a small moving picture. A person
//! picks one, gives it a mark, writes a note, opens it, or puts it in a
//! reel. The marks and the notes go into `scenes/board.json` at once
//! (`crate::board`), and Claude reads them with `bent board notes`.

use super::scenes;
use super::thumbs::Thumbs;
use crate::board::{self, Row};
use bentfables::stage::Stage;
use eframe::egui;
use std::path::{Path, PathBuf};
use tiny_skia::Pixmap;

/// The pictures of one scene: 16, in 4 rows of 4.
const SIDE: u32 = 4;
const W: u32 = 160;
const H: u32 = 120;
/// Pictures each second on the page.
const RATE: f64 = 3.0;
/// The size of a card, in window points.
const CARD: egui::Vec2 = egui::vec2(180.0, 135.0 + 18.0);
/// At most this many scenes stay in memory (1.2 MB each).
const KEEP: usize = 60;

/// What the page asks the app to do.
pub enum Ask {
    Open(PathBuf),
    Reel(Vec<PathBuf>),
}

#[derive(Clone, Copy, PartialEq)]
enum Sort {
    Name,
    Best,
    Worst,
}

pub struct Page {
    files: Vec<PathBuf>,
    rows: Vec<Row>,
    words: String,
    sort: Sort,
    /// Only the scenes without a mark of Mikey.
    fresh: bool,
    picked: Option<PathBuf>,
    /// The note of the picked scene, while it is written.
    note: String,
    reel: Vec<PathBuf>,
    thumbs: Thumbs,
    error: Option<String>,
}

/// Where the pictures of a scene are kept. A change of the scene file
/// gives another name.
fn kept(scene: &Path) -> Option<PathBuf> {
    let m = std::fs::metadata(scene).ok()?;
    let t = m
        .modified()
        .ok()?
        .duration_since(std::time::UNIX_EPOCH)
        .ok()?;
    let name = format!("{}-{}-{}.png", scenes::name(scene), t.as_millis(), m.len());
    let home = std::env::var_os("HOME")?;
    Some(Path::new(&home).join(".cache/bentfables/board").join(name))
}

/// 16 pictures of a scene, from its start to its end.
fn draw(scene: &Path) -> Option<egui::ColorImage> {
    let file = kept(scene);
    let old = file.as_ref().and_then(|f| Pixmap::load_png(f).ok());
    let pix = match old {
        Some(p) => p,
        None => {
            let p = draw_new(scene)?;
            if let Some(f) = file {
                let _ = std::fs::create_dir_all(f.parent()?);
                let _ = p.save_png(f);
            }
            p
        }
    };
    let size = [pix.width() as usize, pix.height() as usize];
    // The paper is opaque, so the colours are not premultiplied.
    Some(egui::ColorImage::from_rgba_unmultiplied(size, pix.data()))
}

fn draw_new(scene: &Path) -> Option<Pixmap> {
    let mut stage = Stage::load(scene).ok()?;
    stage.keep_small_levels(W * 2);
    stage.quality = tiny_skia::FilterQuality::Bilinear;
    let mut all = Pixmap::new(W * SIDE, H * SIDE)?;
    let mut one = Pixmap::new(W, H)?;
    let n = SIDE * SIDE;
    for i in 0..n {
        stage.draw(stage.length * (i as f32 + 0.5) / n as f32, &mut one);
        all.draw_pixmap(
            (i % SIDE * W) as i32,
            (i / SIDE * H) as i32,
            one.as_ref(),
            &tiny_skia::PixmapPaint::default(),
            tiny_skia::Transform::identity(),
            None,
        );
    }
    Some(all)
}

/// Paints picture `i` of a scene into `rect`.
fn paint(p: &egui::Painter, t: Option<&egui::TextureHandle>, i: u32, rect: egui::Rect) {
    let Some(t) = t else {
        p.rect_filled(rect, 3.0, egui::Color32::from_gray(60));
        return;
    };
    let k = 1.0 / SIDE as f32;
    let at = egui::pos2((i % SIDE) as f32 * k, (i / SIDE) as f32 * k);
    let uv = egui::Rect::from_min_size(at, egui::vec2(k, k));
    p.image(t.id(), rect, uv, egui::Color32::WHITE);
}

fn title(scene: &Path) -> String {
    scenes::name(scene)
        .trim_start_matches("shot-")
        .replace('-', " ")
}

impl Page {
    pub fn open(root: &Path, ctx: &egui::Context) -> Page {
        let mut p = Page {
            files: Vec::new(),
            rows: Vec::new(),
            words: String::new(),
            sort: Sort::Name,
            fresh: false,
            picked: None,
            note: String::new(),
            reel: Vec::new(),
            // One thread: a scene needs more memory than a figure.
            thumbs: Thumbs::new(ctx, 1, KEEP, draw),
            error: None,
        };
        p.read(root);
        p
    }

    /// Reads the scenes and the marks again.
    pub fn read(&mut self, root: &Path) {
        self.files = scenes::list(root);
        // A person may have changed it since: its pictures are drawn again.
        if let Some(p) = &self.picked {
            self.thumbs.forget(p);
        }
        match board::load(root) {
            Ok(r) => self.rows = r,
            Err(e) => self.error = Some(e),
        }
    }

    fn row(&self, scene: &Path) -> Row {
        let name = scenes::name(scene);
        let row = self.rows.iter().find(|r| r.scene == name).cloned();
        row.unwrap_or(Row {
            scene: name,
            ..Row::default()
        })
    }

    fn change(&mut self, root: &Path, scene: &Path, f: impl FnOnce(&mut Row)) {
        match board::change(root, &scenes::name(scene), f) {
            Ok(r) => {
                self.rows = r;
                self.error = None;
            }
            Err(e) => self.error = Some(format!("not saved: {e}")),
        }
    }

    /// Saves the note of the picked scene, if it changed.
    fn keep_note(&mut self, root: &Path) {
        if let Some(p) = self.picked.clone()
            && self.row(&p).note != self.note.trim()
        {
            let note = self.note.trim().to_string();
            self.change(root, &p, |r| r.note = note);
        }
    }

    /// The scenes that show now, in order.
    fn list(&self) -> Vec<(PathBuf, Row)> {
        let words = self.words.to_lowercase();
        let mut out: Vec<(PathBuf, Row)> = self
            .files
            .iter()
            .map(|f| (f.clone(), self.row(f)))
            .filter(|(_, r)| !self.fresh || r.mikey.is_none())
            .filter(|(f, r)| {
                let text = format!("{} {} {} {}", title(f), r.view, r.note, r.weak).to_lowercase();
                words.split_whitespace().all(|w| text.contains(w))
            })
            .collect();
        match self.sort {
            Sort::Name => {}
            Sort::Best => out.sort_by(|a, b| {
                let m = |r: &Row| r.mark().unwrap_or(-1.0);
                m(&b.1).total_cmp(&m(&a.1))
            }),
            Sort::Worst => out.sort_by(|a, b| {
                let m = |r: &Row| r.mark().unwrap_or(11.0);
                m(&a.1).total_cmp(&m(&b.1))
            }),
        }
        out
    }

    pub fn show(&mut self, ui: &mut egui::Ui, root: &Path, busy: bool) -> Option<Ask> {
        let mut ask = None;
        self.thumbs.begin(ui.ctx());
        let now = ui.input(|i| i.time);
        let i = (now * RATE) as u32 % (SIDE * SIDE);
        ui.ctx()
            .request_repaint_after(std::time::Duration::from_secs_f64(1.0 / RATE));
        egui::Panel::right("board side")
            .resizable(true)
            .default_size(330.0)
            .show(ui, |ui| {
                egui::ScrollArea::vertical().show(ui, |ui| {
                    ask = self.side(ui, root, i, busy);
                });
            });
        egui::CentralPanel::default().show(ui, |ui| {
            let list = self.list();
            self.bar(ui, root, list.len());
            if let Some(e) = &self.error {
                ui.colored_label(egui::Color32::from_rgb(230, 40, 40), e);
            }
            ui.separator();
            if let Some(p) = self.cards(ui, &list, i) {
                self.keep_note(root);
                self.note = self.row(&p).note;
                self.picked = Some(p);
            }
        });
        self.thumbs.end();
        ask
    }

    fn bar(&mut self, ui: &mut egui::Ui, root: &Path, n: usize) {
        ui.horizontal_wrapped(|ui| {
            let search = egui::TextEdit::singleline(&mut self.words)
                .hint_text("Search: owl, night, close-up ...")
                .desired_width(220.0);
            ui.add(search);
            ui.selectable_value(&mut self.sort, Sort::Name, "By name");
            ui.selectable_value(&mut self.sort, Sort::Best, "Best first");
            ui.selectable_value(&mut self.sort, Sort::Worst, "Weakest first");
            ui.checkbox(&mut self.fresh, "Without a mark of yours");
            let tip = "Reads the scenes and the marks from the files again";
            if ui.button("Read again").on_hover_text(tip).clicked() {
                let files = std::mem::take(&mut self.files);
                for f in &files {
                    self.thumbs.forget(f);
                }
                self.keep_note(root);
                self.read(root);
            }
            ui.weak(format!("{n} scenes"));
        });
    }

    /// The scenes. Returns the one that was clicked.
    fn cards(&mut self, ui: &mut egui::Ui, list: &[(PathBuf, Row)], i: u32) -> Option<PathBuf> {
        let mut clicked = None;
        let gap = 8.0;
        ui.spacing_mut().item_spacing = egui::vec2(gap, gap);
        let wide = ui.available_width() - ui.spacing().scroll.allocated_width();
        let across = ((wide + gap) / (CARD.x + gap)).floor().max(1.0) as usize;
        let rows = list.len().div_ceil(across);
        egui::ScrollArea::vertical()
            .auto_shrink([false, false])
            .show_rows(ui, CARD.y, rows, |ui, range| {
                for row in range {
                    ui.horizontal(|ui| {
                        for (f, r) in list.iter().skip(row * across).take(across) {
                            let picture = self.thumbs.get(f);
                            let on = self.picked.as_ref() == Some(f);
                            if card(ui, f, r, picture.as_ref(), i, on) {
                                clicked = Some(f.clone());
                            }
                        }
                    });
                }
            });
        clicked
    }

    /// The picked scene, its mark and its note, and the reel.
    fn side(&mut self, ui: &mut egui::Ui, root: &Path, i: u32, busy: bool) -> Option<Ask> {
        let mut ask = None;
        match self.picked.clone() {
            None => {
                ui.heading("The board");
                ui.label("Click a scene to give it a mark or a note.");
            }
            Some(p) => {
                let r = self.row(&p);
                ui.heading(title(&p));
                let w = ui.available_width().min(420.0);
                let (rect, _) =
                    ui.allocate_exact_size(egui::vec2(w, w * 0.75), egui::Sense::hover());
                paint(ui.painter(), self.thumbs.get(&p).as_ref(), i, rect);
                if ui
                    .button("Open and play it")
                    .on_hover_text("Click Board again to come back")
                    .clicked()
                {
                    self.keep_note(root);
                    ask = Some(Ask::Open(p.clone()));
                }
                ui.separator();
                ui.strong("Your mark");
                ui.horizontal_wrapped(|ui| {
                    for m in 0..=10 {
                        let on = r.mikey == Some(f64::from(m));
                        let b = ui.selectable_label(on, format!(" {m} "));
                        if b.on_hover_text("A second click takes it away").clicked() {
                            let new = (!on).then_some(f64::from(m));
                            self.change(root, &p, |r| r.mikey = new);
                        }
                    }
                });
                ui.strong("Your note");
                let edit = egui::TextEdit::multiline(&mut self.note)
                    .hint_text("What do you feel? What is too much, or too little?")
                    .desired_rows(4)
                    .desired_width(f32::INFINITY);
                // Each change is saved, so that a quit loses nothing.
                if ui.add(edit).changed() {
                    self.keep_note(root);
                }
                if let Some(m) = r.claude {
                    ui.separator();
                    ui.label(format!("Claude gave it {m}."));
                    if !r.weak.is_empty() {
                        ui.weak(format!("Weak spot: {}", r.weak));
                    }
                }
                ui.separator();
                let mut on = self.reel.contains(&p);
                if ui.checkbox(&mut on, "Put it in the reel").changed() {
                    match on {
                        true => self.reel.push(p),
                        false => self.reel.retain(|q| *q != p),
                    }
                }
            }
        }
        if !self.reel.is_empty() {
            ui.separator();
            ui.strong(format!("The reel: {} scenes", self.reel.len()));
            for (i, p) in self.reel.iter().enumerate() {
                ui.label(format!("{}. {}", i + 1, title(p)));
            }
            ui.horizontal(|ui| {
                let make = egui::Button::new("Make the reel");
                let tip = "One video of these scenes, with their names";
                if ui.add_enabled(!busy, make).on_hover_text(tip).clicked() {
                    ask = Some(Ask::Reel(self.reel.clone()));
                }
                if ui.button("Empty it").clicked() {
                    self.reel.clear();
                }
            });
        }
        ask
    }
}

/// One scene. True if it was clicked.
fn card(
    ui: &mut egui::Ui,
    file: &Path,
    r: &Row,
    picture: Option<&egui::TextureHandle>,
    i: u32,
    on: bool,
) -> bool {
    let (rect, resp) = ui.allocate_exact_size(CARD, egui::Sense::CLICK);
    let name = title(file);
    resp.widget_info(|| {
        egui::WidgetInfo::labeled(egui::Role::Button, true, format!("Scene {name}"))
    });
    let top = egui::Rect::from_min_size(rect.min, egui::vec2(CARD.x, CARD.x * 0.75));
    paint(ui.painter(), picture, i, top);
    if on || resp.hovered() {
        let c = ui.visuals().selection.stroke.color;
        let width = if on { 3.0 } else { 1.5 };
        let s = egui::Stroke::new(width, c);
        ui.painter()
            .rect_stroke(top, 2.0, s, egui::StrokeKind::Inside);
    }
    let font = egui::FontId::proportional(12.0);
    let y = top.bottom() + 2.0;
    let p = ui.painter().with_clip_rect(rect);
    let colour = ui.visuals().text_color();
    p.text(
        egui::pos2(rect.left(), y),
        egui::Align2::LEFT_TOP,
        &name,
        font.clone(),
        colour,
    );
    if let Some(m) = r.mark() {
        // Mikey's mark is bright, Claude's is weak.
        let c = match r.mikey {
            Some(_) => egui::Color32::from_rgb(255, 212, 0),
            None => ui.visuals().weak_text_color(),
        };
        p.text(
            egui::pos2(rect.right(), y),
            egui::Align2::RIGHT_TOP,
            format!("{m}"),
            font,
            c,
        );
    }
    resp.clicked()
}
