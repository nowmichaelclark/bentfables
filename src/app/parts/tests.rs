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
