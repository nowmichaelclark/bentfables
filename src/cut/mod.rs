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
mod font;
pub(crate) mod fringe;
pub(crate) mod limits;
pub(crate) mod patch;
pub(crate) mod pil;
mod props;

use pil::{Filter, Img, Window};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::path::{Path, PathBuf};

pub const USAGE: &str = "\
usage: bent cut new <figure> --picture FILE --licence LICENCE --page URL
                   --author TEXT --what TEXT --not-ai
       bent cut mask <figure> [--grid PX] [--size 512|1024]
       bent cut preview <figure> [--grid PX]
       bent cut parts <figure>
       bent cut limits <figure>
       bent cut sheet <figure>
       bent cut props <figure> [--part NAME]
       bent cut bigger <figure> --picture FILE
       bent cut fit <figure> <scene> --was WxH

  new     make the figure folder from a picture: cut.json (the source,
          no parts yet) and a row in THIRD-PARTY-NOTICES.md. The licence
          flags are the same as for bent backdrop.
  mask    find the figure: write mask.png and preview.png
  preview write preview.png again, with the strokes of brush.json
  parts   cut the parts of cut.json: write parts/*.png and <figure>.rig.json
  limits  Claude's first limits (D16): a limit for each joint that has
          none, from its name, in the rig and in plan/limits-log.md
  sheet   write sheet.png to check the cut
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
    let mut it = args.into_iter();
    let cmd = it
        .next()
        .ok_or("give new, mask, preview, parts, limits, sheet, props, bigger or fit")?;
    let (mut figure, mut grid, mut size) = (None, 250usize, 512usize);
    let (mut picture, mut was, mut scene) = (None, None, None);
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
        2 => Img {
            data: img.data.chunks_exact(2).flat_map(|p| [p[0]; 3]).collect(),
            ch: 3,
            ..img
        },
        _ => Img {
            data: img
                .data
                .chunks_exact(4)
                .flat_map(|p| [p[0], p[1], p[2]])
                .collect(),
            ch: 3,
            ..img
        },
    })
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
    let cut = read_json(&figure_dir.join("cut.json"))?;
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

// ---------------------------------------------------------------- parts

/// A hard mask that is 0 outside its box: the pixels `[x0, x0 + w) ×
/// [y0, y0 + h)` of the picture.
struct Plane {
    x0: usize,
    y0: usize,
    img: Img,
}

/// A box of the picture: `(x0, y0, x1, y1)`, the ends outside.
type Rect = (usize, usize, usize, usize);

impl Plane {
    /// The plane's pixels in `win`, with 0 outside the plane.
    fn sample(&self, win: Rect) -> Img {
        let (wx0, wy0, wx1, wy1) = win;
        let mut out = Img::new(wx1 - wx0, wy1 - wy0, 1);
        let x0 = self.x0.max(wx0);
        let x1 = (self.x0 + self.img.w).min(wx1);
        let y0 = self.y0.max(wy0);
        let y1 = (self.y0 + self.img.h).min(wy1);
        if x0 >= x1 {
            return out;
        }
        for y in y0..y1 {
            let src = (y - self.y0) * self.img.w;
            let dst = (y - wy0) * out.w;
            out.data[dst + x0 - wx0..dst + x1 - wx0]
                .copy_from_slice(&self.img.data[src + x0 - self.x0..src + x1 - self.x0]);
        }
        out
    }
}

fn points(v: &Value, what: &str) -> Result<Vec<(f64, f64)>, String> {
    v.as_array()
        .ok_or(format!("{what}: not a list of points"))?
        .iter()
        .map(|p| match (p[0].as_f64(), p[1].as_f64()) {
            (Some(x), Some(y)) => Ok((x, y)),
            _ => Err(format!("{what}: a point is not [x, y]")),
        })
        .collect()
}

fn pil_points(pts: &[(f64, f64)]) -> Vec<(i32, i32)> {
    pts.iter()
        .map(|&(x, y)| (pil::pil_coord(x), pil::pil_coord(y)))
        .collect()
}

/// `polygon_mask(size, pts, 0)` of cut.py, kept only inside the polygon's
/// box.
fn polygon_plane(pts: &[(i32, i32)], w: usize, h: usize) -> Plane {
    let x0 = pts
        .iter()
        .map(|p| p.0)
        .min()
        .unwrap_or(0)
        .clamp(0, w as i32) as usize;
    let x1 = (pts.iter().map(|p| p.0).max().unwrap_or(0) + 1).clamp(0, w as i32) as usize;
    let y0 = pts
        .iter()
        .map(|p| p.1)
        .min()
        .unwrap_or(0)
        .clamp(0, h as i32) as usize;
    let y1 = (pts.iter().map(|p| p.1).max().unwrap_or(0) + 1).clamp(0, h as i32) as usize;
    let mut img = Img::new(x1.saturating_sub(x0), y1.saturating_sub(y0), 1);
    if img.w > 0 && img.h > 0 {
        let mut win = Window {
            img: &mut img,
            x0: x0 as i32,
            y0: y0 as i32,
            full_w: w as i32,
            full_h: h as i32,
        };
        pil::fill_polygon(&mut win, pts, 255);
    }
    Plane { x0, y0, img }
}

/// Grows a hard mask by `pad` px (cut.py, `grow`).
fn grow(m: &mut Img, pad: i64) {
    if pad <= 0 {
        return;
    }
    if pad < 6 {
        pil::max_filter(m, 2 * pad as usize + 1);
        return;
    }
    pil::box_blur(m, pad as f32);
    for v in &mut m.data {
        *v = if *v > 0 { 255 } else { 0 };
    }
}

/// A hard paper edge: smooth the jaggies, threshold, then a 1 px soft rim
/// (cut.py, `crisp`).
fn crisp(alpha: &mut Img, smooth: f32) {
    if smooth > 0.0 {
        pil::gaussian_blur(alpha, smooth);
    }
    alpha.threshold(128);
    pil::gaussian_blur(alpha, 0.6);
}

/// The linear percentile of NumPy (`np.percentile`, method "linear") of
/// float32 values, as float64.
fn percentile(sorted: &mut [f32], q: f64) -> f64 {
    let n = sorted.len();
    let vi = (n - 1) as f64 * (q / 100.0);
    if vi >= (n - 1) as f64 {
        let (_, v, _) = sorted.select_nth_unstable_by(n - 1, f32::total_cmp);
        return *v as f64;
    }
    let vi = vi.max(0.0);
    let prev = vi.floor();
    let t = vi - prev;
    let i = prev as usize;
    let a = *sorted.select_nth_unstable_by(i, f32::total_cmp).1;
    let b = sorted[i + 1..]
        .iter()
        .copied()
        .min_by(f32::total_cmp)
        .unwrap_or(a);
    let diff = (b - a) as f64;
    if t >= 0.5 {
        b as f64 - diff * (1.0 - t)
    } else {
        a as f64 + diff * t
    }
}

/// Black and white with BT.709 weights, stretched inside the figure
/// (cut.py, `to_grey`, with NumPy's float types).
fn to_grey(rgb: &Img, alpha: &Img, levels: (f64, f64)) -> Img {
    let y = |p: &[u8]| p[0] as f32 * 0.2126f32 + p[1] as f32 * 0.7152f32 + p[2] as f32 * 0.0722f32;
    let mut inside: Vec<f32> = rgb
        .data
        .chunks_exact(3)
        .zip(&alpha.data)
        .filter(|&(_, &a)| a > 128)
        .map(|(p, _)| y(p))
        .collect();
    let (lo, hi) = if inside.is_empty() {
        (0.0, 255.0)
    } else {
        (
            percentile(&mut inside, levels.0),
            percentile(&mut inside, levels.1),
        )
    };
    drop(inside);
    let k = 255.0 / (hi - lo).max(1.0);
    let data = rgb
        .data
        .chunks_exact(3)
        .map(|p| (((y(p) as f64 - lo) * k).clamp(0.0, 255.0) + 0.5) as u8)
        .collect();
    Img {
        w: rgb.w,
        h: rgb.h,
        ch: 1,
        data,
    }
}

/// `a - b` for a JSON number, kept an integer when `a` is one (as Python).
fn num_add(a: &Value, b: i64) -> Value {
    match a.as_i64() {
        Some(i) => json!(i + b),
        None => json!(a.as_f64().unwrap_or(0.0) + b as f64),
    }
}

/// One part of the rig before it is written.
struct RigPart {
    name: String,
    file: String,
    parent: Option<String>,
    z: Value,
    offset: (usize, usize),
    size: (usize, usize),
    pin: Option<[Value; 2]>,
    pin_picture: Option<[Value; 2]>,
}

fn pin_of(v: &Value) -> Result<Option<[Value; 2]>, String> {
    if v.is_null() {
        return Ok(None);
    }
    match v.as_array().map(Vec::as_slice) {
        Some([x, y]) if x.is_number() && y.is_number() => Ok(Some([x.clone(), y.clone()])),
        _ => Err(format!("a pin is not [x, y]: {v}")),
    }
}

fn cmd_parts(figure_dir: &Path) -> Result<(), String> {
    let cut = read_json(&figure_dir.join("cut.json"))?;
    let mut img = load_source(&cut, figure_dir)?;
    let (w, h) = (img.w, img.h);
    // The brush strokes (B-020) fix the model's mask: the fringe step
    // uses the fixed mask too, so a removed gap counts as background.
    let mut mask = fixed_mask(figure_dir, w, h)?;
    // The model's own mask (with the brush), before the trims: the fringe step finds the
    // paper colour in it.
    let fringe_opt = fringe::Fringe::from_json(&cut["options"]["fringe"], w.max(h));
    let model_mask = fringe_opt.is_some().then(|| mask.clone());
    // "trim": polygons in picture pixels that are cut away from the figure,
    // as with scissors (for example to round a sharp lip). No new pixels.
    if let Some(trims) = cut["trim"].as_array() {
        for t in trims {
            let pts = pil_points(&points(t, "trim")?);
            let mut win = Window {
                img: &mut mask,
                x0: 0,
                y0: 0,
                full_w: w as i32,
                full_h: h as i32,
            };
            pil::fill_polygon(&mut win, &pts, 0);
        }
    }
    let opt = &cut["options"];
    let pad_frac = opt["pad"].as_f64().unwrap_or(0.01);
    let smooth = opt["smooth"].as_f64().unwrap_or(2.0) as f32;
    let rim = opt["rim"].as_i64().unwrap_or(0).max(0) as usize;
    let levels = match opt["levels"].as_array().map(Vec::as_slice) {
        Some([a, b]) => (a.as_f64().unwrap_or(1.0), b.as_f64().unwrap_or(99.0)),
        _ => (1.0, 99.0),
    };

    // The fringe step (B-015): take the paper out of the fine hairs at the
    // figure's edge. On for every figure; `"fringe": false` turns it off.
    let edge = match (&model_mask, &fringe_opt) {
        (Some(soft), Some(opt)) => {
            let mut hard = mask.clone();
            if smooth > 0.0 {
                pil::gaussian_blur(&mut hard, smooth);
            }
            hard.threshold(128);
            println!("fringe: band {} px, chroma {}", opt.band, opt.chroma);
            Some(fringe::apply(&mut img, soft, &hard, opt))
        }
        _ => None,
    };
    drop(model_mask);

    // Black and white for the whole figure at once, so parts match.
    let mut fig_alpha = mask.clone();
    fig_alpha.threshold(128);
    let grey = to_grey(&img, &fig_alpha, levels);
    drop(img);

    let all = cut["parts"].as_array().ok_or("cut.json: no parts")?;
    let names: Vec<&str> = all.iter().filter_map(|p| p["name"].as_str()).collect();
    if names.len() != all.len() {
        return Err("cut.json: a part has no name".into());
    }
    let zs: Vec<Value> = all
        .iter()
        .enumerate()
        .map(|(i, p)| p.get("z").cloned().unwrap_or(json!(i)))
        .collect();
    let zf = |i: usize| zs[i].as_f64().unwrap_or(0.0);
    // Shape parts are plain paper, not cut from the picture.
    let cut_idx: Vec<usize> = (0..all.len())
        .filter(|&i| all[i].get("shape").is_none())
        .collect();
    let shape_idx: Vec<usize> = (0..all.len())
        .filter(|&i| all[i].get("shape").is_some())
        .collect();
    let is_rest = |i: usize| all[i]["polygon"].as_str() == Some("rest");
    std::fs::create_dir_all(figure_dir.join("parts")).map_err(|e| e.to_string())?;

    // The polygons without pads. One part may say "polygon": "rest": it gets
    // all of the figure that no other polygon has (often the body).
    let mut planes: Vec<Option<Plane>> = (0..all.len()).map(|_| None).collect();
    let mut raw_pts: Vec<Vec<(f64, f64)>> = vec![Vec::new(); all.len()];
    for &i in &cut_idx {
        if !is_rest(i) {
            raw_pts[i] = points(&all[i]["polygon"], names[i])?;
            planes[i] = Some(polygon_plane(&pil_points(&raw_pts[i]), w, h));
        }
    }
    // The part's own polygon mask in a window of the picture.
    let plain = |i: usize, win: Rect| -> Img {
        if let Some(p) = &planes[i] {
            return p.sample(win);
        }
        let mut out = Img::filled(win.2 - win.0, win.3 - win.1, 1, 255);
        for p in planes.iter().flatten() {
            for (o, &v) in out.data.iter_mut().zip(&p.sample(win).data) {
                *o = (*o).min(255 - v);
            }
        }
        out
    };
    let fig_box = fig_alpha.bbox().ok_or("the mask is empty")?;

    let mut rig_parts: Vec<RigPart> = Vec::new();
    for &i in &cut_idx {
        let part = &all[i];
        let name = names[i];
        let length = if is_rest(i) {
            (fig_box.2 - fig_box.0).max(fig_box.3 - fig_box.1) as f64
        } else {
            let xs = raw_pts[i].iter().map(|p| p.0);
            let ys = raw_pts[i].iter().map(|p| p.1);
            let span = |it: &mut dyn Iterator<Item = f64>| {
                let (lo, hi) = it.fold((f64::MAX, f64::MIN), |(a, b), v| (a.min(v), b.max(v)));
                hi - lo
            };
            span(&mut xs.clone()).max(span(&mut ys.clone()))
        };
        let pad = match part.get("pad_px").and_then(Value::as_f64) {
            Some(p) => p as i64,
            None => py_round(length * pad_frac).max(1),
        };
        // Work in a window around the part: the steps give the same pixels
        // as on the whole picture, because the window's edge stays 0.
        let win: Rect = match &planes[i] {
            None => (0, 0, w, h),
            Some(p) => {
                let m = pad.max(0) as usize + 3 * smooth.ceil() as usize + rim + 32;
                (
                    p.x0.saturating_sub(m),
                    p.y0.saturating_sub(m),
                    (p.x0 + p.img.w + m).min(w),
                    (p.y0 + p.img.h + m).min(h),
                )
            }
        };
        // The part grows past its cut lines by the pad, so no gap shows when
        // a part above it turns. It grows only under the parts above it
        // (higher z), never over a part below it. The figure's own edge stays
        // where it is.
        let own = plain(i, win);
        let mut grown = own.clone();
        grow(&mut grown, pad);
        let mut below = Img::new(own.w, own.h, 1);
        for &j in &cut_idx {
            if zf(j) < zf(i) {
                for (b, &v) in below.data.iter_mut().zip(&plain(j, win).data) {
                    *b = (*b).max(v);
                }
            }
        }
        let mut alpha = Img::new(own.w, own.h, 1);
        for (k, a) in alpha.data.iter_mut().enumerate() {
            let region = if below.data[k] > 0 {
                own.data[k]
            } else {
                grown.data[k]
            };
            let (x, y) = (win.0 + k % own.w, win.1 + k / own.w);
            *a = mask.data[y * w + x].min(region);
        }
        drop((own, grown, below));
        crisp(&mut alpha, smooth);
        // The paper patch (B-026, D18): only the rest part has holes, where
        // a part above it was cut out of its middle.
        let patch = if is_rest(i) {
            let ww = win.2 - win.0;
            let in_win = |img: &Img| -> Vec<u8> {
                let mut v = Vec::with_capacity(ww * (win.3 - win.1));
                for y in win.1..win.3 {
                    v.extend_from_slice(&img.data[y * img.w + win.0..y * img.w + win.2]);
                }
                v
            };
            let mut ups: Vec<usize> = cut_idx
                .iter()
                .copied()
                .filter(|&j| j != i && !is_rest(j))
                .collect();
            // The top part claims a pixel first.
            ups.sort_by(|&a, &b| zf(b).total_cmp(&zf(a)));
            let mut over = Vec::new();
            for j in ups {
                match &all[j]["patch"] {
                    Value::Bool(false) => {
                        println!("no patch under {}: its hole stays open", names[j]);
                        continue;
                    }
                    v => over.push(patch::Over {
                        name: names[j].into(),
                        grey: v.as_f64(),
                        region: plain(j, win).data,
                    }),
                }
            }
            let (cover, lines) = patch::find(
                ww,
                win.3 - win.1,
                &alpha.data,
                &in_win(&mask),
                &in_win(&grey),
                &over,
            );
            for l in &lines {
                let how = if l.picked {
                    "picked from around the hole"
                } else {
                    "set in cut.json"
                };
                println!(
                    "patch under {}: grey {:.2} ({how}), {} px",
                    l.name, l.grey, l.px
                );
            }
            (!lines.is_empty()).then_some(cover)
        } else {
            None
        };
        let b = alpha
            .bbox()
            .ok_or(format!("part {name}: nothing inside the mask"))?;
        let m = rim + 4;
        let bx = (
            (win.0 + b.0).saturating_sub(m),
            (win.1 + b.1).saturating_sub(m),
            (win.0 + b.2 + m).min(w),
            (win.1 + b.3 + m).min(h),
        );
        assert!(
            bx.0 >= win.0 && bx.1 >= win.1 && bx.2 <= win.2 && bx.3 <= win.3,
            "part {name}: the window is too small"
        );
        let mut a = alpha.crop(bx.0 - win.0, bx.1 - win.1, bx.2 - win.0, bx.3 - win.1);
        let mut g = grey.crop(bx.0, bx.1, bx.2, bx.3);
        if let Some(e) = &edge {
            let e = e.crop(bx.0, bx.1, bx.2, bx.3);
            for (v, &k) in a.data.iter_mut().zip(&e.data) {
                *v = ((*v as u32 * k as u32 + 127) / 255) as u8;
            }
        }
        if let Some(cover) = &patch {
            let ww = win.2 - win.0;
            for y in 0..a.h {
                for x in 0..a.w {
                    let k = (bx.1 - win.1 + y) * ww + bx.0 - win.0 + x;
                    if let Some(p) = cover[k] {
                        let o = y * a.w + x;
                        let al = a.data[o] as u32;
                        g.data[o] =
                            ((g.data[o] as u32 * al + p as u32 * (255 - al) + 127) / 255) as u8;
                        a.data[o] = 255;
                    }
                }
            }
        }
        if rim > 0 {
            // Paper rim: white paper shows around the ink.
            let mut outer = a.clone();
            pil::max_filter(&mut outer, 2 * rim + 1);
            crisp(&mut outer, 0.0);
            let white = Img::filled(a.w, a.h, 1, 255);
            g = pil::composite(&g, &white, &a);
            a = outer;
        }
        let out = pack_la(&g, &a);
        let fname = format!("parts/{name}.png");
        write_png(&figure_dir.join(&fname), &out)?;

        let parent = part["parent"].as_str().map(String::from);
        if let Some(p) = &parent
            && !names.contains(&p.as_str())
        {
            return Err(format!("part {name}: no parent {p}"));
        }
        let pin = pin_of(&part["pin"])?;
        rig_parts.push(RigPart {
            name: name.into(),
            file: fname.clone(),
            parent,
            z: zs[i].clone(),
            offset: (bx.0, bx.1),
            size: (bx.2 - bx.0, bx.3 - bx.1),
            pin: pin
                .as_ref()
                .map(|[x, y]| [num_add(x, -(bx.0 as i64)), num_add(y, -(bx.1 as i64))]),
            pin_picture: pin,
        });
        println!("{fname}: {}x{}, pad {pad} px", out.w, out.h);
    }

    let by_name = |n: &str| rig_parts.iter().find(|p| p.name == n);
    let mut pin_parent: Vec<Option<[Value; 2]>> = Vec::new();
    for p in &rig_parts {
        pin_parent.push(match (&p.parent, &p.pin_picture) {
            (Some(par), Some([x, y])) => {
                let q = by_name(par).ok_or(format!("part {}: its parent is a shape", p.name))?;
                Some([
                    num_add(x, -(q.offset.0 as i64)),
                    num_add(y, -(q.offset.1 as i64)),
                ])
            }
            _ => None,
        });
    }

    let fig_count = fig_alpha.data.iter().filter(|&&v| v > 0).count();
    let lost = if cut_idx.iter().any(|&i| is_rest(i)) {
        0
    } else {
        let full = (0, 0, w, h);
        let mut union = Img::new(w, h, 1);
        for p in planes.iter().flatten() {
            for (u, &v) in union.data.iter_mut().zip(&p.sample(full).data) {
                *u = (*u).max(v);
            }
        }
        fig_alpha
            .data
            .iter()
            .zip(&union.data)
            .filter(|&(&f, &u)| f > 0 && u == 0)
            .count()
    };
    println!(
        "figure pixels outside every part: {:.2}%",
        100.0 * lost as f64 / fig_count.max(1) as f64
    );

    // The rig in the format of plan/format.md ("bentfables-rig 1"). The
    // figure's own space is the source picture: a root's `at` is its pin in
    // picture pixels.
    let mut order: Vec<usize> = (0..rig_parts.len()).collect();
    let zof = |v: &Value| v.as_f64().unwrap_or(0.0);
    order.sort_by(|&a, &b| zof(&rig_parts[a].z).total_cmp(&zof(&rig_parts[b].z)));
    let mut out_parts: Vec<(f64, Value)> = Vec::new();
    for &k in &order {
        let p = &rig_parts[k];
        let pin = p.pin.clone().unwrap_or_else(|| {
            // A root without a pin turns on its centre.
            [json!(p.size.0 / 2), json!(p.size.1 / 2)]
        });
        let mut q = serde_json::Map::new();
        q.insert("name".into(), json!(p.name));
        q.insert("file".into(), json!(p.file));
        if let Some(par) = &p.parent {
            q.insert("parent".into(), json!(par));
        }
        q.insert("pin".into(), json!(pin));
        let at = match &p.parent {
            Some(_) => json!(pin_parent[k]),
            None => json!([
                num_add(&pin[0], p.offset.0 as i64),
                num_add(&pin[1], p.offset.1 as i64)
            ]),
        };
        q.insert("at".into(), at);
        q.insert("z".into(), p.z.clone());
        out_parts.push((zof(&p.z), Value::Object(q)));
    }
    // A shape uses its parent's picture pixels: pin and at are (0, 0).
    for &i in &shape_idx {
        let s = &all[i];
        let par = s["parent"]
            .as_str()
            .and_then(by_name)
            .ok_or(format!("shape {}: it needs a parent part", names[i]))?;
        let pts: Vec<Value> = s["shape"]
            .as_array()
            .ok_or(format!("shape {}: not a list of points", names[i]))?
            .iter()
            .map(|p| {
                json!([
                    num_add(&p[0], -(par.offset.0 as i64)),
                    num_add(&p[1], -(par.offset.1 as i64))
                ])
            })
            .collect();
        let q = json!({
            "name": names[i],
            "shape": {"kind": "polygon", "points": pts},
            "grey": s.get("grey").cloned().unwrap_or(json!(0.0)),
            "parent": par.name,
            "pin": [0, 0],
            "at": [0, 0],
            "z": zs[i],
        });
        out_parts.push((zf(i), q));
    }
    out_parts.sort_by(|a, b| a.0.total_cmp(&b.0));
    let figure = cut["figure"].as_str().ok_or("cut.json: no figure")?;
    let rig = json!({
        "format": "bentfables-rig 1",
        "name": figure,
        "parts": out_parts.into_iter().map(|p| p.1).collect::<Vec<_>>(),
    });
    let rig_path = figure_dir.join(format!("{figure}.rig.json"));
    let mut rig = rig;
    keep_limits(&rig_path, &mut rig);
    let text = serde_json::to_string_pretty(&rig).map_err(|e| e.to_string())? + "\n";
    std::fs::write(&rig_path, text).map_err(|e| format!("{}: {e}", rig_path.display()))?;
    println!("wrote {}", rig_path.display());
    Ok(())
}

// ---------------------------------------------------------------- sheet

/// Packs grey and alpha into one "LA" picture. Under alpha 0 the grey is 0,
/// so that no hidden photo shows in a viewer that ignores alpha.
fn pack_la(grey: &Img, alpha: &Img) -> Img {
    let mut out = Img::new(alpha.w, alpha.h, 2);
    for (k, px) in out.data.chunks_exact_mut(2).enumerate() {
        let a = alpha.data[k];
        px[0] = if a == 0 { 0 } else { grey.data[k] };
        px[1] = a;
    }
    out
}

/// Resizes a grey picture with alpha as Pillow does for "LA": with the
/// alpha multiplied in.
fn resize_la(g: &Img, a: &Img, w: usize, h: usize, f: Filter) -> (Img, Img) {
    let mut pre = g.clone();
    for (p, &al) in pre.data.iter_mut().zip(&a.data) {
        let t = *p as u32 * al as u32 + 128;
        *p = (((t >> 8) + t) >> 8) as u8;
    }
    let pre = pil::resize(&pre, w, h, f);
    let a = pil::resize(a, w, h, f);
    let mut g = pre;
    for (p, &al) in g.data.iter_mut().zip(&a.data) {
        *p = if al == 0 {
            0
        } else {
            ((*p as u32 * 255 + al as u32 / 2) / al as u32).min(255) as u8
        };
    }
    (g, a)
}

fn split_la(img: &Img) -> (Img, Img) {
    let (mut g, mut a) = (Img::new(img.w, img.h, 1), Img::new(img.w, img.h, 1));
    for (k, px) in img.data.chunks_exact(2).enumerate() {
        g.data[k] = px[0];
        a.data[k] = px[1];
    }
    (g, a)
}

/// A ring of 2 px around `(cx, cy)` with radius 4 (an `ellipse` outline).
fn ring(img: &mut Img, cx: f64, cy: f64, rgb: [u8; 3]) {
    for y in (cy - 5.0) as i64..=(cy + 5.0) as i64 {
        for x in (cx - 5.0) as i64..=(cx + 5.0) as i64 {
            let d = ((x as f64 + 0.5 - cx).powi(2) + (y as f64 + 0.5 - cy).powi(2)).sqrt();
            if (2.5..=4.5).contains(&d) {
                line(img, x, y, x, y, rgb);
            }
        }
    }
}

/// The parts put back together at rest, pins in red, and each part apart.
fn cmd_sheet(figure_dir: &Path) -> Result<(), String> {
    let mut rigs: Vec<PathBuf> = std::fs::read_dir(figure_dir)
        .map_err(|e| format!("{}: {e}", figure_dir.display()))?
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.to_string_lossy().ends_with(".rig.json"))
        .collect();
    rigs.sort();
    let [rig_path] = rigs.as_slice() else {
        return Err(format!(
            "{}: give exactly one *.rig.json",
            figure_dir.display()
        ));
    };
    let rig = read_json(rig_path)?;
    let parts = rig["parts"].as_array().ok_or("rig: no parts")?;
    let xy = |v: &Value| (v[0].as_f64().unwrap_or(0.0), v[1].as_f64().unwrap_or(0.0));
    // The top left corner of each part at rest, in the figure's space.
    let mut pos: Vec<Option<(f64, f64)>> = vec![None; parts.len()];
    fn place(
        i: usize,
        parts: &[Value],
        pos: &mut Vec<Option<(f64, f64)>>,
        depth: usize,
    ) -> (f64, f64) {
        if let Some(p) = pos[i] {
            return p;
        }
        let p = &parts[i];
        let at = |v: &Value| (v[0].as_f64().unwrap_or(0.0), v[1].as_f64().unwrap_or(0.0));
        let (mut ax, mut ay) = if p["at"].is_array() {
            at(&p["at"])
        } else {
            (0.0, 0.0)
        };
        if let Some(par) = p["parent"].as_str()
            && depth < parts.len()
            && let Some(j) = parts.iter().position(|q| q["name"].as_str() == Some(par))
        {
            let (px, py) = place(j, parts, pos, depth + 1);
            ax += px;
            ay += py;
        }
        let (pinx, piny) = at(&p["pin"]);
        pos[i] = Some((ax - pinx, ay - piny));
        pos[i].unwrap()
    }
    for i in 0..parts.len() {
        place(i, parts, &mut pos, 0);
    }
    let mut ims: Vec<Option<(Img, Img)>> = Vec::new();
    for p in parts {
        ims.push(match p["file"].as_str() {
            Some(f) => Some(split_la(&read_png_file(&figure_dir.join(f))?)),
            None => None,
        });
    }
    let (mut big_w, mut big_h) = (0f64, 0f64);
    for (i, im) in ims.iter().enumerate() {
        if let (Some((g, _)), Some((x, y))) = (im, pos[i]) {
            big_w = big_w.max(x + g.w as f64);
            big_h = big_h.max(y + g.h as f64);
        }
    }
    if big_w <= 0.0 {
        return Err("rig: no part with a file".into());
    }
    let k = PREVIEW_W as f64 / big_w;
    let (sw_all, sh_all) = (PREVIEW_W, py_round(big_h * k).max(1) as usize);
    let mut whole = Img::filled(sw_all, sh_all, 3, 150);
    let mut order: Vec<usize> = (0..parts.len()).collect();
    order.sort_by(|&a, &b| {
        let z = |i: usize| parts[i]["z"].as_f64().unwrap_or(0.0);
        z(a).total_cmp(&z(b))
    });
    let mut thumbs: Vec<(usize, Img, Img)> = Vec::new();
    for &i in &order {
        let Some((g, a)) = &ims[i] else { continue };
        let sw = py_round(g.w as f64 * k).max(1) as usize;
        let sh = py_round(g.h as f64 * k).max(1) as usize;
        let (sg, sa) = resize_la(g, a, sw, sh, Filter::Lanczos);
        let (x, y) = pos[i].unwrap();
        pil::paste_ga(&mut whole, &sg, &sa, py_round(x * k), py_round(y * k));
        thumbs.push((i, sg, sa));
    }
    for (i, p) in parts.iter().enumerate() {
        if p["pin"].is_array() {
            let (px, py) = xy(&p["pin"]);
            let (x0, y0) = pos[i].unwrap();
            let (x, y) = ((x0 + px) * k, (y0 + py) * k);
            ring(&mut whole, x, y, [255, 0, 0]);
            let name = p["name"].as_str().unwrap_or("?");
            font::text(
                &mut whole,
                (x + 6.0) as i64,
                (y - 6.0) as i64,
                name,
                [200, 0, 0],
            );
        }
    }
    // Each part apart, on a row below, with its outline box.
    let row_h = 180;
    let mut strip = Img::filled(PREVIEW_W, row_h, 3, 150);
    let mut x = 4usize;
    for (i, g, a) in &thumbs {
        let s = 1f64
            .min((row_h - 20) as f64 / g.h as f64)
            .min(240.0 / g.w as f64);
        let tw = py_round(g.w as f64 * s).max(1) as usize;
        let th = py_round(g.h as f64 * s).max(1) as usize;
        let (tg, ta) = resize_la(g, a, tw, th, Filter::Bicubic);
        if x + tw > PREVIEW_W {
            break;
        }
        pil::paste_ga(&mut strip, &tg, &ta, x as i64, 16);
        let (x0, x1) = (x as i64, (x + tw - 1) as i64);
        let (y0, y1) = (16, (16 + th - 1) as i64);
        let blue = [0, 120, 255];
        line(&mut strip, x0, y0, x1, y0, blue);
        line(&mut strip, x0, y1, x1, y1, blue);
        line(&mut strip, x0, y0, x0, y1, blue);
        line(&mut strip, x1, y0, x1, y1, blue);
        let name = parts[*i]["name"].as_str().unwrap_or("?");
        font::text(&mut strip, x as i64, 4, name, [0, 0, 0]);
        x += tw + 8;
    }
    let mut sheet = Img::filled(PREVIEW_W, sh_all + row_h, 3, 150);
    sheet.data[..whole.data.len()].copy_from_slice(&whole.data);
    sheet.data[whole.data.len()..].copy_from_slice(&strip.data);
    let out = figure_dir.join("sheet.png");
    write_png(&out, &sheet)?;
    println!("wrote {}", out.display());
    Ok(())
}

/// A new cut must not lose the limits that Claude or Mikey set (B-014).
/// The `limit` of each part in the old rig goes into the part of the same
/// name in the new rig, with its `limit_unlocked` (B-017) when that is true.
fn keep_limits(old_path: &Path, rig: &mut Value) {
    let Ok(text) = std::fs::read_to_string(old_path) else {
        return;
    };
    let Ok(old) = serde_json::from_str::<Value>(&text) else {
        return;
    };
    let Some(old_parts) = old["parts"].as_array() else {
        return;
    };
    let Some(parts) = rig["parts"].as_array_mut() else {
        return;
    };
    for part in parts {
        let Some(o) = old_parts.iter().find(|o| o["name"] == part["name"]) else {
            continue;
        };
        if let (Some(limit), Some(obj)) = (o.get("limit"), part.as_object_mut()) {
            obj.insert("limit".into(), limit.clone());
            if o["limit_unlocked"] == json!(true) {
                obj.insert("limit_unlocked".into(), json!(true));
            }
        }
    }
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
