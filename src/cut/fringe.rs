//! The fringe step of `bent cut parts` (B-015): it removes the light paper
//! of the photo from the fine hairs at the figure's edge, and keeps the
//! hairs.
//!
//! The mask of the model is soft at fine hairs, so the hard cut keeps the
//! paper between the hairs. After the black and white stretch, that paper
//! is near white, and it shows as a white fringe on a dark background.
//!
//! Near the edge (in a band of `band` px inside the figure), each pixel is
//! a mix of the paper colour P and a figure colour. The step estimates:
//!
//! - P: the mean colour of the background pixels near it (mask 0), in a
//!   coarse grid with bilinear steps;
//! - the ink colour I: the 2nd percentile of each channel in the figure.
//!
//! The pixel's alpha is the largest of two numbers: how far it is from P
//! toward I (a dark hair), and how far it is off that line (a colour that is
//! not paper, as the skunk's tan fur), divided by `chroma`. Then its colour
//! is unmixed: C' = P + (C - P) / alpha. This is a foreground colour
//! estimate from the pixel and the pixels near it, not AI fill (D6). The
//! alpha goes back to 1 over the inner half of the band, so the inside of
//! the figure does not change.

use super::pil::Img;

/// The options of cut.json `options.fringe`.
pub struct Fringe {
    /// The width of the edge band in picture px.
    pub band: f32,
    /// The colour distance (0 to 255 per channel) at which a pixel that is
    /// not on the paper-to-ink line counts as solid figure.
    pub chroma: f32,
}

/// The default band: this part of the picture's long side. It gave 30 px
/// on the skunk (5792 px), the first figure it was tuned on.
pub const BAND_OF_SIDE: f64 = 0.0052;
/// The default colour distance.
pub const CHROMA: f64 = 15.0;

impl Fringe {
    /// The options from cut.json `options.fringe`: missing or `true` gives
    /// the defaults, `false` or a band of 0 turns the step off, and an
    /// object can set `band` (px) and `chroma`.
    pub fn from_json(v: &serde_json::Value, long_side: usize) -> Option<Fringe> {
        let band = (long_side as f64 * BAND_OF_SIDE).round().max(2.0);
        let f = match v {
            serde_json::Value::Bool(false) => return None,
            serde_json::Value::Object(_) => Fringe {
                band: v["band"].as_f64().unwrap_or(band) as f32,
                chroma: v["chroma"].as_f64().unwrap_or(CHROMA) as f32,
            },
            _ => Fringe {
                band: band as f32,
                chroma: CHROMA as f32,
            },
        };
        (f.band > 0.0).then_some(f)
    }
}

/// The coarse grid step for the paper colour, in picture px.
const CELL: usize = 8;
/// The radius of the paper mean, in cells (about 48 px).
const PAPER_R: usize = 6;
/// The smallest alpha that is unmixed. Below it the colour stays.
const MIN_A: f32 = 0.02;

/// Changes `rgb` in place (the edge colours are unmixed) and returns the
/// edge alpha (one channel, 255 = keep). `hard` is the figure's hard mask
/// after the smoothing of `crisp` (255 inside), and `soft` the model's mask.
pub fn apply(rgb: &mut Img, soft: &Img, hard: &Img, opt: &Fringe) -> Img {
    let (w, h) = (rgb.w, rgb.h);
    assert!(rgb.ch == 3 && soft.ch == 1 && hard.ch == 1);
    assert!((soft.w, soft.h, hard.w, hard.h) == (w, h, w, h));
    let mut edge = Img::filled(w, h, 1, 255);
    if opt.band <= 0.0 {
        return edge;
    }
    let dist = chamfer(hard, opt.band);
    let paper = PaperGrid::new(rgb, soft);
    let ink = ink_colour(rgb, soft);
    let band = opt.band;
    let chroma = opt.chroma.max(1.0);
    for y in 0..h {
        for x in 0..w {
            let k = y * w + x;
            let d = dist[k];
            // d is 0 outside the hard mask too: the soft rim of `crisp`
            // reaches 1 px out there, so those pixels get the step as well.
            if d >= band {
                continue;
            }
            let p = paper.at(x, y);
            let px = &mut rgb.data[3 * k..3 * k + 3];
            let c = [px[0] as f32, px[1] as f32, px[2] as f32];
            let v = [ink[0] - p[0], ink[1] - p[1], ink[2] - p[2]];
            let len2 = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).max(1.0);
            let q = [c[0] - p[0], c[1] - p[1], c[2] - p[2]];
            let t = (q[0] * v[0] + q[1] * v[1] + q[2] * v[2]) / len2;
            let off = [q[0] - t * v[0], q[1] - t * v[1], q[2] - t * v[2]];
            let perp = (off[0] * off[0] + off[1] * off[1] + off[2] * off[2]).sqrt();
            let a = t.max(perp / chroma).clamp(0.0, 1.0);
            // 1 at the edge, 0 at the inner end of the band.
            let ramp = ((band - d) / (band / 2.0)).clamp(0.0, 1.0);
            let a = 1.0 - ramp * (1.0 - a);
            if (MIN_A..1.0).contains(&a) {
                for i in 0..3 {
                    px[i] = (p[i] + q[i] / a).clamp(0.0, 255.0).round() as u8;
                }
            }
            edge.data[k] = (a * 255.0).round() as u8;
        }
    }
    edge
}

