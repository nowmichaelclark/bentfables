use super::*;

#[test]
fn the_skunks_parts_come_back_the_same() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/assets/skunk/cut.json");
    let cut: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
    let parts = Parts::from_cut(&cut);
    assert!(parts.list.len() > 5);
    assert!(parts.problems().is_empty(), "{:?}", parts.problems());
    assert_eq!(parts.to_json(), cut["parts"]);
}

#[test]
fn a_patch_grey_and_an_open_hole_come_back_the_same() {
    let parts = json!([
        {"name": "body", "polygon": "rest", "z": 0},
        {"name": "larm", "parent": "body", "polygon": [[0, 0], [9, 0], [9, 9]], "z": 1, "patch": 0.3},
        {"name": "rfoot", "parent": "body", "polygon": [[0, 0], [9, 0], [9, 9]], "z": 2, "patch": false}
    ]);
    let mut p = Parts::from_cut(&json!({ "parts": parts }));
    assert_eq!(p.list[1].patch, Patch::Grey(0.3));
    assert_eq!(p.list[2].patch, Patch::Open);
    assert_eq!(p.to_json(), parts);
    p.list[1].patch = Patch::Picked;
    assert!(p.to_json()[1].get("patch").is_none(), "picked: no field");
}

#[test]
fn a_new_figure_starts_with_the_body_as_the_rest() {
    let mut parts = Parts::from_cut(&json!({"parts": []}));
    assert_eq!(parts.list[0].outline, Outline::Rest);
    parts.add_part();
    assert_eq!(parts.list[1].parent.as_deref(), Some("body"));
    assert_eq!(parts.list[1].z, 1.0, "a new part draws on top");
    let p = parts.problems();
    assert!(p.iter().any(|s| s.contains("3 points")), "{p:?}");
    assert!(p.iter().any(|s| s.contains("pin")), "{p:?}");
    parts.list[1].name = "tail".into();
    parts.list[1].outline = Outline::Points(vec![(10.4, 10.0), (50.0, 10.0), (30.0, 40.6)]);
    parts.list[1].pin = Some((20.0, 12.0));
    assert!(parts.problems().is_empty());
    assert_eq!(
        parts.to_json(),
        json!([
            {"name": "body", "polygon": "rest", "z": 0},
            {"name": "tail", "parent": "body", "pin": [20, 12],
             "polygon": [[10, 10], [50, 10], [30, 41]], "z": 1}
        ])
    );
    parts.undo();
    assert_eq!(parts.list.len(), 1, "undo takes the new part away");
}

#[test]
fn a_rename_and_a_delete_keep_the_tree() {
    let mut parts = Parts::from_cut(&json!({"parts": [
        {"name": "body", "polygon": "rest", "z": 0},
        {"name": "leg", "parent": "body", "pin": [1, 1], "polygon": [[0,0],[5,0],[0,5]], "z": 1},
        {"name": "paw", "parent": "leg", "pin": [2, 2], "polygon": [[0,0],[3,0],[0,3]], "z": 2}
    ]}));
    parts.sel = 1;
    parts.delete_part();
    assert_eq!(
        parts.list[1].parent.as_deref(),
        Some("body"),
        "the paw goes to the body"
    );
    parts.list[1].parent = Some("paw".into());
    assert!(parts.problems().iter().any(|s| s.contains("circle")));
    // To the back: the paw changes z with the body.
    parts.list[1].parent = Some("body".into());
    parts.sel = 1;
    parts.step_z(-1.0);
    assert_eq!((parts.list[0].z, parts.list[1].z), (2.0, 0.0));
}

#[test]
fn a_moved_outline_drops_its_hole() {
    let cut = json!([
        {"name": "body", "polygon": "rest", "z": 0},
        {"name": "leg", "parent": "body", "pin": [1, 1], "polygon": [[0, 0], [5, 0], [0, 5]],
         "hole": [[0, 1], [5, 1], [0, 5]], "z": 1}
    ]);
    let mut parts = Parts::from_cut(&json!({ "parts": cut }));
    assert_eq!(parts.to_json(), cut);
    parts.list[1].outline = Outline::Points(vec![(0.0, 0.0), (6.0, 0.0), (0.0, 5.0)]);
    assert!(parts.to_json()[1].get("hole").is_none());
}

