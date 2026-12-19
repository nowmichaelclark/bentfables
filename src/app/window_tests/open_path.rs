//! Window test of Scene > Open with a pasted path (D33): a scene outside
//! `scenes/` opens from the box under the list.

use super::*;

#[test]
fn a_scene_outside_scenes_opens_from_a_pasted_path() {
    let scene = TestScene::new("paste", &kurd_scene());
    // A copy beside `scenes/`, in a folder of its own: the menu does not
    // list it. Its rig paths start with ../, so they still find assets/.
    let other = scene.root().join("elsewhere");
    std::fs::create_dir_all(&other).unwrap();
    let far = other.join("far away.scene.json");
    std::fs::copy(&scene.0, &far).unwrap();

    let mut h = scene.window();
    h.get_by_label("Scene").click();
    frames(&mut h);
    h.get_by_label("Open").hover();
    frames(&mut h);
    assert!(
        h.query_by_label("far away").is_none(),
        "the menu lists only scenes/"
    );
    let input = h.get_by_role(egui::accesskit::Role::TextInput);
    input.focus();
    input.type_text(&format!("'{}'", far.display()));
    frames(&mut h);
    h.get_by_label("Open this path").click();
    frames(&mut h);
    shown(&h, "playing");
    let open = h.state().session.as_ref().map(|s| s.scene.clone());
    assert_eq!(open, Some(far));
}
