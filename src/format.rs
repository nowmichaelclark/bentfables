//! The rig and scene files (`plan/format.md`), read with serde.

use serde::Deserialize;
use std::path::{Path, PathBuf};

pub const RIG_FORMAT: &str = "bentfables-rig 1";
pub const SCENE_FORMAT: &str = "bentfables-scene 1";

/// The stage is the 4K master frame, 2880 × 2160.
pub const STAGE_W: f32 = 2880.0;
/// The video always has 30 frames each second.
pub const VIDEO_FPS: u32 = 30;

/// One number for x and y, or `[x, y]`.
#[derive(Deserialize, Clone, Copy, Debug)]
#[serde(untagged)]
pub enum Pair {
    One(f32),
    Two([f32; 2]),
}

impl Pair {
    pub fn xy(self) -> [f32; 2] {
        match self {
            Pair::One(v) => [v, v],
            Pair::Two(v) => v,
        }
    }
}

#[derive(Deserialize, Debug)]
#[serde(deny_unknown_fields)]
pub struct Rig {
    pub format: String,
    /// The figure's name. The renderer does not need it.
    #[allow(dead_code)]
    pub name: String,
    pub parts: Vec<Part>,
}

#[derive(Deserialize, Debug)]
#[serde(deny_unknown_fields)]
pub struct Part {
    pub name: String,
    pub file: Option<String>,
    pub shape: Option<Shape>,
    pub grey: Option<f32>,
    pub parent: Option<String>,
    pub pin: [f32; 2],
    #[serde(default)]
    pub at: [f32; 2],
    #[serde(default)]
    pub z: i32,
    pub swap: Option<String>,
    #[serde(default)]
    pub hidden: bool,
    /// The range of motion of a joint: the lowest and the highest `turn`,
    /// in degrees (B-014, D13). Only the puppet window uses it.
    pub limit: Option<[f32; 2]>,
    /// True: the limit is unlocked, so a take and a pose can pass it
    /// (B-017, D16). Written only when true.
    #[serde(default)]
    pub limit_unlocked: bool,
}

#[derive(Deserialize, Debug, Clone)]
#[serde(deny_unknown_fields, tag = "kind", rename_all = "lowercase")]
pub enum Shape {
    Rect { size: [f32; 2] },
    Ellipse { size: [f32; 2] },
    Polygon { points: Vec<[f32; 2]> },
}

#[derive(Deserialize, Debug)]
#[serde(deny_unknown_fields)]
pub struct Scene {
    pub format: String,
    pub length: f32,
    #[serde(default = "default_drawn_fps")]
    pub drawn_fps: u32,
    #[serde(default)]
    pub seed: u64,
    #[serde(default)]
    pub paper: Paper,
    /// The camera keys (B-042). None: the frame shows the whole stage.
    #[serde(default)]
    pub camera: Vec<CameraKey>,
    pub cast: Vec<Member>,
    #[serde(default)]
    pub keys: Vec<Key>,
    /// The music: a Ballad Falls seed and request (B-002, D28).
    pub music: Option<crate::music::Music>,
}

fn default_drawn_fps() -> u32 {
    15
}

#[derive(Deserialize, Debug)]
#[serde(deny_unknown_fields)]
pub struct Paper {
    #[serde(default = "default_paper_grey")]
    pub grey: f32,
    #[serde(default = "default_grain")]
    pub grain: f32,
}

fn default_paper_grey() -> f32 {
    0.92
}
fn default_grain() -> f32 {
    0.05
}

impl Default for Paper {
    fn default() -> Self {
        Paper {
            grey: default_paper_grey(),
            grain: default_grain(),
        }
    }
}

#[derive(Deserialize, Debug)]
#[serde(deny_unknown_fields)]
pub struct Member {
    pub name: String,
    pub rig: String,
    #[serde(default)]
    pub at: [f32; 2],
    #[serde(default)]
    pub turn: f32,
    pub scale: Option<Pair>,
    #[serde(default)]
    pub z: i32,
    /// The point of the figure that stands on `at`, in the figure's own
    /// pixels (its feet, say). The member turns and scales around it.
    #[serde(default)]
    pub pin: [f32; 2],
    /// How much the camera moves the member (B-042): 1 is the stage, less
    /// is farther away, 0 is fixed to the frame.
    #[serde(default = "default_depth")]
    pub depth: f32,
    /// The part that the member sits on, as `who/part` (B-048). Its `at`
    /// and its moves are then in the picture pixels of that part, and it
    /// has no depth of its own.
    pub on: Option<String>,
    /// The opening that the member shows through (B-048).
    pub inside: Option<Inside>,
    /// It goes on and on to both sides, and runs past by this many stage
    /// pixels each second: above 0 to the right, below 0 to the left (B-051).
    pub run: Option<f32>,
}