/// Two clicks on a neck (B-049): the part stops at the line with a round
/// end past it, the hole stops at the line, and the pin is in the middle.
#[test]
fn a_joint_makes_a_round_end_and_a_pin() {
    // A head on a neck: the outline goes down to y 200 past the joint.
    let pts = [
        (0.0, 0.0),
        (100.0, 0.0),
        (100.0, 90.0),
        (70.0, 200.0),
        (30.0, 200.0),
        (0.0, 90.0),
    ];
    for (a, b) in [
        ((20.0, 150.0), (80.0, 150.0)),
        ((80.0, 150.0), (20.0, 150.0)),
    ] {
        let (all, hole, pin) = with_joint(&pts, a, b).unwrap();
        assert_eq!(pin, (50.0, 150.0));
        assert_eq!(hole.len(), 6, "{hole:?}");
        assert!(hole.iter().all(|p| p.1 <= 150.0 + 1e-6));
        let low = all.iter().map(|p| p.1).fold(0.0, f64::max);
        assert!((low - 180.0).abs() < 0.5, "half of 60 past the line: {low}");
        // The outline does not cross itself: its area is head and half disc.
        let n = all.len();
        let area = (0..n).map(|i| {
            let (p, q) = (all[i], all[(i + 1) % n]);
            p.0 * q.1 - q.0 * p.1
        });
        let area = area.sum::<f64>().abs() / 2.0;
        let want = 9000.0 + (100.0 + 60.0) / 2.0 * 60.0 + std::f64::consts::PI * 450.0;
        assert!((area - want).abs() < 60.0, "{area} {want}");
    }
    assert!(with_joint(&pts, (0.0, 500.0), (10.0, 500.0)).is_none());
}

#[test]
fn the_hole_of_a_joint_goes_into_cut_json_until_the_outline_changes() {
    let mut p = Parts::from_cut(&json!({"parts": [
        {"name": "body", "polygon": "rest", "z": 0},
        {"name": "head", "parent": "body", "pin": [1, 1], "z": 1,
         "polygon": [[0, 0], [9, 0], [9, 9]]}
    ]}));
    p.list[1].hole = Some(vec![(0.0, 0.0), (9.0, 0.0), (9.0, 5.0)]);
    assert_eq!(p.to_json()[1]["hole"], json!([[0, 0], [9, 0], [9, 5]]));
    p.list[1].hole = None;
    p.list[1].outline = Outline::Points(vec![(0.0, 0.0), (9.0, 0.0), (8.0, 9.0)]);
    assert!(p.to_json()[1].get("hole").is_none());
}

/// A joint of the Joint tool is repaired one time, and Z takes it back.
#[test]
fn the_joints_are_repaired_one_time() {
    let mut p = Parts::from_cut(&json!({"parts": [
        {"name": "box", "polygon": "rest", "z": 0},
        {"name": "head", "parent": "box", "pin": [1, 1], "z": 1, "polygon": [[0, 0], [9, 0], [9, 9]]}
    ]}));
    let square = [(270.0, 90.0), (490.0, 90.0), (490.0, 330.0), (270.0, 330.0)];
    let (all, hole, _) = with_joint(&square, (270.0, 300.0), (490.0, 300.0)).unwrap();
    p.list[1].outline = Outline::Points(all);
    p.list[1].hole = Some(hole);
    let before = p.list.clone();
    let mut mask = crate::cut::pil::Img::new(700, 700, 1);
    for y in 100..600 {
        for x in 200..500 {
            let head = (280..420).contains(&x);
            let scrap = (460..480).contains(&x) && y < 140;
            if y >= 300 || head || scrap {
                mask.data[y * 700 + x] = 255;
            }
        }
    }
    assert_eq!(p.repair(&mask), 1);
    assert_ne!(p.list, before);
    assert_eq!(p.repair(&mask), 0, "one time");
    p.undo();
    assert_eq!(p.list, before);
    // Also after the figure is opened again.
    let mut again = Parts::from_cut(&json!({"parts": p.to_json()}));
    assert_eq!(again.repair(&mask), 1);
}
