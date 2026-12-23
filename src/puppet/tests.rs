use super::*;

fn repo(rel: &str) -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join(rel)
}

#[test]
fn a_save_without_takes_keeps_the_file() {
    // A scene that a script wrote. A save writes a hand-written scene
    // in the same layout as the scripts.
    // One has a camera (B-042).
    for scene in [
        "scenes/skunk.scene.json",
        "scenes/shot-lips-stage.scene.json",
    ] {
        let path = repo(scene);
        let doc = SceneDoc::load(&path).unwrap();
        let out =
            std::env::temp_dir().join(format!("bent-puppet-test-{}.json", std::process::id()));
        doc.save(&out).unwrap();
        let same = std::fs::read(&out).unwrap() == std::fs::read(&path).unwrap();
        std::fs::remove_file(&out).unwrap();
        assert!(same, "{scene} changed");
    }
}

#[test]
fn a_take_changes_the_drawing() {
    let path = repo("scenes/shapes.scene.json");
    let mut doc = SceneDoc::load(&path).unwrap();
    let mut stage = Stage::load(&path).unwrap();
    let j = joints(&stage).into_iter().next().expect("a joint");
    let draw = |stage: &Stage| {
        let mut pix = Pixmap::new(160, 120).unwrap();
        stage.draw(0.5, &mut pix);
        pix.data().to_vec()
    };
    let before = draw(&stage);
    let mut keys = doc.keys_json();
    let samples: Vec<(f32, f32)> = (0..10).map(|i| (i as f32 * 0.1, i as f32 * 8.0)).collect();
    apply_take(&mut keys, &j.who, &j.name, &samples);
    doc.set_keys_json(keys);
    stage.set_keys(&doc.keys().unwrap()).unwrap();
    assert_ne!(before, draw(&stage));
}

#[test]
fn a_pose_key_replaces_the_turn_at_its_time() {
    let mut keys = vec![
        json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 5, "scale": 1.1}),
        json!({"t": 2.0, "who": "s", "part": "jaw", "turn": 9, "take": "jaw-1"}),
        json!({"t": 1.0, "who": "s", "part": "tail", "turn": 3}),
    ];
    set_pose_key(&mut keys, "s", "jaw", 1.0, 12.345);
    assert_eq!(
        keys[0],
        json!({"t": 1.0, "who": "s", "part": "jaw", "scale": 1.1})
    );
    assert_eq!(
        keys.last().unwrap(),
        &json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 12.35,
                    "ease": "inout", "take": "jaw-pose"})
    );
    // The new key parses as a plain key.
    let _: Key = serde_json::from_value(keys.last().unwrap().clone()).unwrap();
    assert_eq!(
        turn_keys(&keys, "s", "jaw"),
        vec![(1.0, true), (2.0, false)]
    );
    assert!(remove_turn_at(&mut keys, "s", "jaw", 2.0));
    assert!(!remove_turn_at(&mut keys, "s", "jaw", 2.0));
    assert_eq!(turn_keys(&keys, "s", "jaw"), vec![(1.0, true)]);
    assert_eq!(turn_keys(&keys, "s", "tail"), vec![(1.0, false)]);
}

#[test]
fn the_light_draws_only_the_picked_part() {
    let path = repo("scenes/shapes.scene.json");
    let stage = Stage::load(&path).unwrap();
    let j = joints(&stage).into_iter().next().expect("a joint");
    let mut mask = Pixmap::new(160, 120).unwrap();
    assert!(stage.draw_part(j.member, j.part, 0.5, &mut mask));
    let lit = mask.pixels().iter().filter(|p| p.alpha() > 0).count();
    assert!(lit > 0 && lit < 160 * 120 / 2, "{lit} pixels");
    // The light is in the window only: the stage draws as before.
    let mut a = Pixmap::new(160, 120).unwrap();
    let mut b = Pixmap::new(160, 120).unwrap();
    stage.draw(0.5, &mut a);
    let mut buf = vec![0x80_8080u32; 160 * 120];
    highlight(&mut buf, 160, 120, &mask);
    stage.draw(0.5, &mut b);
    assert_eq!(a.data(), b.data());
    assert!(buf.contains(&OUTLINE));
}