/// The distance in px from each pixel inside `hard` to the nearest pixel
/// outside it (a 3-4 chamfer, so about 4% off), 0 outside, and capped at
/// `cap`.
fn chamfer(hard: &Img, cap: f32) -> Vec<f32> {
    let (w, h) = (hard.w, hard.h);
    let big = ((cap * 3.0).ceil() as u32 + 4).min(u16::MAX as u32) as u16;
    let mut d: Vec<u16> = hard
        .data
        .iter()
        .map(|&v| if v >= 128 { big } else { 0 })
        .collect();
    let step = |d: &mut Vec<u16>, k: usize, j: usize, c: u16| {
        let n = d[j].saturating_add(c);
        if n < d[k] {
            d[k] = n;
        }
    };
    for y in 0..h {
        for x in 0..w {
            let k = y * w + x;
            if d[k] == 0 {
                continue;
            }
            if x > 0 {
                step(&mut d, k, k - 1, 3);
            }
            if y > 0 {
                step(&mut d, k, k - w, 3);
                if x > 0 {
                    step(&mut d, k, k - w - 1, 4);
                }
                if x + 1 < w {
                    step(&mut d, k, k - w + 1, 4);
                }
            }
        }
    }
    for y in (0..h).rev() {
        for x in (0..w).rev() {
            let k = y * w + x;
            if d[k] == 0 {
                continue;
            }
            if x + 1 < w {
                step(&mut d, k, k + 1, 3);
            }
            if y + 1 < h {
                step(&mut d, k, k + w, 3);
                if x + 1 < w {
                    step(&mut d, k, k + w + 1, 4);
                }
                if x > 0 {
                    step(&mut d, k, k + w - 1, 4);
                }
            }
        }
    }
    d.into_iter().map(|v| v as f32 / 3.0).collect()
}

/// The 2nd percentile of each channel of the pixels inside the mask.
fn ink_colour(rgb: &Img, soft: &Img) -> [f32; 3] {
    let mut hist = [[0u64; 256]; 3];
    let mut n = 0u64;
    for (p, &m) in rgb.data.chunks_exact(3).zip(&soft.data) {
        if m > 128 {
            n += 1;
            for i in 0..3 {
                hist[i][p[i] as usize] += 1;
            }
        }
    }
    let goal = n / 50;
    let mut out = [0.0; 3];
    for i in 0..3 {
        let mut sum = 0;
        for (v, &c) in hist[i].iter().enumerate() {
            sum += c;
            if sum > goal {
                out[i] = v as f32;
                break;
            }
        }
    }
    out
}

/// The mean colour of the background (mask 0) near each pixel.
struct PaperGrid {
    gw: usize,
    gh: usize,
    mean: Vec<[f32; 3]>,
}

impl PaperGrid {
    fn new(rgb: &Img, soft: &Img) -> PaperGrid {
        let (w, h) = (rgb.w, rgb.h);
        let (gw, gh) = (w.div_ceil(CELL), h.div_ceil(CELL));
        // The sums of each cell: r, g, b and the count.
        let mut cell = vec![[0u64; 4]; gw * gh];
        let mut all = [0u64; 4];
        for y in 0..h {
            for x in 0..w {
                let k = y * w + x;
                if soft.data[k] != 0 {
                    continue;
                }
                let c = &mut cell[(y / CELL) * gw + x / CELL];
                for i in 0..3 {
                    c[i] += rgb.data[3 * k + i] as u64;
                    all[i] += rgb.data[3 * k + i] as u64;
                }
                c[3] += 1;
                all[3] += 1;
            }
        }
        let fallback = if all[3] > 0 {
            [0, 1, 2].map(|i| all[i] as f32 / all[3] as f32)
        } else {
            [255.0; 3]
        };
        // A box sum over the cells, in two passes.
        let r = PAPER_R as i64;
        let mut rows = vec![[0u64; 4]; gw * gh];
        for gy in 0..gh {
            for gx in 0..gw {
                let mut s = [0u64; 4];
                for x in (gx as i64 - r).max(0)..=(gx as i64 + r).min(gw as i64 - 1) {
                    let c = cell[gy * gw + x as usize];
                    for i in 0..4 {
                        s[i] += c[i];
                    }
                }
                rows[gy * gw + gx] = s;
            }
        }
        let mut mean = vec![fallback; gw * gh];
        for gy in 0..gh {
            for gx in 0..gw {
                let mut s = [0u64; 4];
                for y in (gy as i64 - r).max(0)..=(gy as i64 + r).min(gh as i64 - 1) {
                    let c = rows[y as usize * gw + gx];
                    for i in 0..4 {
                        s[i] += c[i];
                    }
                }
                if s[3] > 0 {
                    mean[gy * gw + gx] = [0, 1, 2].map(|i| s[i] as f32 / s[3] as f32);
                }
            }
        }
        PaperGrid { gw, gh, mean }
    }

