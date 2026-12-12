//! Window tests (B-033): they drive the real app window with
//! egui_kittest. A test clicks the menus and the panels, drags on the
//! stage and presses keys, as Mikey does, and then reads the text that
//! the window shows. There is no GPU and no real window: egui runs the
//! frames in memory. `plan/tech.md` says how a later row adds a test.
//! `window_tests/` holds the scenes that a test reads, and the tests of
//! Claude's copy (`claude.rs`, B-039).

mod cast;
mod claude;

use super::App;
use eframe::egui;
use egui_kittest::Harness;
use egui_kittest::kittest::{NodeT, Queryable};
use serde_json::{Value, json};
use std::path::{Path, PathBuf};

/// The size of the window, as `bent app` opens it.
const SIZE: [f32; 2] = [1320.0, 820.0];

/// A test scene in `scenes/` of a temp folder of its own (the Scene > Open
/// menu lists that folder). Each test has its own folder, because the
/// tests run at the same time: a scene that another test adds or removes
/// moves the rows of the menu between two frames, and a click then opens
/// the wrong scene. `assets` in the folder is a link to the repo's
/// `assets/`, and each rig of the repo's `scenes/` has a link too. The
/// folder goes away at the end of the test, also when the
/// test fails.
struct TestScene(PathBuf);

impl TestScene {
    /// Writes `scene` as `scenes/window-<name>.scene.json` in a new temp
    /// folder.
    fn new(name: &str, scene: &Value) -> Self {
        let repo = Path::new(env!("CARGO_MANIFEST_DIR"));
        let root = std::env::temp_dir().join(format!("bent-window-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&root);
        std::fs::create_dir_all(root.join("scenes")).unwrap();
        std::os::unix::fs::symlink(repo.join("assets"), root.join("assets")).unwrap();
        // The rigs of `scenes/` (the ground and the shapes man), for the
        // scenes that name them.
        for e in std::fs::read_dir(repo.join("scenes")).unwrap().flatten() {
            if e.file_name().to_string_lossy().ends_with(".rig.json") {
                std::os::unix::fs::symlink(e.path(), root.join("scenes").join(e.file_name()))
                    .unwrap();
            }
        }
        Self::write(root.join(format!("scenes/window-{name}.scene.json")), scene)
    }

    fn write(path: PathBuf, scene: &Value) -> Self {
        std::fs::write(&path, serde_json::to_string_pretty(scene).unwrap()).unwrap();
        TestScene(path)
    }

    /// The temp folder: the root of the app in the test.
    fn root(&self) -> PathBuf {
        self.0
            .parent()
            .and_then(Path::parent)
            .unwrap()
            .to_path_buf()
    }

    /// The app in a window of `SIZE` on the temp folder, with no scene
    /// open.
    fn window(&self) -> Harness<'static, App> {
        window_on(self.root())
    }

    /// The scene file, as the app saves it now.
    fn saved(&self) -> Value {
        serde_json::from_str(&std::fs::read_to_string(&self.0).unwrap()).unwrap()
    }
}

impl Drop for TestScene {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(self.root());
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

/// The app in a window of `SIZE` on `root`, with no scene open.
fn window_on(root: PathBuf) -> Harness<'static, App> {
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
    let mut h = scene.window();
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
    let mut h = scene.window();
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
    let mut h = scene.window();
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

/// The number of keys in the saved scene.
fn saved_key_count(scene: &TestScene) -> usize {
    scene.saved()["keys"].as_array().map_or(0, Vec::len)
}

/// The turn on the status line: the text after "turn: ".
fn whole_turn(h: &Harness<'_, App>) -> String {
    let status = shown(h, "turn: ");
    status.rsplit_once("turn: ").unwrap().1.to_string()
}

/// B-036, auto-key on (D22): a pose keys itself when the scene plays and
/// when the drawing changes, so K is not needed. A drag of a part while
/// the scene plays records a take, as before.
#[test]
fn auto_key_on_keys_a_pose_at_play_and_at_a_drawing_change() {
    let scene = TestScene::new("b036-on", &kurd_scene());
    let mut h = scene.window();
    open(&mut h, &scene);
    shown(&h, "Auto-key: a pose keys itself");
    press(&mut h, egui::Key::Space);
    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    let p = stage_point(&h);

    // A pose, then the next drawing: the pose keys itself.
    drag(&mut h, p, [p[0], p[1] - 40.0]);
    shown(&h, "paused, pose not keyed");
    let turn = whole_turn(&h);
    press(&mut h, egui::Key::ArrowRight);
    shown(&h, "kept the turn pose");
    shown(&h, "paused");

    // A pose, then play: the pose keys itself too.
    drag(&mut h, p, [p[0], p[1] + 25.0]);
    shown(&h, "paused, pose not keyed");
    press(&mut h, egui::Key::Space);
    shown(&h, "playing");
    shown(&h, "kept the turn pose");
    press(&mut h, egui::Key::S);
    h.get_by_label("saved");
    assert_eq!(saved_key_count(&scene), 2, "{:#}", scene.saved()["keys"]);
    assert_ne!(turn, "0.0°", "the drag did not turn the puppet");

    // While it plays, a drag of a part records a take of keys.
    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    drag(&mut h, p, [p[0], p[1] - 40.0]);
    shown(&h, "take of ");
}

/// B-036, auto-key off (D22): A turns it off, and a red sign says so.
/// Mikey moves the whole puppet and a part freely, also while the scene
/// plays. Nothing is keyed or saved. K keys a pose, and A again (auto-key
/// on) takes the free poses away.
#[test]
fn auto_key_off_lets_mikey_play_with_the_puppet() {
    let scene = TestScene::new("b036-off", &kurd_scene());
    let mut h = scene.window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::A);
    shown(&h, "AUTO-KEY OFF");
    shown(&h, "playing");
    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    let p = stage_point(&h);

