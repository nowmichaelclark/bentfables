//! The tests of `bent scene`.

use super::*;

/// A folder in the temp dir with a two-part shape rig and an empty
/// scene of 2 s at 15 drawings each second.
fn setup(name: &str) -> (PathBuf, PathBuf) {
    let dir = std::env::temp_dir().join(format!("bent-scene-{name}-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(dir.join("rigs")).unwrap();
    std::fs::write(
            dir.join("rigs/stick.rig.json"),
            format!(
                r#"{{"format": "{}", "name": "stick", "parts": [
                {{"name": "body", "shape": {{"kind": "rect", "size": [100, 300]}}, "pin": [50, 150]}},
                {{"name": "arm", "shape": {{"kind": "rect", "size": [20, 120]}}, "parent": "body",
                  "pin": [10, 0], "at": [50, 20], "limit": [-40, 40]}}]}}"#,
                format::RIG_FORMAT
            ),
        )
        .unwrap();
    std::fs::create_dir_all(dir.join("scenes")).unwrap();
    let scene = dir.join("scenes/s.scene.json");
    std::fs::write(
        &scene,
        format!(
            r#"{{"format": "{}", "length": 2.0, "drawn_fps": 15, "seed": 3, "cast": []}}"#,
            format::SCENE_FORMAT
        ),
    )
    .unwrap();
    (dir, scene)
}

fn run(words: &str) -> Result<(), String> {
    main(words.split_whitespace().map(String::from).collect())
}

