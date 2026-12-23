//! A window test of the ready moves (B-043).

use super::*;

/// Click Hop, make it stronger, undo it, and take another move. The keys
/// are in the scene, and one Z takes all of a move back.
#[test]
fn a_ready_move_is_written_changed_and_undone() {
    let file = TestScene::new("moves", &kurd_scene());
    let mut h = file.window();
    open(&mut h, &file);
    press(&mut h, egui::Key::Space);
    press(&mut h, egui::Key::Home);
    h.get_by_label("Moves").click();
    frames(&mut h);
    shown(&h, "What does kurd-man do at 0.00 s?");
    h.get_by_label("Hop").click();
    frames(&mut h);
    // It plays at once.
    shown(&h, "playing");
    press(&mut h, egui::Key::S);
    let keys = file.saved()["keys"].as_array().unwrap().clone();
    assert!(keys.iter().all(|k| k["take"] == "hop-1"), "{keys:#?}");
    let high = |keys: &[Value]| {
        let y = keys.iter().filter_map(|k| k["move"][1].as_f64());
        y.fold(0.0, f64::min)
    };
    let one = high(&keys);
    assert!(one < -50.0);

    // A click on the slider "how strong", near its right end.
    let r = h
        .get_by_role_and_label(egui::accesskit::Role::Slider, "how strong")
        .rect();
    let p = [r.left() + r.height() * 4.5, r.center().y];
    drag(&mut h, [p[0] - 5.0, p[1]], p);
    press(&mut h, egui::Key::S);
    let keys = file.saved()["keys"].as_array().unwrap().clone();
    assert!(high(&keys) < one * 1.2, "{one} {}", high(&keys));
    assert!(keys.iter().all(|k| k["take"] == "hop-1"));

    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["keys"], json!([]));
    assert_eq!(file.saved()["cast"], kurd_scene()["cast"]);
}
