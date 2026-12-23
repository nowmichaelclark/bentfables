//! A window test of the Run past window (B-051).

use super::*;

/// Background > Let it run past: a side, the other side, and one Z each.
#[test]
fn the_background_runs_past_to_a_side_and_stops() {
    let mut scene = kurd_scene();
    // The kurd-man as the background: his pictures are small, so this is fast.
    let mut bg = scene["cast"][0].clone();
    bg["name"] = json!("background");
    bg["z"] = json!(-50);
    scene["cast"].as_array_mut().unwrap().insert(0, bg);
    let file = TestScene::new("run", &scene);
    let mut h = file.window();
    open(&mut h, &file);
    h.get_by_label("Background").click();
    frames(&mut h);
    h.get_by_label("Let it run past ...").click();
    frames(&mut h);
    h.get_by_label("To the left").click();
    frames(&mut h);
    shown(&h, "background runs to the left, 1000 pixels a second");
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["cast"][0]["run"], json!(-1000.0));
    h.get_by_label("Stand still").click();
    frames(&mut h);
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["cast"], scene["cast"]);
    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["cast"][0]["run"], json!(-1000.0));
}