#[test]
fn the_commands_alone_make_a_short_scene() {
    let (dir, scene) = setup("make");
    let s = scene.display().to_string();
    let rig = dir.join("rigs/stick.rig.json").display().to_string();
    run(&format!("cast add {s} {rig}")).unwrap();
    run(&format!("cast add {s} {rig} --at 2000,1000")).unwrap();
    run(&format!("key add {s} stick/arm turn 0 -30")).unwrap();
    run(&format!("key add {s} stick/arm turn d15 30 --ease linear")).unwrap();
    run(&format!("key add {s} stick-2 move 0.5 120,-4")).unwrap();
    run(&format!("key add {s} stick-2/body scale 1.2 1,1.1")).unwrap();
    run(&format!("key add {s} stick/arm show 1.8 false")).unwrap();
    // The same channel at the same time replaces the value.
    run(&format!("key add {s} stick/arm turn 0 -35")).unwrap();
    run(&format!("key move {s} stick-2 move 0.5 d12")).unwrap();
    run(&format!("key delete {s} stick/arm show 1.8")).unwrap();
    run(&format!("cast move {s} stick 1000,1100 --z 5")).unwrap();

    // The renderer reads it, and check finds no problem.
    assert!(check(&scene).unwrap().is_empty());
    let stage = Stage::load(&scene).unwrap();
    assert_eq!(stage.cast.len(), 2);

    let root: Value = serde_json::from_str(&std::fs::read_to_string(&scene).unwrap()).unwrap();
    assert_eq!(root["cast"][0]["name"], "stick");
    assert_eq!(root["cast"][0]["rig"], "../rigs/stick.rig.json");
    assert_eq!(root["cast"][0]["at"], json!([1000, 1100]));
    assert_eq!(root["cast"][0]["z"], 5);
    assert_eq!(root["cast"][1]["name"], "stick-2");
    assert_eq!(root["cast"][1]["at"], json!([2000, 1000]));
    // The same rig gets the same scale as the first one.
    assert_eq!(root["cast"][0].get("scale"), root["cast"][1].get("scale"));
    let keys = root["keys"].as_array().unwrap();
    assert_eq!(keys.len(), 4);
    assert_eq!(
        keys[0],
        json!({"t": 1.0, "who": "stick", "part": "arm", "turn": 30.0,
                   "ease": "linear", "take": "arm-pose"})
    );
    // A replaced or moved key goes to the end, as in the app.
    assert_eq!(keys[2]["turn"], -35.0);
    assert_eq!(keys[3]["t"], 0.8);
    assert_eq!(keys[3]["move"], json!([120.0, -4.0]));
    assert_eq!(keys[3]["take"], "stick-2-pose");

    let text = show(&scene).unwrap();
    assert!(text.contains("    parts: body, arm [-40, 40]"), "{text}");
    assert!(
        text.contains("      turn    0.000 s  d0     -35  inout  (arm-pose)"),
        "{text}"
    );
    assert!(
        text.contains("      turn    1.000 s  d15    30  linear  (arm-pose)"),
        "{text}"
    );
    assert!(
        text.contains("    (whole member)\n      move    0.800 s  d12    [120, -4]"),
        "{text}"
    );
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn a_command_refuses_a_wrong_key() {
    let (dir, scene) = setup("refuse");
    let s = scene.display().to_string();
    let rig = dir.join("rigs/stick.rig.json").display().to_string();
    run(&format!("cast add {s} {rig}")).unwrap();
    let before = std::fs::read_to_string(&scene).unwrap();
    for bad in [
        "key add {s} stick/leg turn 0 10",  // no such part
        "key add {s} nobody turn 0 10",     // no such member
        "key add {s} stick/arm turn 2.5 0", // after the end
        "key add {s} stick/arm turn 0 50",  // past the locked limit
        "key add {s} stick/arm spin 0 50",  // no such channel
        "key move {s} stick/arm turn 1 0",  // no key there
        "key add {s} stick/arm fade 0 0.5", // a part cannot fade
        "key add {s} stick fade 0 1.5",     // more than all of it
    ] {
        assert!(run(&bad.replace("{s}", &s)).is_err(), "{bad}");
    }
    assert_eq!(std::fs::read_to_string(&scene).unwrap(), before);
    // A turn of 370 is 10 after a whole turn: inside the limit.
    run(&format!("key add {s} stick/arm turn 0 370")).unwrap();
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn check_lists_each_problem() {
    let (dir, scene) = setup("check");
    std::fs::write(
        &scene,
        format!(
            r#"{{"format": "{}", "length": 2.0, "cast": [
                  {{"name": "a", "rig": "../rigs/stick.rig.json"}}],
                 "keys": [
                  {{"t": 0, "who": "a", "part": "leg", "turn": 1}},
                  {{"t": 3, "who": "a", "part": "arm", "turn": 1}},
                  {{"t": 1, "who": "a", "part": "arm", "turn": 60}},
                  {{"t": 1, "who": "a", "part": "arm", "turn": 2, "ease": "linear"}},
                  {{"t": 1, "who": "b", "turn": 2}},
                  {{"t": 1, "who": "a"}}]}}"#,
            format::SCENE_FORMAT
        ),
    )
    .unwrap();
    let p = check(&scene).unwrap();
    assert_eq!(p.len(), 6, "{p:#?}");
    assert!(p[0].contains("no part \"leg\""));
    assert!(p[1].contains("outside the scene"));
    assert!(p[2].contains("outside the locked limit"));
    assert!(p[3].contains("the same turn at the same time"));
    assert!(p[4].contains("not in the cast"));
    assert!(p[5].contains("sets no channel"));
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn out_writes_a_copy_and_keeps_the_scene() {
    let (dir, scene) = setup("out");
    let s = scene.display().to_string();
    let rig = dir.join("rigs/stick.rig.json").display().to_string();
    let before = std::fs::read_to_string(&scene).unwrap();
    let copy = dir.join("scenes/s.claude.scene.json");
    run(&format!("cast add {s} {rig} --out {}", copy.display())).unwrap();
    assert_eq!(std::fs::read_to_string(&scene).unwrap(), before);
    assert!(std::fs::read_to_string(&copy).unwrap().contains("stick"));
    let away = dir.join("rigs/s.scene.json");
    assert!(run(&format!("cast add {s} {rig} --out {}", away.display())).is_err());
    std::fs::remove_dir_all(&dir).unwrap();
}

