//! The camera of a scene (B-042, D42): where it looks and how close it
//! is, from the `camera` keys of the scene file.
//!
//! Each cast member keeps a copy of the camera (one `Arc`) and its own
//! depth, so that every drawing of a member goes through the camera.

use crate::anim::Track;
use crate::format::{CameraKey, STAGE_W};
use tiny_skia::Transform;

/// The middle of the stage: where a camera without keys looks.
pub const MIDDLE: [f32; 2] = [STAGE_W / 2.0, STAGE_W * 3.0 / 8.0];

#[derive(Debug, Default, Clone)]
pub struct Camera {
    at: Track,
    zoom: Track,
}

impl Camera {
    pub fn new(keys: &[CameraKey]) -> Camera {
        let mut c = Camera::default();
        for k in keys {
            if let Some(at) = k.at {
                c.at.push(k.t, k.ease, at);
            }
            if let Some(z) = k.zoom {
                c.zoom.push(k.t, k.ease, [z, 0.0]);
            }
        }
        c.at.finish();
        c.zoom.finish();
        c
    }

    pub fn is_empty(&self) -> bool {
        self.at.is_empty() && self.zoom.is_empty()
    }

    /// The stage point in the middle of the frame, and the zoom.
    pub fn at(&self, t: f32) -> ([f32; 2], f32) {
        (self.at.at(t, MIDDLE), self.zoom.at(t, [1.0, 0.0])[0])
    }

    /// How much bigger a member at `depth` looks at time `t`.
    pub fn scale(&self, t: f32, depth: f32) -> f32 {
        self.at(t).1.powf(depth)
    }

    /// Takes the stage to the frame, for a member at `depth`: 1 goes with
    /// the camera, 0 stays fixed to the frame, 0.35 is a far background.
    pub fn view(&self, t: f32, depth: f32) -> Transform {
        let (at, _) = self.at(t);
        let z = self.scale(t, depth);
        Transform::from_translate(MIDDLE[0], MIDDLE[1])
            .pre_scale(z, z)
            .pre_translate(
                -MIDDLE[0] - (at[0] - MIDDLE[0]) * depth,
                -MIDDLE[1] - (at[1] - MIDDLE[1]) * depth,
            )
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::format::Ease;

    fn key(t: f32, at: Option<[f32; 2]>, zoom: Option<f32>, ease: Ease) -> CameraKey {
        CameraKey { t, at, zoom, ease }
    }

    fn map(tr: Transform, x: f32, y: f32) -> (f32, f32) {
        let mut p = [tiny_skia::Point::from_xy(x, y)];
        tr.map_points(&mut p);
        (p[0].x, p[0].y)
    }

    #[test]
    fn the_point_that_it_looks_at_is_in_the_middle_of_the_frame() {
        let c = Camera::new(&[key(0.0, Some([500.0, 700.0]), Some(2.0), Ease::Step)]);
        assert_eq!(map(c.view(0.0, 1.0), 500.0, 700.0), (1440.0, 1080.0));
        // Twice as close: 100 pixels of the stage are 200 in the frame.
        assert_eq!(map(c.view(0.0, 1.0), 600.0, 700.0), (1640.0, 1080.0));
    }

    #[test]
    fn depth_0_does_not_move_and_a_far_member_moves_less() {
        let c = Camera::new(&[key(0.0, Some([1640.0, 1080.0]), Some(1.0), Ease::Step)]);
        assert_eq!(map(c.view(0.0, 0.0), 300.0, 400.0), (300.0, 400.0));
        assert_eq!(map(c.view(0.0, 1.0), 1440.0, 1080.0), (1240.0, 1080.0));
        assert_eq!(map(c.view(0.0, 0.5), 1440.0, 1080.0), (1340.0, 1080.0));
    }

    #[test]
    fn it_moves_between_keys_and_cuts_on_a_step() {
        let c = Camera::new(&[
            key(0.0, None, Some(1.0), Ease::Step),
            key(2.0, None, Some(2.0), Ease::Linear),
            key(3.0, None, Some(1.0), Ease::Step),
        ]);
        assert_eq!(c.at(1.0).1, 1.5);
        assert_eq!(c.at(2.9).1, 2.0);
        assert_eq!(c.at(3.0).1, 1.0);
    }
}
