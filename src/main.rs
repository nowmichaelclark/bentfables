//! `bent`: renders a Bent Fables scene to an MP4 and a contact sheet.
//! `bent` alone opens the app (B-016).
//! The formats are in `plan/format.md`, the output in `plan/tech.md`.

// The scene player is the library (src/lib.rs), shared with Broken Friends.
use bentfables::{anim, camera, format, grain, music, stage};

mod app;
mod backdrop;
mod beat;
mod board;
mod commons;
mod cut;
mod doctor;
mod effects;
mod frames;
mod library;
mod moves;
mod puppet;
mod run;
mod scene_cmd;
mod tidy;
mod together;

use std::io::Write;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use tiny_skia::Pixmap;

const USAGE: &str = "\
usage: bent                          open the app (the same as bent app)
       bent app [scene.scene.json]
       bent <scene.scene.json> [--out FILE.mp4] [--master|--upload] [--sheet FILE.png]
            [--threads N]
       bent board list|notes|mark ...   (bent board --help)
       bent reel <out.mp4> <scene.scene.json> ...
       bent strip <scene.scene.json> [--from T] [--step S] [--out FILE.png]
       bent puppet <scene.scene.json> [--width PIXELS] [--bench]
       bent cut mask|parts|sheet|props|bigger <figure>   (bent cut --help)
       bent backdrop <picture> --name NAME --crop ...   (bent backdrop --help)
       bent scene list|show|check|key|cast|camera|do|effect|beat|doctor ...   (bent scene --help)
       bent library find|check ...   (bent library --help)
       bent tidy [away|back] ...   (bent tidy --help)
       bent commons <link> [--no-download]   (bent commons --help)

  --out FILE     write the MP4 (the draft, 960 x 720, unless --master)
  --master       write the 4K master (2880 x 2160, CRF 10, preset slow)
  --upload       write the 4K upload file with Mikey's export settings
                 (CRF 15, preset slow, AAC 384 kb/s)
A scene with music gets its sound in the MP4 (48 kHz, stereo).
  --sheet FILE   write a contact sheet: 12 frames, 1280 x 720
At least one of --out and --sheet.
  --threads N    draw the video on N cores (without it: from the cores and
                 the free RAM). The video is the same for each N.

  puppet         play the scene in a window and move a joint like a puppet;
                 S saves the takes into the scene file as keys
  --width N      the width of the window (default 640)
  --bench        draw 3 seconds without a window and print the speed";

struct Args {
    scene: PathBuf,
    out: Option<PathBuf>,
    size: Size,
    sheet: Option<PathBuf>,
    threads: Option<usize>,
}

/// The kind of MP4 (tech.md, "Output", D9).
#[derive(Clone, Copy, PartialEq, Debug)]
enum Size {
    Draft,
    Master,
    Upload,
}