    /// The paper colour at a pixel: bilinear between the cell centres.
    fn at(&self, x: usize, y: usize) -> [f32; 3] {
        let fx = ((x as f32 + 0.5) / CELL as f32 - 0.5).clamp(0.0, (self.gw - 1) as f32);
        let fy = ((y as f32 + 0.5) / CELL as f32 - 0.5).clamp(0.0, (self.gh - 1) as f32);
        let (x0, y0) = (fx.floor() as usize, fy.floor() as usize);
        let (x1, y1) = ((x0 + 1).min(self.gw - 1), (y0 + 1).min(self.gh - 1));
        let (tx, ty) = (fx - x0 as f32, fy - y0 as f32);
        let g = |x: usize, y: usize| self.mean[y * self.gw + x];
        let (a, b, c, d) = (g(x0, y0), g(x1, y0), g(x0, y1), g(x1, y1));
        [0, 1, 2].map(|i| {
            let top = a[i] + (b[i] - a[i]) * tx;
            let bot = c[i] + (d[i] - c[i]) * tx;
            top + (bot - top) * ty
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A dark disc on light paper, with paper pixels inside the cut edge
    /// and one dark hair that crosses the edge.
    #[test]
    fn paper_at_the_edge_goes_and_the_hair_stays() {
        let (w, h) = (64, 64);
        let mut rgb = Img::filled(w, h, 3, 0);
        let mut soft = Img::new(w, h, 1);
        let paper = [200u8, 180, 160];
        let ink = [40u8, 35, 30];
        for y in 0..h {
            for x in 0..w {
                let k = y * w + x;
                let r = ((x as f32 - 32.0).powi(2) + (y as f32 - 32.0).powi(2)).sqrt();
                // The figure is ink to r 14, paper from 14 to 20 (the bad
                // part of the cut), and the cut goes to r 20.
                let c = if r < 14.0 || x == 32 { ink } else { paper };
                rgb.data[3 * k..3 * k + 3].copy_from_slice(&c);
                soft.data[k] = if r < 20.0 { 255 } else { 0 };
            }
        }
        let hard = soft.clone();
        let edge = apply(
            &mut rgb,
            &soft,
            &hard,
            &Fringe {
                band: 10.0,
                chroma: 15.0,
            },
        );
        let at = |x: usize, y: usize| edge.data[y * w + x];
        assert!(at(32 + 18, 32) < 10, "paper at the edge must go");
        assert_eq!(at(32, 32 + 18), 255, "the hair must stay");
        assert_eq!(at(32, 32), 255, "the inside does not change");
    }

    #[test]
    fn the_default_is_on_and_scales_with_the_picture() {
        use serde_json::json;
        let f = Fringe::from_json(&serde_json::Value::Null, 5792).unwrap();
        assert_eq!((f.band, f.chroma), (30.0, 15.0));
        assert_eq!(Fringe::from_json(&json!(true), 1000).unwrap().band, 5.0);
        assert!(Fringe::from_json(&json!(false), 5792).is_none());
        assert!(Fringe::from_json(&json!({"band": 0}), 5792).is_none());
        let g = Fringe::from_json(&json!({"chroma": 20}), 5792).unwrap();
        assert_eq!((g.band, g.chroma), (30.0, 20.0));
    }

    #[test]
    fn a_band_of_0_changes_nothing() {
        let mut rgb = Img::filled(8, 8, 3, 200);
        let soft = Img::filled(8, 8, 1, 255);
        let before = rgb.data.clone();
        let e = apply(
            &mut rgb,
            &soft,
            &soft,
            &Fringe {
                band: 0.0,
                chroma: 15.0,
            },
        );
        assert!(e.data.iter().all(|&v| v == 255));
        assert_eq!(rgb.data, before);
    }
}
