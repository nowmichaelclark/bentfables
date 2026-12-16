//! The tests of prop picking (D26): Tab picks the parts of the puppets,
//! P picks the props (the one-part figures, such as leaves).

use super::*;

fn repo(rel: &str) -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join(rel)
}

fn press(act: Act) -> Input {
    Input {
        acts: vec![act],
        ..Default::default()
    }
}

/// A copy of the shapes scene with two more leaves (one-part figures)
/// beside its ground, a background behind them, and a session on it.
fn leafy_session(tag: &str) -> (PathBuf, Session) {
    let path = repo(&format!(
        "scenes/test-props-{tag}-{}.scene.json",
        std::process::id()
    ));
    let src = std::fs::read_to_string(repo("scenes/shapes.scene.json")).unwrap();
    let mut scene: Value = serde_json::from_str(&src).unwrap();
    let cast = scene["cast"].as_array_mut().unwrap();
    let ground = cast.iter().find(|m| m["name"] == "ground").unwrap().clone();
    for name in ["leaf1", "leaf2"] {
        let mut leaf = ground.clone();
        leaf["name"] = json!(name);
        cast.push(leaf);
    }
    let mut bg = ground.clone();
    bg["name"] = json!("bg");
    bg["z"] = json!(-1);
    cast.push(bg);
    std::fs::write(&path, serde_json::to_string_pretty(&scene).unwrap()).unwrap();
    let s = Session::open(&path, 160).unwrap();
    (path, s)
}

#[test]
fn cycle_goes_round_and_starts_at_an_end() {
    assert_eq!(cycle(&[2, 5, 7], Some(5), true), Some(7));
    assert_eq!(cycle(&[2, 5, 7], Some(7), true), Some(2));
    assert_eq!(cycle(&[2, 5, 7], Some(2), false), Some(7));
    assert_eq!(cycle(&[2, 5, 7], Some(0), true), Some(2));
    assert_eq!(cycle(&[2, 5, 7], None, false), Some(7));
    assert_eq!(cycle(&[], Some(1), true), None);
}

#[test]
fn tab_skips_the_props_and_p_picks_them() {
    let (path, mut s) = leafy_session("tab");
    let props: Vec<&str> = s
        .joints
        .iter()
        .filter(|j| j.prop)
        .map(|j| j.who.as_str())
        .collect();
    // The background is not a prop.
    assert_eq!(props, ["ground", "leaf1", "leaf2"]);
    assert!(s.joints.iter().all(|j| j.who != "bg"));
    assert!(!s.joints[s.ji].prop, "the first pick is a puppet part");
    let puppet_parts = s.joints.iter().filter(|j| !j.prop).count();
    // Tab goes round the parts of the man and never stops on a prop.
    for _ in 0..puppet_parts + 2 {
        s.step(0.0, &press(Act::NextJoint)).unwrap();
        assert_eq!(s.joints[s.ji].who, "man");
    }
    // P picks the props in scene order, round and round.
    let mut seen = Vec::new();
    for _ in 0..4 {
        s.step(0.0, &press(Act::NextProp)).unwrap();
        assert!(s.joints[s.ji].prop);
        seen.push(s.joints[s.ji].who.clone());
    }
    assert_eq!(seen, ["ground", "leaf1", "leaf2", "ground"]);
    s.step(0.0, &press(Act::LastProp)).unwrap();
    assert_eq!(s.joints[s.ji].who, "leaf2");
    assert!(s.note.contains("leaf2"), "{}", s.note);
    // Tab from a prop goes back to the puppet.
    s.step(0.0, &press(Act::NextJoint)).unwrap();
    assert_eq!(s.joints[s.ji].who, "man");
    // The timeline rows are the puppet's parts only.
    assert!(s.parts().iter().all(|(who, _)| who == "man"));
    std::fs::remove_file(&path).unwrap();
}

#[test]
fn a_picked_prop_can_be_keyed() {
    let (path, mut s) = leafy_session("key");
    if s.playing() {
        s.step(0.0, &press(Act::PlayPause)).unwrap();
    }
    s.step(0.0, &press(Act::NextProp)).unwrap();
    s.step(0.0, &press(Act::NextProp)).unwrap();
    assert_eq!(s.joints[s.ji].who, "leaf1");
    s.set_channel(Channel::Turn, false);
    s.set_value([12.0, 0.0]);
    s.step(0.0, &press(Act::SetKey)).unwrap();
    let keys = s.doc.keys_json();
    std::fs::remove_file(&path).unwrap();
    assert!(
        keys.iter()
            .any(|k| k["who"] == "leaf1" && k["turn"] == json!(12.0)),
        "no key of leaf1 in {keys:?}"
    );
}

#[test]
fn cast_mode_tab_picks_puppets_and_p_picks_props() {
    let (path, mut s) = leafy_session("cast");
    s.set_place(true);
    let mut tabbed = Vec::new();
    for _ in 0..3 {
        s.step(0.0, &press(Act::NextJoint)).unwrap();
        tabbed.push(s.picked.clone().unwrap());
    }
    assert_eq!(tabbed, ["man", "man", "man"]);
    let mut propped = Vec::new();
    for _ in 0..3 {
        s.step(0.0, &press(Act::NextProp)).unwrap();
        propped.push(s.picked.clone().unwrap());
    }
    std::fs::remove_file(&path).unwrap();
    assert_eq!(propped, ["ground", "leaf1", "leaf2"]);
}
