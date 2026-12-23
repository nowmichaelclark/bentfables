//! A window test of the Tidy window (B-050).

use super::*;

/// A cut figure that no scene uses goes away after two clicks, and comes
/// back with one. A figure without its tick stays.
#[test]
fn a_spare_figure_goes_away_after_a_yes_and_comes_back() {
    let file = TestScene::new("tidy", &kurd_scene());
    let root = file.root();
    let shots = root.join("scenes/shots");
    std::fs::create_dir_all(&shots).unwrap();
    let rig = r#"{"format": "bentfables-rig 1", "name": "x", "parts": []}"#;
    for n in ["old-hat", "old-boot"] {
        std::fs::write(shots.join(format!("{n}.rig.json")), rig).unwrap();
    }
    let repo = Path::new(env!("CARGO_MANIFEST_DIR"));
    let notices = "THIRD-PARTY-NOTICES.md";
    std::fs::copy(repo.join(notices), root.join(notices)).unwrap();
    let mut h = file.window();
    open(&mut h, &file);
    h.get_by_label("Scene").click();
    frames(&mut h);
    h.get_by_label("Tidy ...").click();
    frames(&mut h);
    shown(&h, "2 cut figures are in no scene");
    shown(&h, "Each figure has its source and its licence.");
    h.get_by_label_contains("old-boot").click();
    frames(&mut h);
    h.get_by_label("Take away ...").click();
    frames(&mut h);
    assert!(shots.join("old-hat.rig.json").exists());
    h.get_by_label("Yes, take them away").click();
    frames(&mut h);
    shown(&h, "1 files went away.");
    assert!(!shots.join("old-hat.rig.json").exists());
    assert!(shots.join("old-boot.rig.json").exists());
    h.get_by_label("Put them back").click();
    frames(&mut h);
    shown(&h, "1 files are back.");
    assert!(shots.join("old-hat.rig.json").exists());
}
