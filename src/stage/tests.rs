use super::*;

fn test_scene() -> Stage {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("scenes/shapes.scene.json");
    Stage::load(&path).expect("the test scene loads")
}

fn shown_names(m: &StageMember, t: f32) -> Vec<&str> {
    let shown = shown_parts(m, t);
    m.parts
        .iter()
        .zip(shown)
        .filter(|(_, s)| *s)
        .map(|(p, _)| p.name.as_str())
        .collect()
}

#[test]
fn members_with_the_same_picture_share_it() {
    let dir = std::env::temp_dir().join(format!("bent-stage-share-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let mut pix = Pixmap::new(1024, 512).unwrap();
    pix.fill(tiny_skia::Color::from_rgba8(90, 90, 90, 255));
    pix.save_png(dir.join("leaf.png")).unwrap();
    std::fs::write(
        dir.join("leaf.rig.json"),
        r#"{"format": "bentfables-rig 1", "name": "leaf",
            "parts": [{"name": "leaf", "file": "leaf.png", "pin": [100, 50]}]}"#,
    )
    .unwrap();
    std::fs::write(
        dir.join("two.scene.json"),
        r#"{"format": "bentfables-scene 1", "length": 1.0, "drawn_fps": 15, "seed": 1,
            "paper": {"grey": 0.9, "grain": 0.0},
            "cast": [{"name": "a", "rig": "leaf.rig.json", "at": [500, 500], "z": 0},
                     {"name": "b", "rig": "leaf.rig.json", "at": [900, 500], "scale": 0.1, "z": 1}],
            "keys": []}"#,
    )
    .unwrap();
    let mut stage = Stage::load(&dir.join("two.scene.json")).unwrap();
    let pic = |stage: &Stage, m: usize| match &stage.cast[m].parts[0].look {
        Look::Picture(p) => p.levels.clone(),
        Look::Shape(..) => panic!("a picture part"),
    };
    let (a, b) = (pic(&stage, 0), pic(&stage, 1));
    assert_eq!(a.len(), b.len());
    assert!(a.iter().zip(&b).all(|(x, y)| Arc::ptr_eq(x, y)));
    // Each member still drops its own big levels: the small one more.
    stage.keep_small_levels(320);
    let (a2, b2) = (pic(&stage, 0), pic(&stage, 1));
    assert!(b2.len() < a2.len(), "{} {}", a2.len(), b2.len());
    assert!(Arc::ptr_eq(a2.last().unwrap(), b2.last().unwrap()));
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn swap_groups_show_one_part() {
    let stage = test_scene();
    let man = stage.cast.iter().find(|m| m.parts.len() > 1).unwrap();
    let at_start = shown_names(man, 0.0);
    assert!(at_start.contains(&"jaw_closed") && !at_start.contains(&"jaw_open"));
    assert!(!at_start.contains(&"mouth"));
    let open = shown_names(man, 2.0);
    assert!(open.contains(&"jaw_open") && !open.contains(&"jaw_closed"));
    assert!(open.contains(&"mouth"));
    let closed = shown_names(man, 2.9);
    assert!(closed.contains(&"jaw_closed") && !closed.contains(&"jaw_open"));
}

#[test]
fn the_same_time_draws_the_same_pixels() {
    let stage = test_scene();
    let draw = || {
        let mut pix = Pixmap::new(320, 240).unwrap();
        stage.draw(1.6, &mut pix);
        pix.data().to_vec()
    };
    assert_eq!(draw(), draw());
}

#[test]
fn a_branch_is_a_part_and_the_parts_under_it() {
    let stage = test_scene();
    let man = stage.cast.iter().find(|m| m.parts.len() > 1).unwrap();
    let leaf = man
        .parts
        .iter()
        .enumerate()
        .find(|(i, _)| !man.parts.iter().any(|q| q.parent == Some(*i)))
        .unwrap()
        .0;
    let only = man.branch(leaf);
    assert_eq!(only.iter().filter(|&&b| b).count(), 1);
    assert!(only[leaf]);
    // The reach does not change when the part turns.
    let mi = stage.cast.iter().position(|m| m.parts.len() > 1).unwrap();
    let mut stage = stage;
    let (_, r0, _) = stage.branch_reach(mi, leaf, 0.0);
    stage.live = Some(Live::turn(mi, leaf, 40.0));
    let (_, r1, _) = stage.branch_reach(mi, leaf, 0.0);
    assert!((r0 - r1).abs() < 0.01, "{r0} {r1}");
}

#[test]
fn a_member_turns_and_scales_around_its_pin() {
    let mut stage = test_scene();
    let m = &mut stage.cast[0];
    (m.at, m.pin) = ([1000.0, 900.0], [120.0, 40.0]);
    let pin = |stage: &Stage| {
        let m = &stage.cast[0];
        let mut p = [tiny_skia::Point::from_xy(m.pin[0], m.pin[1])];
        member_base(m, 0.0, Transform::identity(), &[]).map_points(&mut p);
        (p[0].x.round(), p[0].y.round())
    };
    let before = pin(&stage);
    stage.cast[0].turn += 90.0;
    stage.cast[0].scale = [2.0, 0.5];
    assert_eq!(pin(&stage), before);
}
