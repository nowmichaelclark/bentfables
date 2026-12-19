//! The tests of cast work (B-019) and of removing a cast member.

use super::*;

fn cast(v: Value) -> Vec<Value> {
    v.as_array().unwrap().clone()
}

fn names(cast: &[Value]) -> Vec<&str> {
    draw_order(cast)
        .iter()
        .map(|&i| name_of(&cast[i]))
        .collect()
}

#[test]
fn one_step_swaps_only_two_members() {
    let mut c = cast(json!([
        { "name": "bg", "z": -1 },
        { "name": "a" }, { "name": "b" }, { "name": "c" },
        { "name": "top", "z": 2 }
    ]));
    assert_eq!(names(&c), ["bg", "a", "b", "c", "top"]);
    assert_eq!(one_step(&mut c, "a", true).unwrap(), "b");
    assert_eq!(names(&c), ["bg", "b", "a", "c", "top"]);
    assert_eq!(one_step(&mut c, "c", true).unwrap(), "top");
    assert_eq!(names(&c), ["bg", "b", "a", "top", "c"]);
    assert_eq!(z_of(&c[4]), 2);
    assert_eq!(one_step(&mut c, "b", false).unwrap(), "bg");
    assert_eq!(names(&c), ["b", "bg", "a", "top", "c"]);
    assert!(one_step(&mut c, "c", true).is_err());
    assert!(one_step(&mut c, "b", false).is_err());
}

#[test]
fn a_new_name_is_free() {
    let c = cast(json!([{ "name": "skunk" }, { "name": "skunk-2" }]));
    assert_eq!(unique_name(&c, "skunk"), "skunk-3");
    assert_eq!(unique_name(&c, "man"), "man");
}

#[test]
fn a_rig_path_is_relative_to_the_scene() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    assert_eq!(
        relative(
            &root.join("scenes"),
            &root.join("assets/skunk/skunk.rig.json")
        ),
        "../assets/skunk/skunk.rig.json"
    );
    assert_eq!(
        relative(&root.join("scenes"), &root.join("scenes/shapes.rig.json")),
        "shapes.rig.json"
    );
}

#[test]
fn the_menu_lists_the_rigs() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let groups = rig_files(root);
    let has = |g: &str, f: &str| {
        groups
            .iter()
            .any(|(n, fs)| n == g && fs.iter().any(|p| p.ends_with(f)))
    };
    assert!(has("skunk", "skunk.rig.json"), "{groups:?}");
    assert!(has("scenes", "shapes.rig.json"), "{groups:?}");
}

fn step(s: &mut Session, acts: &[Act], down: bool, x: f32, y: f32) {
    let input = Input {
        acts: acts.to_vec(),
        mouse_down: down,
        mouse_x: x,
        mouse_y: y,
        ..Default::default()
    };
    s.step(0.02, &input).unwrap();
}

