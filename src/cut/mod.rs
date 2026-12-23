//! `bent cut`: cuts one picture into paper parts and writes a rig file.
//! It replaced the Python tool `tools/cut.py` (B-012, D10) with the same
//! steps and the same output files; Mikey agreed to delete the Python tool. For a figure folder `assets/<figure>/`:
//!
//! 0. `new`    (B-020) Makes the figure folder from a picture: keeps the
//!    source in `~/.cache/bentfables/sources/`, writes cut.json with the
//!    source and no parts, and puts the licence in THIRD-PARTY-NOTICES.md.
//! 1. `mask`   The model (BiRefNet-lite, MIT, D1) finds the figure. Writes
//!    mask.png (full size) and preview.png (small, with a grid in picture
//!    pixels, for Claude to read).
//! 2. Claude writes cut.json: the source picture (`path`, `sha256`), and
//!    each part as a polygon in picture pixels, with its parent and its pin.
//!    One part may have `"polygon": "rest"`: all of the figure that no other
//!    polygon has. A part with `shape` instead of `polygon` is a plain paper
//!    shape (an open mouth): a polygon in picture pixels and a `grey`. An
//!    optional `trim` list holds polygons that are cut away from the figure.
//!    A part may have a `hole`: the polygon that it takes from the rest part,
//!    up to the joint's cut line. Its own `polygon` then goes past that line
//!    with a round end, and the rest part keeps its paper there.
//!    `options`: `pad`, `smooth`, `rim`, `levels`, `fringe`; a part may set
//!    `pad_px`, and `patch` (B-026, `patch.rs`): the grey of the paper
//!    patch in the hole that the part leaves in the rest part, or `false`.
//!    `fringe` (B-015, on for every figure) takes the photo's
//!    background out of the fine hairs at the figure's edge (`fringe.rs`):
//!    `{"band": PX, "chroma": N}` changes it, `false` turns it off.
//!
//!    `brush.json` (B-020, `brush.rs`) holds Mikey's brush strokes that fix
//!    the mask (add or remove). `parts` and `preview` put them on mask.png;
//!    a new `mask` run keeps them. `preview` writes preview.png again with
//!    the strokes.
//! 3. `parts`  Cuts each part at full size with a crisp paper edge and a pad
//!    at the joints, makes it black and white, and writes parts/*.png and
//!    `<figure>.rig.json`.
//! 4. `limits` (B-021, D16) Claude's first limits: a limit for each joint
//!    that has none, from its name (`limits.rs`).
//! 5. `sheet`  Writes sheet.png: the parts put back together, with the pins
//!    marked, to check the cut.
//! 6. `bigger` (B-029, `bigger.rs`) Moves the figure to a bigger copy of
//!    its picture, and fits the scenes that use it. `fit` fits one scene.
//!
//! The pixel steps copy Pillow's maths (`pil.rs`), so `bent cut` and
//! the old `cut.py` gave the same parts from the same mask and picture.

pub(crate) mod bigger;
pub(crate) mod brush;
pub mod font;
pub(crate) mod fringe;
pub(crate) mod ink;
pub mod joint;
pub(crate) mod limits;
mod parts;
pub(crate) mod patch;
pub(crate) mod pil;
mod poses;
mod props;
mod sheet;

use parts::cmd_parts;
#[cfg(test)]
use parts::{keep_limits, num_add, pack_la, percentile};
use pil::{Filter, Img, Window};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use sheet::cmd_sheet;
use std::path::{Path, PathBuf};