#[test]
fn a_locked_limit_stops_the_turn() {
    let mut l = Limit {
        lo: -30.0,
        hi: 30.0,
        locked: true,
    };
    assert_eq!(l.clamp(45.0), 30.0);
    assert_eq!(l.clamp(-50.0), -30.0);
    assert_eq!(l.clamp(10.0), 10.0);
    l.locked = false;
    assert_eq!(l.clamp(45.0), 45.0);
}

#[test]
fn n_moves_the_near_edge_and_locks() {
    let l = Limit {
        lo: -30.0,
        hi: 30.0,
        locked: false,
    };
    let n = Limit::set_near(Some(l), 41.26);
    assert_eq!((n.lo, n.hi, n.locked), (-30.0, 41.3, true));
    // Inside: the nearer edge moves in.
    assert_eq!(Limit::set_near(Some(l), -10.0).lo, -10.0);
    assert_eq!(Limit::set_near(Some(l), 12.0).hi, 12.0);
    // No limit: from the rest turn to the value.
    let n = Limit::set_near(None, -15.0);
    assert_eq!((n.lo, n.hi), (-15.0, 0.0));
}

/// Mikey's kurd-man try (B-024): his larm limit was -392 to -304 and
/// his two keys -381.78. That is a whole turn from the rest turn, so
/// the arm spun once around before the first key.
#[test]
fn turns_stay_within_half_a_turn() {
    assert!((wrap_near(-381.78, 0.0) - -21.78).abs() < 1e-3);
    assert_eq!(wrap_near(170.0, 0.0), 170.0);
    assert_eq!(wrap_near(-190.0, 0.0), 170.0);
    assert_eq!(wrap_near(200.0, 150.0), 200.0);
    let l = Limit {
        lo: -392.0,
        hi: -304.0,
        locked: true,
    }
    .normal();
    assert_eq!((l.lo, l.hi, l.locked), (-32.0, 56.0, true));
    // A limit near the rest turn stays.
    let k = Limit {
        lo: -25.0,
        hi: 25.0,
        locked: true,
    };
    assert_eq!(k.normal(), k);
    assert!((Limit::near_turn(Some(l), -381.78) - -21.78).abs() < 1e-3);
    assert_eq!(l.past(-40.0), Some(Edge::Lo));
    assert_eq!(l.past(60.0), Some(Edge::Hi));
    assert_eq!(l.past(0.0), None);
}

#[test]
fn the_skunk_has_limits_and_its_keys_are_inside() {
    let path = repo("scenes/skunk.scene.json");
    let stage = Stage::load(&path).unwrap();
    let js = joints(&stage);
    let cast = format::load_scene(&path).unwrap().cast;
    let lims = rig_limits(&path, &cast, &stage, &js).unwrap();
    for (j, (_, l)) in js.iter().zip(&lims) {
        let l = l.unwrap_or_else(|| panic!("{} has no limit", j.name));
        let (lo, hi) = (l.lo, l.hi);
        let ch = &stage.cast[j.member].parts[j.part].ch.turn;
        for d in 0..(stage.length * 15.0) as u32 {
            let v = ch.at(d as f32 / 15.0, [0.0, 0.0])[0];
            assert!(lo - 1e-3 <= v && v <= hi + 1e-3, "{} turns to {v}", j.name);
        }
    }
}

