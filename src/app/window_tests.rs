//! Window tests (B-033): they drive the real app window with
//! egui_kittest. A test clicks the menus and the panels, drags on the
//! stage and presses keys, as Mikey does, and then reads the text that
//! the window shows. There is no GPU and no real window: egui runs the
//! frames in memory. `plan/tech.md` says how a later row adds a test.
//! `window_tests/` holds the scenes that a test reads.

use super::App;
use eframe::egui;
use egui_kittest::Harness;
use egui_kittest::kittest::{NodeT, Queryable};
use serde_json::{Value, json};
use std::path::{Path, PathBuf};

/// The size of the window, as `bent app` opens it.
const SIZE: [f32; 2] = [1320.0, 820.0];

/// A test scene in `scenes/` (the Scene > Open menu lists that folder).
/// It goes away at the end of the test, also when the test fails.
struct TestScene(PathBuf);

impl TestScene {
    /// Writes `scene` as `scenes/window-<name>-<pid>.scene.json`.
    fn new(name: &str, scene: &Value) -> Self {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let path = root.join(format!(
            "scenes/window-{name}-{}.scene.json",
            std::process::id()
        ));
        std::fs::write(&path, serde_json::to_string_pretty(scene).unwrap()).unwrap();
        TestScene(path)
    }

    /// The scene file, as the app saves it now.
    fn saved(&self) -> Value {
        serde_json::from_str(&std::fs::read_to_string(&self.0).unwrap()).unwrap()
    }
}

impl Drop for TestScene {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.0);
    }
}

/// A scene of ten seconds with one puppet: Mikey's kurd-man.
fn kurd_scene() -> Value {
    json!({
        "format": "bentfables-scene 1",
        "length": 10.0,
        "drawn_fps": 30,
        "seed": 1,
        "paper": {"grey": 0.92, "grain": 0.05},
        "cast": [{
            "name": "kurd-man",
            "rig": "../assets/kurd-man/kurd-man.rig.json",
            "at": [1915, 855],
            "z": 0
        }],
        "keys": []
    })
}

/// The app in a window of `SIZE`, with no scene open.
fn window() -> Harness<'static, App> {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let mut h = Harness::builder()
        .with_size(SIZE)
        .build_ui_state(|ui, app: &mut App| app.show(ui), App::new(root));
    frames(&mut h);
    h
}

/// Runs a few frames. `Harness::run` waits until the window is still,
/// and a playing scene is never still.
fn frames(h: &mut Harness<'_, App>) {
    h.run_steps(3);
}

/// Opens `scene` with the menu: Scene > Open > its name.
fn open(h: &mut Harness<'_, App>, scene: &TestScene) {
    h.get_by_label("Scene").click();
    frames(h);
    h.get_by_label("Open").hover();
    frames(h);
    h.get_by_label(&super::scenes::name(&scene.0)).click();
    frames(h);
}

/// Presses `key` and lets the app run the frames after it.
fn press(h: &mut Harness<'_, App>, key: egui::Key) {
    h.key_press(key);
    frames(h);
}

/// A drag with the left button from `from` to `to`, in window points,
/// in a few steps, as a hand does.
fn drag(h: &mut Harness<'_, App>, from: [f32; 2], to: [f32; 2]) {
    let at = |f: f32| {
        egui::pos2(
            from[0] + (to[0] - from[0]) * f,
            from[1] + (to[1] - from[1]) * f,
        )
    };
    h.hover_at(at(0.0));
    frames(h);
    h.drag_at(at(0.0));
    frames(h);
    for i in 1..=4 {
        h.hover_at(at(i as f32 / 4.0));
        frames(h);
    }
    h.drop_at(at(1.0));
    frames(h);
}

/// A point on the stage: the middle of the free space left of the joint
/// panel.
fn stage_point(h: &Harness<'_, App>) -> [f32; 2] {
    let panel = h.get_by_label("The whole puppet").rect();
    [panel.left() / 2.0, SIZE[1] / 2.0]
}

/// The first label that the window shows and that contains `text`. It fails
/// with every label of the window, so that a failed test says what
/// showed.
fn shown(h: &Harness<'_, App>, text: &str) -> String {
    if let Some(n) = h.query_all_by_label_contains(text).next() {
        return text_of(&n.accesskit_node());
    }
    let all: Vec<String> = h
        .query_all_by(|n| !text_of(n).is_empty())
        .map(|n| text_of(&n.accesskit_node()))
        .collect();
    panic!("no label with {text:?} in the window. It shows: {all:#?}");
}

/// The text of a node: AccessKit keeps the text of a label in its value.
fn text_of(n: &egui_kittest::kittest::AccessKitNode<'_>) -> String {
    let text = if n.role() == egui::accesskit::Role::Label {
        n.value()
    } else {
        n.label()
    };
    text.unwrap_or_default()
}