    // While it plays: the whole puppet turns, and no take records.
    drag(&mut h, p, [p[0], p[1] - 40.0]);
    shown(&h, "playing");
    let turn = whole_turn(&h);
    assert_ne!(
        turn, "0.0°",
        "the drag did not turn the puppet while it played"
    );
    frames(&mut h);
    assert_eq!(
        whole_turn(&h),
        turn,
        "the free turn did not stay while it played"
    );

    // A part turns freely too, and the whole turn stays.
    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    drag(&mut h, p, [p[0], p[1] + 30.0]);
    shown(&h, "playing");
    shown(&h, "Free poses: 2");
    press(&mut h, egui::Key::Space);
    press(&mut h, egui::Key::ArrowRight);
    shown(&h, "Free poses: 2");
    press(&mut h, egui::Key::S);
    h.get_by_label("saved");
    assert_eq!(saved_key_count(&scene), 0, "a free pose was keyed or saved");

    // K keys the pose of the picked part: that free pose goes.
    press(&mut h, egui::Key::K);
    shown(&h, "Free poses: 1");
    // Auto-key on again: the free whole turn goes away.
    press(&mut h, egui::Key::A);
    shown(
        &h,
        "auto-key on: a pose keys itself (1 free poses went away)",
    );
    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    assert_eq!(
        whole_turn(&h),
        "0.0°",
        "the free whole turn did not go away"
    );
    press(&mut h, egui::Key::S);
    assert_eq!(saved_key_count(&scene), 1, "{:#}", scene.saved()["keys"]);
}

/// The keys in the saved scene of the whole `who` (no part) that set
/// `channel`.
fn saved_whole_keys(scene: &TestScene, who: &str, channel: &str) -> Vec<Value> {
    scene.saved()["keys"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|k| k["who"] == who && k.get("part").is_none() && k.get(channel).is_some())
        .cloned()
        .collect()
}

/// B-031: with auto-key on, Mikey moves the whole puppet while the scene
/// plays. The drag records a take of move keys, the timeline shows them
/// and S saves them. A squash of a part while it plays records a take
/// too. Before B-031 both said "pause first".
#[test]
fn a_whole_puppet_move_while_playing_records_keys() {
    let scene = TestScene::new("b031", &kurd_scene());
    let mut h = scene.window();
    open(&mut h, &scene);
    shown(&h, "playing");
    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    // C picks the channel: turn, then squash and stretch, then move.
    press(&mut h, egui::Key::C);
    press(&mut h, egui::Key::C);
    shown(&h, "a pose sets move");
    let p = stage_point(&h);

    drag(&mut h, p, [p[0] + 60.0, p[1] - 40.0]);
    shown(&h, "playing");
    shown(&h, "take of all of kurd-man (move)");
    h.get_by_label("Open all").click();
    frames(&mut h);
    assert!(
        timeline_keys(&h)
            .iter()
            .any(|k| k.starts_with("all of kurd-man, move key at")),
        "the timeline shows no move key: {:#?}",
        timeline_keys(&h)
    );

    // A part's squash while it plays records a take too.
    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    press(&mut h, egui::Key::C);
    press(&mut h, egui::Key::C);
    shown(&h, "a pose sets squash and stretch");
    drag(&mut h, p, [p[0] + 40.0, p[1]]);
    shown(&h, "(scale)");

    press(&mut h, egui::Key::S);
    h.get_by_label("saved");
    let moves = saved_whole_keys(&scene, "kurd-man", "move");
    assert!(moves.len() >= 2, "{:#}", scene.saved()["keys"]);
    assert!(
        moves
            .iter()
            .all(|k| k["take"] == "kurd-man-1" && k["ease"] == "linear"),
        "{moves:#?}"
    );
    assert_ne!(
        moves.first().unwrap()["move"],
        moves.last().unwrap()["move"],
        "the take did not move the puppet: {moves:#?}"
    );
    let scales = scene.saved()["keys"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|k| k.get("part").is_some() && k.get("scale").is_some())
        .count();
    assert!(scales >= 2, "{:#}", scene.saved()["keys"]);
}

/// Presses Tab until the joint panel picks `part`.
fn pick(h: &mut Harness<'_, App>, part: &str) {
    for _ in 0..8 {
        if h.query_all_by_label_contains(&format!("{part} ("))
            .next()
            .is_some()
        {
            return;
        }
        press(h, egui::Key::Tab);
    }
    shown(h, &format!("{part} ("));
}

/// The picture of the stage, as the app shows it now.
fn stage_picture(h: &Harness<'_, App>) -> Vec<u32> {
    h.state().session.as_ref().unwrap().buf.clone()
}

/// The turn under the dial of the joint view: "turn now 12.5°".
fn dial_turn(h: &Harness<'_, App>) -> String {
    let t = shown(h, "turn now ");
    t.trim_start_matches("turn now ").to_string()
}

/// B-037 (D23): a drag in the joint view turns the picked part as a drag
/// on the stage does. The stage shows the same pose, the limit of the
/// arm stops it, and Z undoes it.
#[test]
fn a_drag_in_the_joint_view_turns_the_part_on_the_stage() {
    let scene = TestScene::new("b037-drag", &kurd_scene());
    let mut h = scene.window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");
    pick(&mut h, "larm");
    assert_eq!(dial_turn(&h), "0.0°");
    let before = stage_picture(&h);

    let c = h
        .get_by_label(super::joint::JOINT_VIEW_LABEL)
        .rect()
        .center();
    drag(&mut h, [c.x, c.y], [c.x, c.y + 30.0]);
    shown(&h, "paused, pose not keyed");
    let turn = dial_turn(&h);
    assert_ne!(
        turn, "0.0°",
        "the drag in the joint view did not turn the arm"
    );
    // The stage shows the same pose: its picture changed, and its status
    // line has the turn of the dial.
    assert_ne!(before, stage_picture(&h), "the stage did not change");
    let status = shown(&h, "°, limit");
    assert!(
        status.starts_with("larm (") && status.contains(&format!(") {turn}, limit")),
        "{status} (dial {turn})"
    );

    // A long drag: the limit of the arm stops it, as on the stage.
    drag(&mut h, [c.x, c.y], [c.x, c.y + 400.0]);
    shown(&h, "STOPPED at ");

    // K keys the pose; Z undoes the key.
    press(&mut h, egui::Key::K);
    shown(&h, "turn key of larm");
    press(&mut h, egui::Key::S);
    h.get_by_label("saved");
    assert_eq!(saved_key_count(&scene), 1, "{:#}", scene.saved()["keys"]);
    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert_eq!(saved_key_count(&scene), 0, "{:#}", scene.saved()["keys"]);
}

/// B-037 (D23): a click on a child part in the joint view picks it.
#[test]
fn a_click_in_the_joint_view_picks_a_child_part() {
    let scene = TestScene::new("b037-click", &kurd_scene());
    let mut h = scene.window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    pick(&mut h, "body");
    let rect = h.get_by_label(super::joint::JOINT_VIEW_LABEL).rect();
    // A point of the joint view on the arm. The session says which part
    // is under each point; the click itself goes through the window.
    let k = {
        let s = h.state().session.as_ref().unwrap();
        let w = s.closeup_size().expect("the joint view shows") as f32;
        rect.width() / w
    };
    let mut on_arm = None;
    'find: for i in 1..40 {
        for j in 1..40 {
            let p = rect.min + egui::vec2(i as f32, j as f32) * rect.width() / 40.0;
            let at = (p - rect.min) / k;
            let s = h.state().session.as_ref().unwrap();
            if s.part_in_closeup(at.x, at.y).as_deref() == Some("larm") {
                on_arm = Some(p);
                break 'find;
            }
        }
    }
    let p = on_arm.expect("the arm shows in the joint view of the body");
    h.hover_at(p);
    frames(&mut h);
    h.drag_at(p);
    frames(&mut h);
    h.drop_at(p);
    frames(&mut h);
    shown(&h, "larm (");
    shown(&h, "picked larm in the joint view");
}

