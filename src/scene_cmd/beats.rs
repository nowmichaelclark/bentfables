//! `bent scene beat check|snap`: the hits of a scene and the beats of its
//! music (B-044, `crate::beat`).

use super::*;
use crate::beat;

/// The hits of the scene, and how far each one is from a half beat.
pub(super) fn beat_check(path: &Path) -> Result<String, String> {
    let scene = format::load_scene(path)?;
    let m = scene.music.as_ref().ok_or("the scene has no music")?;
    let grid = crate::music::grid(m)?;
    let hits = beat::hits(&scene);
    let mut out = format!("{} beats a minute, {} hits\n", grid.bpm, hits.len());
    let mut far = 0;
    for h in &hits {
        let off = beat::off(&grid, h.t);
        let n = (h.t - off - grid.beat(1.0)) * grid.bpm / 60.0 + 1.0;
        let bad = off.abs() > beat::NEAR;
        far += usize::from(bad);
        out += &format!(
            "  {:>7.3} s  beat {n:<5.1} {off:+.3} s  size {:.0}{}\n",
            h.t,
            h.size,
            if bad { "  OFF" } else { "" }
        );
    }
    out += &format!("{far} hits are off the beat\n");
    Ok(out)
}

impl Edit {
    /// Bends the time of the whole scene a little, so that its hits are on
    /// half beats. The length stays.
    pub(super) fn beat_snap(&mut self) -> Result<String, String> {
        let grid = self.grid()?;
        let scene: format::Scene =
            serde_json::from_value(self.root.clone()).map_err(|e| e.to_string())?;
        let hits: Vec<f64> = beat::hits(&scene).iter().map(|h| h.t).collect();
        let end = self.length() - 1.0 / self.drawn_fps();
        let points = beat::bend(&hits, &grid, end);
        beat::bend_keys(self.list("keys"), &points);
        if self.root.get("camera").is_some() {
            beat::bend_keys(self.list("camera"), &points);
        }
        Ok(format!(
            "beat: put {} of {} hits on the beat",
            points.len() - 2,
            hits.len()
        ))
    }
}
