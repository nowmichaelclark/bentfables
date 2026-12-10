use super::*;

#[test]
fn the_name_comes_from_the_file_name() {
    let dir = std::env::temp_dir().join(format!("bent-cutout-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let file = dir.join("pexels-1234567-red-fox-in-snow.png");
    crate::cut::write_png(&file, &Img::filled(300, 240, 3, 200)).unwrap();
    let ed = Editor::new_from(&file).unwrap();
    assert_eq!(ed.name, "red-fox-in");
    assert_eq!(ed.licence, 0, "a Pexels file name picks the Pexels licence");
    assert_eq!((ed.w, ed.h, ed.small.w), (300, 240, 300));
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
fn the_cut_view_shows_the_figure_and_not_the_background() {
    // A light photo with a dark square; the model found the square.
    let (w, h) = (120, 100);
    let mut rgb = Img::filled(w, h, 3, 235);
    let mut model = Img::new(w, h, 1);
    for y in 30..70 {
        for x in 40..80 {
            rgb.data[(y * w + x) * 3..(y * w + x) * 3 + 3].copy_from_slice(&[30, 30, 30]);
            model.data[y * w + x] = 255;
        }
    }
    let mut ed = Editor::blank(Path::new("x.png"), &rgb);
    ed.model = Some(model);
    // A stroke takes away a corner of the square.
    ed.strokes.push(Stroke {
        add: false,
        r: 6.0,
        points: vec![(40.0, 30.0)],
    });
    ed.redo_mask();
    ed.show = Show::Cut;
    let (_, alpha) = ed.cut_look(ed.mask.as_ref().unwrap());
    assert_eq!(alpha.data[50 * w + 60], 255, "the middle of the figure");
    assert_eq!(alpha.data[10 * w + 10], 0, "the background");
    assert_eq!(alpha.data[31 * w + 41], 0, "the corner the brush took away");
    let img = ed.image();
    assert_eq!(img.resolution(), [w, h]);
}

#[test]
fn the_parts_step_writes_cut_json_and_the_cut_sets_first_limits() {
    use super::super::parts::Outline;
    // A made-up figure: a dark body with a leg below it.
    let root = std::env::temp_dir().join(format!("bent-parts-{}", std::process::id()));
    let dir = root.join("assets/fox");
    std::fs::create_dir_all(&dir).unwrap();
    std::fs::create_dir_all(root.join("plan")).unwrap();
    std::fs::write(
        root.join("plan/limits-log.md"),
        "# Log\n\n## Claude's first limits\n\n## Mikey's changes\n\n| a |\n",
    )
    .unwrap();
    let (w, h) = (300, 240);
    let mut rgb = Img::filled(w, h, 3, 235);
    let mut mask = Img::new(w, h, 1);
    for y in 0..h {
        for x in 0..w {
            let body = (60..240).contains(&x) && (60..140).contains(&y);
            let leg = (80..110).contains(&x) && (140..210).contains(&y);
            if body || leg {
                rgb.data[(y * w + x) * 3..(y * w + x) * 3 + 3].copy_from_slice(&[40, 30, 20]);
                mask.data[y * w + x] = 255;
            }
        }
    }
    crate::cut::write_png(&dir.join("photo.png"), &rgb).unwrap();
    crate::cut::write_png(&dir.join("mask.png"), &mask).unwrap();
    std::fs::write(
        dir.join("cut.json"),
        r#"{"figure": "fox", "source": {"path": "photo.png"}, "options": {}, "parts": []}"#,
    )
    .unwrap();

    let mut ed = Editor::open(&root, &dir).unwrap();
    let parts = ed.parts.as_mut().unwrap();
    assert_eq!(parts.list[0].outline, Outline::Rest, "the body is the rest");
    parts.list.push(super::super::parts::Part {
        name: "front_leg".into(),
        parent: Some("body".into()),
        pin: Some((95.0, 140.0)),
        outline: Outline::Points(vec![
            (70.0, 135.0),
            (120.0, 135.0),
            (120.0, 220.0),
            (70.0, 220.0),
        ]),
        z: 1.0,
        patch: Default::default(),
        kept: serde_json::Map::new(),
    });
    assert!(ed.unsaved());
    ed.write_parts(&root).unwrap();
    assert!(!ed.unsaved());
    let cut = read_json(&dir.join("cut.json")).unwrap();
    assert_eq!(cut["parts"][1]["pin"], serde_json::json!([95, 140]));
    assert_eq!(cut["source"]["path"], "photo.png", "the other fields stay");

    let d = dir.display().to_string();
    crate::cut::main(vec!["parts".into(), d.clone()]).unwrap();
    crate::cut::main(vec!["limits".into(), d.clone()]).unwrap();
    ed.read_limits(&root);
    let rig = read_json(&dir.join("fox.rig.json")).unwrap();
    assert_eq!(rig["parts"][1]["name"], "front_leg");
    assert_eq!(rig["parts"][1]["limit"], serde_json::json!([-25, 25]));
    assert!(rig["parts"][0].get("limit").is_none());
    let shown = &ed.parts.as_ref().unwrap().limits;
    assert_eq!(
        shown,
        &vec![("front_leg".to_string(), "-25 to 25".to_string())]
    );
    let log = std::fs::read_to_string(root.join("plan/limits-log.md")).unwrap();
    assert!(log.contains("| front_leg | -25 to 25 |"), "{log}");
    // A second run keeps the limit, and the log does not grow.
    crate::cut::main(vec!["limits".into(), d]).unwrap();
    assert_eq!(
        std::fs::read_to_string(root.join("plan/limits-log.md")).unwrap(),
        log
    );
    std::fs::remove_dir_all(&root).unwrap();
}

#[test]
fn the_patch_lines_of_a_cut_give_the_grey_of_each_patch() {
    let out = "parts/body.png: 304x762, pad 8 px\n\
                   patch under larm: grey 0.31 (picked from around the hole), 9000 px\n\
                   no patch under rfoot: its hole stays open\n";
    assert_eq!(patch_lines(out), vec![("larm".to_string(), 0.31)]);
}

#[test]
fn undo_takes_the_last_stroke_off_the_mask() {
    let mut ed = Editor::blank(Path::new("x.png"), &Img::new(100, 80, 3));
    ed.model = Some(Img::new(100, 80, 1));
    ed.redo_mask();
    let st = Stroke {
        add: true,
        r: 5.0,
        points: vec![(50.0, 40.0)],
    };
    ed.paint(&st, 0);
    ed.strokes.push(st);
    assert_eq!(ed.mask.as_ref().unwrap().data[40 * 100 + 50], 255);
    assert!(ed.unsaved());
    ed.undo();
    assert_eq!(ed.mask.as_ref().unwrap().data[40 * 100 + 50], 0);
    assert!(ed.unsaved(), "an undo after a save is a change too");
}