#[test]
fn a_save_writes_limits_and_keeps_the_rest_of_the_rig() {
    let path = repo("assets/skunk/skunk.rig.json");
    let text = std::fs::read_to_string(&path).unwrap();
    let mut rig: Value = serde_json::from_str(&text).unwrap();
    let lim = |lo, hi, locked| Limit { lo, hi, locked };
    // The same limits again: the same bytes as the file.
    set_rig_limits(&mut rig, &[("tail".into(), Some(lim(-30.0, 30.0, true)))]);
    assert_eq!(serde_json::to_string_pretty(&rig).unwrap() + "\n", text);
    set_rig_limits(&mut rig, &[("tail".into(), Some(lim(-40.0, 25.5, false)))]);
    let tail = rig["parts"]
        .as_array()
        .unwrap()
        .iter()
        .find(|p| p["name"] == "tail")
        .unwrap();
    assert_eq!(tail["limit"], json!([-40, 25.5]));
    assert_eq!(tail["limit_unlocked"], json!(true));
    assert_eq!(tail["pin"], json!([506, 806]));
    // The rig reads again, with the lock.
    let tmp = std::env::temp_dir().join(format!("bent-lock-{}.rig.json", std::process::id()));
    std::fs::write(&tmp, serde_json::to_string_pretty(&rig).unwrap()).unwrap();
    let back = format::load_rig(&tmp);
    std::fs::remove_file(&tmp).unwrap();
    let back = back.unwrap();
    let p = back.parts.iter().find(|p| p.name == "tail").unwrap();
    assert!(p.limit_unlocked);
    // A lock again takes the field away.
    set_rig_limits(&mut rig, &[("tail".into(), Some(lim(-30.0, 30.0, true)))]);
    assert_eq!(serde_json::to_string_pretty(&rig).unwrap() + "\n", text);
    assert_eq!(
        log_row(
            "2026-12-08",
            "skunk",
            "tail",
            Some(lim(-30.0, 30.0, true)),
            Some(lim(-40.0, 25.5, false))
        ),
        "| 2026-12-08 | skunk | tail | -30 to 30 | -40 to 25.5, unlocked |\n"
    );
}

#[test]
fn channel_keys_set_and_delete_one_channel() {
    let mut keys = vec![json!({"t": 1.0, "who": "s", "part": "body", "turn": 5.0})];
    set_channel_key(
        &mut keys,
        "s",
        Some("body"),
        Channel::Scale,
        1.0,
        [1.0, 1.0204],
    );
    set_channel_key(&mut keys, "s", None, Channel::Move, 1.0, [-18.0, 4.0]);
    assert_eq!(
        keys[1],
        json!({"t": 1.0, "who": "s", "part": "body", "scale": [1.0, 1.02],
                    "ease": "inout", "take": "body-pose"})
    );
    assert_eq!(
        keys[2],
        json!({"t": 1.0, "who": "s", "move": [-18.0, 4.0],
                    "ease": "inout", "take": "s-pose"})
    );
    assert_eq!(
        channel_keys(&keys, "s", Some("body"), Channel::Scale),
        vec![(1.0, true)]
    );
    assert_eq!(
        channel_keys(&keys, "s", None, Channel::Move),
        vec![(1.0, true)]
    );
    // A key of the whole member is not a key of a part.
    assert!(channel_keys(&keys, "s", None, Channel::Scale).is_empty());
    // X takes away only its channel: the turn stays.
    assert!(remove_channel_at(
        &mut keys,
        "s",
        Some("body"),
        Channel::Scale,
        1.0
    ));
    assert!(!remove_channel_at(
        &mut keys,
        "s",
        Some("body"),
        Channel::Scale,
        1.0
    ));
    assert_eq!(keys.len(), 2);
    assert_eq!(keys[0]["turn"], json!(5.0));
}

