//! The panel of Camera mode (B-042): what the camera does at the time on
//! the screen, and how near or far the picked member is. The frame on the
//! stage is `view.rs`, and the work is `puppet::camera`.

use crate::puppet::{Act, Session};
use eframe::egui;

/// The ways to get to a camera mark, with the words on the buttons.
const WAYS: [(&str, &str, &str); 3] = [
    (
        "inout",
        "smooth",
        "The camera starts slowly and stops slowly",
    ),
    ("linear", "even", "The camera moves at one speed"),
    ("step", "cut", "No move: the picture jumps to this mark"),
];

/// Depths with a name, for a click.
const DEPTHS: [(f32, &str, &str); 4] = [
    (
        0.0,
        "on the screen",
        "The camera does not move it, like a title",
    ),
    (0.35, "far", "It moves little, like hills far away"),
    (1.0, "middle", "It moves with the stage"),
    (
        1.5,
        "near",
        "It moves more than the stage, like a branch close by",
    ),
];

/// Shows the panel. The acts that need a step go into `acts`.
pub fn show(ui: &mut egui::Ui, s: &mut Session, acts: &mut Vec<Act>) {
    ui.heading("Camera");
    if s.playing() {
        ui.label("This is what the viewer sees.");
        ui.add_space(6.0);
        if ui.button("Pause to move the camera").clicked() {
            acts.push(Act::PlayPause);
        }
        return;
    }
    ui.label("The yellow frame is what the viewer sees. Drag it to move it. Drag a corner to go closer or farther.");
    ui.add_space(8.0);
    let (at, zoom) = s.camera_now();
    let mut z = zoom;
    ui.label("How close");
    let slider = egui::Slider::new(&mut z, 0.5..=6.0)
        .logarithmic(true)
        .clamping(egui::SliderClamping::Never)
        .custom_formatter(|v, _| format!("{v:.2} x"));
    if ui
        .add(slider)
        .on_hover_text("1 shows the whole stage, 2 is twice as close")
        .changed()
    {
        s.set_camera((at, z));
    }
    if ui
        .button("Show the whole stage here")
        .on_hover_text("Puts the frame back on the whole stage, at this time")
        .clicked()
    {
        s.reset_camera();
    }
    ui.separator();

    let (t, _) = s.time();
    match s.camera_ease() {
        Some(ease) => {
            ui.strong(format!("Camera mark at {t:.2} s"));
            ui.horizontal(|ui| {
                ui.label("Get here:");
                for (e, word, tip) in WAYS {
                    if ui
                        .selectable_label(ease == e, word)
                        .on_hover_text(tip)
                        .clicked()
                    {
                        s.set_camera_ease(e);
                    }
                }
            });
            if ui
                .button("Delete this camera mark")
                .on_hover_text("Delete or X")
                .clicked()
            {
                s.delete_camera_mark();
            }
        }
        None => {
            ui.label(format!("No camera mark at {t:.2} s."));
            if ui
                .button("Set a camera mark here")
                .on_hover_text("Holds the frame as it is now, at this time (K)")
                .clicked()
            {
                s.set_camera((at, zoom));
            }
        }
    }
    ui.add_enabled_ui(s.camera_marks() > 0, |ui| {
        ui.horizontal(|ui| {
            if ui.button("Last mark").on_hover_text("[").clicked() {
                s.go_to_camera_mark(false);
            }
            if ui.button("Next mark").on_hover_text("]").clicked() {
                s.go_to_camera_mark(true);
            }
        });
        if ui
            .button("Delete all camera marks")
            .on_hover_text("The camera stands still and shows the whole stage. Z puts them back")
            .clicked()
        {
            s.delete_camera();
        }
    });
    ui.separator();
    let depth = ui.scope(|ui| near_or_far(ui, s)).response;
    // The picked member lights up while the mouse is on this part.
    let over = ui.rect_contains_pointer(depth.rect);
    s.light_picked(over);
}

/// The depth of the picked member.
fn near_or_far(ui: &mut egui::Ui, s: &mut Session) {
    ui.strong("Near or far");
    let Some((name, depth)) = s.picked_depth() else {
        ui.label("Click a thing on the stage to pick it.");
        return;
    };
    egui::ComboBox::from_id_salt("depth of")
        .selected_text(&name)
        .width(200.0)
        .show_ui(ui, |ui| {
            for m in s.members().into_iter().rev() {
                if ui.selectable_label(m == name, &m).clicked() {
                    s.pick_member(&m);
                }
            }
        });
    ui.horizontal_wrapped(|ui| {
        for (d, word, tip) in DEPTHS {
            if ui
                .selectable_label((depth - d).abs() < 0.001, word)
                .on_hover_text(tip)
                .clicked()
            {
                s.set_picked_depth(d);
            }
        }
    });
    let mut d = depth;
    let slider = egui::Slider::new(&mut d, 0.0..=2.0)
        .step_by(0.05)
        .clamping(egui::SliderClamping::Never);
    if ui
        .add(slider)
        .on_hover_text("How much the camera moves it: 0 not at all, 1 as the stage")
        .changed()
    {
        s.set_picked_depth(d.max(0.0));
    }
    ui.weak("It shows when the camera moves or goes closer.");
}
