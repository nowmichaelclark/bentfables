//! `bent cut parts`: cuts each part at full size and writes the rig.

use super::*;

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
pub(super) fn percentile(sorted: &mut [f32], q: f64) -> f64 {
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
pub(super) fn num_add(a: &Value, b: i64) -> Value {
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

pub(super) fn cmd_parts(figure_dir: &Path) -> Result<(), String> {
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
    // What each part takes from the rest part: its `hole`, or its polygon.
    // With a hole that ends at the joint's cut line, the rest part keeps its
    // own paper under the part's round end, so no gap opens when it turns.
    let mut holes: Vec<Option<Plane>> = (0..all.len()).map(|_| None).collect();
    for &i in &cut_idx {
        if !is_rest(i) && all[i]["hole"].is_array() {
            let pts = points(&all[i]["hole"], names[i])?;
            holes[i] = Some(polygon_plane(&pil_points(&pts), w, h));
        }
    }
    // The part's own polygon mask in a window of the picture.
    let plain = |i: usize, win: Rect| -> Img {
        if let Some(p) = &planes[i] {
            return p.sample(win);
        }
        let mut out = Img::filled(win.2 - win.0, win.3 - win.1, 1, 255);
        for p in holes
            .iter()
            .zip(&planes)
            .filter_map(|(h, p)| h.as_ref().or(p.as_ref()))
        {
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

/// Packs grey and alpha into one "LA" picture. Under alpha 0 the grey is 0,
/// so that no hidden photo shows in a viewer that ignores alpha.
pub(super) fn pack_la(grey: &Img, alpha: &Img) -> Img {
    let mut out = Img::new(alpha.w, alpha.h, 2);
    for (k, px) in out.data.chunks_exact_mut(2).enumerate() {
        let a = alpha.data[k];
        px[0] = if a == 0 { 0 } else { grey.data[k] };
        px[1] = a;
    }
    out
}

/// A new cut must not lose the limits that Claude or Mikey set (B-014).
/// The `limit` of each part in the old rig goes into the part of the same
/// name in the new rig, with its `limit_unlocked` (B-017) when that is true.
pub(super) fn keep_limits(old_path: &Path, rig: &mut Value) {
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