pub const USAGE: &str = "\
usage: bent cut new <figure> --picture FILE --licence LICENCE --page URL
                   --author TEXT --what TEXT --not-ai
       bent cut mask <figure> [--grid PX] [--size 512|1024]
       bent cut ink <figure> [--gap PX]
       bent cut preview <figure> [--grid PX]
       bent cut parts <figure>
       bent cut limits <figure>
       bent cut sheet <figure>
       bent cut poses <figure>
       bent cut joint <text file> [<figure> ...]   (bent cut joint --help)
       bent cut props <figure> [--part NAME]
       bent cut bigger <figure> --picture FILE
       bent cut fit <figure> <scene> --was WxH

  new     make the figure folder from a picture: cut.json (the source,
          no parts yet) and a row in THIRD-PARTY-NOTICES.md. The licence
          flags are the same as for bent backdrop.
  mask    find the figure: write mask.png and preview.png
  ink     the same for an ink drawing on clear paper, with no model: the
          paper goes away from the edge up to the ink. --gap closes gaps
          in the outline (default 4: more fills the space between legs)
  preview write preview.png again, with the strokes of brush.json
  parts   cut the parts of cut.json: write parts/*.png and <figure>.rig.json
  limits  Claude's first limits (D16): a limit for each joint that has
          none, from its name, in the rig and in plan/limits-log.md
  sheet   write sheet.png to check the cut
  poses   write poses.png: the puppet at rest and at its limits, and print
          its faults
  joint   cut and joint many figures from a text file, such as
          assets/puppets.spec.txt, and repair the joints. Each one needs
          its mask first (new, then ink or mask)
  props   write props/<part>.rig.json: one prop rig (one part) for each
          picture part. --part NAME names that one part (the leaves use leaf)
  bigger  move the figure to a bigger copy of its picture (B-029): scale
          mask.png, brush.json and the outlines, pins and trims of cut.json,
          then cut the parts again. The limits stay. Each scene in scenes/
          that uses the figure is fitted, so it looks the same.
  fit     fit one scene that was made when the picture was W x H px
  <figure> is the figure folder, for example assets/skunk
  --grid PX   the grid step of preview.png in picture pixels (default 250)
  --size N    the model input: 512 (light, default) or 1024 (about 3.5 GB of RAM)

mask.png is the model's mask. brush.json holds the brush strokes that fix
it (the app writes them); parts and preview put them on the mask.

parts also takes the photo's background out of fine hairs and fur at the
figure's edge (the fringe step, B-015), so no light rim shows on a dark
scene. It is on for every figure. In cut.json, options.fringe can set
{\"band\": PX, \"chroma\": N} (default: 0.52% of the picture's long side,
and 15), or false to turn it off.

The model runs on the onnxruntime library of the Python venv
(~/.cache/bentfables/venv), or on the file in ORT_DYLIB_PATH.";

const PREVIEW_W: usize = 1000;
/// Fixed, so that the model gives the same mask each run.
const THREADS: usize = 4;

struct Model {
    file: &'static str,
    sigmoid: bool,
    sha256: &'static str,
    how: &'static str,
}

/// The two model files. The 512 px one comes from `tools/export_birefnet.py`.
fn model_spec(size: usize) -> Option<Model> {
    match size {
        512 => Some(Model {
            file: "birefnet-lite-512.onnx",
            sigmoid: false,
            sha256: "a52c9f4836f3e6f5a6c24c2f31c1174e9fbfee5e8a93ade238d7a22c8529e5b1",
            how: "run tools/export_birefnet.py (see its doc comment)",
        }),
        1024 => Some(Model {
            file: "birefnet-general-lite.onnx",
            sigmoid: true,
            sha256: "5600024376f572a557870a5eb0afb1e5961636bef4e1e22132025467d0f03333",
            how: "download it (224 MB) from https://github.com/danielgatis/rembg/releases/\
                  download/v0.0.0/BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx",
        }),
        _ => None,
    }
}

fn home() -> PathBuf {
    PathBuf::from(std::env::var("HOME").unwrap_or_default())
}

/// Runs `bent cut ...` with the arguments after `cut`.
pub fn main(args: Vec<String>) -> Result<(), String> {
    if args.first().is_some_and(|a| a == "joint") {
        return joint::main(&crate::app::root(), &args[1..]);
    }
    let mut it = args.into_iter();
    let cmd = it.next().ok_or(
        "give new, mask, ink, preview, parts, limits, sheet, poses, joint, props, bigger or fit",
    )?;
    let (mut figure, mut grid, mut size) = (None, 250usize, 512usize);
    let (mut picture, mut was, mut scene) = (None, None, None);
    let mut gap = 4usize;
    let mut part_name: Option<String> = None;
    let mut source = crate::backdrop::Source::default();
    while let Some(a) = it.next() {
        if source.take(&a, &mut it)? {
            continue;
        }
        match a.as_str() {
            "--picture" => {
                picture = Some(PathBuf::from(it.next().ok_or("--picture needs a file")?))
            }
            "--grid" => {
                grid = it
                    .next()
                    .and_then(|v| v.parse().ok())
                    .filter(|&g| g > 0)
                    .ok_or("--grid needs a number")?
            }
            "--size" => {
                size = it
                    .next()
                    .and_then(|v| v.parse().ok())
                    .ok_or("--size needs 512 or 1024")?
            }
            "--gap" => {
                gap = it
                    .next()
                    .and_then(|v| v.parse().ok())
                    .filter(|g| *g <= 40)
                    .ok_or("--gap needs a number from 0 to 40")?
            }
            "--was" => was = Some(it.next().ok_or("--was needs W x H")?),
            "--part" => part_name = Some(it.next().ok_or("--part needs a name")?),
            "-h" | "--help" => return Err(String::new()),
            s if s.starts_with('-') => return Err(format!("unknown option {s}")),
            s if cmd == "fit" && figure.is_some() => {
                if scene.replace(PathBuf::from(s)).is_some() {
                    return Err("give one scene".into());
                }
            }
            s => {
                if figure.replace(PathBuf::from(s)).is_some() {
                    return Err("give one figure folder".into());
                }
            }
        }
    }
    let figure = figure.ok_or("give a figure folder")?;
    match cmd.as_str() {
        "new" => cmd_new(&figure, &picture.ok_or("give --picture FILE")?, &source),
        "mask" => cmd_mask(&figure, grid, size),
        "ink" => ink::cmd_ink(&figure, gap, grid),
        "poses" => poses::cmd_poses(&figure),
        "preview" => cmd_preview(&figure, grid),
        "parts" => cmd_parts(&figure),
        "limits" => limits::cmd_limits(&figure),
        "sheet" => cmd_sheet(&figure),
        "props" => props::cmd_props(&figure, part_name.as_deref()),
        "bigger" => bigger::cmd_bigger(&figure, &picture.ok_or("give --picture FILE")?, grid),
        "fit" => bigger::cmd_fit(
            &figure,
            &scene.ok_or("give a scene file")?,
            &was.ok_or("give --was WxH")?,
        ),
        "-h" | "--help" => Err(String::new()),
        c => Err(format!("unknown cut step {c}")),
    }
}

// --------------------------------------------------------------- files

pub(crate) fn read_json(path: &Path) -> Result<Value, String> {
    let s = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
    serde_json::from_str(&s).map_err(|e| format!("{}: {e}", path.display()))
}

pub(crate) fn sha256(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}

fn sha256_file(path: &Path) -> Result<String, String> {
    let bytes = std::fs::read(path).map_err(|e| format!("{}: {e}", path.display()))?;
    Ok(sha256(&bytes))
}

/// The source picture of cut.json, as RGB (`Image.open(...).convert("RGB")`).
pub(crate) fn load_source(cut: &Value, figure_dir: &Path) -> Result<Img, String> {
    let raw = cut["source"]["path"]
        .as_str()
        .ok_or("cut.json: no source.path")?;
    let mut path = match raw.strip_prefix("~/") {
        Some(rest) => home().join(rest),
        None => PathBuf::from(raw),
    };
    if !path.is_absolute() {
        path = figure_dir.join(path);
    }
    let bytes = std::fs::read(&path).map_err(|e| format!("{}: {e}", path.display()))?;
    if let Some(want) = cut["source"]["sha256"].as_str()
        && !want.is_empty()
        && sha256(&bytes) != want
    {
        return Err(format!(
            "{}: the sha256 is not the one in cut.json",
            path.display()
        ));
    }
    decode(&bytes).map_err(|e| format!("{}: {e}", path.display()))
}

/// Decodes a JPEG or a PNG to RGB.
pub(crate) fn decode(bytes: &[u8]) -> Result<Img, String> {
    if bytes.starts_with(&[0xFF, 0xD8]) {
        // libjpeg's defaults, as Pillow: the slow exact DCT, fancy
        // upsampling. mozjpeg's errors unwind, so catch them here.
        let jpeg = std::panic::catch_unwind(|| -> std::io::Result<Img> {
            let mut d = mozjpeg::Decompress::new_mem(bytes)?.rgb()?;
            let (w, h) = (d.width(), d.height());
            let data = d.read_scanlines::<u8>()?;
            d.finish()?;
            Ok(Img { w, h, ch: 3, data })
        });
        return match jpeg {
            Ok(r) => r.map_err(|e| e.to_string()),
            Err(_) => Err("libjpeg could not read the JPEG".into()),
        };
    }
    let img = read_png(bytes)?;
    Ok(match img.ch {
        3 => img,
        1 => img.to_rgb(),
        // Clear parts lie on white paper.
        2 => Img {
            data: img
                .data
                .chunks_exact(2)
                .flat_map(|p| [on_white(p[0], p[1]); 3])
                .collect(),
            ch: 3,
            ..img
        },
        _ => Img {
            data: img
                .data
                .chunks_exact(4)
                .flat_map(|p| [0, 1, 2].map(|c| on_white(p[c], p[3])))
                .collect(),
            ch: 3,
            ..img
        },
    })
}

/// A grey or a colour with an alpha, on white.
fn on_white(v: u8, alpha: u8) -> u8 {
    let (v, a) = (u32::from(v), u32::from(alpha));
    ((v * a + 255 * (255 - a) + 127) / 255) as u8
}

fn read_png(bytes: &[u8]) -> Result<Img, String> {
    let mut dec = png::Decoder::new(bytes);
    dec.set_transformations(png::Transformations::EXPAND | png::Transformations::STRIP_16);
    let mut reader = dec.read_info().map_err(|e| e.to_string())?;
    let mut data = vec![0; reader.output_buffer_size()];
    let info = reader.next_frame(&mut data).map_err(|e| e.to_string())?;
    data.truncate(info.buffer_size());
    let ch = match info.color_type {
        png::ColorType::Grayscale => 1,
        png::ColorType::GrayscaleAlpha => 2,
        png::ColorType::Rgb => 3,
        png::ColorType::Rgba => 4,
        png::ColorType::Indexed => return Err("indexed PNG after expand".into()),
    };
    Ok(Img {
        w: info.width as usize,
        h: info.height as usize,
        ch,
        data,
    })
}

pub(crate) fn read_png_file(path: &Path) -> Result<Img, String> {
    let bytes = std::fs::read(path).map_err(|e| format!("{}: {e}", path.display()))?;
    read_png(&bytes).map_err(|e| format!("{}: {e}", path.display()))
}

/// Writes an 8-bit PNG with no time stamp, so that the same pixels make the
/// same file.
pub(crate) fn write_png(path: &Path, img: &Img) -> Result<(), String> {
    let f = std::fs::File::create(path).map_err(|e| format!("{}: {e}", path.display()))?;
    let mut enc = png::Encoder::new(std::io::BufWriter::new(f), img.w as u32, img.h as u32);
    enc.set_color(match img.ch {
        1 => png::ColorType::Grayscale,
        2 => png::ColorType::GrayscaleAlpha,
        3 => png::ColorType::Rgb,
        _ => png::ColorType::Rgba,
    });
    enc.set_depth(png::BitDepth::Eight);
    enc.set_compression(png::Compression::Best);
    enc.set_adaptive_filter(png::AdaptiveFilterType::Adaptive);
    let mut w = enc
        .write_header()
        .map_err(|e| format!("{}: {e}", path.display()))?;
    w.write_image_data(&img.data)
        .map_err(|e| format!("{}: {e}", path.display()))
}

/// Python's `round()` of a float (ties to even).
fn py_round(v: f64) -> i64 {
    v.round_ties_even() as i64
}

// ---------------------------------------------------------------- mask

/// The onnxruntime library: ORT_DYLIB_PATH, or the one in the Python venv.
fn ort_library() -> Result<PathBuf, String> {
    if let Some(p) = std::env::var_os("ORT_DYLIB_PATH") {
        return Ok(PathBuf::from(p));
    }
    let lib = home().join(".cache/bentfables/venv/lib");
    let mut found = Vec::new();
    for py in std::fs::read_dir(&lib).into_iter().flatten().flatten() {
        let capi = py.path().join("site-packages/onnxruntime/capi");
        for f in std::fs::read_dir(&capi).into_iter().flatten().flatten() {
            let name = f.file_name().to_string_lossy().into_owned();
            if name.starts_with("libonnxruntime.so") {
                found.push(f.path());
            }
        }
    }
    found.sort();
    found.pop().ok_or_else(|| {
        format!(
            "no libonnxruntime.so in {}: set ORT_DYLIB_PATH",
            lib.display()
        )
    })
}

/// Runs the model on a `size` × `size` RGB picture and returns its mask.
fn run_model(model: &Path, spec: &Model, small: &Img, size: usize) -> Result<Img, String> {
    use ort::session::{Session, builder::GraphOptimizationLevel};
    let e = |e: ort::Error| e.to_string();
    let lib = ort_library()?;
    let env = ort::init_from(&lib)
        .map_err(|e| format!("{}: {e}", lib.display()))?
        .with_name("bent-cut")
        .build()
        .map_err(e)?;
    let be = |e: ort::Error<ort::session::builder::SessionBuilder>| e.to_string();
    let mut sess = Session::builder(&env)
        .map_err(e)?
        .with_optimization_level(GraphOptimizationLevel::All)
        .map_err(be)?
        .with_intra_threads(THREADS)
        .map_err(be)?
        .with_inter_threads(1)
        .map_err(be)?
        .with_execution_providers([ort::ep::CPU::default().with_arena_allocator(false).build()])
        .map_err(be)?
        .commit_from_file(model)
        .map_err(e)?;

    // As cut.py: float32 / 255, then (x - mean) / std in float64, NCHW.
    let (mean, std) = ([0.485f64, 0.456, 0.406], [0.229f64, 0.224, 0.225]);
    let plane = size * size;
    let mut x = vec![0f32; 3 * plane];
    for (i, p) in small.data.chunks_exact(3).enumerate() {
        for c in 0..3 {
            let v = p[c] as f32 / 255.0f32;
            x[c * plane + i] = ((v as f64 - mean[c]) / std[c]) as f32;
        }
    }
    let input = ort::value::Tensor::from_array(([1usize, 3, size, size], x)).map_err(e)?;
    let outputs = sess.run(ort::inputs![input]).map_err(e)?;
    let (_, out) = outputs[0].try_extract_tensor::<f32>().map_err(e)?;
    let data = out[..plane]
        .iter()
        .map(|&o| {
            let p = if spec.sigmoid {
                1.0f32 / (1.0f32 + (-o).exp())
            } else {
                o
            };
            (p * 255.0f32 + 0.5f32).clamp(0.0, 255.0) as u8
        })
        .collect();
    Ok(Img {
        w: size,
        h: size,
        ch: 1,
        data,
    })
}

fn cmd_mask(figure_dir: &Path, grid: usize, size: usize) -> Result<(), String> {
    let mut cut = read_json(&figure_dir.join("cut.json"))?;
    // It was cut as an ink drawing before (`ink.rs`): the fringe step is on
    // again.
    let was_ink = cut["options"]["mask"]
        .as_str()
        .is_some_and(|m| m.starts_with("fill"));
    let img = load_source(&cut, figure_dir)?;
    let spec = model_spec(size).ok_or("--size is 512 or 1024")?;
    let model = home().join(".cache/bentfables/models").join(spec.file);
    if !model.exists() {
        return Err(format!("No model at {}: {}", model.display(), spec.how));
    }
    if sha256_file(&model)? != spec.sha256 {
        eprintln!(
            "warning: {} is not the file that was tested (sha256 differs), so the mask can differ",
            model.display()
        );
    }
    let small = pil::resize(&img, size, size, Filter::Lanczos);
    let m = run_model(&model, &spec, &small, size)?;
    let m = pil::resize(&m, img.w, img.h, Filter::Bicubic);
    write_png(&figure_dir.join("mask.png"), &m)?;
    if was_ink && let Some(o) = cut["options"].as_object_mut() {
        o.shift_remove("mask");
        o.shift_remove("fringe");
        crate::backdrop::write_json(&figure_dir.join("cut.json"), &cut)?;
    }
    let strokes = brush::read(figure_dir)?;
    let mut fixed = m;
    brush::apply(&mut fixed, &strokes);
    write_preview(&img, &fixed, &figure_dir.join("preview.png"), grid)?;
    println!(
        "wrote {} ({}, {}) and preview.png",
        figure_dir.join("mask.png").display(),
        img.w,
        img.h
    );
    if !strokes.is_empty() {
        println!(
            "preview.png has the {} strokes of brush.json",
            strokes.len()
        );
    }
    Ok(())
}

/// The `how` of a figure's notice row.
const HOW_CUT: &str = "`bent cut` (B-020) cut the figure out of it, cut it into parts and \
                       made them black and white";

/// `bent cut new`: the figure folder from a picture (B-020).
fn cmd_new(
    figure_dir: &Path,
    picture: &Path,
    source: &crate::backdrop::Source,
) -> Result<(), String> {
    let name = figure_dir
        .file_name()
        .map(|n| n.to_string_lossy().into_owned())
        .unwrap_or_default();
    if !crate::backdrop::good_name(&name) {
        return Err(format!(
            "the figure name \"{name}\": use only a to z, 0 to 9 and '-'"
        ));
    }
    source.check()?;
    let bytes = std::fs::read(picture).map_err(|e| format!("{}: {e}", picture.display()))?;
    let img = decode(&bytes).map_err(|e| format!("{}: {e}", picture.display()))?;
    let sum = sha256(&bytes);
    let path = figure_dir.join("cut.json");
    let mut cut = if path.exists() {
        let old = read_json(&path)?;
        let old_sum = old["source"]["sha256"].as_str().unwrap_or("");
        if !old_sum.is_empty() && old_sum != sum {
            return Err(format!(
                "{} has another picture: give the figure another name",
                figure_dir.display()
            ));
        }
        old
    } else {
        json!({"figure": name, "source": {}, "options": {}, "parts": []})
    };
    let kept = crate::backdrop::keep_source(picture, &bytes, &sum)?;
    cut["source"] = json!({
        "path": kept,
        "page": source.page,
        "author": source.author,
        "licence": source.licence,
        "not_ai": source.not_ai,
        "sha256": sum,
    });
    std::fs::create_dir_all(figure_dir).map_err(|e| format!("{}: {e}", figure_dir.display()))?;
    crate::backdrop::write_json(&path, &cut)?;
    let key = format!(
        "`{}/`",
        figure_dir.display().to_string().trim_end_matches('/')
    );
    let size = format!("{} x {} px", img.w, img.h);
    source.note(Path::new("."), &size, HOW_CUT, &key)?;
    println!("wrote {} ({size}); next: bent cut mask", path.display());
    Ok(())
}

/// `bent cut preview`: preview.png again, from mask.png and brush.json.
fn cmd_preview(figure_dir: &Path, grid: usize) -> Result<(), String> {
    let cut = read_json(&figure_dir.join("cut.json"))?;
    let img = load_source(&cut, figure_dir)?;
    let mask = fixed_mask(figure_dir, img.w, img.h)?;
    write_preview(&img, &mask, &figure_dir.join("preview.png"), grid)?;
    println!("wrote {}", figure_dir.join("preview.png").display());
    Ok(())
}

/// mask.png with the strokes of brush.json on it.
pub(crate) fn fixed_mask(figure_dir: &Path, w: usize, h: usize) -> Result<Img, String> {
    let mut mask = read_png_file(&figure_dir.join("mask.png"))?;
    if (mask.w, mask.h, mask.ch) != (w, h, 1) {
        return Err("mask.png does not fit the picture: run mask".into());
    }
    brush::apply(&mut mask, &brush::read(figure_dir)?);
    Ok(mask)
}

/// Draws a 1 px line in an RGB picture, from `(x0, y0)` to `(x1, y1)`; only
/// level and upright lines.
fn line(img: &mut Img, x0: i64, y0: i64, x1: i64, y1: i64, rgb: [u8; 3]) {
    for y in y0.min(y1)..=y0.max(y1) {
        for x in x0.min(x1)..=x0.max(x1) {
            if x >= 0 && y >= 0 && (x as usize) < img.w && (y as usize) < img.h {
                let o = (y as usize * img.w + x as usize) * 3;
                img.data[o..o + 3].copy_from_slice(&rgb);
            }
        }
    }
}

/// A small picture with the mask's edge and a grid in picture pixels.
fn write_preview(img: &Img, mask: &Img, out: &Path, grid: usize) -> Result<(), String> {
    let k = PREVIEW_W as f64 / img.w as f64;
    let (pw, ph) = (PREVIEW_W, py_round(img.h as f64 * k) as usize);
    let mut p = pil::resize(&img.to_l(), pw, ph, Filter::Bilinear).to_rgb();
    let ms = pil::resize(mask, pw, ph, Filter::Bilinear);
    // Dim the background, so that the figure stands out.
    for (i, &m) in ms.data.iter().enumerate() {
        if m < 128 {
            for v in &mut p.data[i * 3..i * 3 + 3] {
                *v = (*v as f64 * 0.35 + 165.0) as u8;
            }
        }
    }
    let (blue, dark) = ([0, 140, 255], [0, 90, 200]);
    for gx in (0..img.w).step_by(grid) {
        let x = gx as f64 * k;
        line(&mut p, x as i64, 0, x as i64, ph as i64, blue);
        font::text(&mut p, (x + 2.0) as i64, 2, &gx.to_string(), dark);
    }
    for gy in (0..img.h).step_by(grid) {
        let y = gy as f64 * k;
        line(&mut p, 0, y as i64, pw as i64, y as i64, blue);
        font::text(&mut p, 2, (y + 2.0) as i64, &gy.to_string(), dark);
    }
    write_png(out, &p)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_new_cut_keeps_the_limits() {
        let old = std::env::temp_dir().join(format!("bent-cut-limits-{}.json", std::process::id()));
        std::fs::write(
            &old,
            r#"{"parts": [{"name": "tail", "limit": [-30, 30]}, {"name": "body"}]}"#,
        )
        .unwrap();
        let mut rig = json!({"parts": [{"name": "body", "z": 0}, {"name": "tail", "z": 1}]});
        keep_limits(&old, &mut rig);
        std::fs::remove_file(&old).unwrap();
        assert_eq!(
            rig,
            json!({"parts": [{"name": "body", "z": 0}, {"name": "tail", "z": 1, "limit": [-30, 30]}]})
        );
    }

    #[test]
    fn a_new_cut_keeps_an_unlocked_limit_unlocked() {
        let old = std::env::temp_dir().join(format!("bent-cut-unlock-{}.json", std::process::id()));
        std::fs::write(
            &old,
            r#"{"parts": [{"name": "tail", "limit": [-30, 30], "limit_unlocked": true},
                          {"name": "head", "limit": [-10, 10]}]}"#,
        )
        .unwrap();
        let mut rig = json!({"parts": [{"name": "head", "z": 1}, {"name": "tail", "z": 0}]});
        keep_limits(&old, &mut rig);
        std::fs::remove_file(&old).unwrap();
        assert_eq!(
            rig,
            json!({"parts": [{"name": "head", "z": 1, "limit": [-10, 10]},
                             {"name": "tail", "z": 0, "limit": [-30, 30], "limit_unlocked": true}]})
        );
        // The field comes after `limit`, as the app writes it.
        let keys: Vec<&String> = rig["parts"][1].as_object().unwrap().keys().collect();
        assert_eq!(keys, ["name", "z", "limit", "limit_unlocked"]);
    }

    #[test]
    fn percentile_is_numpy_linear() {
        // np.percentile(np.float32([0.5, 1.25, 3, 7, 9.5]), [1, 99])
        // gives 0.53 and 9.4 (float64), checked with NumPy 2.5.5.
        let mut v = vec![7.0f32, 0.5, 9.5, 1.25, 3.0];
        assert_eq!(percentile(&mut v, 1.0), 0.53);
        assert_eq!(percentile(&mut v, 99.0), 9.4);
    }

    #[test]
    fn no_grey_hides_under_alpha_0() {
        let mut grey = Img::new(3, 1, 1);
        grey.data = vec![200, 120, 90];
        let mut alpha = Img::new(3, 1, 1);
        alpha.data = vec![0, 1, 255];
        let out = pack_la(&grey, &alpha);
        assert_eq!(out.ch, 2);
        assert_eq!(out.data, vec![0, 0, 120, 1, 90, 255]);
    }

    #[test]
    fn numbers_stay_integers() {
        assert_eq!(num_add(&json!(3650), -100), json!(3550));
        assert_eq!(num_add(&json!(10.5), 2), json!(12.5));
    }

    #[test]
    fn python_round_ties_to_even() {
        assert_eq!(py_round(5.5), 6);
        assert_eq!(py_round(6.5), 6);
        assert_eq!(py_round(5.63), 6);
    }
}
