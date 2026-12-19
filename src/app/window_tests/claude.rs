//! Window tests of Claude's copy and live reload (B-039, D21).

use super::*;
use crate::app::claude::copy_path;

/// Claude's copy of a test scene, and the backup that "Take Claude's
/// version" makes. Both go away at the end of the test.
struct Copy {
    copy: PathBuf,
    backup: PathBuf,
}

impl Copy {
    fn of(scene: &TestScene) -> Self {
        let root = scene.root();
        let name = crate::app::scenes::name(&scene.0);
        Copy {
            copy: copy_path(&scene.0),
            backup: root.join(format!("out/{name}.before-claude.scene.json")),
        }
    }
}

impl Drop for Copy {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.copy);
        let _ = std::fs::remove_file(&self.backup);
    }
}

/// Runs `bent scene <words>`, as Claude does in a terminal (B-038).
fn bent_scene(words: &[&str]) {
    let args = words.iter().map(|w| w.to_string()).collect();
    crate::scene_cmd::main(args).unwrap();
}

/// The bar of Claude's version is in the window.
fn offered(h: &Harness<'_, App>) -> bool {
    h.query_all_by_label_contains("Claude's version")
        .next()
        .is_some()
}

/// Runs frames until the app saw the copy. The app looks at the file
/// each frame.
fn look(h: &mut Harness<'_, App>) {
    frames(h);
    frames(h);
}

/// The keys of the timeline, with every track open.
fn all_keys(h: &mut Harness<'_, App>) -> Vec<String> {
    h.get_by_label("Open all").click();
    frames(h);
    timeline_keys(h)
}

/// Mikey's steps: Claude has a copy with a key. The scene plays. One
/// click shows Claude's version, one click shows his own again, and the
/// scene plays on. His file does not change until he clicks "Take
/// Claude's version".
#[test]
fn the_switch_goes_between_my_version_and_claudes_while_playing() {
    let scene = TestScene::new("b039-switch", &kurd_scene());
    let copy = Copy::of(&scene);
    let mut claudes = kurd_scene();
    claudes["keys"] = json!([
        {"t": 2.0, "who": "kurd-man", "part": "larm", "turn": -20.0, "ease": "inout", "take": "larm-pose"}
    ]);
    std::fs::write(&copy.copy, serde_json::to_string_pretty(&claudes).unwrap()).unwrap();

    let mut h = scene.window();
    open(&mut h, &scene);
    look(&mut h);
    shown(&h, "playing");
    shown(&h, "Claude has a version of this scene");
    assert!(timeline_keys(&h).is_empty(), "{:?}", timeline_keys(&h));

    h.get_by_label("Claude's version").click();
    frames(&mut h);
    shown(&h, "You see Claude's copy");
    shown(&h, "playing");
    let keys = all_keys(&mut h);
    assert_eq!(keys.len(), 1, "{keys:?}");
    assert!(
        keys[0].contains("larm of kurd-man, turn key at 2.00 s"),
        "{keys:?}"
    );

    h.get_by_label("My version").click();
    frames(&mut h);
    shown(&h, "Claude has a version of this scene");
    shown(&h, "playing");
    assert!(timeline_keys(&h).is_empty(), "{:?}", timeline_keys(&h));
    assert_eq!(scene.saved(), kurd_scene(), "Mikey's file changed");

    h.get_by_label("Claude's version").click();
    frames(&mut h);
    h.get_by_label("Take Claude's version").click();
    look(&mut h);
    shown(&h, "your version is Claude's now");
    assert!(!offered(&h), "the bar still shows after the take");
    assert_eq!(scene.saved()["keys"], claudes["keys"]);
    assert_eq!(all_keys(&mut h).len(), 1);
    let old: Value = serde_json::from_str(&std::fs::read_to_string(&copy.backup).unwrap()).unwrap();
    assert_eq!(old, kurd_scene(), "the backup is not Mikey's old version");
}

/// Claude changes its copy with `bent scene ... --out` while the app is
/// open. The app offers it. While Mikey looks at Claude's version, a new
/// change by `bent scene` shows with no click. "Keep mine" goes back to
/// his version, which never changed.
#[test]
fn a_change_by_bent_scene_on_claudes_copy_shows_in_the_open_app() {
    let scene = TestScene::new("b039-live", &kurd_scene());
    let copy = Copy::of(&scene);
    let mine = scene.0.display().to_string();
    let theirs = copy.copy.display().to_string();

    let mut h = scene.window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    look(&mut h);
    assert!(!offered(&h), "a bar with no copy");

    bent_scene(&[
        "key",
        "add",
        &mine,
        "kurd-man/larm",
        "turn",
        "1",
        "-20",
        "--out",
        &theirs,
    ]);
    look(&mut h);
    shown(&h, "Claude has a version of this scene");
    for _ in 0..3 {
        press(&mut h, egui::Key::ArrowRight);
    }
    let time = shown(&h, " / 10.0 s");
    assert_ne!(time, "0.00 / 10.0 s");
    h.get_by_label("Claude's version").click();
    frames(&mut h);
    shown(&h, "paused");
    assert_eq!(
        shown(&h, " / 10.0 s"),
        time,
        "the time did not go with the switch"
    );
    let keys = all_keys(&mut h);
    assert_eq!(keys.len(), 1, "{keys:?}");

    bent_scene(&["key", "add", &theirs, "kurd-man/larm", "turn", "3", "30"]);
    look(&mut h);
    shown(&h, "Claude changed the copy: you see the change");
    let keys = timeline_keys(&h);
    assert_eq!(keys.len(), 2, "{keys:?}");
    assert!(
        keys.iter().any(|k| k.contains("turn key at 3.00 s")),
        "{keys:?}"
    );
    shown(&h, "paused");
    assert_eq!(
        shown(&h, " / 10.0 s"),
        time,
        "the time did not stay at the reload"
    );

    h.get_by_label("Keep mine").click();
    look(&mut h);
    assert!(!offered(&h), "the bar still shows after Keep mine");
    shown(&h, "you keep your version");
    assert!(timeline_keys(&h).is_empty(), "{:?}", timeline_keys(&h));
    assert_eq!(scene.saved(), kurd_scene(), "Mikey's file changed");

    // A new change by Claude makes the offer again.
    bent_scene(&["key", "add", &theirs, "kurd-man/larm", "turn", "4", "10"]);
    look(&mut h);
    shown(&h, "Claude has a version of this scene");
}

/// V switches between his version and Claude's, as the two buttons do.
#[test]
fn v_switches_between_my_version_and_claudes() {
    let scene = TestScene::new("b039-v", &kurd_scene());
    let copy = Copy::of(&scene);
    let mut claudes = kurd_scene();
    claudes["keys"] = json!([
        {"t": 2.0, "who": "kurd-man", "part": "larm", "turn": -20.0, "ease": "inout", "take": "larm-pose"}
    ]);
    std::fs::write(&copy.copy, serde_json::to_string_pretty(&claudes).unwrap()).unwrap();
    let mut h = scene.window();
    open(&mut h, &scene);
    look(&mut h);
    shown(&h, "Claude has a version of this scene");
    press(&mut h, egui::Key::V);
    shown(&h, "You see Claude's copy");
    assert_eq!(all_keys(&mut h).len(), 1);
    press(&mut h, egui::Key::V);
    shown(&h, "Claude has a version of this scene");
    assert!(timeline_keys(&h).is_empty(), "{:?}", timeline_keys(&h));
    assert_eq!(scene.saved(), kurd_scene(), "Mikey's file changed");
}