/// Mikey's steps of B-030 in the window: tick "The whole puppet", turn
/// the kurd-man with a drag, press Tab to pick the next part. The turn
/// stays (before B-030 it snapped back to 0). S saves it as a key.
#[test]
fn a_whole_turn_stays_when_tab_picks_a_part() {
    let scene = TestScene::new("b030", &kurd_scene());
    let mut h = window();
    open(&mut h, &scene);
    shown(&h, "playing");
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");

    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    let p = stage_point(&h);
    drag(&mut h, p, [p[0], p[1] - 40.0]);
    shown(&h, "paused, pose not keyed");
    let status = shown(&h, "turn: ");
    let turn = status.rsplit_once("turn: ").unwrap().1.to_string();
    assert_ne!(turn, "0.0°", "the drag did not turn the puppet: {status}");

    press(&mut h, egui::Key::Tab);
    let status = shown(&h, "turn: ");
    assert!(
        status.ends_with(&format!("turn: {turn}")),
        "the turn did not stay after Tab: {status} (was {turn})"
    );
    let note = shown(&h, "kept the turn pose");
    assert!(note.contains(&turn), "{note}");

    press(&mut h, egui::Key::S);
    h.get_by_label("saved");
    let keys = scene.saved()["keys"].clone();
    assert_eq!(keys.as_array().map(Vec::len), Some(1), "{keys:#}");
}

/// Mikey's scene of 2026-12-10 (a copy): 14 keys of the kurd-man.
fn mikeys_test_scene() -> Value {
    serde_json::from_str(include_str!("window_tests/12-10-26-test.scene.json")).unwrap()
}

/// The labels of the timeline keys in the window (B-034).
fn timeline_keys(h: &Harness<'_, App>) -> Vec<String> {
    let mut v: Vec<String> = h
        .query_all_by_label_contains(" key at ")
        .map(|n| text_of(&n.accesskit_node()))
        .collect();
    v.sort();
    v
}

/// B-034: the timeline shows every key of Mikey's scene in its lane, and
/// a click on a key goes to its drawing and picks its part.
#[test]
fn the_timeline_shows_every_key_and_a_click_goes_to_it() {
    let scene = TestScene::new("b034", &mikeys_test_scene());
    let mut h = window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");
    h.get_by_label("Open all").click();
    frames(&mut h);

    let keys = timeline_keys(&h);
    assert_eq!(keys.len(), 14, "{keys:#?}");
    let lane = |what: &str| keys.iter().filter(|k| k.starts_with(what)).count();
    assert_eq!(lane("body of kurd-man, turn key"), 1, "{keys:#?}");
    assert_eq!(lane("larm of kurd-man, turn key"), 4, "{keys:#?}");
    assert_eq!(lane("rfoot of kurd-man, turn key"), 5, "{keys:#?}");
    assert_eq!(lane("leyebrow of kurd-man, turn key"), 1, "{keys:#?}");
    assert_eq!(lane("leyebrow of kurd-man, move key"), 3, "{keys:#?}");
    assert!(keys.iter().all(|k| k.ends_with("(pose)")), "{keys:#?}");

    // Only moves: the turn lanes go away.
    h.get_by_label("Only moves").click();
    frames(&mut h);
    assert_eq!(timeline_keys(&h).len(), 3);
    h.get_by_label("All keys").click();
    frames(&mut h);

    h.get_by_label("larm of kurd-man, turn key at 7.43 s (pose)")
        .click();
    frames(&mut h);
    shown(&h, "7.43 / 10.0 s");
    let status = shown(&h, "larm (");
    assert!(status.contains("35.7°"), "{status}");
    shown(&h, "the turn key of larm at 7.43 s");

    // A move key picks the move channel. Only moves: the move lane is
    // in view without a scroll.
    h.get_by_label("Only moves").click();
    frames(&mut h);
    h.get_by_label("leyebrow of kurd-man, move key at 3.47 s (pose)")
        .click();
    frames(&mut h);
    shown(&h, "3.47 / 10.0 s");
    shown(&h, "leyebrow (");
    shown(&h, "move: x -1.5, y -0.6");
}

/// The middle of the timeline key with the label `label`.
fn key_at(h: &Harness<'_, App>, label: &str) -> [f32; 2] {
    let c = h.get_by_label(label).rect().center();
    [c.x, c.y]
}

/// The labels of the timeline keys whose label starts with `what`.
fn lane_keys(h: &Harness<'_, App>, what: &str) -> Vec<String> {
    timeline_keys(h)
        .into_iter()
        .filter(|k| k.starts_with(what))
        .collect()
}

