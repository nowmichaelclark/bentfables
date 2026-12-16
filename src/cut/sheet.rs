//! `bent cut sheet`: the parts put back together, to check the cut.

use super::*;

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
pub(super) fn cmd_sheet(figure_dir: &Path) -> Result<(), String> {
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
