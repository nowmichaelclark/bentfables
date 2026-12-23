//! Window tests of Camera mode (B-042).

use super::*;

/// Five seconds with the ground and the man of `scenes/`, and no camera.
fn scene() -> Value {
    json!({
        "format": "bentfables-scene 1",
        "length": 5.0,
        "drawn_fps": 30,
        "seed": 1,
        "paper": {"grey": 0.92, "grain": 0.05},
        "cast": [
            {"name": "ground", "rig": "ground.rig.json", "at": [0, 1870], "z": 0},
            {"name": "man", "rig": "shapes.rig.json", "at": [1300, 1290], "z": 1}
        ],
        "keys": [{"t": 2.0, "who": "man", "move": [40, 0], "ease": "linear"}]
    })
}

/// Opens `scene`, pauses it, goes to the start and to Camera mode.
fn camera_mode(scene: &TestScene) -> Harness<'static, App> {
    let mut h = scene.window();
    open(&mut h, scene);
    press(&mut h, egui::Key::Space);
    press(&mut h, egui::Key::Home);
    // The name of the first row of the timeline opens Camera mode.
    camera_row(&h).click();
    frames(&mut h);
    shown(&h, "The yellow frame is what the viewer sees");
    h
}

/// The button "Camera" of the timeline.
fn camera_row<'h>(h: &'h Harness<'_, App>) -> egui_kittest::Node<'h> {
    h.query_all_by_label("Camera")
        .find(|n| n.accesskit_node().role() == egui::accesskit::Role::Button)
        .expect("the row of the camera")
}

/// The frame in window points: left, top, right and bottom.
fn frame(h: &Harness<'_, App>) -> [f32; 4] {
    let app = h.state();
    let s = app.session.as_ref().unwrap();
    let r = app.view.picture_rect();
    let [x, y, w, hh] = s.camera_frame().expect("a frame");
    let k = r.width() / s.w as f32;
    let (l, t) = (r.left() + x * k, r.top() + y * k);
    [l, t, l + w * k, t + hh * k]
}

fn middle(f: [f32; 4]) -> [f32; 2] {
    [(f[0] + f[2]) / 2.0, (f[1] + f[3]) / 2.0]
}

/// Drags the frame and a corner, and reads the saved scene.
#[test]
fn a_drag_of_the_frame_sets_the_camera_at_the_time_on_the_screen() {
    let file = TestScene::new("camera-drag", &scene());
    let mut h = camera_mode(&file);
    let f = frame(&h);

    // The bottom right corner, to the middle: twice as close.
    drag(&mut h, [f[2], f[3]], middle(f));
    shown(&h, "camera mark at 0.00 s, zoom 2.0");
    let g = frame(&h);
    assert!(
        (g[0] - f[0]).abs() < 2.0,
        "the other corner stays: {f:?} {g:?}"
    );

    // A click on the ruler goes to 2 s. A drag inside moves the frame.
    let ruler = h.get_by_label("The time: click to go there").rect();
    let x0 = ruler.left() + 196.0;
    let x = x0 + (ruler.right() - 10.0 - x0) * 0.4;
    drag(&mut h, [x, ruler.center().y], [x, ruler.center().y]);
    shown(&h, "2.00 / 5.0 s");
    let m = middle(frame(&h));
    drag(&mut h, m, [m[0] + 60.0, m[1] + 20.0]);
    let n = middle(frame(&h));
    assert!((n[0] - m[0] - 60.0).abs() < 3.0, "{m:?} {n:?}");
    assert!((n[1] - m[1] - 20.0).abs() < 3.0, "{m:?} {n:?}");

    press(&mut h, egui::Key::S);
    let saved = file.saved();
    let cam = saved["camera"].as_array().unwrap();
    assert_eq!(cam.len(), 2, "{cam:#?}");
    assert_eq!((&cam[0]["t"], &cam[1]["t"]), (&json!(0.0), &json!(2.0)));
    let zoom = cam[0]["zoom"].as_f64().unwrap();
    assert!((zoom - 2.0).abs() < 0.03, "{zoom}");
    assert_eq!(cam[0]["zoom"], cam[1]["zoom"], "a move keeps the zoom");
    assert_eq!(saved["keys"], scene()["keys"], "the other keys stay");

    // One Z for each drag.
    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert!(file.saved().get("camera").is_none());
}

/// The marks on the timeline: a click goes there, a drag moves one, the
/// panel makes a cut, Delete takes one away, and Z brings it back.
#[test]
fn the_camera_marks_on_the_timeline_move_and_go_away() {
    let mut s = scene();
    s["camera"] = json!([
        {"t": 1.0, "at": [1000.0, 900.0], "ease": "inout"},
        {"t": 1.0, "zoom": 1.5, "ease": "linear"},
        {"t": 3.0, "zoom": 1.0, "ease": "inout"}
    ]);
    let file = TestScene::new("camera-marks", &s);
    let mut h = scene_paused(&file);
    let one = "camera mark at 1.00 s";
    // A click on a mark goes to Camera mode too.
    h.get_by_label(one).click();
    frames(&mut h);
    shown(&h, "Camera mark at 1.00 s");
    let a = key_at(&h, one);
    let b = key_at(&h, "camera mark at 3.00 s");
    drag(&mut h, a, [(a[0] + b[0]) / 2.0, a[1]]);
    h.get_by_label("camera mark at 2.00 s");
    press(&mut h, egui::Key::S);
    let cam = file.saved()["camera"].clone();
    // Both values of the mark went, each with its own ease.
    assert_eq!(
        cam[0],
        json!({"t": 2.0, "at": [1000.0, 900.0], "ease": "inout"})
    );
    assert_eq!(cam[1], json!({"t": 2.0, "zoom": 1.5, "ease": "linear"}));

    h.get_by_label("camera mark at 2.00 s").click();
    frames(&mut h);
    h.get_by_label("cut").click();
    frames(&mut h);
    press(&mut h, egui::Key::S);
    assert_eq!(file.saved()["camera"][1]["ease"], "step");

    press(&mut h, egui::Key::Delete);
    assert!(h.query_by_label("camera mark at 2.00 s").is_none());
    press(&mut h, egui::Key::Z);
    h.get_by_label("camera mark at 2.00 s");
}

fn scene_paused(file: &TestScene) -> Harness<'static, App> {
    let mut h = file.window();
    open(&mut h, file);
    press(&mut h, egui::Key::Space);
    shown(&h, "paused");
    h
}

/// A click on the ground picks it, and "far" sets its depth. While the
/// scene plays, the picture is what the viewer sees.
#[test]
fn a_click_picks_a_thing_and_far_sets_its_depth() {
    let file = TestScene::new("camera-depth", &scene());
    let mut h = camera_mode(&file);
    let f = frame(&h);
    // The ground is from 1870 to 1930 of the 2160 pixels of the stage.
    let p = [middle(f)[0], f[1] + (f[3] - f[1]) * 1900.0 / 2160.0];
    drag(&mut h, p, p);
    shown(&h, "picked ground");
    h.get_by_label("far").click();
    frames(&mut h);
    press(&mut h, egui::Key::S);
    let saved = file.saved();
    assert_eq!(saved["cast"][0]["depth"], 0.35);
    assert!(saved.get("camera").is_none(), "a click sets no mark");
    press(&mut h, egui::Key::Z);
    press(&mut h, egui::Key::S);
    assert!(file.saved()["cast"][0].get("depth").is_none());

    press(&mut h, egui::Key::Space);
    shown(&h, "This is what the viewer sees.");
    assert!(h.state().session.as_ref().unwrap().camera_frame().is_none());
}
