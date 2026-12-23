//! A window test of the Check window (B-045).

use super::*;

/// The kurd-man stands still: the check says so. After a move is added it
/// says that the scene changed, and a click on a fault goes to its time.
#[test]
fn the_check_lists_faults_and_a_click_goes_there() {
    let mut scene = kurd_scene();
    scene["keys"] = json!([
        {"t": 0.0, "who": "kurd-man", "move": [0, 0]},
        {"t": 4.0, "who": "kurd-man", "move": [500, 0], "ease": "linear"}
    ]);
    let file = TestScene::new("check", &scene);
    let mut h = file.window();
    open(&mut h, &file);
    press(&mut h, egui::Key::Space);
    press(&mut h, egui::Key::Home);
    h.get_by_label("Check").click();
    frames(&mut h);
    let fault = shown(&h, "a weak end: almost nothing moves for the last 5.9 s");
    h.get_by_label(&fault).click();
    frames(&mut h);
    shown(&h, "4.00 / 10.0 s");
    assert!(h.query_by_label_contains("The scene changed").is_none());
    press(&mut h, egui::Key::K);
    shown(&h, "The scene changed after this check.");
}
