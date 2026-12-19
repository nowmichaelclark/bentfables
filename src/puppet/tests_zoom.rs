//! The tests of the sharp zoom (D30): the session draws the stage again
//! at the zoom, and the mouse and the marks follow it.

use super::*;
use crate::stage::Zoom;

fn repo(rel: &str) -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join(rel)
}

fn step(s: &mut Session, acts: &[Act], down: bool, x: f32, y: f32) {
    let input = Input {
        acts: acts.to_vec(),
        mouse_down: down,
        mouse_x: x,
        mouse_y: y,
        ..Default::default()
    };
    s.step(0.02, &input).unwrap();
}

const TWICE: Zoom = Zoom {
    zoom: 2.0,
    at: [0.25, 0.25],
};

#[test]
fn a_zoomed_stage_is_the_middle_of_a_bigger_picture() {
    // Drawn at 2x, the 320-wide picture holds the same pixels as the
    // middle of a 640-wide picture: no picture is enlarged.
    let path = repo("scenes/shapes.scene.json");
    let mut stage = Stage::load(&path).unwrap();
    let mut big = Pixmap::new(640, 480).unwrap();
    stage.draw(0.5, &mut big);
    stage.view = TWICE;
    let mut small = Pixmap::new(320, 240).unwrap();
    stage.draw(0.5, &mut small);
    let mut differ = 0;
    for y in 0..240 {
        for x in 0..320 {
            let a = small.pixel(x, y).unwrap();
            let b = big.pixel(x + 160, y + 120).unwrap();
            if a != b {
                differ += 1;
            }
        }
    }
    assert!(differ < 320 * 240 / 200, "{differ} pixels differ");
    // With all of the stage shown, the picture is the plain one again.
    stage.view = Zoom::default();
    let mut again = Pixmap::new(640, 480).unwrap();
    stage.draw(0.5, &mut again);
    assert_eq!(again.data(), big.data());
}

#[test]
fn the_session_keeps_the_big_picture_levels() {
    assert_eq!(sharp_width(320), STAGE_W as u32);
    assert_eq!(sharp_width(4000), 4000);
}

#[test]
fn a_cast_drag_at_a_zoom_moves_less_on_the_stage() {
    let path = repo(&format!(
        "scenes/test-zoom-{}.scene.json",
        std::process::id()
    ));
    std::fs::copy(repo("scenes/shapes.scene.json"), &path).unwrap();
    let mut s = Session::open(&path, 320).unwrap();
    s.set_place(true);
    step(&mut s, &[Act::PlayPause], false, 0.0, 0.0);
    let mi = s.stage.member(s.picked.as_deref().unwrap()).unwrap();
    let before = s.stage.pin_at(mi, 0, s.t, 320);
    s.set_view(TWICE);
    step(&mut s, &[], false, 0.0, 0.0);
    // The pin is twice as far from the corner of the zoom.
    let zoomed = s.stage.pin_at(mi, 0, s.t, 320);
    assert!(
        (zoomed.0 - (before.0 * 2.0 - 160.0)).abs() < 0.01,
        "{zoomed:?}"
    );
    assert!(
        (zoomed.1 - (before.1 * 2.0 - 120.0)).abs() < 0.01,
        "{zoomed:?}"
    );
    // 32 picture pixels at 2x are 144 stage pixels, not 288.
    let at = s.stage.cast[mi].at;
    let (x, y) = zoomed;
    step(&mut s, &[], true, x, y);
    step(&mut s, &[], true, x + 32.0, y);
    step(&mut s, &[], false, x + 32.0, y);
    let now = s.stage.cast[mi].at;
    std::fs::remove_file(&path).unwrap();
    assert_eq!(now, [at[0] + 144.0, at[1]]);
}