/// An opening: the member shows only inside of it.
#[derive(Deserialize, Debug, Clone, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Inside {
    /// The member that has the opening, such as a door. The points are in
    /// its figure's pixels, and they move with it. None: stage pixels.
    pub of: Option<String>,
    pub points: Vec<[f32; 2]>,
}

pub fn default_depth() -> f32 {
    1.0
}

/// One key of the camera: the stage point in the middle of the frame, the
/// zoom, or both.
#[derive(Deserialize, Debug, Clone)]
#[serde(deny_unknown_fields)]
pub struct CameraKey {
    pub t: f32,
    pub at: Option<[f32; 2]>,
    pub zoom: Option<f32>,
    #[serde(default)]
    pub ease: Ease,
}

#[derive(Deserialize, Debug, Clone, Copy, PartialEq, Eq, Default)]
#[serde(rename_all = "lowercase")]
pub enum Ease {
    #[default]
    Step,
    Linear,
    Inout,
}

#[derive(Deserialize, Debug, Clone)]
#[serde(deny_unknown_fields)]
pub struct Key {
    pub t: f32,
    pub who: String,
    pub part: Option<String>,
    pub turn: Option<f32>,
    #[serde(rename = "move")]
    pub move_: Option<[f32; 2]>,
    pub scale: Option<Pair>,
    pub show: Option<bool>,
    /// How much of a whole member shows, 0 to 1 (B-057). Not for a part.
    pub fade: Option<f32>,
    #[serde(default)]
    pub ease: Ease,
    /// The puppet take that wrote this key. The renderer ignores it.
    #[allow(dead_code)]
    pub take: Option<String>,
}

fn read_json<T: serde::de::DeserializeOwned>(path: &Path) -> Result<T, String> {
    let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
    serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))
}

pub fn load_rig(path: &Path) -> Result<Rig, String> {
    let rig: Rig = read_json(path)?;
    if rig.format != RIG_FORMAT {
        return Err(format!(
            "{}: format is {:?}, expected {RIG_FORMAT:?}",
            path.display(),
            rig.format
        ));
    }
    for p in &rig.parts {
        if p.file.is_some() == p.shape.is_some() {
            return Err(format!(
                "{}: part {:?} needs exactly one of `file` and `shape`",
                path.display(),
                p.name
            ));
        }
        if let Some([lo, hi]) = p.limit
            && !(lo.is_finite() && hi.is_finite() && lo <= hi)
        {
            return Err(format!(
                "{}: part {:?} needs a limit [lowest, highest], not [{lo}, {hi}]",
                path.display(),
                p.name
            ));
        }
    }
    Ok(rig)
}

pub fn load_scene(path: &Path) -> Result<Scene, String> {
    let scene: Scene = read_json(path)?;
    if scene.format != SCENE_FORMAT {
        return Err(format!(
            "{}: format is {:?}, expected {SCENE_FORMAT:?}",
            path.display(),
            scene.format
        ));
    }
    if ![30, 15, 10].contains(&scene.drawn_fps) {
        return Err(format!(
            "{}: drawn_fps must be 30, 15 or 10, not {}",
            path.display(),
            scene.drawn_fps
        ));
    }
    if scene.length.is_nan() || scene.length <= 0.0 {
        return Err(format!("{}: length must be above 0", path.display()));
    }
    if let Some(k) = scene
        .camera
        .iter()
        .find(|k| k.zoom.is_some_and(|z| z.is_nan() || z <= 0.0))
    {
        return Err(format!(
            "{}: the camera key at t={} needs a zoom above 0",
            path.display(),
            k.t
        ));
    }
    Ok(scene)
}

/// A path in a file, relative to the folder of that file.
pub fn beside(file: &Path, rel: &str) -> PathBuf {
    file.parent().unwrap_or(Path::new(".")).join(rel)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_limit_must_go_from_low_to_high() {
        let path = std::env::temp_dir().join(format!("bent-limit-{}.rig.json", std::process::id()));
        let rig = |limit: &str| {
            format!(
                r#"{{"format": "{RIG_FORMAT}", "name": "x", "parts": [
                {{"name": "a", "shape": {{"kind": "rect", "size": [1, 1]}}, "pin": [0, 0]}},
                {{"name": "b", "shape": {{"kind": "rect", "size": [1, 1]}}, "parent": "a",
                  "pin": [0, 0], "limit": {limit}}}]}}"#
            )
        };
        std::fs::write(&path, rig("[-30, 30]")).unwrap();
        assert_eq!(load_rig(&path).unwrap().parts[1].limit, Some([-30.0, 30.0]));
        std::fs::write(&path, rig("[30, -30]")).unwrap();
        assert!(load_rig(&path).is_err());
        std::fs::remove_file(&path).unwrap();
    }
}
