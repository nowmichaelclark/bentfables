//! The Library panel (B-041): the figures and backgrounds of `assets/`
//! with small pictures. A person searches, picks what the figure can do,
//! and clicks one to add it to the scene. `library::Library::find` does the
//! search, as `bent library find` does.
//!
//! The small pictures are drawn by two threads, only for the rows that
//! show, so a scroll never waits for a file.

use crate::library::{Entry, GROUPS, Library, Want};
use crate::puppet::Session;
use bentfables::format;
use bentfables::stage::Stage;
use eframe::egui;
use std::collections::{HashMap, HashSet, VecDeque};
use std::path::{Path, PathBuf};
use std::sync::{Arc, Condvar, Mutex};
use tiny_skia::Pixmap;

/// The side of a small picture, in window points.
const SIDE: f32 = 88.0;
/// Its side in pixels.
const PIXELS: u32 = 112;
/// The height of a card: the picture and the name.
const CARD_H: f32 = SIDE + 18.0;
/// At most this many small pictures stay in memory (about 50 KB each).
const KEEP: usize = 400;

/// What the threads and the panel share.
#[derive(Default)]
struct Desk {
    /// The rigs that show now and have no picture yet.
    wanted: VecDeque<PathBuf>,
    busy: HashSet<PathBuf>,
    /// None: the rig does not draw.
    done: Vec<(PathBuf, Option<egui::ColorImage>)>,
    closed: bool,
}

type Shared = Arc<(Mutex<Desk>, Condvar)>;

pub struct Panel {
    lib: Library,
    want: Want,
    /// Only what fits the background of the scene.
    fits: bool,
    /// The names that `want` finds, as numbers of `lib.entries`.
    found: Vec<usize>,
    found_for: Option<Want>,
    /// The pictures, with the last frame that showed them.
    pictures: HashMap<PathBuf, (u64, Option<egui::TextureHandle>)>,
    frame: u64,
    desk: Shared,
}

impl Drop for Panel {
    fn drop(&mut self) {
        if let Ok(mut d) = self.desk.0.lock() {
            d.closed = true;
        }
        self.desk.1.notify_all();
    }
}

/// Draws a rig on light paper, small.
fn small_picture(rig: &Path) -> Option<egui::ColorImage> {
    let m = format::Member {
        name: String::new(),
        rig: rig.file_name()?.to_string_lossy().into_owned(),
        at: [0.0, 0.0],
        turn: 0.0,
        scale: None,
        z: 0,
        pin: [0.0, 0.0],
        depth: 1.0,
    };
    let sm = Stage::load_member(rig, &m).ok()?;
    let mut pix = Pixmap::new(PIXELS, PIXELS)?;
    pix.fill(tiny_skia::Color::from_rgba8(214, 212, 206, 255));
    sm.draw_fitted(&mut pix);
    // The paper is opaque, so the colours are not premultiplied.
    let side = PIXELS as usize;
    Some(egui::ColorImage::from_rgba_unmultiplied(
        [side, side],
        pix.data(),
    ))
}

fn work(desk: &Shared, ctx: &egui::Context) {
    loop {
        let rig = {
            let Ok(mut d) = desk.0.lock() else { return };
            loop {
                if d.closed {
                    return;
                }
                if let Some(r) = d.wanted.pop_front() {
                    d.busy.insert(r.clone());
                    break r;
                }
                match desk.1.wait(d) {
                    Ok(g) => d = g,
                    Err(_) => return,
                }
            }
        };
        let picture = small_picture(&rig);
        if let Ok(mut d) = desk.0.lock() {
            d.busy.remove(&rig);
            d.done.push((rig, picture));
        }
        ctx.request_repaint();
    }
}

impl Panel {
    pub fn open(root: &Path, ctx: &egui::Context) -> Result<Panel, String> {
        let desk = Shared::default();
        for _ in 0..2 {
            let (desk, ctx) = (desk.clone(), ctx.clone());
            std::thread::spawn(move || work(&desk, &ctx));
        }
        Ok(Panel {
            lib: Library::load(root)?,
            want: Want::default(),
            fits: false,
            found: Vec::new(),
            found_for: None,
            pictures: HashMap::new(),
            frame: 0,
            desk,
        })
    }

