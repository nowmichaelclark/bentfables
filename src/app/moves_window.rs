//! The Moves window (B-043): ready moves for the picked figure. A click
//! writes the keys at the time on the screen and plays them. The
//! sliders change the move that was clicked last (`Session::try_move`).

use crate::moves::{Do, MOVES};
use crate::puppet::Session;
use eframe::egui;

/// Shows the window. False if a person closed it.
pub fn show(ctx: &egui::Context, s: &mut Session) -> bool {
    let mut open = true;
    egui::Window::new("Moves")
        .open(&mut open)
        .resizable(false)
        .default_width(270.0)
        .default_pos([16.0, 60.0])
        .show(ctx, |ui| form(ui, s));
    open
}

fn form(ui: &mut egui::Ui, s: &mut Session) {
    let Some(who) = s.move_figure() else {
        ui.label("Pick a figure first: Mode > Cast, then click it.");
        return;
    };
    ui.label(format!("What does {who} do at {:.2} s?", s.time().0));
    let now = s.trying().cloned();
    egui::Grid::new("moves").num_columns(3).show(ui, |ui| {
        for (i, m) in MOVES.iter().enumerate() {
            let on = now.as_ref().is_some_and(|d| d.word == m.word);
            let b = egui::Button::new(m.name)
                .selected(on)
                .min_size(egui::vec2(82.0, 24.0));
            if ui.add(b).on_hover_text(m.tip).clicked() {
                // Another button in the same place tries another move.
                let t = now.as_ref().map_or(s.time().0, |d| d.t);
                let far = if m.word == "drift" { 300.0 } else { 0.0 };
                s.try_move(Do {
                    word: m.word.into(),
                    t,
                    length: m.length,
                    strength: 1.0,
                    far: [far, 0.0],
                });
            }
            if i % 3 == 2 {
                ui.end_row();
            }
        }
    });
    ui.separator();
    let Some(mut d) = now else {
        ui.weak("Click a move. It plays at once, and Z takes it back.");
        return;
    };
    let mut changed = false;
    let mut slide = |ui: &mut egui::Ui, v: &mut f32, r, word: &str, tip: &str| {
        let r = ui
            .add(egui::Slider::new(v, r).text(word))
            .on_hover_text(tip);
        // A drag writes the move when it stops, a typed value at once.
        changed |= r.drag_stopped() || (r.changed() && !r.dragged());
    };
    // The values during a drag live in the window's memory.
    let id = ui.scope_id().with("draft");
    let draft: Option<(Do, Do)> = ui.data(|m| m.get_temp(id));
    if let Some((of, v)) = draft
        && of == d
    {
        d = v;
    }
    let was = s.trying().cloned();
    slide(ui, &mut d.strength, 0.2..=3.0, "how strong", "1 is normal");
    slide(
        ui,
        &mut d.length,
        0.3..=8.0,
        "seconds",
        "How long the move is",
    );
    if MOVES.iter().any(|m| m.word == d.word && m.goes) {
        let tip = "Stage pixels: above 0 is to the right. The picture is 2880 wide";
        slide(ui, &mut d.far[0], -1500.0..=1500.0, "to the side", tip);
        slide(ui, &mut d.far[1], -1000.0..=1000.0, "down", "Below 0 is up");
    }
    if let Some(was) = was {
        ui.data_mut(|m| m.insert_temp(id, (was, d.clone())));
    }
    if changed {
        s.try_move(d);
    }
    ui.horizontal(|ui| {
        if ui.button("Play it again").clicked() {
            s.play_again();
        }
        ui.weak("Z takes it back.");
    });
}
