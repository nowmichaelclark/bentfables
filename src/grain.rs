//! Paper grain from a seed. The grain is set in stage pixels, so a draft
//! and the master show the same grain at their own sizes.

use crate::format::STAGE_W;
use tiny_skia::Pixmap;

/// A hash of a lattice point to a value from -1 to 1.
fn lattice(seed: u64, layer: u64, x: i64, y: i64) -> f32 {
    let mut z = seed
        ^ layer.wrapping_mul(0x9E37_79B9_7F4A_7C15)
        ^ (x as u64).wrapping_mul(0xBF58_476D_1CE4_E5B9)
        ^ (y as u64).wrapping_mul(0x94D0_49BB_1331_11EB);
    // splitmix64
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^= z >> 31;
    (z >> 40) as f32 / (1u64 << 23) as f32 - 1.0
}

/// Smooth value noise with lattice cells of `cell` stage pixels.
fn noise(seed: u64, layer: u64, sx: f32, sy: f32, cell: f32) -> f32 {
    let (fx, fy) = (sx / cell, sy / cell);
    let (x0, y0) = (fx.floor(), fy.floor());
    let (tx, ty) = (fx - x0, fy - y0);
    let (tx, ty) = (tx * tx * (3.0 - 2.0 * tx), ty * ty * (3.0 - 2.0 * ty));
    let (x0, y0) = (x0 as i64, y0 as i64);
    let a = lattice(seed, layer, x0, y0);
    let b = lattice(seed, layer, x0 + 1, y0);
    let c = lattice(seed, layer, x0, y0 + 1);
    let d = lattice(seed, layer, x0 + 1, y0 + 1);
    let top = a + (b - a) * tx;
    let bottom = c + (d - c) * tx;
    top + (bottom - top) * ty
}

/// The grain of one frame size: a factor for each pixel, about 1.
pub struct Grain {
    factor: Vec<f32>,
}

impl Grain {
    pub fn new(seed: u64, strength: f32, width: u32, height: u32) -> Grain {
        let per_px = STAGE_W / width as f32;
        let mut factor = Vec::with_capacity((width * height) as usize);
        for y in 0..height {
            for x in 0..width {
                let (sx, sy) = ((x as f32 + 0.5) * per_px, (y as f32 + 0.5) * per_px);
                // Fine tooth, then soft blotches, then long fibres.
                let g = 0.55 * noise(seed, 1, sx, sy, 2.5)
                    + 0.30 * noise(seed, 2, sx, sy, 22.0)
                    + 0.15 * noise(seed, 3, sx * 0.25, sy, 30.0);
                factor.push(1.0 + strength * g);
            }
        }
        Grain { factor }
    }

    /// Multiplies each pixel by its grain. The frame must be opaque.
    pub fn apply(&self, pix: &mut Pixmap) {
        for (px, f) in pix.data_mut().chunks_exact_mut(4).zip(&self.factor) {
            for c in &mut px[..3] {
                *c = (*c as f32 * f).round().clamp(0.0, 255.0) as u8;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Same input, same video (CLAUDE.md): the same seed makes the same
    /// grain, and another seed makes another grain.
    #[test]
    fn the_seed_sets_the_grain() {
        let a = Grain::new(7, 0.05, 96, 72);
        assert_eq!(a.factor, Grain::new(7, 0.05, 96, 72).factor);
        assert_ne!(a.factor, Grain::new(8, 0.05, 96, 72).factor);
    }

    /// Each factor stays within the strength of 1, and the grain is not
    /// flat.
    #[test]
    fn the_strength_bounds_the_grain() {
        let g = Grain::new(3, 0.05, 96, 72);
        assert_eq!(g.factor.len(), 96 * 72);
        assert!(g.factor.iter().all(|f| (0.95..=1.05).contains(f)));
        let lo = g.factor.iter().cloned().fold(f32::INFINITY, f32::min);
        let hi = g.factor.iter().cloned().fold(0.0, f32::max);
        assert!(hi - lo > 0.01, "the grain is flat: {lo} to {hi}");
        assert!(Grain::new(3, 0.0, 96, 72).factor.iter().all(|f| *f == 1.0));
    }

    /// The grain is set in stage pixels: a draft pixel has the grain of
    /// the master pixel at the same point of the stage. The draft is one
    /// third of the master's width, so draft x is master 3x + 1.
    #[test]
    fn a_draft_has_the_grain_of_the_master() {
        let (w, h) = (STAGE_W as u32 / 3, 24);
        let draft = Grain::new(5, 0.05, w, h);
        let master = Grain::new(5, 0.05, w * 3, h * 3);
        for y in [0, 7, 23] {
            for x in [0, 1, 400, w - 1] {
                let d = draft.factor[(y * w + x) as usize];
                let m = master.factor[((3 * y + 1) * w * 3 + 3 * x + 1) as usize];
                assert_eq!(d, m, "draft ({x}, {y})");
            }
        }
    }

    /// `apply` multiplies the colour, keeps the alpha and clamps at 255.
    #[test]
    fn apply_multiplies_and_clamps() {
        let g = Grain {
            factor: vec![1.5, 0.5],
        };
        let mut pix = Pixmap::new(2, 1).unwrap();
        pix.data_mut()
            .copy_from_slice(&[200, 100, 10, 255, 200, 100, 11, 255]);
        g.apply(&mut pix);
        assert_eq!(pix.data(), &[255, 150, 15, 255, 100, 50, 6, 255]);
    }
}
