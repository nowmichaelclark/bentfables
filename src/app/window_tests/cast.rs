//! Window tests of Cast mode: remove a puppet with its keys.

use super::*;

/// A scene of five seconds with two puppets of `scenes/`: the ground at
/// the back and the man in front. The man has two keys, the ground one.
fn two_puppets() -> Value {
    json!({
        "format": "bentfables-scene 1",
        "length": 5.0,
        "drawn_fps": 15,
        "seed": 1,
        "paper": {"grey": 0.92, "grain": 0.05},
        "cast": [
            {"name": "ground", "rig": "ground.rig.json", "at": [0, 1870], "z": 0},
            {"name": "man", "rig": "shapes.rig.json", "at": [1300, 1290], "z": 1}
        ],
        "keys": [
            {"t": 1.0, "who": "man", "part": "arm_r", "turn": -40, "ease": "inout", "take": "arm_r-pose"},
            {"t": 2.0, "who": "man", "move": [40, 0], "ease": "linear", "take": "man-pose"},
            {"t": 1.0, "who": "ground", "move": [0, 10], "ease": "inout", "take": "ground-pose"}
        ]
    })
}

/// Clicks Mode > Cast.
fn cast_mode(h: &mut Harness<'_, App>) {
    h.get_by_label("Mode").click();
    frames(h);
    h.get_by_label("Cast: move, scale and stack the puppets")
        .click();
    frames(h);
    // A radio button keeps the menu open: Escape closes it.
    press(h, egui::Key::Escape);
}

/// Mikey's steps: Cast mode picks the front puppet (the man). Cast >
/// "Remove the puppet and its keys" takes him out with his two keys. Z
/// puts him back. Delete takes him out again, and S saves the scene with
/// the ground and its one key only.
#[test]
fn cast_removes_a_puppet_with_its_keys() {
    let scene = TestScene::new("cast-remove", &two_puppets());
    let mut h = scene.window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");
    cast_mode(&mut h);
    shown(&h, "man (2/2");

    h.get_by_label("Cast").click();
    frames(&mut h);
    h.get_by_label("Remove the puppet and its keys Delete")
        .click();
    frames(&mut h);
    shown(&h, "removed man and its 2 keys");
    shown(&h, "ground (1/1");

    press(&mut h, egui::Key::Z);
    shown(&h, "undone");
    // Z leaves the ground picked; Tab picks the man again.
    press(&mut h, egui::Key::Tab);
    shown(&h, "man (2/2");
    press(&mut h, egui::Key::Delete);
    shown(&h, "removed man and its 2 keys");

    press(&mut h, egui::Key::S);
    shown(&h, "saved");
    let saved = scene.saved();
    let names: Vec<&str> = saved["cast"]
        .as_array()
        .unwrap()
        .iter()
        .filter_map(|m| m["name"].as_str())
        .collect();
    assert_eq!(names, ["ground"]);
    let keys = saved["keys"].as_array().unwrap();
    assert_eq!(keys.len(), 1, "{keys:#?}");
    assert_eq!(keys[0]["who"], "ground");

    // The last puppet can go too: the window still runs and plays.
    press(&mut h, egui::Key::Delete);
    shown(&h, "removed ground and its 1 key ");
    shown(&h, "no puppet picked");
    press(&mut h, egui::Key::Space);
    frames(&mut h);
    shown(&h, "playing");
}