/// Opens Cut out > Fix the edge of a figure > `figure`.
fn open_figure(h: &mut Harness<'_, App>, figure: &str) {
    h.get_by_label("Cut out").click();
    frames(h);
    h.get_by_label("Fix the edge of a figure").hover();
    frames(h);
    h.get_by_label(figure).click();
    frames(h);
}

/// A temp copy of the repo for a window test that reads a source picture:
/// `scenes/` and a copy of the kurd-man figure.
/// The source picture of the copy is a picture that the test makes, at
/// the size of the real one (538 x 881 px): the figure in dark grey on
/// light paper, from the figure's own mask.png. So the test needs no
/// picture from `~/.cache/bentfables/sources/` and runs on CI too. The
/// folder goes away at the end of the test, also when the test fails.
struct TempRepo(PathBuf);

impl TempRepo {
    fn new(name: &str) -> Self {
        let repo = Path::new(env!("CARGO_MANIFEST_DIR"));
        let root = std::env::temp_dir().join(format!("bent-window-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&root);
        std::fs::create_dir_all(root.join("scenes")).unwrap();
        let fig = root.join("assets/kurd-man");
        copy_dir(&repo.join("assets/kurd-man"), &fig);
        let mask = crate::cut::read_png_file(&fig.join("mask.png")).unwrap();
        let mut photo = crate::cut::pil::Img::filled(mask.w, mask.h, 3, 235);
        for (i, &m) in mask.data.iter().enumerate() {
            if m > 127 {
                photo.data[i * 3..i * 3 + 3].copy_from_slice(&[40, 40, 40]);
            }
        }
        crate::cut::write_png(&fig.join("test-photo.png"), &photo).unwrap();
        let mut cut = crate::cut::read_json(&fig.join("cut.json")).unwrap();
        cut["source"]["path"] = json!("test-photo.png");
        cut["source"]["sha256"] = json!("");
        std::fs::write(
            fig.join("cut.json"),
            serde_json::to_string_pretty(&cut).unwrap(),
        )
        .unwrap();
        TempRepo(root)
    }

    /// The app in a window of `SIZE` on this copy, with no scene open.
    fn window(&self) -> Harness<'static, App> {
        window_on(self.0.clone())
    }

    /// Writes `scene` as `scenes/window-<name>.scene.json` in this copy.
    fn scene(&self, name: &str, scene: &Value) -> TestScene {
        TestScene::write(
            self.0.join(format!("scenes/window-{name}.scene.json")),
            scene,
        )
    }
}

impl Drop for TempRepo {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

fn copy_dir(from: &Path, to: &Path) {
    std::fs::create_dir_all(to).unwrap();
    for e in std::fs::read_dir(from).unwrap().flatten() {
        let p = e.path();
        if p.is_dir() {
            copy_dir(&p, &to.join(e.file_name()));
        } else {
            std::fs::copy(&p, to.join(e.file_name())).unwrap();
        }
    }
}

/// B-029: the cut-out editor has Move to a bigger copy. It is off while
/// the open scene has a change that is not saved, because the move fits
/// the scene files on disk.
///
/// The editor reads the figure's source picture, so the test uses a temp
/// copy of the repo with a source picture that it makes (`TempRepo`).
#[test]
fn move_to_a_bigger_copy_waits_for_a_saved_scene() {
    let repo = TempRepo::new("b029");
    let bigger = "Move to a bigger copy ...";
    let mut h = repo.window();
    open_figure(&mut h, "kurd-man");
    shown(&h, "538 x 881 px");
    assert!(!h.get_by_label(bigger).accesskit_node().is_disabled());

    let scene = repo.scene("b029", &kurd_scene());
    let mut h = repo.window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    h.get_by_label("The whole puppet").click();
    frames(&mut h);
    let p = stage_point(&h);
    drag(&mut h, p, [p[0], p[1] - 40.0]);
    press(&mut h, egui::Key::K);
    open_figure(&mut h, "kurd-man");
    assert!(
        h.get_by_label(bigger).accesskit_node().is_disabled(),
        "the move must wait until the scene is saved"
    );
}