    /// Shows the panel. Returns the figure that was clicked.
    pub fn show(&mut self, ui: &mut egui::Ui, s: Option<&Session>) -> Option<Entry> {
        self.frame += 1;
        self.take_pictures(ui.ctx());
        ui.add(
            egui::TextEdit::singleline(&mut self.want.words)
                .hint_text("Search: owl, boat, pumpkin ...")
                .desired_width(f32::INFINITY),
        );
        ui.horizontal_wrapped(|ui| {
            ui.selectable_value(&mut self.want.kind, String::new(), "All");
            for (word, label, _) in GROUPS {
                ui.selectable_value(&mut self.want.kind, word.to_string(), label);
            }
        });
        ui.horizontal_wrapped(|ui| {
            ui.label("Faces:");
            for (side, label) in [
                ("", "any side"),
                ("left", "left"),
                ("right", "right"),
                ("front", "front"),
            ] {
                ui.selectable_value(&mut self.want.faces, side.to_string(), label);
            }
        });
        let ground = s
            .and_then(Session::background_rig)
            .map(|r| crate::library::home(&r))
            .filter(|n| self.lib.has_ground(n));
        ui.add_enabled_ui(ground.is_some(), |ui| {
            ui.checkbox(&mut self.fits, "Only what fits this background")
                .on_hover_text(
                    "For example: boats only on water, walkers only where there is ground",
                );
        });
        self.want.fits = match (self.fits, ground) {
            (true, Some(g)) => g,
            _ => String::new(),
        };
        if self.found_for.as_ref() != Some(&self.want) {
            let found = self.lib.find(&self.want).unwrap_or_default();
            self.found = found.into_iter().map(|(i, _)| i).collect();
            self.found_for = Some(self.want.clone());
        }
        ui.weak(match (s.is_some(), self.found.len()) {
            (_, 0) => "Nothing fits. Try another word.".to_string(),
            (true, n) => format!("{n} found. Click one to add it to the scene."),
            (false, n) => format!("{n} found. Open a scene to add one."),
        });
        ui.separator();
        self.cards(ui, s.is_some())
    }

    fn cards(&mut self, ui: &mut egui::Ui, can_add: bool) -> Option<Entry> {
        let mut clicked = None;
        let gap = 6.0;
        ui.spacing_mut().item_spacing = egui::vec2(gap, gap);
        let wide = ui.available_width() - ui.spacing().scroll.allocated_width();
        let across = ((wide + gap) / (SIDE + gap)).floor().max(1.0) as usize;
        let rows = self.found.len().div_ceil(across);
        let mut missing = VecDeque::new();
        egui::ScrollArea::vertical()
            .auto_shrink([false, false])
            .show_rows(ui, CARD_H, rows, |ui, range| {
                for row in range {
                    ui.horizontal(|ui| {
                        let end = ((row + 1) * across).min(self.found.len());
                        for i in row * across..end {
                            let e = &self.lib.entries[self.found[i]];
                            let picture = match self.pictures.get_mut(&e.rig) {
                                Some((at, p)) => {
                                    *at = self.frame;
                                    p.as_ref()
                                }
                                None => {
                                    missing.push_back(e.rig.clone());
                                    None
                                }
                            };
                            if card(ui, e, picture) && can_add {
                                clicked = Some(e.clone());
                            }
                        }
                    });
                }
            });
        if let Ok(mut d) = self.desk.0.lock() {
            // Rows that went out of view are not wanted any more.
            missing.retain(|r| !d.busy.contains(r) && !d.done.iter().any(|(p, _)| p == r));
            d.wanted = missing;
        }
        self.desk.1.notify_all();
        clicked
    }

    /// Takes the pictures that are ready, and drops the oldest ones.
    fn take_pictures(&mut self, ctx: &egui::Context) {
        let done = match self.desk.0.lock() {
            Ok(mut d) => std::mem::take(&mut d.done),
            Err(_) => return,
        };
        for (rig, image) in done {
            let name = rig.to_string_lossy().into_owned();
            let t = image.map(|i| ctx.load_texture(name, i, egui::TextureOptions::LINEAR));
            self.pictures.insert(rig, (self.frame, t));
        }
        if self.pictures.len() > KEEP {
            let mut at: Vec<u64> = self.pictures.values().map(|p| p.0).collect();
            at.sort_unstable();
            let old = at[self.pictures.len() - KEEP * 3 / 4];
            self.pictures.retain(|_, p| p.0 >= old);
        }
    }
}

/// One figure. True if it was clicked.
fn card(ui: &mut egui::Ui, e: &Entry, picture: Option<&egui::TextureHandle>) -> bool {
    let (rect, r) = ui.allocate_exact_size(egui::vec2(SIDE, CARD_H), egui::Sense::CLICK);
    r.widget_info(|| {
        egui::WidgetInfo::labeled(egui::Role::Button, true, format!("Add {}", e.name))
    });
    let square = egui::Rect::from_min_size(rect.min, egui::vec2(SIDE, SIDE));
    let p = ui.painter();
    p.rect_filled(square, 3.0, egui::Color32::from_rgb(214, 212, 206));
    if let Some(t) = picture {
        let uv = egui::Rect::from_min_max(egui::pos2(0.0, 0.0), egui::pos2(1.0, 1.0));
        p.image(t.id(), square, uv, egui::Color32::WHITE);
    }
    if r.hovered() {
        p.rect_stroke(
            square,
            3.0,
            egui::Stroke::new(2.0, ui.visuals().selection.stroke.color),
            egui::StrokeKind::Inside,
        );
    }
    let font = egui::FontId::proportional(10.5);
    p.with_clip_rect(rect).text(
        egui::pos2(square.left() + 1.0, square.bottom() + 2.0),
        egui::Align2::LEFT_TOP,
        e.name
            .trim_start_matches("photo-")
            .trim_start_matches("bg-"),
        font,
        ui.visuals().text_color(),
    );
    r.on_hover_text(format!("{}\n{}", e.name, e.about()))
        .clicked()
}
