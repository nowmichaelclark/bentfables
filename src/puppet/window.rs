//! `bent puppet`: the minifb window, its keys, and the bench.

use super::*;

/// The acts of the keys pressed in a minifb window, the same keys as in
/// `HELP`.
pub(super) fn keys_of_window(window: &Window) -> Input {
    let mut acts = Vec::new();
    let once = |k| window.is_key_pressed(k, KeyRepeat::No);
    let again = |k| window.is_key_pressed(k, KeyRepeat::Yes);
    let shift = window.is_key_down(K::LeftShift) || window.is_key_down(K::RightShift);
    for (pressed, act) in [
        (once(K::Space), Act::PlayPause),
        (once(K::Home), Act::Start),
        (again(K::Left), Act::Back),
        (again(K::Right), Act::On),
        (once(K::Tab) && !shift, Act::NextJoint),
        (once(K::Tab) && shift, Act::LastJoint),
        (once(K::P) && !shift, Act::NextProp),
        (once(K::P) && shift, Act::LastProp),
        (once(K::H), Act::Light),
        (again(K::LeftBracket), Act::LastKey),
        (again(K::RightBracket), Act::NextKey),
        (once(K::Z), Act::Undo),
        (once(K::S), Act::Save),
        (once(K::Escape), Act::Quit),
        (once(K::K), Act::SetKey),
        (once(K::X) || once(K::Delete), Act::DeleteKey),
        (once(K::L) && !shift, Act::Lock),
        (once(K::L) && shift, Act::NoLimit),
        (once(K::N), Act::Near),
        (once(K::C), Act::NextChannel),
        (once(K::W), Act::Whole),
        (once(K::A), Act::AutoKey),
    ] {
        if pressed {
            acts.push(act);
        }
    }
    Input {
        acts,
        up: window.is_key_down(K::Up),
        down: window.is_key_down(K::Down),
        mouse_down: window.get_mouse_down(MouseButton::Left),
        mouse_x: window
            .get_mouse_pos(MouseMode::Clamp)
            .map_or(0.0, |(x, _)| x),
        mouse_y: window
            .get_mouse_pos(MouseMode::Clamp)
            .map_or(0.0, |(_, y)| y),
        in_joint_view: false,
    }
}

pub fn run(opts: &Opts) -> Result<(), String> {
    let mut s = Session::open(&opts.scene, opts.width)?;
    if opts.bench {
        return bench(&s.stage, &s.layers, &s.grain, &mut s.pix);
    }
    if !s.has_joints() {
        return Err("the scene has no joints to move".into());
    }
    let (w, h) = (s.w as usize, s.h as usize);
    let mut window = Window::new("bent puppet", w, h, WindowOptions::default())
        .map_err(|e| format!("cannot open the window: {e}"))?;
    window.set_target_fps(120);
    eprintln!("{HELP}");
    let mut last = Instant::now();
    let mut log_at = Instant::now();
    let mut title_at = Instant::now() - Duration::from_secs(1);
    while window.is_open() {
        let now = Instant::now();
        let dt = (now - last).as_secs_f32();
        last = now;
        let input = keys_of_window(&window);
        if s.step(dt, &input)?.quit {
            break;
        }
        window
            .update_with_buffer(&s.buf, w, h)
            .map_err(|e| e.to_string())?;
        if log_at.elapsed() >= Duration::from_secs(10) {
            log_at = Instant::now();
            eprintln!(
                "bent: the window draws {:.0} pictures each second",
                s.rate()
            );
        }
        if title_at.elapsed() >= Duration::from_millis(250) {
            title_at = Instant::now();
            window.set_title(&s.status());
        }
    }
    if s.unsaved() > 0 {
        eprintln!("bent: quit without saving the last changes");
    }
    Ok(())
}

/// Draws 3 seconds of drawings without a window and prints the speed.
/// It also checks that the layers draw what the renderer draws.
pub(super) fn bench(
    stage: &Stage,
    layers: &[Layer],
    grain: &Grain,
    pix: &mut Pixmap,
) -> Result<(), String> {
    let n = (3.0 * stage.drawn_fps as f32) as u32;
    let start = Instant::now();
    for d in 0..n {
        draw_layers(stage, layers, d as f32 / stage.drawn_fps as f32, pix);
        grain.apply(pix);
    }
    let s = start.elapsed().as_secs_f32();
    let mut full = Pixmap::new(pix.width(), pix.height()).expect("non-zero size");
    let t = (n - 1) as f32 / stage.drawn_fps as f32;
    stage.draw(t, &mut full);
    draw_layers(stage, layers, t, pix);
    let most = full
        .data()
        .iter()
        .zip(pix.data())
        .map(|(a, b)| a.abs_diff(*b))
        .max()
        .unwrap_or(0);
    eprintln!(
        "bent: {} layers; the largest difference from the renderer is {most} of 255",
        layers.len()
    );
    eprintln!(
        "bent: {n} drawings at {} x {} in {s:.2} s: {:.1} drawings each second ({:.0} for 1:1 time; the stage is {STAGE_W} wide)",
        pix.width(),
        pix.height(),
        n as f32 / s,
        stage.drawn_fps
    );
    Ok(())
}
