//! `bent`: renders a Bent Fables scene to an MP4 and a contact sheet.
//! `bent` alone opens the app (B-016).
//! The formats are in `plan/format.md`, the output in `plan/tech.md`.

mod anim;
mod app;
mod backdrop;
mod commons;
mod cut;
mod format;
mod grain;
mod puppet;
mod scene_cmd;
mod stage;

use std::io::Write;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use tiny_skia::Pixmap;

const USAGE: &str = "\
usage: bent                          open the app (the same as bent app)
       bent app [scene.scene.json]
       bent <scene.scene.json> [--out FILE.mp4] [--master] [--sheet FILE.png]
       bent puppet <scene.scene.json> [--width PIXELS] [--bench]
       bent cut mask|parts|sheet|props|bigger <figure>   (bent cut --help)
       bent backdrop <picture> --name NAME --crop ...   (bent backdrop --help)
       bent scene show|check|key|cast <scene> ...   (bent scene --help)
       bent commons <link> [--no-download]   (bent commons --help)

  --out FILE     write the MP4 (the draft, 960 x 720, unless --master)
  --master       write the 4K master (2880 x 2160, CRF 10, preset slow)
  --sheet FILE   write a contact sheet: 12 frames, 1280 x 720
At least one of --out and --sheet.

  puppet         play the scene in a window and move a joint like a puppet;
                 S saves the takes into the scene file as keys
  --width N      the width of the window (default 640)
  --bench        draw 3 seconds without a window and print the speed";

struct Args {
    scene: PathBuf,
    out: Option<PathBuf>,
    master: bool,
    sheet: Option<PathBuf>,
}

fn parse_args() -> Result<Args, String> {
    let mut it = std::env::args().skip(1);
    let mut scene = None;
    let (mut out, mut master, mut sheet) = (None, false, None);
    while let Some(a) = it.next() {
        match a.as_str() {
            "--out" => out = Some(PathBuf::from(it.next().ok_or("--out needs a file")?)),
            "--sheet" => sheet = Some(PathBuf::from(it.next().ok_or("--sheet needs a file")?)),
            "--master" => master = true,
            "-h" | "--help" => return Err(String::new()),
            s if s.starts_with('-') => return Err(format!("unknown option {s}")),
            s => {
                if scene.replace(PathBuf::from(s)).is_some() {
                    return Err("give one scene".into());
                }
            }
        }
    }
    let scene = scene.ok_or("give a scene file")?;
    if out.is_none() && sheet.is_none() {
        return Err("give --out or --sheet".into());
    }
    Ok(Args {
        scene,
        out,
        master,
        sheet,
    })
}

fn puppet_args(mut it: impl Iterator<Item = String>) -> Result<puppet::Opts, String> {
    let (mut scene, mut width, mut bench) = (None, 640, false);
    while let Some(a) = it.next() {
        match a.as_str() {
            "--width" => {
                width = it
                    .next()
                    .and_then(|v| v.parse().ok())
                    .ok_or("--width needs a number")?
            }
            "--bench" => bench = true,
            "-h" | "--help" => return Err(String::new()),
            s if s.starts_with('-') => return Err(format!("unknown option {s}")),
            s => {
                if scene.replace(PathBuf::from(s)).is_some() {
                    return Err("give one scene".into());
                }
            }
        }
    }
    Ok(puppet::Opts {
        scene: scene.ok_or("give a scene file")?,
        width,
        bench,
    })
}

