//! `bent cut ink` (B-049): the mask of an ink drawing, with no model. The
//! model takes white fur on white paper for background. So this fills the
//! page from its edge up to the ink: what the fill cannot reach is the
//! figure. A copy of `silhouette` and `filled` of `tools/puppets.py`.

use super::pil::{self, Filter, Img};
use super::{brush, load_source, read_json, write_png, write_preview};
use std::path::Path;

/// The width of the small copy that the fill works on.
const W: usize = 960;
/// A grey below this is ink.
const INK: f32 = 170.0;

/// The picture `w` pixels wide or less: each pixel is a mean of its area.
fn small(grey: &Img, w: usize) -> (usize, usize, Vec<f32>) {
    let w = w.min(grey.w);
    let h = ((grey.h * w) as f64 / grey.w as f64).round().max(1.0) as usize;
    let mut out = vec![0.0; w * h];
    for y in 0..h {
        let (y0, y1) = (y * grey.h / h, ((y + 1) * grey.h).div_ceil(h));
        for x in 0..w {
            let (x0, x1) = (x * grey.w / w, ((x + 1) * grey.w).div_ceil(w));
            let mut sum = 0u32;
            for r in y0..y1 {
                sum += (x0..x1)
                    .map(|c| u32::from(grey.data[r * grey.w + c]))
                    .sum::<u32>();
            }
            out[y * w + x] = sum as f32 / ((y1 - y0) * (x1 - x0)) as f32;
        }
    }
    (w, h, out)
}

/// The figure of an ink drawing. `gap` closes gaps in the outline, in
/// pixels of the small copy: more also fills the space between legs.
pub fn mask(picture: &Img, gap: usize) -> Img {
    let (w, h, grey) = small(&picture.to_l(), W);
    let ink = Img {
        w,
        h,
        ch: 1,
        data: grey
            .iter()
            .map(|&v| if v < INK { 255 } else { 0 })
            .collect(),
    };
    let mut wall = ink.clone();
    if gap > 0 {
        pil::max_filter(&mut wall, 2 * gap + 1);
    }
    // The fill goes round the page too, so that a figure on one edge does
    // not cut the paper in two.
    let (pw, ph) = (w + 2, h + 2);
    let open = |x: usize, y: usize| {
        let inside = (1..=w).contains(&x) && (1..=h).contains(&y);
        !inside || wall.data[(y - 1) * w + x - 1] == 0
    };
    let mut seen = vec![false; pw * ph];
    let mut todo = vec![(0usize, 0usize)];
    seen[0] = true;
    while let Some((x, y)) = todo.pop() {
        let near = [
            (x.wrapping_sub(1), y),
            (x + 1, y),
            (x, y.wrapping_sub(1)),
            (x, y + 1),
        ];
        for (a, b) in near {
            if a < pw && b < ph && !seen[b * pw + a] && open(a, b) {
                seen[b * pw + a] = true;
                todo.push((a, b));
            }
        }
    }
    let mut page = Img::new(w, h, 1);
    for y in 0..h {
        for x in 0..w {
            page.data[y * w + x] = if seen[(y + 1) * pw + x + 1] { 255 } else { 0 };
        }
    }
    if gap > 0 {
        pil::max_filter(&mut page, 2 * gap + 1);
    }
    for (p, i) in page.data.iter_mut().zip(&ink.data) {
        *p = if *p > 0 && *i == 0 { 0 } else { 255 };
    }
    let mut out = pil::resize(&page, picture.w, picture.h, Filter::Bicubic);
    out.threshold(127);
    out
}

pub fn cmd_ink(figure_dir: &Path, gap: usize, grid: usize) -> Result<(), String> {
    let path = figure_dir.join("cut.json");
    let mut cut = read_json(&path)?;
    let img = load_source(&cut, figure_dir)?;
    let m = mask(&img, gap);
    let share = m.data.iter().filter(|&&v| v > 127).count() as f64 / m.data.len() as f64;
    if !(0.005..0.97).contains(&share) {
        return Err(
            "this is not an ink drawing on clear paper: the paper is dark, or the outline is open"
                .into(),
        );
    }
    write_png(&figure_dir.join("mask.png"), &m)?;
    // No fringe step: the white at the edge is the drawing's own paper.
    cut["options"]["mask"] = format!("fill from the edge, gap {gap}").into();
    cut["options"]["fringe"] = false.into();
    crate::backdrop::write_json(&path, &cut)?;
    let mut fixed = m;
    brush::apply(&mut fixed, &brush::read(figure_dir)?);
    write_preview(&img, &fixed, &figure_dir.join("preview.png"), grid)?;
    println!(
        "wrote {} (ink, gap {gap}) and preview.png",
        figure_dir.join("mask.png").display()
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A ring of ink with white in it, with a small gap in its outline.
    fn ring(gap: f64) -> Img {
        let mut p = Img::filled(1000, 800, 3, 255);
        for y in 0..800 {
            for x in 0..1000 {
                let (dx, dy) = (x as f64 - 500.0, y as f64 - 400.0);
                let r = dx.hypot(dy);
                if (200.0..212.0).contains(&r) && !(dx > 0.0 && dy.abs() < gap / 2.0) {
                    let o = (y * 1000 + x) * 3;
                    p.data[o..o + 3].fill(20);
                }
            }
        }
        p
    }

    #[test]
    fn the_white_inside_an_ink_outline_is_the_figure() {
        for gap in [0.0, 6.0] {
            let m = mask(&ring(gap), 4);
            let at = |x: usize, y: usize| m.data[y * 1000 + x];
            assert_eq!((at(500, 400), at(5, 5), at(750, 400)), (255, 0, 0), "{gap}");
        }
        // An open outline: the paper runs in, until the gap is closed.
        let at = |m: &Img| m.data[400 * 1000 + 500];
        assert_eq!(at(&mask(&ring(24.0), 4)), 0);
        assert_eq!(at(&mask(&ring(24.0), 14)), 255);
    }
}