/// A scene with two sticks: `stick` with keys of each part and of the
/// whole member, and `stick-2` with one key.
fn two_sticks(name: &str) -> (PathBuf, PathBuf, String) {
    let (dir, scene) = setup(name);
    let s = scene.display().to_string();
    let rig = dir.join("rigs/stick.rig.json").display().to_string();
    run(&format!("cast add {s} {rig}")).unwrap();
    run(&format!("cast add {s} {rig}")).unwrap();
    run(&format!("key add {s} stick/arm turn 0 -30")).unwrap();
    run(&format!("key add {s} stick/body turn 1 5")).unwrap();
    run(&format!("key add {s} stick move 1 10,0")).unwrap();
    run(&format!("key add {s} stick-2/arm turn 1 20")).unwrap();
    (dir, scene, s)
}

fn root_of(scene: &Path) -> Value {
    serde_json::from_str(&std::fs::read_to_string(scene).unwrap()).unwrap()
}

#[test]
fn cast_remove_takes_the_member_and_only_its_keys() {
    let (dir, scene, s) = two_sticks("remove");
    run(&format!("cast remove {s} stick")).unwrap();
    let root = root_of(&scene);
    let cast = root["cast"].as_array().unwrap();
    assert_eq!(cast.len(), 1);
    assert_eq!(cast[0]["name"], "stick-2");
    let keys = root["keys"].as_array().unwrap();
    assert_eq!(keys.len(), 1, "{keys:#?}");
    assert_eq!(keys[0]["who"], "stick-2");
    assert!(check(&scene).unwrap().is_empty());
    // A member that is not there: an error, and the file stays.
    let before = std::fs::read_to_string(&scene).unwrap();
    assert!(run(&format!("cast remove {s} stick")).is_err());
    assert_eq!(std::fs::read_to_string(&scene).unwrap(), before);
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn cast_turn_sets_and_clears_the_turn_of_a_member() {
    let (dir, scene, s) = two_sticks("turn");
    run(&format!("cast turn {s} stick-2 -12.345")).unwrap();
    let root = root_of(&scene);
    let m = &root["cast"][1];
    assert_eq!(m["turn"], -12.35);
    // The turn comes after `at`, as in the format.
    let fields: Vec<&String> = m.as_object().unwrap().keys().collect();
    assert_eq!(fields, ["name", "rig", "at", "turn", "z"]);
    // The renderer reads it.
    let stage = Stage::load(&scene).unwrap();
    assert!((stage.cast[1].turn - -12.35).abs() < 1e-4);
    assert!(show(&scene).unwrap().contains("turn -12.35"));
    run(&format!("cast turn {s} stick-2 0")).unwrap();
    assert!(root_of(&scene)["cast"][1].get("turn").is_none());
    assert!(run(&format!("cast turn {s} nobody 5")).is_err());
    assert!(run(&format!("cast turn {s} stick-2 left")).is_err());
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn key_pose_sets_several_parts_in_one_command() {
    let (dir, scene, s) = two_sticks("pose");
    run(&format!("key pose {s} stick d15 arm=25 body=-8")).unwrap();
    let keys = root_of(&scene)["keys"].as_array().unwrap().clone();
    let at_1: Vec<&Value> = keys
        .iter()
        .filter(|k| k["who"] == "stick" && k["t"] == 1.0 && k.get("turn").is_some())
        .collect();
    assert_eq!(at_1.len(), 2, "{keys:#?}");
    // body=-8 replaced the turn of 5 at 1 s; the whole-member move stays.
    assert!(
        keys.contains(&json!({"t": 1.0, "who": "stick", "part": "body",
        "turn": -8.0, "ease": "inout", "take": "body-pose"}))
    );
    assert!(
        keys.contains(&json!({"t": 1.0, "who": "stick", "part": "arm",
        "turn": 25.0, "ease": "inout", "take": "arm-pose"}))
    );
    assert!(keys.iter().any(|k| k.get("move").is_some()));
    // Another channel, ease and label for every part.
    run(&format!(
        "key pose {s} stick 0.5 arm=1,1.2 body=0.9 --channel scale --ease linear --take wave"
    ))
    .unwrap();
    let keys = root_of(&scene)["keys"].as_array().unwrap().clone();
    assert!(
        keys.contains(&json!({"t": 0.5, "who": "stick", "part": "arm",
        "scale": [1.0, 1.2], "ease": "linear", "take": "wave"}))
    );
    assert!(check(&scene).unwrap().is_empty());
    // One wrong part, value or limit: nothing is written.
    let before = std::fs::read_to_string(&scene).unwrap();
    for bad in [
        "key pose {s} stick 0 arm=10 leg=5",   // no such part
        "key pose {s} stick 0 arm=10 body=x",  // not a number
        "key pose {s} stick 0 body=10 arm=50", // past the locked limit
        "key pose {s} stick 0 arm=10 arm=12",  // a part two times
        "key pose {s} stick 0 arm",            // no value
        "key pose {s} stick/arm 0 arm=10",     // a part, not a member
        "key pose {s} stick 3 arm=10",         // after the end
    ] {
        assert!(run(&bad.replace("{s}", &s)).is_err(), "{bad}");
    }
    assert!(run(&format!("key pose {s} stick 0")).is_err(), "no parts");
    assert_eq!(std::fs::read_to_string(&scene).unwrap(), before);
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn show_can_name_one_member_or_one_part() {
    let (dir, scene, s) = two_sticks("show-only");
    let all = show(&scene).unwrap();
    assert!(all.contains("keys (4)"), "{all}");
    assert!(all.contains("  stick-2: rig"), "{all}");

    let one = show_only(&scene, Some("stick")).unwrap();
    assert!(one.contains("keys of stick (3)"), "{one}");
    assert!(one.contains("  stick: rig"), "{one}");
    assert!(!one.contains("stick-2"), "{one}");

    let arm = show_only(&scene, Some("stick/arm")).unwrap();
    assert!(arm.contains("keys of stick/arm (1)"), "{arm}");
    assert!(arm.contains("    arm\n      turn"), "{arm}");
    assert!(!arm.contains("    body\n"), "{arm}");
    assert!(!arm.contains("(whole member)"), "{arm}");

    // The command takes the name as a third word.
    assert!(run(&format!("show {s} stick-2/arm")).is_ok());
    assert!(show_only(&scene, Some("nobody")).is_err());
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn a_key_can_fall_on_a_beat_or_a_bar_of_the_music() {
    let (dir, scene) = setup("beats");
    let s = scene.display().to_string();
    let rig = dir.join("rigs/stick.rig.json").display().to_string();
    run(&format!("cast add {s} {rig}")).unwrap();
    // No music: a beat is an error, and the scene is not changed.
    let err = run(&format!("key add {s} stick/arm turn b2 10")).unwrap_err();
    assert!(err.contains("needs music"), "{err}");

    let mut root: Value = serde_json::from_str(&std::fs::read_to_string(&scene).unwrap()).unwrap();
    root["music"] = json!({"seed": 1, "request": "bpm=120"});
    std::fs::write(&scene, root.to_string()).unwrap();
    run(&format!("key add {s} stick/arm turn b2 10")).unwrap();
    run(&format!("key add {s} stick/arm turn 1:4 20")).unwrap();
    // A beat past the end of the scene is outside it, as a time is.
    assert!(run(&format!("key add {s} stick/arm turn b9 5")).is_err());

    // The file keeps seconds: beat 2 at 120 bpm is 0.085 + 0.5 s.
    let root: Value = serde_json::from_str(&std::fs::read_to_string(&scene).unwrap()).unwrap();
    let times: Vec<f64> = root["keys"]
        .as_array()
        .unwrap()
        .iter()
        .map(|k| k["t"].as_f64().unwrap())
        .collect();
    assert_eq!(times, vec![0.585, 1.585]);
    let stage = Stage::load(&scene).unwrap();
    assert_eq!(stage.music.as_ref().map(|m| m.seed), Some(1));
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn the_camera_and_the_depth_of_a_member_can_be_edited() {
    let (dir, scene) = setup("camera");
    let s = scene.display().to_string();
    let rig = dir.join("rigs/stick.rig.json").display().to_string();
    run(&format!("cast add {s} {rig} --at 500,700")).unwrap();
    run(&format!("cast add {s} {rig} --name far --at 500,700")).unwrap();
    run(&format!("cast depth {s} far 0")).unwrap();
    run(&format!(
        "camera add {s} 1 --at 500,700 --zoom 2 --ease step"
    ))
    .unwrap();
    run(&format!("camera add {s} 0 --zoom 1")).unwrap();
    assert!(check(&scene).unwrap().is_empty());
    let stage = Stage::load(&scene).unwrap();
    let at = |name: &str, t: f32| stage.origin_at(stage.member(name).unwrap(), t, 2880);
    assert_eq!(at("stick", 0.5), (500.0, 700.0));
    assert_eq!(at("stick", 1.5), (1440.0, 1080.0));
    assert_eq!(at("far", 1.5), (500.0, 700.0));

    // The same time keeps the other value, and a key can move and go.
    run(&format!("camera add {s} 1 --zoom 3")).unwrap();
    let (look, zoom) = Stage::load(&scene).unwrap().camera.at(1.5);
    assert_eq!((look, zoom), ([500.0, 700.0], 3.0));
    assert!(run(&format!("camera add {s} 1")).is_err());
    assert!(run(&format!("camera add {s} 1 --zoom 0")).is_err());
    assert!(run(&format!("camera move {s} 0 1")).is_err());
    run(&format!("camera move {s} 1 1.5")).unwrap();
    run(&format!("camera delete {s} 1.5")).unwrap();
    run(&format!("camera delete {s} 0")).unwrap();
    assert!(root_of(&scene).get("camera").is_none());
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn an_edit_changes_only_its_own_lines_of_the_file() {
    let (dir, scene) = setup("lines");
    let s = scene.display().to_string();
    let rig = dir.join("rigs/stick.rig.json").display().to_string();
    run(&format!("cast add {s} {rig}")).unwrap();
    run(&format!("key add {s} stick/arm turn 0 -30")).unwrap();
    run(&format!("key add {s} stick/arm turn 1 30")).unwrap();
    let before = std::fs::read_to_string(&scene).unwrap();
    run(&format!("cast move {s} stick 900,901")).unwrap();
    let after = std::fs::read_to_string(&scene).unwrap();
    let changed = before.lines().zip(after.lines()).filter(|(a, b)| a != b);
    assert_eq!(changed.count(), 1);
    assert_eq!(before.lines().count(), after.lines().count());
    std::fs::remove_dir_all(&dir).unwrap();
}

/// `beat snap` moves the hits to half beats, and `beat check` then finds
/// none off the beat (B-044).
#[test]
fn a_scene_goes_on_the_beat_of_its_music() {
    let (dir, scene) = setup("beat-snap");
    let mut root = root_of(&scene);
    root["music"] = json!({"seed": 1, "request": "bpm=120"});
    root["length"] = json!(6.0);
    root["keys"] = json!([]);
    root["cast"] = json!([{"name": "a", "rig": "../rigs/stick.rig.json", "at": [1440, 1080]}]);
    root["camera"] = json!([{"t": 0.0, "zoom": 1.0}, {"t": 2.2, "zoom": 1.6}]);
    std::fs::write(&scene, root.to_string()).unwrap();
    let s = scene.display();
    let before = beat_check(&scene).unwrap();
    assert!(before.contains("\n1 hits are off"), "{before}");
    run(&format!("beat snap {s}")).unwrap();
    let after = beat_check(&scene).unwrap();
    assert!(after.contains("\n0 hits are off"), "{after}");
    std::fs::remove_dir_all(dir).unwrap();
}

/// The grey of the picture at a stage point, at time `t`.
fn grey_at(stage: &Stage, t: f32, x: u32, y: u32) -> u8 {
    let mut pix = tiny_skia::Pixmap::new(720, 540).unwrap();
    stage.draw(t, &mut pix);
    pix.pixel(x / 4, y / 4).unwrap().red()
}

#[test]
fn a_figure_fades_as_a_whole() {
    let (dir, scene) = setup("fade");
    let s = scene.display().to_string();
    // A white arm over a black body: a faint arm must not let the body
    // through.
    let rig = dir.join("rigs/two.rig.json");
    let text = format!(
        r#"{{"format": "{}", "name": "two", "parts": [
        {{"name": "body", "shape": {{"kind": "rect", "size": [400, 400]}}, "grey": 0, "pin": [200, 200]}},
        {{"name": "arm", "shape": {{"kind": "rect", "size": [200, 200]}}, "grey": 1, "parent": "body",
          "pin": [100, 100], "at": [200, 200], "z": 1}}]}}"#,
        format::RIG_FORMAT
    );
    std::fs::write(&rig, text).unwrap();
    run(&format!("cast add {s} {} --at 1000,1000", rig.display())).unwrap();
    let paper = grey_at(&Stage::load(&scene).unwrap(), 0.0, 200, 200);
    run(&format!("key add {s} two fade 0 0 --ease step")).unwrap();
    run(&format!("key add {s} two fade 1 1 --ease linear")).unwrap();
    assert!(check(&scene).unwrap().is_empty());
    assert!(show(&scene).unwrap().contains("fade    1.000 s"));
    let stage = Stage::load(&scene).unwrap();
    let mix = |over: f32| f32::from(paper) + (over - f32::from(paper)) * 0.5;
    let near = |a: u8, b: f32| (f32::from(a) - b).abs() <= 1.5;
    // Nothing, then half, then all of it.
    assert_eq!(grey_at(&stage, 0.0, 1000, 1000), paper);
    assert_eq!(grey_at(&stage, 0.0, 840, 1000), paper);
    assert!(near(grey_at(&stage, 0.5, 1000, 1000), mix(255.0)));
    assert!(near(grey_at(&stage, 0.5, 840, 1000), mix(0.0)));
    assert_eq!(grey_at(&stage, 1.5, 1000, 1000), 255);
    assert_eq!(grey_at(&stage, 1.5, 840, 1000), 0);
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn a_figure_fades_with_the_one_that_it_sits_on() {
    let (dir, scene) = setup("fade-on");
    let s = scene.display().to_string();
    let rig = dir.join("rigs/stick.rig.json").display().to_string();
    run(&format!("cast add {s} {rig} --at 1000,1000")).unwrap();
    run(&format!("cast add {s} {rig} --at 1000,900 --name hat")).unwrap();
    run(&format!("cast on {s} hat stick/body")).unwrap();
    run(&format!("key add {s} stick fade 0 0.5")).unwrap();
    run(&format!("key add {s} hat fade 0 0.5")).unwrap();
    let stage = Stage::load(&scene).unwrap();
    assert_eq!(stage.fade_of(stage.member("stick").unwrap(), 1.0), 0.5);
    assert_eq!(stage.fade_of(stage.member("hat").unwrap(), 1.0), 0.25);
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn a_part_that_fades_is_an_error() {
    let (dir, scene) = setup("fade-part");
    let text = format!(
        r#"{{"format": "{}", "length": 2.0, "cast": [
              {{"name": "a", "rig": "../rigs/stick.rig.json"}}],
             "keys": [
              {{"t": 0, "who": "a", "part": "arm", "fade": 0.5}},
              {{"t": 1, "who": "a", "fade": 2}}]}}"#,
        format::SCENE_FORMAT
    );
    std::fs::write(&scene, text).unwrap();
    let p = check(&scene).unwrap();
    assert_eq!(p.len(), 2, "{p:#?}");
    assert!(p[0].contains("only a whole figure can fade"));
    assert!(p[1].contains("not 0 to 1"));
    assert!(Stage::load(&scene).is_err());
    std::fs::remove_dir_all(&dir).unwrap();
}
