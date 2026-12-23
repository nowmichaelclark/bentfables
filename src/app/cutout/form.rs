//! The side panel of the cut-out editor: the source, the brush and the parts.

use super::*;

impl Editor {
    /// The side panel.
    pub fn form(&mut self, ui: &mut egui::Ui, root: &Path) -> Done {
        let mut done = Done::Stay;
        ui.heading("Cut out a puppet");
        ui.horizontal(|ui| {
            ui.label(format!("{} x {} px", self.w, self.h));
            if self.rel.is_some() {
                let ok = self.job.is_none()
                    && !self.bigger.busy()
                    && !self.unsaved()
                    && self.no_bigger.is_none();
                let why = if self.unsaved() {
                    "save the strokes and the parts first"
                } else {
                    self.no_bigger.as_deref().unwrap_or("")
                };
                let b = ui
                    .add_enabled(ok, egui::Button::new("Move to a bigger copy ..."))
                    .on_hover_text(
                        "pick a bigger copy of the same photo: the edge, the parts and \
                         the pins scale to it, and the parts are cut again (B-029)",
                    )
                    .on_disabled_hover_text(why);
                if b.clicked() {
                    self.pick_bigger();
                }
            }
        });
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
        if self.take_moved() && matches!(done, Done::Stay) {
            done = Done::Moved;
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

    pub(super) fn source_form(&mut self, ui: &mut egui::Ui, root: &Path) {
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
        let free = self.job.is_none();
        if commons::button(ui, &self.commons, &self.source.page, free) {
            self.error = None;
            if let Err(e) = self.commons.start(root, &self.source.page) {
                self.error = Some(e);
            }
        }
        ui.small("Not here: NC, ND (never), CC BY-SA (ask in a Claude session first).");
        ui.checkbox(
            &mut self.source.not_ai,
            "I checked: the photo is not AI-made (D6)",
        );
        ui.checkbox(&mut self.ink, "It is an ink drawing on clear paper")
            .on_hover_text("The white inside of the drawing stays white. No model runs");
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
        if ui
            .add_enabled(self.job.is_none() && !self.commons.busy(), b)
            .clicked()
        {
            self.make(root);
        }
    }

    pub(super) fn brush_form(&mut self, ui: &mut egui::Ui, root: &Path) {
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
        ui.checkbox(&mut self.ink, "It is an ink drawing on clear paper")
            .on_hover_text("The white inside of the drawing stays white. No model runs");
        if self.ink {
            ui.add(egui::Slider::new(&mut self.gap, 0..=20).text("close gaps"))
                .on_hover_text(
                    "If the inside of the figure goes away, its outline is open: move this up. \
                     If the space between the legs fills, move it down",
                );
        }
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
    pub(super) fn parts_form(&mut self, ui: &mut egui::Ui, root: &Path) -> Option<PathBuf> {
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
        let fix = egui::Button::new("Repair the joints");
        if ui
            .add_enabled(idle && self.model.is_some(), fix)
            .on_hover_text(
                "After the Joint tool: takes scraps of other parts out of each part, \
                 and keeps paper under a head, so that nothing breaks when it turns",
            )
            .clicked()
            && let Err(e) = self.repair_joints(root)
        {
            self.line = Some(e);
        }
        if let Some((t, faults)) = &self.poses {
            ui.separator();
            ui.strong("The joints: at rest, lowest, highest");
            let w = ui.available_width();
            ui.image((t.id(), egui::vec2(w, w / 3.0)));
            if faults.is_empty() {
                ui.label("No faults found.");
            }
            for f in faults {
                ui.colored_label(egui::Color32::from_rgb(230, 120, 40), f);
            }
        }
        let rig = self.rig(root)?;
        let add = egui::Button::new("Add the puppet to the scene");
        if ui.add_enabled(idle, add).clicked() {
            return Some(rig);
        }
        None
    }

    pub(super) fn undo(&mut self) {
        if self.strokes.pop().is_some() {
            self.dirty = true;
            self.redo_mask();
        }
    }
}
