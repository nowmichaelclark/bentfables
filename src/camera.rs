//! The camera of a scene (B-042, D42): where it looks and how close it
//! is, from the `camera` keys of the scene file.
//!
//! Each cast member keeps a copy of the camera (one `Arc`) and its own
//! depth, so that every drawing of a member goes through the camera.

use crate::anim::Track;
use crate::format::{CameraKey, STAGE_W};
use serde_json::{Map, Value, json};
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

/// The channels of a camera key in the scene file.
pub const CHANNELS: [&str; 2] = ["at", "zoom"];

/// Two camera keys have the same time if they are this close.
const SAME_T: f64 = 0.0005;

fn round_to(v: f64, k: f64) -> f64 {
    (v * k).round() / k
}

/// The time of a camera key, in seconds.
pub fn key_time(k: &Value) -> f64 {
    k.get("t").and_then(Value::as_f64).unwrap_or(f64::NAN)
}

fn near(k: &Value, t: f64) -> bool {
    (key_time(k) - t).abs() <= SAME_T
}

/// Puts the camera keys in time order.
pub fn sort_keys(keys: &mut [Value]) {
    keys.sort_by(|a, b| key_time(a).total_cmp(&key_time(b)));
}

/// Sets the camera at time `t` in the `camera` list of a scene: `at`,
/// `zoom` or both. A value that is there already at that time is
/// replaced. The app and `bent scene camera add` both use it.
pub fn set_key(
    keys: &mut Vec<Value>,
    t: f64,
    at: Option<[f64; 2]>,
    zoom: Option<f64>,
    ease: &str,
) -> Result<(), String> {
    if at.is_none() && zoom.is_none() {
        return Err("a camera key needs a place, a zoom or both".into());
    }
    if zoom.is_some_and(|z| z <= 0.0) {
        return Err("the zoom must be above 0".into());
    }
    let mut new = Map::new();
    new.insert("t".into(), json!(t));
    if let Some([x, y]) = at {
        new.insert("at".into(), json!([round_to(x, 100.0), round_to(y, 100.0)]));
    }
    if let Some(z) = zoom {
        new.insert("zoom".into(), json!(round_to(z, 10000.0)));
    }
    new.insert("ease".into(), json!(ease));
    for k in keys.iter_mut().filter(|k| near(k, t)) {
        if let Some(k) = k.as_object_mut() {
            k.retain(|f, _| !(CHANNELS.contains(&f.as_str()) && new.contains_key(f)));
        }
    }
    keys.retain(|k| CHANNELS.iter().any(|c| k.get(*c).is_some()));
    keys.push(Value::Object(new));
    sort_keys(keys);
    Ok(())
}

/// Moves the camera key at time `t` to time `to`.
pub fn move_key(keys: &mut [Value], t: f64, to: f64) -> Result<(), String> {
    if (t - to).abs() > SAME_T && keys.iter().any(|k| near(k, to)) {
        return Err(format!("there is a camera key at {to} s already"));
    }
    let mut n = 0;
    for k in keys.iter_mut().filter(|k| near(k, t)) {
        k["t"] = json!(to);
        n += 1;
    }
    if n == 0 {
        return Err(format!("no camera key at {t} s"));
    }
    sort_keys(keys);
    Ok(())
}

/// Takes the camera key at time `t` away.
pub fn delete_key(keys: &mut Vec<Value>, t: f64) -> Result<(), String> {
    let before = keys.len();
    keys.retain(|k| !near(k, t));
    if keys.len() == before {
        return Err(format!("no camera key at {t} s"));
    }
    Ok(())
}

/// Sets how much the camera moves member `name` of the `cast` list: 1 is
/// the stage, less is farther away, 0 is fixed to the frame. Returns the
/// depth as the scene keeps it. The app and `bent scene cast depth` use
/// it.
pub fn set_depth(cast: &mut [Value], name: &str, depth: f64) -> Result<f64, String> {
    let d = round_to(depth, 1000.0);
    let m = cast
        .iter_mut()
        .find(|m| m.get("name").and_then(Value::as_str) == Some(name))
        .and_then(Value::as_object_mut)
        .ok_or(format!("no cast member {name:?}"))?;
    if d == 1.0 {
        m.remove("depth");
    } else {
        m.insert("depth".into(), json!(d));
    }
    Ok(d)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::format::Ease;

    #[test]
    fn the_keys_of_the_scene_file_are_set_moved_and_deleted() {
        let mut k = Vec::new();
        set_key(&mut k, 2.0, None, Some(2.0), "step").unwrap();
        set_key(&mut k, 1.0, Some([10.0, 20.0]), Some(1.5), "inout").unwrap();
        // A new zoom replaces only the zoom at that time.
        set_key(&mut k, 1.0, None, Some(3.0), "linear").unwrap();
        assert_eq!(
            k,
            [
                json!({"t": 1.0, "at": [10.0, 20.0], "ease": "inout"}),
                json!({"t": 1.0, "zoom": 3.0, "ease": "linear"}),
                json!({"t": 2.0, "zoom": 2.0, "ease": "step"}),
            ]
        );
        assert!(set_key(&mut k, 1.0, None, None, "step").is_err());
        assert!(set_key(&mut k, 1.0, None, Some(0.0), "step").is_err());
        assert!(move_key(&mut k, 1.0, 2.0).is_err());
        move_key(&mut k, 1.0, 3.0).unwrap();
        delete_key(&mut k, 3.0).unwrap();
        assert_eq!(k, [json!({"t": 2.0, "zoom": 2.0, "ease": "step"})]);
        assert!(delete_key(&mut k, 3.0).is_err());
    }

    #[test]
    fn a_depth_of_1_takes_the_field_away() {
        let mut cast = vec![json!({"name": "owl"})];
        assert_eq!(set_depth(&mut cast, "owl", 0.35004).unwrap(), 0.35);
        assert_eq!(cast[0]["depth"], 0.35);
        set_depth(&mut cast, "owl", 1.0).unwrap();
        assert_eq!(cast[0], json!({"name": "owl"}));
        assert!(set_depth(&mut cast, "cat", 1.0).is_err());
    }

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
