//! The Run past window (B-051): the background goes on and on behind a
//! runner who stays in the frame. A person picks the side and the speed.
//! `bent scene cast run` does the same.

use crate::puppet::Session;
use eframe::egui;

/// The speed of a first click, in stage pixels a second.
const RUN: f32 = 1000.0;

/// Shows the window. False if a person closed it.
pub fn show(ctx: &egui::Context, s: &mut Session) -> bool {
    let mut open = true;
    egui::Window::new("Run past")
        .open(&mut open)
        .resizable(false)
        .default_width(300.0)
        .default_pos([16.0, 60.0])
        .show(ctx, |ui| form(ui, s));
    open
}

fn form(ui: &mut egui::Ui, s: &mut Session) {
    let all = s.members();
    // What a person chose here, or else the background at the back.
    let id = ui.scope_id().with("who");
    let mut who: String = ui.data(|m| m.get_temp(id)).unwrap_or_default();
    if !all.contains(&who) {
        let bg = all.iter().find(|m| m.as_str() == "background");
        who = bg.or(all.first()).cloned().unwrap_or_default();
    }
    if who.is_empty() {
        ui.label("There is nothing in this scene yet.");
        return;
    }
    ui.horizontal(|ui| {
        ui.label("Let this run past:");
        egui::ComboBox::from_id_salt("run past")
            .selected_text(&who)
            .show_ui(ui, |ui| {
                for m in all {
                    if crate::effects::effect_of(&m).is_none() {
                        ui.selectable_value(&mut who, m.clone(), m);
                    }
                }
            });
    });
    let now = s.run_of(&who);
    let speed = now.map_or(RUN, f32::abs).max(50.0);
    ui.horizontal(|ui| {
        for (word, v, tip) in [
            ("To the left", Some(-speed), "For a runner who looks right"),
            ("Stand still", None, "It does not run past"),
            ("To the right", Some(speed), "For a runner who looks left"),
        ] {
            let on = now.map(f32::signum) == v.map(f32::signum);
            let b = egui::Button::new(word).selected(on);
            if ui.add(b).on_hover_text(tip).clicked() && !on {
                s.set_run(&who, v, false);
            }
        }
    });
    if let Some(v) = now {
        let mut fast = v.abs();
        let slider = egui::Slider::new(&mut fast, 50.0..=5000.0)
            .logarithmic(true)
            .step_by(10.0)
            .text("how fast");
        if ui
            .add(slider)
            .on_hover_text("300 is a walk, 1000 a run, 2500 a fast car")
            .changed()
        {
            s.set_run(&who, Some(fast.copysign(v)), true);
        }
    }
    ui.weak("It goes on and on, so its end never shows. Z takes it back.");
    ui.data_mut(|m| m.insert_temp(id, who));
}
