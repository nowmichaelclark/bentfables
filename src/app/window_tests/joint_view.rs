//! Window tests of the joint view (B-037, D23).

use super::*;

/// Presses Tab until the joint panel picks `part`.
fn pick(h: &mut Harness<'_, App>, part: &str) {
    for _ in 0..8 {
        if h.query_all_by_label_contains(&format!("{part} ("))
            .next()
            .is_some()
        {
            return;
        }
        press(h, egui::Key::Tab);
    }
    shown(h, &format!("{part} ("));
}

/// The picture of the stage, as the app shows it now.
fn stage_picture(h: &Harness<'_, App>) -> Vec<u32> {
    h.state().session.as_ref().unwrap().buf.clone()
}

/// The turn under the dial of the joint view: "turn now 12.5°".
fn dial_turn(h: &Harness<'_, App>) -> String {
    let t = shown(h, "turn now ");
    t.trim_start_matches("turn now ").to_string()
}

/// B-037 (D23): a drag in the joint view turns the picked part as a drag
/// on the stage does. The stage shows the same pose, the limit of the
/// arm stops it, and Z undoes it.
#[test]
fn a_drag_in_the_joint_view_turns_the_part_on_the_stage() {
    let scene = TestScene::new("b037-drag", &kurd_scene());
    let mut h = scene.window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");
    pick(&mut h, "larm");
    assert_eq!(dial_turn(&h), "0.0°");
    let before = stage_picture(&h);

    let c = h
        .get_by_label(crate::app::joint::JOINT_VIEW_LABEL)
        .rect()
        .center();
    drag(&mut h, [c.x, c.y], [c.x, c.y + 30.0]);
    shown(&h, "paused, pose not keyed");
    let turn = dial_turn(&h);
    assert_ne!(
        turn, "0.0°",
        "the drag in the joint view did not turn the arm"
    );
    // The stage shows the same pose: its picture changed, and its status
    // line has the turn of the dial.
    assert_ne!(before, stage_picture(&h), "the stage did not change");
    let status = shown(&h, "°, limit");
    assert!(
        status.starts_with("larm (") && status.contains(&format!(") {turn}, limit")),
        "{status} (dial {turn})"
    );

    // A long drag: the limit of the arm stops it, as on the stage.
    drag(&mut h, [c.x, c.y], [c.x, c.y + 400.0]);
    shown(&h, "STOPPED at ");

    // K keys the pose; Z undoes the key.
    press(&mut h, egui::Key::K);
    shown(&h, "turn key of larm");
    press(&mut h, egui::Key::S);
    h.get_by_label("saved");
    assert_eq!(saved_key_count(&scene), 1, "{:#}", scene.saved()["keys"]);
    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert_eq!(saved_key_count(&scene), 0, "{:#}", scene.saved()["keys"]);
}

/// B-037 (D23): a click on a child part in the joint view picks it.
#[test]
fn a_click_in_the_joint_view_picks_a_child_part() {
    let scene = TestScene::new("b037-click", &kurd_scene());
    let mut h = scene.window();
    open(&mut h, &scene);
    press(&mut h, egui::Key::Space);
    pick(&mut h, "body");
    let rect = h.get_by_label(crate::app::joint::JOINT_VIEW_LABEL).rect();
    // A point of the joint view on the arm. The session says which part
    // is under each point; the click itself goes through the window.
    let k = {
        let s = h.state().session.as_ref().unwrap();
        let w = s.closeup_size().expect("the joint view shows") as f32;
        rect.width() / w
    };
    let mut on_arm = None;
    'find: for i in 1..40 {
        for j in 1..40 {
            let p = rect.min + egui::vec2(i as f32, j as f32) * rect.width() / 40.0;
            let at = (p - rect.min) / k;
            let s = h.state().session.as_ref().unwrap();
            if s.part_in_closeup(at.x, at.y).as_deref() == Some("larm") {
                on_arm = Some(p);
                break 'find;
            }
        }
    }
    let p = on_arm.expect("the arm shows in the joint view of the body");
    h.hover_at(p);
    frames(&mut h);
    h.drag_at(p);
    frames(&mut h);
    h.drop_at(p);
    frames(&mut h);
    shown(&h, "larm (");
    shown(&h, "picked larm in the joint view");
}
