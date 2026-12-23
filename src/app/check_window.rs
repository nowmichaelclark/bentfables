//! The Check window (B-045): the faults that a viewer sees, in a list. A
//! click goes to the time of the fault. `doctor::faults` finds them, as
//! `bent scene doctor` does.

use crate::doctor::Fault;
use crate::puppet::Session;
use eframe::egui;

#[derive(Default)]
pub struct Check {
    pub open: bool,
    /// What the last check found, and the scene and the keys version then.
    found: Option<(std::path::PathBuf, usize, Result<Vec<Fault>, String>)>,
}

impl Check {
    pub fn show(&mut self, ctx: &egui::Context, s: &mut Session) {
        let mut open = self.open;
        egui::Window::new("Check")
            .open(&mut open)
            .default_width(330.0)
            .default_pos([16.0, 60.0])
            .show(ctx, |ui| self.list(ui, s));
        self.open = open;
        if !open {
            // The next time, it looks again.
            self.found = None;
        }
    }

    fn list(&mut self, ui: &mut egui::Ui, s: &mut Session) {
        let same = |f: &(std::path::PathBuf, usize, _)| f.0 == s.scene;
        if !self.found.as_ref().is_some_and(same) {
            self.look(s);
        }
        let Some((_, version, found)) = &self.found else {
            return;
        };
        let mut go = None;
        match found {
            Err(e) => {
                ui.label(format!("The check did not work: {e}"));
            }
            Ok(f) if f.is_empty() => {
                ui.label("No faults found. Watch it once yourself too.");
            }
            Ok(f) => {
                ui.label("A viewer can see these. Click one to go there.");
                egui::ScrollArea::vertical()
                    .max_height(260.0)
                    .show(ui, |ui| {
                        for x in f {
                            let text = format!("{:.1} s: {}", x.t, x.text);
                            let b = egui::Button::new(text).wrap().frame(false);
                            if ui.add(b).clicked() {
                                go = Some(x.t);
                            }
                        }
                    });
            }
        }
        ui.separator();
        let mut again = false;
        ui.horizontal(|ui| {
            again = ui.button("Check again").clicked();
            if *version != s.keys_version() {
                ui.weak("The scene changed after this check.");
            }
        });
        if let Some(t) = go {
            s.go_to(t);
        }
        if again {
            self.look(s);
        }
    }

    fn look(&mut self, s: &mut Session) {
        let found = s.faults();
        self.found = Some((s.scene.clone(), s.keys_version(), found));
    }
}