fn main() {
    let first = std::env::args().nth(1);
    if first.is_none() || first.as_deref() == Some("app") {
        let rest: Vec<String> = std::env::args().skip(2).collect();
        if rest.len() > 1 || rest.first().is_some_and(|a| a.starts_with('-')) {
            eprintln!("{USAGE}");
            std::process::exit(2);
        }
        if let Err(e) = app::run(rest.first().map(PathBuf::from)) {
            eprintln!("bent: {e}");
            std::process::exit(1);
        }
        return;
    }
    if first.as_deref() == Some("cut") {
        if let Err(e) = cut::main(std::env::args().skip(2).collect()) {
            if !e.is_empty() {
                eprintln!("bent cut: {e}");
            }
            eprintln!("{}", cut::USAGE);
            std::process::exit(if e.is_empty() { 2 } else { 1 });
        }
        return;
    }
    if first.as_deref() == Some("backdrop") {
        if let Err(e) = backdrop::main(std::env::args().skip(2).collect()) {
            if !e.is_empty() {
                eprintln!("bent backdrop: {e}");
            }
            eprintln!("{}", backdrop::USAGE);
            std::process::exit(if e.is_empty() { 2 } else { 1 });
        }
        return;
    }
    if first.as_deref() == Some("commons") {
        if let Err(e) = commons::main(std::env::args().skip(2).collect()) {
            if !e.is_empty() {
                eprintln!("bent commons: {e}");
            }
            eprintln!("{}", commons::USAGE);
            std::process::exit(if e.is_empty() { 2 } else { 1 });
        }
        return;
    }
    if first.as_deref() == Some("scene") {
        if let Err(e) = scene_cmd::main(std::env::args().skip(2).collect()) {
            if !e.is_empty() {
                eprintln!("bent scene: {e}");
                std::process::exit(1);
            }
            eprintln!("{}", scene_cmd::USAGE);
            std::process::exit(2);
        }
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("puppet") {
        let opts = match puppet_args(std::env::args().skip(2)) {
            Ok(o) => o,
            Err(e) => {
                if !e.is_empty() {
                    eprintln!("bent: {e}");
                }
                eprintln!("{USAGE}\n\n{}", puppet::HELP);
                std::process::exit(2);
            }
        };
        if let Err(e) = puppet::run(&opts) {
            eprintln!("bent: {e}");
            std::process::exit(1);
        }
        return;
    }
    let args = match parse_args() {
        Ok(a) => a,
        Err(e) => {
            if !e.is_empty() {
                eprintln!("bent: {e}");
            }
            eprintln!("{USAGE}");
            std::process::exit(2);
        }
    };
    if let Err(e) = run(&args) {
        eprintln!("bent: {e}");
        std::process::exit(1);
    }
}

fn run(args: &Args) -> Result<(), String> {
    let stage = stage::Stage::load(&args.scene)?;
    if let Some(sheet) = &args.sheet {
        write_sheet(&stage, sheet)?;
        eprintln!("bent: wrote {}", sheet.display());
    }
    if let Some(out) = &args.out {
        write_video(&stage, out, args.master)?;
        eprintln!("bent: wrote {}", out.display());
    }
    Ok(())
}

/// Draws the frame of drawing time `t` at `width` × 3/4 `width`, with grain.
fn frame(stage: &stage::Stage, t: f32, pix: &mut Pixmap, grain: &grain::Grain) {
    stage.draw(t, pix);
    grain.apply(pix);
}

fn write_video(stage: &stage::Stage, out: &PathBuf, master: bool) -> Result<(), String> {
    let (w, h) = if master { (2880, 2160) } else { (960, 720) };
    // tech.md, "Output" (D9).
    let (preset, crf) = if master {
        ("slow", "10")
    } else {
        ("veryfast", "18")
    };
    let mut child = Command::new("ffmpeg")
        .args(["-hide_banner", "-loglevel", "error", "-y"])
        .args(["-f", "rawvideo", "-pix_fmt", "rgba"])
        .args(["-s", &format!("{w}x{h}"), "-r", "30", "-i", "-"])
        .args([
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,\
             setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
        ])
        .args(["-c:v", "libx264", "-preset", preset, "-crf", crf])
        .args(["-g", "15", "-bf", "2"])
        .args(["-threads", "4"])
        .args(["-colorspace", "bt709", "-color_primaries", "bt709"])
        .args(["-color_trc", "bt709", "-color_range", "tv"])
        // No encoder tag with a version, so the bytes do not change with
        // the ffmpeg build more than they must.
        .args(["-fflags", "+bitexact", "-flags:v", "+bitexact"])
        .args(["-movflags", "+faststart"])
        .arg(out)
        .stdin(Stdio::piped())
        .spawn()
        .map_err(|e| format!("cannot start ffmpeg: {e}"))?;
    let mut pipe = child.stdin.take().expect("piped stdin");

    let grain = grain::Grain::new(stage.seed, stage.grain, w, h);
    let mut pix = Pixmap::new(w, h).expect("non-zero size");
    let frames = stage.frames();
    let mut last_drawing = None;
    for n in 0..frames {
        let (d, t) = anim::drawing_of_frame(n, stage.drawn_fps);
        // A held drawing is sent again without drawing it again.
        if last_drawing != Some(d) {
            frame(stage, t, &mut pix, &grain);
            last_drawing = Some(d);
        }
        if let Err(e) = pipe.write_all(pix.data()) {
            drop(pipe);
            let _ = child.wait();
            return Err(format!("ffmpeg stopped at frame {n}: {e}"));
        }
        if n % 30 == 29 {
            eprint!("\rbent: {}/{} frames", n + 1, frames);
        }
    }
    eprintln!();
    drop(pipe);
    let status = child.wait().map_err(|e| e.to_string())?;
    if !status.success() {
        return Err(format!("ffmpeg failed: {status}"));
    }
    Ok(())
}

/// 12 frames, from the first to the last, in 4 columns and 3 rows.
fn write_sheet(stage: &stage::Stage, path: &PathBuf) -> Result<(), String> {
    const COLS: u32 = 4;
    const ROWS: u32 = 3;
    const CW: u32 = 320;
    const CH: u32 = 240;
    let mut sheet = Pixmap::new(COLS * CW, ROWS * CH).expect("non-zero size");
    let mut cell = Pixmap::new(CW, CH).expect("non-zero size");
    let grain = grain::Grain::new(stage.seed, stage.grain, CW, CH);
    let last = stage.frames().saturating_sub(1);
    let count = COLS * ROWS;
    let mut shown = Vec::new();
    for i in 0..count {
        let n = (i * last + (count - 1) / 2) / (count - 1);
        let (_, t) = anim::drawing_of_frame(n, stage.drawn_fps);
        frame(stage, t, &mut cell, &grain);
        // A black line on the left and top of each cell.
        let (cx, cy) = ((i % COLS) * CW, (i / COLS) * CH);
        sheet.draw_pixmap(
            cx as i32,
            cy as i32,
            cell.as_ref(),
            &tiny_skia::PixmapPaint::default(),
            tiny_skia::Transform::identity(),
            None,
        );
        let mut paint = tiny_skia::Paint::default();
        paint.set_color_rgba8(0, 0, 0, 255);
        for r in [
            tiny_skia::Rect::from_xywh(cx as f32, cy as f32, CW as f32, 2.0),
            tiny_skia::Rect::from_xywh(cx as f32, cy as f32, 2.0, CH as f32),
        ]
        .into_iter()
        .flatten()
        {
            sheet.fill_rect(r, &paint, tiny_skia::Transform::identity(), None);
        }
        shown.push(format!("{n} ({t:.2}s)"));
    }
    sheet
        .save_png(path)
        .map_err(|e| format!("{}: {e}", path.display()))?;
    eprintln!("bent: sheet frames, left to right: {}", shown.join(", "));
    Ok(())
}
