//! The paper patch (B-026, D18). When a part is cut out of the middle of
//! another part (an arm over the chest), the part below has a hole. A
//! flat grey paper patch fills it, as a hand-made cutout would. No AI fill
//! (D6): the patch is one grey, with no detail.
//!
//! A hole is the place of an upper part's polygon in the figure, where
//! the part below has no paper, and that the part below closes in on all
//! 8 sides. So an arm that hangs beside the body leaves no patch: its
//! place opens to the background.
//!
//! The first grey is the median of the part's own pixels in a thin ring
//! around the hole. A part in cut.json can set `"patch"`: a grey (0 black,
//! 1 white) or `false` (the hole stays open).

/// One upper part that may leave a hole.
pub struct Over {
    pub name: String,
    /// The grey of the patch. None: pick it from around the hole.
    pub grey: Option<f64>,
    /// The part's polygon in the window (255 inside).
    pub region: Vec<u8>,
}

/// The patch under one upper part.
pub struct Patched {
    pub name: String,
    pub grey: f64,
    /// The grey came from the pixels around the hole.
    pub picked: bool,
    pub px: usize,
}

/// The width of the ring that the first grey comes from, in px.
const RING: i64 = 3;

/// The 8 directions of the enclosure test.
const DIRS: [(i64, i64); 8] = [
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
    (1, 1),
    (1, -1),
    (-1, 1),
    (-1, -1),
];

/// Finds the holes in a window of `w` x `h` px. `alpha` is the lower
/// part's alpha, `figure` the figure's mask (both 0 to 255), and `grey` the
/// black and white picture, all in the window. Returns the patch grey of
/// each pixel (None: no patch), and one line for each upper part that has
/// a patch.
pub fn find(
    w: usize,
    h: usize,
    alpha: &[u8],
    figure: &[u8],
    grey: &[u8],
    over: &[Over],
) -> (Vec<Option<u8>>, Vec<Patched>) {
    let n = w * h;
    let mut out: Vec<Option<u8>> = vec![None; n];
    let mut lines = Vec::new();
    let paper = |k: usize| alpha[k] >= 128;
    let open = |k: usize| alpha[k] < 128 && figure[k] >= 128;
    // Each pixel belongs to the first upper part that has it.
    let mut taken = vec![false; n];
    for o in over {
        let mut mine = vec![false; n];
        let mut count = 0;
        for k in 0..n {
            if taken[k] || o.region[k] == 0 || !open(k) {
                continue;
            }
            taken[k] = true;
            let (x, y) = ((k % w) as i64, (k / w) as i64);
            let closed = DIRS.iter().all(|&(dx, dy)| {
                let (mut qx, mut qy) = (x + dx, y + dy);
                while qx >= 0 && qy >= 0 && (qx as usize) < w && (qy as usize) < h {
                    let q = qy as usize * w + qx as usize;
                    if paper(q) {
                        return true;
                    }
                    if !open(q) {
                        return false;
                    }
                    qx += dx;
                    qy += dy;
                }
                false
            });
            if closed {
                mine[k] = true;
                count += 1;
            }
        }
        if count == 0 {
            continue;
        }
        let (grey_v, picked) = match o.grey {
            Some(g) => (g.clamp(0.0, 1.0), false),
            None => (ring_median(w, h, &mine, alpha, grey), true),
        };
        let byte = (grey_v * 255.0).round() as u8;
        for (k, m) in mine.iter().enumerate() {
            if *m {
                out[k] = Some(byte);
            }
        }
        lines.push(Patched {
            name: o.name.clone(),
            grey: grey_v,
            picked,
            px: count,
        });
    }
    (out, lines)
}

/// The median grey (0 to 1) of the lower part's own paper in a ring of
/// `RING` px around the hole. Mid grey if the ring is empty.
fn ring_median(w: usize, h: usize, hole: &[bool], alpha: &[u8], grey: &[u8]) -> f64 {
    let mut ring = vec![false; w * h];
    for (k, &m) in hole.iter().enumerate() {
        if !m {
            continue;
        }
        let (x, y) = ((k % w) as i64, (k / w) as i64);
        for dy in -RING..=RING {
            for dx in -RING..=RING {
                let (qx, qy) = (x + dx, y + dy);
                if qx >= 0 && qy >= 0 && (qx as usize) < w && (qy as usize) < h {
                    let q = qy as usize * w + qx as usize;
                    if alpha[q] >= 250 && !hole[q] {
                        ring[q] = true;
                    }
                }
            }
        }
    }
    let mut v: Vec<u8> = (0..w * h).filter(|&k| ring[k]).map(|k| grey[k]).collect();
    if v.is_empty() {
        return 0.5;
    }
    let mid = v.len() / 2;
    let (_, m, _) = v.select_nth_unstable(mid);
    // Two decimals, so that cut.json and the app show a short number.
    ((*m as f64 / 255.0) * 100.0).round() / 100.0
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A 20 x 20 window: the figure fills it, the lower part has a square
    /// hole at 5..10 (closed), and a notch at the right edge (open).
    fn window() -> (usize, usize, Vec<u8>, Vec<u8>, Vec<u8>, Vec<u8>) {
        let (w, h) = (20, 20);
        let mut alpha = vec![255u8; w * h];
        let mut region = vec![0u8; w * h];
        for y in 0..h {
            for x in 0..w {
                let hole = (5..10).contains(&x) && (5..10).contains(&y);
                let notch = x >= 15 && (5..10).contains(&y);
                if hole || notch {
                    alpha[y * w + x] = 0;
                    region[y * w + x] = 255;
                }
            }
        }
        let figure = vec![255u8; w * h];
        let grey = vec![102u8; w * h];
        (w, h, alpha, figure, grey, region)
    }

    #[test]
    fn a_closed_hole_gets_a_patch_and_an_open_notch_does_not() {
        let (w, h, alpha, figure, grey, region) = window();
        let over = [Over {
            name: "arm".into(),
            grey: None,
            region,
        }];
        let (out, lines) = find(w, h, &alpha, &figure, &grey, &over);
        assert_eq!(lines.len(), 1);
        assert_eq!(lines[0].px, 25, "only the closed hole");
        assert!(lines[0].picked);
        assert_eq!(lines[0].grey, 0.4, "the ring is all 102 of 255");
        assert_eq!(out[7 * w + 7], Some(102));
        assert_eq!(out[7 * w + 17], None, "the notch opens to the edge");
    }

    #[test]
    fn a_set_grey_wins_over_the_picked_one() {
        let (w, h, alpha, figure, grey, region) = window();
        let over = [Over {
            name: "arm".into(),
            grey: Some(1.0),
            region,
        }];
        let (out, lines) = find(w, h, &alpha, &figure, &grey, &over);
        assert!(!lines[0].picked);
        assert_eq!(out[7 * w + 7], Some(255));
    }

    #[test]
    fn a_hole_in_the_photo_stays_a_hole() {
        // The background shows through the figure there: no patch.
        let (w, h, alpha, mut figure, grey, region) = window();
        for y in 5..10 {
            for x in 5..10 {
                figure[y * w + x] = 0;
            }
        }
        let over = [Over {
            name: "arm".into(),
            grey: None,
            region,
        }];
        let (_, lines) = find(w, h, &alpha, &figure, &grey, &over);
        assert!(lines.is_empty());
    }
}
