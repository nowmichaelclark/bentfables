//! A window test of the Library panel (B-041).

use super::*;

/// Search with the keyboard, add an owl, then fit the background, and
/// put a background in. The keys of the words do not move the scene.
#[test]
fn the_library_finds_a_figure_and_adds_it() {
    let mut scene = kurd_scene();
    scene["cast"].as_array_mut().unwrap().insert(
        0,
        json!({"name": "background", "rig": "../assets/bg-ga-lake/bg-ga-lake.rig.json", "z": -1}),
    );
    let file = TestScene::new("library", &scene);
    let mut h = file.window();
    open(&mut h, &file);
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");
    h.get_by_label("Library").click();
    frames(&mut h);
    shown(&h, "found. Click one to add it");

    // S and Space of the words must not save or play.
    let edit = h.get_by_role(egui::accesskit::Role::TextInput);
    edit.focus();
    frames(&mut h);
    for c in "snowy owl".chars() {
        let key = egui::Key::from_name(&c.to_uppercase().to_string());
        if let Some(k) = key.or((c == ' ').then_some(egui::Key::Space)) {
            h.key_press(k);
        }
        h.event(egui::Event::Text(c.to_string()));
        frames(&mut h);
    }
    shown(&h, "1 found. Click one");
    shown(&h, "paused");
    h.get_by_label("Add snowy-owl").click();
    frames(&mut h);
    shown(&h, "added snowy-owl");
    // A click on the stage gives the keys back to the stage.
    let edit = h.get_by_role(egui::accesskit::Role::TextInput).rect();
    h.hover_at(egui::pos2(edit.right() + 500.0, 60.0));
    frames(&mut h);
    let p = [edit.right() + 500.0, 60.0];
    drag(&mut h, p, p);
    press(&mut h, egui::Key::S);
    let saved = file.saved();
    let names: Vec<&str> = saved["cast"]
        .as_array()
        .unwrap()
        .iter()
        .filter_map(|m| m["name"].as_str())
        .collect();
    assert_eq!(names, ["background", "kurd-man", "snowy-owl"]);

    // A lake has no land: an owl that stands does not fit it.
    h.get_by_label("Only what fits this background").click();
    frames(&mut h);
    shown(&h, "Nothing fits");
}
