//! The Effects window (B-047): rain, snow, leaves and others. A click adds
//! the effect at the time on the screen and plays it. The sliders change
//! the effect that was added last (`Session::try_effect`).

use crate::effects::{Do, EFFECTS};
use crate::puppet::Session;
use eframe::egui;

/// Shows the window. False if a person closed it.
pub fn show(ctx: &egui::Context, s: &mut Session) -> bool {
    let mut open = true;
    egui::Window::new("Effects")
        .open(&mut open)
        .resizable(false)
        .default_width(290.0)
        .default_pos([16.0, 60.0])
        .show(ctx, |ui| form(ui, s));
    open
}

fn form(ui: &mut egui::Ui, s: &mut Session) {
    let (t, length) = s.time();
    let now = s.trying_effect().cloned();
    let from = now.as_ref().map_or(t, |d| d.from);
    ui.label(format!("Add at {from:.2} s:"));
    egui::Grid::new("effects").num_columns(3).show(ui, |ui| {
        for (i, e) in EFFECTS.iter().enumerate() {
            let on = now.as_ref().is_some_and(|d| d.word == e.word);
            let b = egui::Button::new(e.name)
                .selected(on)
                .min_size(egui::vec2(88.0, 24.0));
            if ui.add(b).on_hover_text(e.tip).clicked() {
                let at = now.as_ref().map_or_else(|| s.feet(), |d| d.at);
                s.try_effect(Do {
                    word: e.word.into(),
                    from,
                    until: length,
                    amount: 1.0,
                    size: 1.0,
                    at,
                    seed: 1,
                });
            }
            if i % 3 == 2 {
                ui.end_row();
            }
        }
    });
    if let Some(d) = now {
        ui.separator();
        change(ui, s, d, length);
    } else {
        ui.weak("Smoke, dust and splashes start at the feet of the picked figure.");
    }
    let all = s.effects();
    if !all.is_empty() {
        ui.separator();
        ui.strong("In this scene");
        for l in all {
            ui.horizontal(|ui| {
                ui.label(&l);
                let b = ui.button("Remove").on_hover_text("Z puts it back");
                if b.clicked() {
                    s.remove_effect(&l);
                }
            });
        }
    }
}

/// The sliders of the effect that was added last.
fn change(ui: &mut egui::Ui, s: &mut Session, now: Do, length: f32) {
    let Some(kind) = EFFECTS.iter().find(|e| e.word == now.word) else {
        return;
    };
    // The values during a drag live in the window's memory.
    let id = ui.scope_id().with("draft");
    let draft: Option<(Do, Do)> = ui.data(|m| m.get_temp(id));
    let mut d = match draft {
        Some((of, v)) if of == now => v,
        _ => now.clone(),
    };
    let mut changed = false;
    let mut slide = |ui: &mut egui::Ui, v: &mut f32, r, word: &str, tip: &str| {
        let r = ui
            .add(egui::Slider::new(v, r).text(word))
            .on_hover_text(tip);
        // A drag writes the effect when it stops, a typed value at once.
        changed |= r.drag_stopped() || (r.changed() && !r.dragged());
    };
    slide(ui, &mut d.amount, 0.2..=4.0, "how much", "1 is normal");
    slide(ui, &mut d.size, 0.3..=3.0, "how big", "1 is normal");
    if kind.lasts {
        let r = now.from + 0.1..=length;
        slide(ui, &mut d.until, r, "until (seconds)", "When it stops");
    }
    if kind.place {
        let tip = "The place on the stage. The picture is 2880 wide and 2160 high";
        slide(ui, &mut d.at[0], 0.0..=2880.0, "from the left", tip);
        slide(ui, &mut d.at[1], 0.0..=2160.0, "from the top", tip);
    }
    ui.horizontal(|ui| {
        let tip = "The same effect with the pieces in other places";
        if ui.button("Another one").on_hover_text(tip).clicked() {
            d.seed += 1;
            changed = true;
        }
        if ui.button("Play it again").clicked() {
            s.play_again();
        }
        ui.weak("Z takes it back.");
    });
    ui.data_mut(|m| m.insert_temp(id, (now, d.clone())));
    if changed {
        s.try_effect(d);
    }
}
