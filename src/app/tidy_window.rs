//! The Tidy window (B-050): the pictures that no scene uses, with a picture
//! of each, and the figures without a notice. Nothing goes away before a
//! second click, and Put them back undoes it. `bent tidy` does the same.

use super::thumbs::Thumbs;
use crate::tidy::{self, Found};
use eframe::egui;
use std::collections::HashSet;
use std::path::{Path, PathBuf};
use tiny_skia::{FilterQuality, Pixmap, PixmapPaint, Transform};

/// The side of a small picture, in window points.
const SIDE: f32 = 56.0;
/// The longest side of a lone picture in memory.
const PIXELS: f32 = 160.0;

pub struct Tidy {
    found: Result<Found, String>,
    /// The names that the person wants to keep.
    keep: HashSet<String>,
    /// The first click is done: it asks for the second.
    sure: bool,
    said: String,
    thumbs: Thumbs,
}

fn draw(file: &Path) -> Option<egui::ColorImage> {
    if file.to_string_lossy().ends_with(".rig.json") {
        return super::library_panel::small_picture(file);
    }
    let big = Pixmap::load_png(file).ok()?;
    let k = PIXELS / big.width().max(big.height()) as f32;
    let side = |v: u32| ((v as f32 * k) as u32).max(1);
    let mut pix = Pixmap::new(side(big.width()), side(big.height()))?;
    let paint = PixmapPaint {
        quality: FilterQuality::Bilinear,
        ..PixmapPaint::default()
    };
    let small = Transform::from_scale(k, k);
    pix.draw_pixmap(0, 0, big.as_ref(), &paint, small, None);
    let size = [pix.width() as usize, pix.height() as usize];
    Some(egui::ColorImage::from_rgba_premultiplied(size, pix.data()))
}

impl Tidy {
    pub fn open(root: &Path, rigs: &[PathBuf], ctx: &egui::Context) -> Tidy {
        Tidy {
            found: tidy::look(root, rigs),
            keep: HashSet::new(),
            sure: false,
            said: String::new(),
            thumbs: Thumbs::new(ctx, 1, 200, draw),
        }
    }

    /// Shows the window. `rigs` are the figures of the open scene. False:
    /// it was closed.
    pub fn show(&mut self, ctx: &egui::Context, root: &Path, rigs: &[PathBuf]) -> bool {
        let mut open = true;
        self.thumbs.begin(ctx);
        egui::Window::new("Tidy")
            .open(&mut open)
            .default_width(380.0)
            .default_pos([16.0, 60.0])
            .show(ctx, |ui| self.page(ui, root, rigs));
        self.thumbs.end();
        open
    }

    fn page(&mut self, ui: &mut egui::Ui, root: &Path, rigs: &[PathBuf]) {
        let found = match &self.found {
            Ok(f) => f.clone(),
            Err(e) => {
                ui.label(format!("Tidy cannot look: {e}"));
                Found::default()
            }
        };
        if self.found.is_ok() {
            self.list(ui, &found);
        }
        let go: Vec<String> = found
            .spare
            .iter()
            .map(|s| s.name.clone())
            .filter(|n| !self.keep.contains(n))
            .collect();
        let mut done = None;
        ui.horizontal(|ui| {
            if self.sure {
                ui.label(format!("Take {} away?", go.len()));
                if ui.button("Yes, take them away").clicked() {
                    let n = tidy::put_away(root, rigs, &go);
                    done = Some(n.map(|n| format!("{n} files went away.")));
                }
                if ui.button("No").clicked() {
                    self.sure = false;
                }
                return;
            }
            let b = egui::Button::new("Take away ...");
            if ui
                .add_enabled(!go.is_empty(), b)
                .on_hover_text("It asks once more. You can put them back.")
                .clicked()
            {
                self.sure = true;
            }
            if tidy::can_put_back(root)
                && ui
                    .button("Put them back")
                    .on_hover_text("Brings back what went away last")
                    .clicked()
            {
                let n = tidy::put_back(root);
                done = Some(n.map(|n| format!("{n} files are back.")));
            }
            if ui.button("Look again").clicked() {
                done = Some(Ok(String::new()));
            }
        });
        if let Some(d) = done {
            self.said = d.unwrap_or_else(|e| format!("It did not work: {e}"));
            self.sure = false;
            self.found = tidy::look(root, rigs);
        }
        if !self.said.is_empty() {
            ui.label(&self.said);
        }
    }

    fn list(&mut self, ui: &mut egui::Ui, found: &Found) {
        if found.spare.is_empty() {
            ui.label("Each cut picture is in a scene.");
        } else {
            let all = found.spare.iter().map(|s| s.bytes).sum();
            ui.label(format!(
                "{} cut figures are in no scene ({}). Untick one to keep it.",
                found.spare.len(),
                tidy::size_text(all)
            ));
            egui::ScrollArea::vertical()
                .id_salt("spare")
                .max_height(300.0)
                .show_rows(ui, SIDE, found.spare.len(), |ui, rows| {
                    for s in &found.spare[rows] {
                        ui.horizontal(|ui| {
                            let mut on = !self.keep.contains(&s.name);
                            let text = format!("{} ({})", s.name, tidy::size_text(s.bytes));
                            let (at, _) = ui
                                .allocate_exact_size(egui::Vec2::splat(SIDE), egui::Sense::hover());
                            if let Some(t) = self.thumbs.get(&s.files[0]) {
                                let size = t.resolution_vec2();
                                let size = size * (SIDE / size.max_elem());
                                egui::Image::new((t.id(), size))
                                    .paint_at(ui, egui::Rect::from_center_size(at.center(), size));
                            }
                            if ui.checkbox(&mut on, text).changed() {
                                self.sure = false;
                                match on {
                                    true => self.keep.remove(&s.name),
                                    false => self.keep.insert(s.name.clone()),
                                };
                            }
                        });
                    }
                });
        }
        ui.separator();
        if found.no_notice.is_empty() {
            ui.label("Each figure has its source and its licence.");
        } else {
            ui.label("These figures have no source and licence. Do not sell a video with them:");
            egui::ScrollArea::vertical()
                .id_salt("notice")
                .max_height(120.0)
                .show(ui, |ui| {
                    for n in &found.no_notice {
                        ui.label(n);
                    }
                });
        }
        ui.weak(format!(
            "{} of the {} figures of the library are in a scene. The others stay.",
            found.in_scenes, found.figures
        ));
        ui.separator();
    }
}
