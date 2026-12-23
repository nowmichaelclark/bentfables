//! A window test of the beat on the timeline (B-044).

use super::*;

/// With music in the scene, a key that is dragged goes to a half beat, the
/// button puts a picked key on the beat, and Z takes it back. Without music
/// there is no button.
#[test]
fn keys_go_to_the_beat_of_the_music() {
    let mut scene = kurd_scene();
    scene["music"] = json!({"seed": 1, "request": "bpm=120"});
    scene["keys"] = json!([
        {"t": 2.2, "who": "kurd-man", "part": "larm", "turn": 5, "take": "larm-pose"}
    ]);
    let file = TestScene::new("beat", &scene);
    let mut h = file.window();
    open(&mut h, &file);
    press(&mut h, egui::Key::Space);
    h.get_by_label("Open all").click();
    frames(&mut h);
    h.get_by_label("larm of kurd-man, turn key at 2.20 s (pose)")
        .click();
    frames(&mut h);
    h.get_by_label("Put the picked keys on the beat").click();
    frames(&mut h);
    // Half beats are at 0.085 s and then each 0.25 s: 2.085 is nearer
    // than 2.335.
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["keys"][0]["t"], 2.085);
    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["keys"][0]["t"], 2.2);

    h.get_by_label("Snap to the beat").click();
    frames(&mut h);
    let p = key_at(&h, "larm of kurd-man, turn key at 2.20 s (pose)");
    drag(&mut h, p, [p[0] + 100.0, p[1]]);
    press(&mut h, egui::Key::S);
    let t = file.saved()["keys"][0]["t"].as_f64().unwrap();
    let half = (t - 0.085) / 0.25;
    assert!(t > 2.4 && (half - half.round()).abs() < 0.01, "{t}");

    let file = TestScene::new("no-beat", &kurd_scene());
    let mut h = file.window();
    open(&mut h, &file);
    assert!(h.query_by_label("Snap to the beat").is_none());
}