fn parse_args() -> Result<Args, String> {
    let mut it = std::env::args().skip(1);
    let mut scene = None;
    let (mut out, mut size, mut sheet) = (None, Size::Draft, None);
    let mut threads = None;
    while let Some(a) = it.next() {
        match a.as_str() {
            "--out" => out = Some(PathBuf::from(it.next().ok_or("--out needs a file")?)),
            "--sheet" => sheet = Some(PathBuf::from(it.next().ok_or("--sheet needs a file")?)),
            "--threads" => {
                let n = it.next().and_then(|v| v.parse().ok());
                let n = n.filter(|n| (1..=64).contains(n));
                threads = Some(n.ok_or("--threads needs a number from 1 to 64")?);
            }
            "--master" | "--upload" if size != Size::Draft => {
                return Err("give --master or --upload, not both".into());
            }
            "--master" => size = Size::Master,
            "--upload" => size = Size::Upload,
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
        size,
        sheet,
        threads,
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
    if first.as_deref() == Some("board") {
        if let Err(e) = board::main(std::env::args().skip(2).collect()) {
            if !e.is_empty() {
                eprintln!("bent board: {e}");
                std::process::exit(1);
            }
            eprintln!("{}", board::USAGE);
            std::process::exit(2);
        }
        return;
    }
    if first.as_deref() == Some("tidy") {
        if let Err(e) = tidy::main(std::env::args().skip(2).collect()) {
            if !e.is_empty() {
                eprintln!("bent tidy: {e}");
                std::process::exit(1);
            }
            eprintln!("{}", tidy::USAGE);
            std::process::exit(2);
        }
        return;
    }
    if first.as_deref() == Some("reel") {
        let files: Vec<PathBuf> = std::env::args().skip(2).map(PathBuf::from).collect();
        let done = match files.split_first() {
            Some((out, scenes)) if !scenes.is_empty() => reel(out, scenes),
            _ => Err("give an MP4 file and the scenes".into()),
        };
        if let Err(e) = done {
            eprintln!("bent reel: {e}");
            std::process::exit(1);
        }
        return;
    }
    if first.as_deref() == Some("strip") {
        if let Err(e) = strip(std::env::args().skip(2)) {
            eprintln!("bent strip: {e}\n{USAGE}");
            std::process::exit(1);
        }
        return;
    }
    if first.as_deref() == Some("library") {
        if let Err(e) = library::main(std::env::args().skip(2).collect()) {
            if !e.is_empty() {
                eprintln!("bent library: {e}");
                std::process::exit(1);
            }
            eprintln!("{}", library::USAGE);
            std::process::exit(2);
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
        write_part(&stage, out, args.size, None, args.threads)?;
        eprintln!("bent: wrote {}", out.display());
    }
    Ok(())
}

/// Draws the frame of drawing time `t` at `width` × 3/4 `width`, with grain.
fn frame(stage: &stage::Stage, t: f32, pix: &mut Pixmap, grain: &grain::Grain) {
    stage.draw(t, pix);
    grain.apply(pix);
}

/// The music of the scene as a WAV file for ffmpeg, for as long as the
/// video. Removed when dropped.
struct Sound(PathBuf);

impl Drop for Sound {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.0);
    }
}

/// `silent`: a scene with no music gets silence, so that all parts of a
/// reel have sound.
fn sound(
    stage: &stage::Stage,
    out: &std::path::Path,
    silent: bool,
) -> Result<Option<Sound>, String> {
    let seconds = f64::from(stage.frames()) / f64::from(format::VIDEO_FPS);
    let (samples, begun) = match &stage.music {
        Some(m) => {
            eprintln!("bent: making the music (seed {}, {seconds} s)", m.seed);
            music::render_with_changes(m, seconds)?
        }
        None if silent => {
            let n = (seconds * f64::from(music::RATE)) as usize;
            (vec![0.0; n * usize::from(music::CHANNELS)], Vec::new())
        }
        None => return Ok(None),
    };
    for (i, t) in begun.iter().enumerate() {
        eprintln!("bent: the music changes ({}) at {t:.3} s", i + 2);
    }
    let name = format!(
        ".{}.{}.wav",
        out.file_name().and_then(|n| n.to_str()).unwrap_or("bent"),
        std::process::id()
    );
    let path = out
        .parent()
        .filter(|d| !d.as_os_str().is_empty())
        .unwrap_or(std::path::Path::new("."))
        .join(name);
    let s = Sound(path);
    music::write_wav(&s.0, &samples)?;
    Ok(Some(s))
}

/// The RAM to leave for ffmpeg: a draft, and a 4K file (tech.md, "RAM").
const DRAFT_RAM: u64 = 300 << 20;
const MASTER_RAM: u64 = 1400 << 20;

/// A video, or a part of a reel with `label` in its corner. Without
/// `threads`, the cores and the free RAM give the number.
fn write_part(
    stage: &stage::Stage,
    out: &std::path::Path,
    size: Size,
    label: Option<&str>,
    threads: Option<usize>,
) -> Result<(), String> {
    let (w, h) = if size == Size::Draft {
        (960, 720)
    } else {
        (2880, 2160)
    };
    // tech.md, "Output" (D9).
    let (preset, crf) = match size {
        Size::Draft => ("veryfast", "18"),
        Size::Master => ("slow", "10"),
        Size::Upload => ("slow", "15"),
    };
    let sound = sound(stage, out, label.is_some())?;
    let mut cmd = Command::new("ffmpeg");
    cmd.args(["-hide_banner", "-loglevel", "error", "-y"])
        .args(["-f", "rawvideo", "-pix_fmt", "rgba"])
        .args(["-s", &format!("{w}x{h}"), "-r", "30", "-i", "-"]);
    if let Some(s) = &sound {
        cmd.arg("-i").arg(&s.0);
    }
    let bitrate = if size == Size::Upload { "384k" } else { "192k" };
    let mut child = cmd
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
        .args(if sound.is_some() {
            vec!["-c:a", "aac", "-b:a", bitrate, "-ar", "48000", "-ac", "2"]
        } else {
            vec!["-an"]
        })
        .args(if sound.is_some() {
            vec!["-flags:a", "+bitexact"]
        } else {
            vec![]
        })
        .arg(out)
        .stdin(Stdio::piped())
        .spawn()
        .map_err(|e| format!("cannot start ffmpeg: {e}"))?;
    let mut pipe = child.stdin.take().expect("piped stdin");

    let grain = grain::Grain::new(stage.seed, stage.grain, w, h);
    let frames = stage.frames();
    let threads = threads.unwrap_or_else(|| {
        let cores = std::thread::available_parallelism().map_or(1, |n| n.get());
        let ffmpeg = if size == Size::Draft {
            DRAFT_RAM
        } else {
            MASTER_RAM
        };
        frames::threads_for(cores, frames::free_ram(), ffmpeg, w, h)
    });
    // The drawings: the time of each, and the video frames that show it.
    // A held drawing is sent again without drawing it again.
    let mut drawings: Vec<(f32, std::ops::Range<u32>)> = Vec::new();
    let mut last_drawing = None;
    for n in 0..frames {
        let (d, t) = anim::drawing_of_frame(n, stage.drawn_fps);
        if last_drawing != Some(d) {
            drawings.push((t, n..n));
            last_drawing = Some(d);
        }
        drawings.last_mut().expect("just pushed").1.end = n + 1;
    }
    let sent = frames::in_order(
        drawings.len(),
        threads,
        (w, h),
        |i, pix| {
            frame(stage, drawings[i].0, pix, &grain);
            if let Some(text) = label {
                label_on(pix, text);
            }
        },
        |i, pix| {
            for n in drawings[i].1.clone() {
                pipe.write_all(pix.data())
                    .map_err(|e| format!("ffmpeg stopped at frame {n}: {e}"))?;
                if n % 30 == 29 {
                    eprint!("\rbent: {}/{} frames", n + 1, frames);
                }
            }
            Ok(())
        },
    );
    if let Err(e) = sent {
        drop(pipe);
        let _ = child.wait();
        return Err(e);
    }
    eprintln!();
    drop(pipe);
    let status = child.wait().map_err(|e| e.to_string())?;
    if !status.success() {
        return Err(format!("ffmpeg failed: {status}"));
    }
    Ok(())
}

/// `bent reel`: draft videos of the scenes one after the other, each with
/// its number, its name and its mark in the corner (B-046).
fn reel(out: &std::path::Path, scenes: &[PathBuf]) -> Result<(), String> {
    let rows = board::load(&app::root())?;
    let dir = out
        .parent()
        .filter(|d| !d.as_os_str().is_empty())
        .unwrap_or(std::path::Path::new("."))
        .join(format!(".reel-{}", std::process::id()));
    std::fs::create_dir_all(&dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    let make = || -> Result<(), String> {
        let mut list = String::new();
        for (i, scene) in scenes.iter().enumerate() {
            let name = board::name_of(&scene.to_string_lossy());
            eprintln!("bent: reel {} of {}: {name}", i + 1, scenes.len());
            let words = name.trim_start_matches("shot-").replace('-', " ");
            let mut label = format!("{}. {words}", i + 1);
            if let Some(m) = rows.iter().find(|r| r.scene == name).and_then(|r| r.mark()) {
                label += &format!("  {m}/10");
            }
            let part = format!("{i:03}.mp4");
            let stage = stage::Stage::load(scene)?;
            write_part(&stage, &dir.join(&part), Size::Draft, Some(&label), None)?;
            list += &format!("file '{part}'\n");
        }
        let text = dir.join("list.txt");
        std::fs::write(&text, list).map_err(|e| e.to_string())?;
        let status = Command::new("ffmpeg")
            .args(["-hide_banner", "-loglevel", "error", "-y"])
            .args(["-f", "concat", "-safe", "0", "-i"])
            .arg(&text)
            .args(["-c", "copy", "-movflags", "+faststart"])
            .arg(out)
            .status()
            .map_err(|e| format!("cannot start ffmpeg: {e}"))?;
        status
            .success()
            .then_some(())
            .ok_or(format!("ffmpeg failed: {status}"))
    };
    let done = make();
    // Only the parts that this run made.
    let _ = std::fs::remove_dir_all(&dir);
    done?;
    eprintln!("bent: wrote {}", out.display());
    Ok(())
}

/// Writes `text` on white in the bottom left corner of a picture.
fn label_on(pix: &mut Pixmap, text: &str) {
    const K: u32 = 3;
    let (w, h) = (pix.width(), pix.height());
    let (bw, bh) = ((text.chars().count() as u32 * 6 + 5) * K, 13 * K);
    let top = h - bh;
    let mut put = |x: u32, y: u32, v: u8| {
        if x < w && y < h {
            let i = ((y * w + x) * 4) as usize;
            pix.data_mut()[i..i + 4].copy_from_slice(&[v, v, v, 255]);
        }
    };
    for y in top..h {
        for x in 0..bw {
            put(x, y, 245);
        }
    }
    cut::font::big(text, K, |x, y| put(x + 3 * K, y + top + 3 * K, 15));
}

/// `bent strip`: 12 frames close together, to judge the timing (B-045).
fn strip(mut it: impl Iterator<Item = String>) -> Result<(), String> {
    let (mut scene, mut from, mut step) = (None, 0.0f32, 0.1f32);
    let mut out = PathBuf::from("out/strip.png");
    while let Some(a) = it.next() {
        let mut value = || it.next().ok_or(format!("{a} needs a value"));
        let num = |v: String| {
            v.parse::<f32>()
                .map_err(|_| format!("{v:?} is not a number"))
        };
        match a.as_str() {
            "--from" => from = num(value()?)?,
            "--step" => step = num(value()?)?,
            "--out" => out = PathBuf::from(value()?),
            s if s.starts_with('-') => return Err(format!("unknown option {s}")),
            s => scene = Some(PathBuf::from(s)),
        }
    }
    let stage = stage::Stage::load(&scene.ok_or("give a scene file")?)?;
    if let Some(dir) = out.parent() {
        std::fs::create_dir_all(dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    }
    let last = stage.frames().saturating_sub(1);
    let at = |i: u32| (from + i as f32 * step) * format::VIDEO_FPS as f32;
    let frames: Vec<u32> = (0..12)
        .map(|i| (at(i).round().max(0.0) as u32).min(last))
        .collect();
    write_frames(&stage, &frames, &out)?;
    eprintln!("bent: wrote {}", out.display());
    Ok(())
}

/// 12 frames, from the first to the last.
fn write_sheet(stage: &stage::Stage, path: &std::path::Path) -> Result<(), String> {
    let last = stage.frames().saturating_sub(1);
    let frames: Vec<u32> = (0..12).map(|i| (i * last + 5) / 11).collect();
    write_frames(stage, &frames, path)
}

/// 12 frames in 4 columns and 3 rows.
fn write_frames(
    stage: &stage::Stage,
    frames: &[u32],
    path: &std::path::Path,
) -> Result<(), String> {
    const COLS: u32 = 4;
    const ROWS: u32 = 3;
    const CW: u32 = 320;
    const CH: u32 = 240;
    let mut sheet = Pixmap::new(COLS * CW, ROWS * CH).expect("non-zero size");
    let mut cell = Pixmap::new(CW, CH).expect("non-zero size");
    let grain = grain::Grain::new(stage.seed, stage.grain, CW, CH);
    let mut shown = Vec::new();
    for (i, &n) in (0..COLS * ROWS).zip(frames) {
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

#[cfg(test)]
mod tests {
    use super::*;

    /// The streams of an MP4, as ffprobe names them, or None without ffprobe.
    fn streams(path: &std::path::Path) -> Option<String> {
        let out = Command::new("ffprobe")
            .args(["-v", "error", "-show_entries"])
            .args(["stream=codec_type,sample_rate,channels", "-of", "compact"])
            .arg(path)
            .output()
            .ok()?;
        Some(String::from_utf8_lossy(&out.stdout).into_owned())
    }

    #[test]
    fn a_scene_with_music_gets_its_sound_in_the_mp4() {
        let ok = |c: &str| Command::new(c).arg("-version").output().is_ok();
        if !ok("ffmpeg") || !ok("ffprobe") {
            eprintln!("no ffmpeg: skipped");
            return;
        }
        let dir = std::env::temp_dir().join(format!("bent-music-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        for (name, music) in [
            ("with", r#", "music": {"seed": 1, "request": "bpm=100"}"#),
            ("without", ""),
        ] {
            let scene = dir.join(format!("{name}.scene.json"));
            std::fs::write(
                &scene,
                format!(
                    r#"{{"format": "{}", "length": 1.0, "cast": []{music}}}"#,
                    format::SCENE_FORMAT
                ),
            )
            .unwrap();
            let stage = stage::Stage::load(&scene).unwrap();
            let out = dir.join(format!("{name}.mp4"));
            write_part(&stage, &out, Size::Draft, None, None).unwrap();
            let s = streams(&out).unwrap();
            assert!(s.contains("codec_type=video"), "{s}");
            if music.is_empty() {
                assert!(!s.contains("codec_type=audio"), "{s}");
            } else {
                assert!(
                    s.contains("codec_type=audio|sample_rate=48000|channels=2"),
                    "{s}"
                );
            }
        }
        // The sound file is gone after the render.
        let left: Vec<_> = std::fs::read_dir(&dir).unwrap().flatten().collect();
        assert!(
            left.iter()
                .all(|e| !e.path().to_string_lossy().ends_with(".wav"))
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    /// Same input, same video, on each number of cores.
    #[test]
    fn four_threads_make_the_same_video_as_one() {
        if Command::new("ffmpeg").arg("-version").output().is_err() {
            eprintln!("no ffmpeg: skipped");
            return;
        }
        let mut stage = stage::Stage::load(&app::root().join("scenes/shapes.scene.json")).unwrap();
        stage.length = 1.0;
        let make = |threads| {
            let out =
                std::env::temp_dir().join(format!("bent-{}-{threads}.mp4", std::process::id()));
            write_part(&stage, &out, Size::Draft, None, Some(threads)).unwrap();
            let bytes = std::fs::read(&out).unwrap();
            let _ = std::fs::remove_file(&out);
            bytes
        };
        // Drawings that differ, or the test shows nothing.
        let picture = |t| {
            let mut pix = Pixmap::new(96, 72).unwrap();
            stage.draw(t, &mut pix);
            pix.take()
        };
        assert_ne!(picture(0.0), picture(0.8));
        assert!(make(1) == make(4), "the videos differ");
    }

    #[test]
    fn a_label_is_in_the_bottom_left_corner() {
        let mut pix = Pixmap::new(400, 100).unwrap();
        label_on(&mut pix, "1. owl 9/10");
        let at = |x: u32, y: u32| pix.pixel(x, y).unwrap().red();
        assert_eq!((at(0, 99), at(399, 99), at(0, 0)), (245, 0, 0));
        assert!(pix.pixels().iter().any(|p| p.red() == 15), "it has letters");
    }
}