/// The times of the keys of `part` that set `channel`, in the saved
/// scene, sorted, with their ease.
fn saved_keys(scene: &TestScene, part: &str, channel: &str) -> Vec<(f64, String)> {
    let mut v: Vec<(f64, String)> = scene.saved()["keys"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|k| k["part"] == part && k.get(channel).is_some())
        .map(|k| {
            let ease = k["ease"].as_str().unwrap_or("step").to_string();
            (k["t"].as_f64().unwrap(), ease)
        })
        .collect();
    v.sort_by(|a, b| a.0.total_cmp(&b.0));
    v
}

/// B-035: in the timeline, drag a key to another drawing (Z undoes it),
/// pick keys with a box and delete them, pick keys with Shift+click,
/// copy them, paste them at the playhead and change their ease. S saves
/// the right keys.
#[test]
fn the_timeline_moves_deletes_pastes_and_eases_keys() {
    let scene = TestScene::new("b035", &mikeys_test_scene());
    let mut h = window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");
    h.get_by_label("Open all").click();
    frames(&mut h);

    // A click on a key picks it. Space then plays the scene, and does
    // not click the key again.
    h.get_by_label("larm of kurd-man, turn key at 1.93 s (pose)")
        .click();
    frames(&mut h);
    shown(&h, "1 key picked");
    press(&mut h, egui::Key::Space);
    shown(&h, "playing");
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");

    // Points for each second, from two keys of the larm lane.
    let a = key_at(&h, "larm of kurd-man, turn key at 1.93 s (pose)");
    let b = key_at(&h, "larm of kurd-man, turn key at 7.43 s (pose)");
    let per_s = (b[0] - a[0]) / (7.433 - 1.933);

    // Retime: one second later. Z undoes it, and the drag again.
    drag(&mut h, b, [b[0] + per_s, b[1]]);
    shown(&h, "moved 1 key by +1.00 s");
    let larm = lane_keys(&h, "larm of kurd-man, turn key");
    assert!(larm.iter().any(|k| k.contains("at 8.43 s")), "{larm:#?}");
    assert!(!larm.iter().any(|k| k.contains("at 7.43 s")), "{larm:#?}");
    press(&mut h, egui::Key::Z);
    shown(&h, "undone");
    h.get_by_label("larm of kurd-man, turn key at 7.43 s (pose)");
    drag(&mut h, b, [b[0] + per_s, b[1]]);
    h.get_by_label("larm of kurd-man, turn key at 8.43 s (pose)");

    // A box over the rfoot lane from 3.0 s to 7.5 s picks three keys.
    // Delete deletes them, and not the key at the playhead.
    let r = key_at(&h, "rfoot of kurd-man, turn key at 3.50 s (pose)");
    let x = |t: f32| a[0] + (t - 1.933) * per_s;
    drag(&mut h, [x(3.0), r[1] - 4.0], [x(7.5), r[1] + 4.0]);
    shown(&h, "3 keys picked");
    press(&mut h, egui::Key::Delete);
    shown(&h, "deleted 3 keys");
    assert_eq!(lane_keys(&h, "rfoot of kurd-man, turn key").len(), 2);

    // Shift+click picks two keys. Copy, go to 0 s, paste: the keys go
    // in at 0 s and 2.87 s, and they stay picked. Then a linear ease.
    h.get_by_label("larm of kurd-man, turn key at 1.93 s (pose)")
        .click();
    frames(&mut h);
    shown(&h, "1 key picked");
    h.get_by_label("larm of kurd-man, turn key at 4.80 s (pose)")
        .click_modifiers(egui::Modifiers::SHIFT);
    frames(&mut h);
    shown(&h, "2 keys picked");
    h.event(egui::Event::Copy);
    frames(&mut h);
    press(&mut h, egui::Key::Home);
    shown(&h, "0.00 / 10.0 s");
    h.key_press_modifiers(egui::Modifiers::COMMAND, egui::Key::V);
    frames(&mut h);
    shown(&h, "pasted 2 keys at 0.00 s");
    shown(&h, "2 keys picked");
    h.get_by_label("linear").click();
    frames(&mut h);
    shown(&h, "the ease of 2 keys is linear");
    assert_eq!(lane_keys(&h, "larm of kurd-man, turn key").len(), 6);

    press(&mut h, egui::Key::S);
    h.get_by_label("saved");
    let inout = |t: f64| (t, "inout".to_string());
    let linear = |t: f64| (t, "linear".to_string());
    assert_eq!(
        saved_keys(&scene, "larm", "turn"),
        [
            linear(0.0),
            inout(1.933),
            linear(2.867),
            inout(4.8),
            inout(8.433),
            inout(9.067)
        ]
    );
    assert_eq!(
        saved_keys(&scene, "rfoot", "turn"),
        [inout(2.333), inout(9.0)]
    );
    assert_eq!(scene.saved()["keys"].as_array().unwrap().len(), 13);
}
