//! A window test of the Effects window (B-047).

use super::*;

/// A click on Snow adds it and plays it, "Another one" changes it, one Z
/// takes all of it back, and Remove takes one out.
#[test]
fn snow_is_added_changed_undone_and_removed() {
    let file = TestScene::new("effects", &kurd_scene());
    let mut h = file.window();
    open(&mut h, &file);
    press(&mut h, egui::Key::Space);
    press(&mut h, egui::Key::Home);
    h.get_by_label("Effects").click();
    frames(&mut h);
    h.get_by_label("Snow").click();
    frames(&mut h);
    shown(&h, "added snow-1");
    press(&mut h, egui::Key::S);
    let one = file.saved();
    let n = one["cast"].as_array().unwrap().len();
    assert!(n > 20, "{n}");
    h.get_by_label("Another one").click();
    frames(&mut h);
    press(&mut h, egui::Key::S);
    let two = file.saved();
    assert_eq!(
        two["cast"].as_array().unwrap().len(),
        n,
        "in place of the first"
    );
    assert_ne!(one["keys"], two["keys"]);

    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["cast"], kurd_scene()["cast"]);

    h.get_by_label("Dust").click();
    frames(&mut h);
    h.get_by_label("Remove").click();
    frames(&mut h);
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["keys"], json!([]));
}