/// A copy of the shapes scene for one test, and a session on it.
fn shapes_session(tag: &str) -> (PathBuf, Session) {
    let path = repo(&format!(
        "scenes/test-{tag}-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(repo("scenes/shapes.scene.json"), &path).unwrap();
    let s = Session::open(&path, 320).unwrap();
    (path, s)
}

fn at(acts: &[Act], mouse_down: bool, mouse_x: f32, mouse_y: f32) -> Input {
    Input {
        acts: acts.to_vec(),
        mouse_down,
        mouse_x,
        mouse_y,
        ..Default::default()
    }
}

#[test]
fn a_part_without_a_parent_breathes() {
    // B-025: pick the body, squash and stretch, type a value, K.
    let (path, mut s) = shapes_session("breathe");
    let root = s
        .joints
        .iter()
        .position(|j| s.stage.cast[j.member].parts[j.part].parent.is_none())
        .expect("a figure has a part without a parent");
    s.ji = root;
    s.step(0.02, &at(&[Act::PlayPause], false, 0.0, 0.0))
        .unwrap();
    s.set_channel(Channel::Scale, false);
    assert_eq!(s.value(), [1.0, 1.0]);
    s.set_value([1.0, 1.02]);
    s.step(0.02, &at(&[], false, 0.0, 0.0)).unwrap();
    assert_eq!(s.value(), [1.0, 1.02]);
    s.step(0.02, &at(&[Act::SetKey], false, 0.0, 0.0)).unwrap();
    let keys = s.doc.keys_json();
    std::fs::remove_file(&path).unwrap();
    let j = &s.joints[root];
    let k = keys
        .iter()
        .find(|k| k["part"] == json!(j.name) && k["take"] == json!(format!("{}-pose", j.name)))
        .expect("a scale key");
    assert_eq!(k["scale"], json!([1.0, 1.02]));
    assert_eq!(k["ease"], json!("inout"));
    // The key plays.
    assert_eq!(
        s.stage.keyed(j.member, Some(j.part), Channel::Scale, s.t),
        [1.0, 1.02]
    );
}

#[test]
fn the_skunk_can_breathe() {
    // B-025, "Done when": the skunk's body is a pick, and two scale
    // keys make it breathe.
    let path = repo(&format!(
        "scenes/test-skunk-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(repo("scenes/skunk.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    std::fs::remove_file(&path).unwrap();
    s.ji = s
        .joints
        .iter()
        .position(|j| j.who == "skunk" && j.name == "body")
        .expect("the skunk's body is a pick");
    s.step(0.02, &at(&[Act::PlayPause], false, 0.0, 0.0))
        .unwrap();
    s.set_channel(Channel::Scale, false);
    s.playhead = 1.0;
    s.set_value([1.0, 1.03]);
    s.step(0.0, &at(&[], false, 0.0, 0.0)).unwrap();
    s.step(0.0, &at(&[Act::SetKey], false, 0.0, 0.0)).unwrap();
    let j = s.joints[s.ji].clone();
    assert_eq!(
        s.stage.keyed(j.member, Some(j.part), Channel::Scale, 1.0),
        [1.0, 1.03]
    );
    let keys = s.doc.keys_json();
    assert!(keys.iter().any(|k| k["part"] == json!("body")
        && k["t"] == json!(1.0)
        && k["scale"] == json!([1.0, 1.03])));
}

#[test]
fn a_drag_moves_the_whole_puppet_in_stage_pixels() {
    let (path, mut s) = shapes_session("move");
    s.step(0.02, &at(&[Act::PlayPause], false, 0.0, 0.0))
        .unwrap();
    for act in [Act::NextChannel, Act::NextChannel, Act::Whole] {
        s.step(0.02, &at(&[act], false, 0.0, 0.0)).unwrap();
    }
    assert_eq!(s.channel(), (Channel::Move, true));
    let j = s.joints[s.ji].clone();
    let (x0, y0) = s.stage.origin_at(j.member, s.t, s.w);
    s.step(0.02, &at(&[], true, 100.0, 100.0)).unwrap();
    s.step(0.02, &at(&[], true, 110.0, 95.0)).unwrap();
    // The puppet follows the mouse on the picture.
    let (x1, y1) = s.stage.origin_at(j.member, s.t, s.w);
    assert!((x1 - x0 - 10.0).abs() < 1e-3 && (y1 - y0 + 5.0).abs() < 1e-3);
    s.step(0.02, &at(&[Act::SetKey], false, 110.0, 95.0))
        .unwrap();
    let keys = s.doc.keys_json();
    std::fs::remove_file(&path).unwrap();
    // 10 picture pixels of 320 are 90 stage pixels of 2880.
    let k = keys
        .iter()
        .find(|k| k.get("part").is_none() && k["take"] == json!(format!("{}-pose", j.who)))
        .expect("a move key of the whole member");
    assert_eq!(k["who"], json!(j.who));
    assert_eq!(k["move"], json!([90.0, -45.0]));
    // No turn key came with it, and no limit changed.
    assert!(k.get("turn").is_none());
    assert_eq!(s.unsaved(), 1);
}

#[test]
fn a_session_keys_a_pose_and_saves_it() {
    // What the app does: pause, drag the joint up, set a key, save.
    let path = repo(&format!(
        "scenes/test-session-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(repo("scenes/shapes.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    let mut step = |acts: &[Act], mouse_down: bool, mouse_y: f32| {
        let input = Input {
            acts: acts.to_vec(),
            mouse_down,
            mouse_y,
            ..Default::default()
        };
        s.step(0.02, &input).unwrap();
    };
    step(&[Act::PlayPause], false, 100.0);
    step(&[], true, 100.0);
    step(&[], true, 90.0);
    step(&[Act::SetKey], false, 90.0);
    let (unsaved, playing, turn) = (s.unsaved(), s.playing(), s.turn());
    s.save().unwrap();
    let saved = std::fs::read_to_string(&path).unwrap();
    let src = std::fs::read_to_string(repo("scenes/shapes.scene.json")).unwrap();
    let keys = SceneDoc::load(&path).unwrap().keys_json();
    std::fs::remove_file(&path).unwrap();
    assert!(!playing);
    assert_eq!(unsaved, 1);
    assert_eq!(s.unsaved(), 0);
    assert_ne!(saved, src);
    let (name, _, _) = s.joint();
    let who = &s.joints[s.ji].who;
    let t = s.time().0;
    assert!(
        turn_keys(&keys, who, &name)
            .iter()
            .any(|k| (k.0 - t).abs() < 1e-3 && k.1),
        "no pose key of {name} at {t} (turn {turn})"
    );
}

#[test]
fn an_edge_moves_to_a_whole_degree_and_not_past_the_other() {
    let l = Limit {
        lo: -30.0,
        hi: 30.0,
        locked: false,
    };
    assert_eq!(l.with_edge(Edge::Hi, 41.6).hi, 42.0);
    assert_eq!(l.with_edge(Edge::Lo, -12.2).lo, -12.0);
    assert_eq!(l.with_edge(Edge::Lo, 50.0).lo, 30.0);
    assert_eq!(l.with_edge(Edge::Hi, -50.0).hi, -30.0);
    assert!(!l.with_edge(Edge::Hi, 10.0).locked);
}

#[test]
fn the_lines_point_where_the_turn_says() {
    // The part points right (angle 0) at turn 10. Mirrored: -1.
    for sign in [1.0, -1.0] {
        let l = Limit {
            lo: -20.0,
            hi: 40.0,
            locked: true,
        };
        let e = Edges::new((100.0, 100.0), (200.0, 100.0), 10.0, l, sign);
        for v in [l.lo, l.hi] {
            let a = e.angle(v);
            let (x, y) = (100.0 + a.cos() * 80.0, 100.0 + a.sin() * 80.0);
            assert!((e.turn_at(x, y).unwrap() - v).abs() < 1e-3);
        }
        let a = e.angle(l.hi);
        let (x, y) = (100.0 + a.cos() * 80.0, 100.0 + a.sin() * 80.0);
        assert_eq!(e.hit(x + 3.0, y), Some(Edge::Hi));
        let a = e.angle(l.lo);
        assert_eq!(
            e.hit(100.0 + a.cos() * 50.0, 100.0 + a.sin() * 50.0),
            Some(Edge::Lo)
        );
        // Far from both lines, and at the pin.
        assert_eq!(e.hit(100.0, 20.0 + 160.0 * (sign + 1.0) / 2.0), None);
        assert_eq!(e.turn_at(101.0, 100.0), None);
    }
}

#[test]
fn a_drag_on_a_limit_line_moves_the_edge_not_the_part() {
    let path = repo("scenes/skunk.scene.json");
    let mut s = Session::open(&path, 320).unwrap();
    let input = |acts: &[Act], down: bool, (x, y): (f32, f32)| Input {
        acts: acts.to_vec(),
        mouse_down: down,
        mouse_x: x,
        mouse_y: y,
        ..Default::default()
    };
    s.step(0.02, &input(&[Act::PlayPause], false, (0.0, 0.0)))
        .unwrap();
    let ji = s.ji;
    let before = s.limits[ji].unwrap();
    let turn = s.turn();
    let e = s.edges.expect("the jaw shows its limit lines");
    let dot = |v: f32| {
        let a = e.angle(v);
        (e.pin.0 + a.cos() * e.len, e.pin.1 + a.sin() * e.len)
    };
    let (from, to) = (dot(before.hi), dot(before.hi - 10.0));
    assert_eq!(s.edge_at(from.0, from.1), Some(Edge::Hi));
    s.step(0.02, &input(&[], true, from)).unwrap();
    s.step(0.02, &input(&[], true, to)).unwrap();
    assert!(s.dragging_edge());
    s.step(0.02, &input(&[], false, to)).unwrap();
    let after = s.limits[ji].unwrap();
    assert_eq!(after.hi, (before.hi - 10.0).round());
    assert_eq!(after.lo, before.lo);
    assert_eq!(s.unsaved(), 1);
    assert_eq!(s.turn(), turn, "the part must not turn");
    assert!(s.pose.is_none());
    // L unlocks: a change to save too.
    s.step(0.02, &input(&[Act::Lock], false, to)).unwrap();
    assert!(!s.limits[ji].unwrap().locked);
    assert_eq!(s.unsaved(), 2);
}

/// Mikey's kurd-man try (B-024): a key a whole turn off. A small drag
/// and K put it back near the limit; a long drag stops at the limit and
/// says so; the joint view draws.
#[test]
fn a_pose_a_whole_turn_off_comes_back_and_stops_at_the_limit() {
    let path = repo("scenes/skunk.scene.json");
    let mut s = Session::open(&path, 320).unwrap();
    let input = |acts: &[Act], down: bool, y: f32| Input {
        acts: acts.to_vec(),
        mouse_down: down,
        mouse_x: 5.0,
        mouse_y: y,
        ..Default::default()
    };
    s.step(0.02, &input(&[Act::PlayPause], false, 100.0))
        .unwrap();
    let ji = s.ji;
    let l = s.limits[ji].unwrap();
    assert!(l.locked);
    let j = &s.joints[ji];
    let (who, name) = (j.who.clone(), j.name.clone());
    // Only one key of the joint, a whole turn below the middle.
    let mut keys: Vec<Value> = s
        .doc
        .keys_json()
        .into_iter()
        .filter(|k| !(same_part(k.as_object().unwrap(), &who, &name) && k.get("turn").is_some()))
        .collect();
    set_pose_key(&mut keys, &who, &name, 0.0, l.mid() - 360.0);
    s.doc.set_keys_json(keys);
    s.stage.set_keys(&s.doc.keys().unwrap()).unwrap();
    s.keys_version += 1;
    // A small drag: the pose comes back near the limit.
    s.step(0.02, &input(&[], true, 100.0)).unwrap();
    s.step(0.02, &input(&[], true, 98.0)).unwrap();
    let v = s.pose.expect("the drag poses")[0];
    assert!((v - (l.mid() - 1.0)).abs() < 0.01, "{v}");
    assert!(s.dial().stopped.is_none());
    // A long drag up stops at the low edge.
    s.step(0.02, &input(&[], true, -2000.0)).unwrap();
    assert_eq!(s.pose, Some([l.lo, 0.0]));
    assert_eq!(s.dial().stopped, Some(Edge::Lo));
    s.step(0.02, &input(&[Act::SetKey], false, -2000.0))
        .unwrap();
    let t = s.t;
    assert_eq!(
        s.stage.cast[s.joints[ji].member].parts[s.joints[ji].part]
            .ch
            .turn
            .at(t, [0.0; 2])[0],
        l.lo
    );
    // The joint view draws the part on the paper.
    let c = s.closeup(120, 120).expect("a joint view");
    assert_eq!((c.w, c.h, c.buf.len()), (120, 120, 14_400));
    assert!(c.buf.iter().any(|&p| p != c.buf[0]), "the part shows");
}

#[test]
fn civil_gives_the_date() {
    assert_eq!(civil(0), (1970, 1, 1));
    assert_eq!(civil(11_017), (2000, 3, 1));
    assert_eq!(civil(11_016), (2000, 2, 29));
}

#[test]
fn thin_keeps_corners_and_drops_lines() {
    let s: Vec<(f32, f32)> = (0..=20)
        .map(|i| {
            let t = i as f32 / 10.0;
            (t, if t <= 1.0 { t * 30.0 } else { 30.0 })
        })
        .collect();
    let k = thin(&s, 0.5);
    assert_eq!(k, vec![(0.0, 0.0), (1.0, 30.0), (2.0, 30.0)]);
}

#[test]
fn a_take_replaces_the_old_turn_keys_in_its_time() {
    let mut keys = vec![
        json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 5}),
        json!({"t": 2.0, "who": "s", "part": "jaw", "turn": 9, "scale": 1.1}),
        json!({"t": 2.0, "who": "s", "part": "tail", "turn": 9}),
        json!({"t": 4.0, "who": "s", "part": "jaw", "turn": 0}),
    ];
    apply_take(
        &mut keys,
        "s",
        "jaw",
        &[(1.5, 0.0), (2.0, 10.0), (2.5, 20.0)],
    );
    // The jaw key at 1.0 and 4.0 stay; the one at 2.0 keeps its scale.
    assert_eq!(keys[0]["t"], json!(1.0));
    assert_eq!(
        keys[1],
        json!({"t": 2.0, "who": "s", "part": "jaw", "scale": 1.1})
    );
    assert_eq!(keys[2]["part"], json!("tail"));
    assert_eq!(keys[3]["t"], json!(4.0));
    // A straight line thins to two keys.
    assert_eq!(keys.len(), 6);
    assert_eq!(keys[4]["take"], json!("jaw-1"));
    assert_eq!(keys[5]["turn"], json!(20.0));
    apply_take(&mut keys, "s", "jaw", &[(3.0, 1.0)]);
    assert_eq!(keys.last().unwrap()["take"], json!("jaw-2"));
}

/// B-031: a take of the move of the whole puppet replaces its old move
/// keys in its time. Keys of a part and other channels stay. A path that
/// bends keeps a key at the bend.
#[test]
fn a_whole_move_take_replaces_the_old_move_keys_in_its_time() {
    let mut keys = vec![
        json!({"t": 2.0, "who": "s", "move": [5, 5], "turn": 3}),
        json!({"t": 2.0, "who": "s", "part": "jaw", "move": [1, 1]}),
        json!({"t": 6.0, "who": "s", "move": [0, 0]}),
    ];
    let samples: Vec<(f32, [f32; 2])> = (0..=20)
        .map(|i| {
            let t = 1.0 + i as f32 / 10.0;
            let x = (i as f32 * 10.0).min(100.0);
            let y = (i as f32 * 10.0 - 100.0).max(0.0);
            (t, [x, y])
        })
        .collect();
    apply_channel_take(&mut keys, "s", None, Channel::Move, &samples);
    assert_eq!(keys[0], json!({"t": 2.0, "who": "s", "turn": 3}));
    assert_eq!(keys[1]["part"], json!("jaw"));
    assert_eq!(keys[2]["t"], json!(6.0));
    let take: Vec<&Value> = keys.iter().filter(|k| k["take"] == "s-1").collect();
    let moves: Vec<Value> = take.iter().map(|k| k["move"].clone()).collect();
    assert_eq!(
        moves,
        vec![
            json!([0.0, 0.0]),
            json!([100.0, 0.0]),
            json!([100.0, 100.0])
        ]
    );
    assert!(
        take.iter()
            .all(|k| k.get("part").is_none() && k["ease"] == "linear")
    );
}

/// B-030, Mikey's steps with the kurd-man: pause, tick the whole
/// puppet, turn him, pick a part; then move him, untick the whole
/// puppet; save. He stays where Mikey put him each time.
#[test]
fn a_whole_puppet_pose_stays_when_a_part_is_picked() {
    let path = repo(&format!(
        "scenes/test-kurd-{}.scene.json",
        std::process::id()
    ));
    let scene = json!({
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
    });
    std::fs::write(&path, serde_json::to_string_pretty(&scene).unwrap()).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    let m = s.joints[s.ji].member;
    s.step(0.02, &at(&[Act::PlayPause], false, 0.0, 0.0))
        .unwrap();
    s.playhead = 1.0;
    // Turn the whole body with a drag.
    s.set_channel(Channel::Turn, true);
    s.step(0.0, &at(&[], true, 100.0, 100.0)).unwrap();
    s.step(0.0, &at(&[], true, 100.0, 80.0)).unwrap();
    s.step(0.0, &at(&[], false, 100.0, 80.0)).unwrap();
    let turned = s.value();
    assert_ne!(turned, [0.0, 0.0]);
    // Tab picks the next part: the body keeps its turn.
    s.step(0.0, &at(&[Act::NextJoint], false, 100.0, 80.0))
        .unwrap();
    assert_eq!(s.stage.keyed(m, None, Channel::Turn, s.t), turned);
    // Move the whole body, then untick the whole puppet.
    s.set_channel(Channel::Move, true);
    s.step(0.0, &at(&[], true, 100.0, 100.0)).unwrap();
    s.step(0.0, &at(&[], true, 120.0, 90.0)).unwrap();
    s.step(0.0, &at(&[], false, 120.0, 90.0)).unwrap();
    let moved = s.value();
    assert_ne!(moved, [0.0, 0.0]);
    s.set_channel(Channel::Move, false);
    s.step(0.0, &at(&[], false, 120.0, 90.0)).unwrap();
    assert_eq!(s.stage.keyed(m, None, Channel::Move, s.t), moved);
    assert_eq!(s.stage.keyed(m, None, Channel::Turn, s.t), turned);
    // A pose that waits for K is kept by Scene > Save too.
    s.set_channel(Channel::Turn, true);
    s.set_value([turned[0] + 5.0, 0.0]);
    s.step(0.0, &at(&[], false, 120.0, 90.0)).unwrap();
    s.save().unwrap();
    let saved = Session::open(&path, 320).unwrap();
    std::fs::remove_file(&path).unwrap();
    assert_eq!(
        saved.stage.keyed(m, None, Channel::Turn, 1.0),
        [turned[0] + 5.0, 0.0]
    );
    assert_eq!(saved.stage.keyed(m, None, Channel::Move, 1.0), moved);
    // Z undoes each kept pose, as it undoes a key.
    assert_eq!(s.undo.len(), 3);
}
