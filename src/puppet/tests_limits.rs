//! The tests of D34: Shift+L takes a limit away, and Z undoes each change
//! of a limit.

use super::*;

fn repo(rel: &str) -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join(rel)
}

fn press(s: &mut Session, act: Act) {
    let input = Input {
        acts: vec![act],
        ..Default::default()
    };
    s.step(0.02, &input).unwrap();
}

#[test]
fn shift_l_takes_the_limit_away_and_z_undoes_limit_changes() {
    let mut s = Session::open(&repo("scenes/skunk.scene.json"), 320).unwrap();
    press(&mut s, Act::PlayPause);
    let ji = s.ji;
    let first = s.limits[ji].expect("the jaw has a limit");
    // L unlocks; Z locks it again.
    press(&mut s, Act::Lock);
    assert!(!s.limits[ji].unwrap().locked);
    press(&mut s, Act::Undo);
    assert_eq!(s.limits[ji], Some(first));
    assert!(s.note.contains("with the limit"), "{}", s.note);
    // Shift+L takes it away; the joint turns freely.
    press(&mut s, Act::NoLimit);
    assert_eq!(s.limits[ji], None);
    assert!(s.note.contains("no limit now"), "{}", s.note);
    press(&mut s, Act::NoLimit);
    assert!(s.note.contains("has no limit"), "{}", s.note);
    // Z puts it back.
    press(&mut s, Act::Undo);
    assert_eq!(s.limits[ji], Some(first));
    press(&mut s, Act::Undo);
    assert_eq!(s.note, "nothing to undo");
}

#[test]
fn a_rig_without_its_limit_has_no_limit_fields() {
    let mut rig = json!({"parts": [
        {"name": "tail", "limit": [-30, 30], "limit_unlocked": true},
        {"name": "leg", "limit": [-10, 10]}
    ]});
    set_rig_limits(&mut rig, &[("tail".into(), None)]);
    assert_eq!(rig["parts"][0], json!({"name": "tail"}));
    assert_eq!(rig["parts"][1]["limit"], json!([-10, 10]));
    let row = log_row(
        "2026-12-19",
        "skunk",
        "tail",
        Some(Limit {
            lo: -30.0,
            hi: 30.0,
            locked: true,
        }),
        None,
    );
    assert_eq!(row, "| 2026-12-19 | skunk | tail | -30 to 30 | none |\n");
}
