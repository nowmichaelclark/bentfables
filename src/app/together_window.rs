//! The Together window (B-048): put a figure on another, show it only
//! through an opening, and change a figure or a head into another one.
//! The work is `puppet::openings`.

use crate::puppet::Session;
use eframe::egui;

#[derive(Default)]
pub struct Together {
    pub open: bool,
    host: String,
    part: String,
    /// The figure that has the opening. Empty: the stage.
    of: String,
    /// The part that changes. Empty: the whole figure.
    old: String,
    into: String,
}

/// A list to pick a name from. `none` is the text for no name.
fn pick(ui: &mut egui::Ui, id: &str, now: &mut String, names: &[String], none: &str) {
    if !names.contains(now) {
        now.clear();
    }
    let text = if now.is_empty() { none } else { now.as_str() }.to_string();
    let r = egui::ComboBox::from_id_salt(id)
        .selected_text(&text)
        .width(150.0)
        .show_ui(ui, |ui| {
            ui.selectable_value(now, String::new(), none);
            for n in names {
                ui.selectable_value(now, n.clone(), n);
            }
        });
    r.response
        .widget_info(|| egui::WidgetInfo::labeled(egui::Role::ComboBox, true, id));
}

impl Together {
    pub fn show(&mut self, ctx: &egui::Context, s: &mut Session) {
        let mut open = self.open;
        egui::Window::new("Together")
            .open(&mut open)
            .resizable(false)
            .default_width(300.0)
            .default_pos([16.0, 60.0])
            .show(ctx, |ui| self.form(ui, s));
        self.open = open;
        if !open && s.is_drawing() {
            s.stop_drawing();
        }
    }

    fn form(&mut self, ui: &mut egui::Ui, s: &mut Session) {
        let Some(who) = s.move_figure() else {
            ui.label("Pick a figure first: Mode > Cast, then click it.");
            return;
        };
        if s.is_drawing() {
            ui.label("Drag on the picture, from one corner of the opening to the other.");
            if ui.button("Stop").clicked() {
                s.stop_drawing();
            }
            return;
        }
        let others: Vec<String> = s
            .members()
            .into_iter()
            .filter(|m| *m != who && crate::effects::effect_of(m).is_none())
            .collect();
        ui.heading(&who);
        let ties = s.ties();

        ui.strong("Put it on another figure");
        if let Some(on) = ties.on {
            ui.horizontal(|ui| {
                ui.label(format!("It sits on {on} and moves with it."));
                if ui.button("Take it off").clicked() {
                    s.put_on(None);
                }
            });
        } else {
            ui.horizontal(|ui| {
                pick(
                    ui,
                    "the figure below",
                    &mut self.host,
                    &others,
                    "which figure?",
                );
                let parts = s.parts_of(&self.host);
                if parts.len() == 1 {
                    self.part = parts[0].clone();
                }
                pick(ui, "its part", &mut self.part, &parts, "which part?");
            });
            let ready = !self.host.is_empty() && !self.part.is_empty();
            let tip = "A hat on a head, a bird on a hand: it stays where it is now, and moves with the part";
            let b = egui::Button::new("Put it there");
            if ui.add_enabled(ready, b).on_hover_text(tip).clicked() {
                s.put_on(Some(&format!("{}/{}", self.host, self.part)));
            }
        }
        ui.separator();

        ui.strong("Show it only through an opening");
        if ties.inside && ui.button("Remove the opening").clicked() {
            s.close_opening();
        }
        ui.horizontal(|ui| {
            ui.label("The opening is in");
            pick(ui, "the opening is in", &mut self.of, &others, "the stage");
        })
        .response
        .on_hover_text("In a figure, such as a door, the opening moves with it");
        ui.horizontal(|ui| {
            for (word, oval) in [("Draw a box", false), ("Draw an oval", true)] {
                if ui.button(word).clicked() {
                    let of = (!self.of.is_empty()).then(|| self.of.clone());
                    s.draw_an_opening(oval, of);
                }
            }
        });
        ui.separator();

        ui.strong("Change it into another figure");
        ui.horizontal(|ui| {
            let parts = s.parts_of(&who);
            pick(ui, "what changes", &mut self.old, &parts, "all of it");
            ui.label("into");
        });
        pick(
            ui,
            "the new figure",
            &mut self.into,
            &others,
            "which figure?",
        );
        let t = s.time().0;
        let b = egui::Button::new(format!("Change it at {t:.2} s"));
        let tip = "Add the new figure with the Library first. A squash hides the change";
        let ready = !self.into.is_empty();
        if ui.add_enabled(ready, b).on_hover_text(tip).clicked() {
            let from = match self.old.as_str() {
                "" => who.clone(),
                p => format!("{who}/{p}"),
            };
            s.change_into(&from, &self.into);
        }
    }
}
