//! A window test of the Together window (B-048).

use super::*;

/// The owl shows only in a box that is drawn on the picture. Z takes it
/// back. A man goes out with what sits on him.
#[test]
fn an_opening_is_drawn_and_a_rider_goes_with_its_figure() {
    let mut scene = kurd_scene();
    scene["cast"].as_array_mut().unwrap().push(json!({
        "name": "owl", "rig": "../assets/great-horned-owl/great-horned-owl.rig.json",
        "at": [600, 700], "scale": 0.5, "z": 3, "on": "kurd-man/larm"
    }));
    let file = TestScene::new("together", &scene);
    let mut h = file.window();
    open(&mut h, &file);
    press(&mut h, egui::Key::Space);
    h.get_by_label("Mode").click();
    frames(&mut h);
    h.get_by_label("Cast: move, scale and stack the puppets")
        .click();
    frames(&mut h);
    press(&mut h, egui::Key::Escape);
    shown(&h, "owl (2/2");
    h.get_by_label("Together").click();
    frames(&mut h);
    shown(&h, "It sits on kurd-man/larm");

    h.get_by_label("Draw a box").click();
    frames(&mut h);
    drag(&mut h, [600.0, 120.0], [800.0, 300.0]);
    press(&mut h, egui::Key::S);
    let saved = file.saved();
    let points = saved["cast"][1]["inside"]["points"].as_array().unwrap();
    assert_eq!(points.len(), 4);
    shown(&h, "Remove the opening");
    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert!(file.saved()["cast"][1].get("inside").is_none());

    h.get_by_label("Take it off").click();
    frames(&mut h);
    press(&mut h, egui::Key::S);
    assert!(file.saved()["cast"][1].get("on").is_none());
    press(&mut h, egui::Key::Z);

    // Tab picks the other figure: the man. The owl goes out with him.
    press(&mut h, egui::Key::Tab);
    press(&mut h, egui::Key::Delete);
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["cast"], json!([]));
}