#[test]
fn cast_work_adds_moves_scales_and_saves() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let path = root.join(format!(
        "scenes/test-cast-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(root.join("scenes/shapes.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    s.set_place(true);
    step(&mut s, &[Act::PlayPause], false, 0.0, 0.0);
    let puppet_parts = |s: &Session| s.joints.iter().filter(|j| !j.prop).count();
    let joints_before = puppet_parts(&s);
    let name = s.add_member(&root.join("scenes/shapes.rig.json")).unwrap();
    assert_eq!(name, "shapes");
    // The same rig: the same scale, more joints, and it is on top.
    assert_eq!(puppet_parts(&s), joints_before * 2);
    assert_eq!(s.stage.cast.last().unwrap().name, "shapes");
    // Drag it 32 picture pixels right: 288 stage pixels.
    let at = s.stage.cast[s.picked_index().unwrap()].at;
    let b = s.stage.cast[s.picked_index().unwrap()].bounds(0.0).unwrap();
    let (cx, cy) = ((b[0] + b[2]) / 2.0 / 9.0, (b[1] + b[3]) / 2.0 / 9.0);
    step(&mut s, &[], true, cx, cy);
    step(&mut s, &[], true, cx + 32.0, cy);
    step(&mut s, &[], false, cx + 32.0, cy);
    let now = s.stage.cast[s.picked_index().unwrap()].at;
    assert_eq!(now, [at[0] + 288.0, at[1]]);
    // Three steps bigger are one change; one step to the back.
    for _ in 0..3 {
        step(&mut s, &[Act::Bigger], false, 0.0, 0.0);
    }
    step(&mut s, &[Act::Behind], false, 0.0, 0.0);
    assert_eq!(s.unsaved(), 4);
    assert_eq!(s.stage.cast.last().unwrap().name, "man");
    s.save().unwrap();
    let back = Session::open(&path, 320).unwrap();
    std::fs::remove_file(&path).unwrap();
    let names: Vec<&str> = back.stage.cast.iter().map(|m| m.name.as_str()).collect();
    assert_eq!(names, ["ground", "shapes", "man"]);
    let m2 = &back.stage.cast[1];
    assert_eq!(m2.at, now);
    assert!((m2.scale[0] - 1.157).abs() < 1e-3, "{:?}", m2.scale);
    // Undo goes back over the order, the scale and the move.
    let mut s = s;
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    assert_eq!(s.stage.cast.last().unwrap().name, "shapes");
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    assert_eq!(s.stage.cast.len(), 2);
    assert_eq!(puppet_parts(&s), joints_before);
}

#[test]
fn remove_takes_only_that_member_and_its_keys() {
    let mut c = cast(json!([{ "name": "a" }, { "name": "b" }]));
    let mut keys = cast(json!([
        { "t": 0, "who": "a", "turn": 1 },
        { "t": 0, "who": "b", "part": "arm", "turn": 2 },
        { "t": 1, "who": "a", "part": "arm", "turn": 3 }
    ]));
    assert_eq!(remove_member_json(&mut c, &mut keys, "a").unwrap(), 2);
    assert_eq!(c, cast(json!([{ "name": "b" }])));
    assert_eq!(keys.len(), 1);
    assert_eq!(keys[0]["who"], "b");
    assert!(remove_member_json(&mut c, &mut keys, "a").is_err());
    assert_eq!(keys.len(), 1);
}

#[test]
fn delete_removes_the_picked_puppet_with_its_keys_and_z_puts_it_back() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let path = root.join(format!(
        "scenes/test-cast-remove-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(root.join("scenes/shapes.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    let keys_before = s.doc.keys_json().len();
    let joints_before = s.joints.len();
    s.set_place(true);
    step(&mut s, &[Act::PlayPause], false, 0.0, 0.0);
    // Cast mode picks the front member at first: the man.
    assert_eq!(s.picked.as_deref(), Some("man"));
    step(&mut s, &[Act::Remove], false, 0.0, 0.0);
    let names: Vec<&str> = s.stage.cast.iter().map(|m| m.name.as_str()).collect();
    assert_eq!(names, ["ground"]);
    assert!(s.doc.keys_json().is_empty(), "every key was the man's");
    assert!(s.joints.len() < joints_before);
    assert_eq!(s.picked.as_deref(), Some("ground"));
    assert!(
        s.note.contains(&format!("its {keys_before} keys")),
        "{}",
        s.note
    );
    assert_eq!(s.unsaved(), 1);
    // Z puts the man and all his keys back.
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    assert_eq!(s.stage.cast.len(), 2);
    assert_eq!(s.doc.keys_json().len(), keys_before);
    assert_eq!(s.joints.len(), joints_before);
    // Remove both: an empty stage still plays and saves.
    s.picked = Some("man".into());
    step(&mut s, &[Act::Remove], false, 0.0, 0.0);
    step(&mut s, &[Act::Remove], false, 0.0, 0.0);
    assert!(s.stage.cast.is_empty());
    assert_eq!(s.picked, None);
    step(&mut s, &[Act::Remove], false, 0.0, 0.0);
    assert_eq!(s.note, "no puppet picked");
    step(&mut s, &[Act::PlayPause], false, 0.0, 0.0);
    step(&mut s, &[], false, 0.0, 0.0);
    s.save().unwrap();
    let saved: Value = serde_json::from_str(&std::fs::read_to_string(&path).unwrap()).unwrap();
    std::fs::remove_file(&path).unwrap();
    assert_eq!(saved["cast"], json!([]));
    assert_eq!(saved["keys"], json!([]));
}

#[test]
fn z_brings_back_a_removed_puppet_with_its_unsaved_limit() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let path = root.join(format!(
        "scenes/test-cast-limit-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(root.join("scenes/shapes.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    s.set_place(true);
    step(&mut s, &[Act::PlayPause], false, 0.0, 0.0);
    assert_eq!(s.picked.as_deref(), Some("man"));
    let ji = s.joints.iter().position(|j| j.who == "man").unwrap();
    let name = s.joints[ji].name.clone();
    let changed = Limit {
        lo: -12.0,
        hi: 34.0,
        locked: false,
    };
    assert_ne!(s.limits[ji], Some(changed));
    s.set_limit(ji, changed);
    step(&mut s, &[Act::Remove], false, 0.0, 0.0);
    assert!(s.joints.iter().all(|j| j.who != "man"));
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    std::fs::remove_file(&path).unwrap();
    let back = s
        .joints
        .iter()
        .position(|j| j.who == "man" && j.name == name)
        .unwrap();
    assert_eq!(s.limits[back], Some(changed));
    assert!(s.parked_limits.is_empty());
}

/// The move keys of the whole member `who`.
fn whole_moves(s: &Session, who: &str) -> usize {
    s.doc
        .keys_json()
        .iter()
        .filter(|k| k["who"] == who && k.get("part").is_none() && k.get("move").is_some())
        .count()
}

#[test]
fn a_cast_drag_while_playing_keys_only_with_auto_key() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    for auto in [true, false] {
        let path = root.join(format!(
            "scenes/test-cast-take-{auto}-{}.scene.json",
            std::process::id()
        ));
        std::fs::copy(root.join("scenes/shapes.scene.json"), &path).unwrap();
        let mut s = Session::open(&path, 320).unwrap();
        s.set_auto_key(auto);
        s.set_place(true);
        step(&mut s, &[], false, 0.0, 0.0);
        assert!(s.playing());
        let man = s.stage.member("man").unwrap();
        let mut point = None;
        'find: for y in (0..240).step_by(4) {
            for x in (0..320).step_by(4) {
                if s.member_at(x as f32, y as f32) == Some(man) {
                    point = Some((x as f32, y as f32));
                    break 'find;
                }
            }
        }
        let (x, y) = point.expect("a point on the man");
        let (at, moves) = (s.stage.cast[man].at, whole_moves(&s, "man"));
        for k in 0..30 {
            step(&mut s, &[], true, x + k as f32, y);
        }
        step(&mut s, &[], false, x + 30.0, y);
        std::fs::remove_file(&path).unwrap();
        if auto {
            // A take: new move keys, and the place stays.
            assert_eq!(s.stage.cast[man].at, at);
            assert!(whole_moves(&s, "man") > moves, "{}", s.note);
            assert!(s.note.starts_with("take of all of man"), "{}", s.note);
        } else {
            // A place for the whole scene, and no new key.
            assert_ne!(s.stage.cast[man].at, at);
            assert_eq!(whole_moves(&s, "man"), moves);
        }
    }
}

#[test]
fn r_turns_and_f_flips_the_picked_member() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let path = root.join(format!(
        "scenes/test-cast-turn-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(root.join("scenes/shapes.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    s.set_place(true);
    step(&mut s, &[Act::PlayPause], false, 0.0, 0.0);
    assert_eq!(s.picked.as_deref(), Some("man"));
    let mi = s.stage.member("man").unwrap();
    let turn0 = s.stage.cast[mi].turn;
    // Three steps one way are one change; one step back.
    for _ in 0..3 {
        step(&mut s, &[Act::TurnRight], false, 0.0, 0.0);
    }
    step(&mut s, &[Act::TurnLeft], false, 0.0, 0.0);
    assert_eq!(s.stage.cast[mi].turn, turn0 + 10.0);
    assert_eq!(s.unsaved(), 1);
    // F flips it and keeps the middle of its box.
    let b = s.stage.cast[mi].bounds(s.t).unwrap();
    let scale = s.stage.cast[mi].scale;
    step(&mut s, &[Act::Flip], false, 0.0, 0.0);
    assert_eq!(s.stage.cast[mi].scale, [-scale[0], scale[1]]);
    let a = s.stage.cast[mi].bounds(s.t).unwrap();
    assert!(((a[0] + a[2]) - (b[0] + b[2])).abs() <= 2.0, "{a:?} {b:?}");
    assert!(((a[1] + a[3]) - (b[1] + b[3])).abs() <= 2.0, "{a:?} {b:?}");
    s.save().unwrap();
    let saved: Value = serde_json::from_str(&std::fs::read_to_string(&path).unwrap()).unwrap();
    let man = saved["cast"]
        .as_array()
        .unwrap()
        .iter()
        .find(|m| m["name"] == "man")
        .unwrap()
        .clone();
    assert_eq!(man["turn"], json!(f64::from(turn0) + 10.0));
    assert_eq!(man["scale"][0].as_f64().unwrap() as f32, -scale[0]);
    // The saved scene, turned and flipped, has no problem.
    assert!(crate::scene_cmd::check(&path).unwrap().is_empty());
    // Z undoes the flip, then the turn.
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    assert_eq!(s.stage.cast[mi].scale, scale);
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    assert_eq!(s.stage.cast[mi].turn, turn0);
    std::fs::remove_file(&path).unwrap();
}

#[test]
fn a_new_background_goes_into_the_open_scene() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let path = root.join(format!(
        "scenes/test-cast-bg-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(root.join("scenes/shapes.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    let members = s.stage.cast.len();
    let woods = root.join("assets/bg-georgia-woods/bg-georgia-woods.rig.json");
    let quiet = root.join("assets/bg-georgia-woods/bg-quiet.rig.json");
    // No background yet: one comes in behind the others.
    assert_eq!(s.set_background(&woods).unwrap(), "background");
    assert_eq!(s.stage.cast.len(), members + 1);
    let bg = &s.stage.cast[0];
    assert_eq!(
        (bg.name.as_str(), bg.z, bg.at),
        ("background", -1, [0.0, 0.0])
    );
    assert_eq!(
        bg.rig,
        "../assets/bg-georgia-woods/bg-georgia-woods.rig.json"
    );
    // A second one takes its place, with the same name.
    s.set_background(&quiet).unwrap();
    assert_eq!(s.stage.cast.len(), members + 1);
    assert_eq!(
        s.stage.cast[0].rig,
        "../assets/bg-georgia-woods/bg-quiet.rig.json"
    );
    assert_eq!(s.unsaved(), 2);
    // Z gives back the woods, and the stage loads them again.
    step(&mut s, &[Act::Undo], false, 0.0, 0.0);
    assert_eq!(
        s.stage.cast[0].rig,
        "../assets/bg-georgia-woods/bg-georgia-woods.rig.json"
    );
    // A rig that does not load changes nothing.
    assert!(s.set_background(&root.join("no-such.rig.json")).is_err());
    assert_eq!(s.stage.cast.len(), members + 1);
    s.save().unwrap();
    assert!(crate::scene_cmd::check(&path).unwrap().is_empty());
    let saved: Value = serde_json::from_str(&std::fs::read_to_string(&path).unwrap()).unwrap();
    std::fs::remove_file(&path).unwrap();
    assert_eq!(
        saved["cast"][0],
        json!({"name": "background", "rig": "../assets/bg-georgia-woods/bg-georgia-woods.rig.json", "at": [0, 0], "z": -1})
    );
}

#[test]
fn a_click_on_empty_stage_picks_the_background_and_b_lets_it_move() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR"));
    let path = root.join(format!(
        "scenes/test-cast-bgheld-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(root.join("scenes/shapes.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    s.set_background(&root.join("assets/bg-georgia-woods/bg-georgia-woods.rig.json"))
        .unwrap();
    s.set_place(true);
    step(&mut s, &[Act::PlayPause], false, 0.0, 0.0);
    // The top left corner shows only the background.
    let bg = s.stage.member("background").unwrap();
    assert_eq!(s.member_at(2.0, 2.0), Some(bg));
    // Held still: the click picks it, the drag does not move it.
    step(&mut s, &[], true, 2.0, 2.0);
    step(&mut s, &[], true, 30.0, 20.0);
    step(&mut s, &[], false, 30.0, 20.0);
    assert_eq!(s.picked.as_deref(), Some("background"));
    assert_eq!(s.stage.cast[bg].at, [0.0, 0.0]);
    assert!(s.note.contains("held still"), "{}", s.note);
    // B lets it move: 16 picture pixels are 144 stage pixels.
    step(&mut s, &[Act::FreeBackground], false, 2.0, 2.0);
    step(&mut s, &[], true, 2.0, 2.0);
    step(&mut s, &[], true, 18.0, 2.0);
    step(&mut s, &[], false, 18.0, 2.0);
    assert_eq!(s.stage.cast[bg].at, [144.0, 0.0]);
    // B again holds it.
    step(&mut s, &[Act::FreeBackground], false, 2.0, 2.0);
    assert!(s.note.contains("held still"), "{}", s.note);
    std::fs::remove_file(&path).unwrap();
}
