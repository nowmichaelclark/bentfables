//! Cast work: put a background into the open scene (D32). The Background
//! panel calls it when Mikey has made one. The background is the member
//! the stage draws behind all the others (`z` below 0): its rig is
//! replaced, and its name, place and keys stay. A scene with none gets a
//! member `background` at [0, 0] with `z` -1, as Scene > New makes it.

use super::*;

impl Session {
    /// The rig file of the background: the member that is drawn behind
    /// all the others.
    pub fn background_rig(&self) -> Option<PathBuf> {
        let m = self.stage.cast.first().filter(|m| m.z < 0)?;
        Some(format::beside(&self.scene, &m.rig))
    }

    /// Puts the background rig at `rig` into the scene. Z takes it back.
    pub fn set_background(&mut self, rig: &Path) -> Result<String, String> {
        format::load_rig(rig)?;
        let dir = self.scene.parent().unwrap_or(Path::new("."));
        let rel = relative(dir, rig);
        let mut cast = self.doc.cast_json();
        let back = cast
            .iter()
            .enumerate()
            .filter(|(_, m)| z_of(m) < 0)
            .min_by_key(|(_, m)| z_of(m))
            .map(|(i, _)| i);
        let snap = self.snap();
        let name = match back {
            Some(i) => {
                cast[i]["rig"] = json!(rel);
                name_of(&cast[i]).to_string()
            }
            None => {
                let name = unique_name(&cast, "background");
                cast.insert(
                    0,
                    json!({ "name": name, "rig": rel, "at": [0, 0], "z": -1 }),
                );
                name
            }
        };
        // The member with the new rig loads anew (`sync_cast`).
        self.doc.set_cast_json(cast);
        if let Err(e) = self.sync_cast() {
            self.doc.set_cast_json(snap.cast);
            return Err(e);
        }
        self.undo.push(snap);
        self.unsaved += 1;
        self.quit_warned = false;
        self.scaling = None;
        self.note = format!("the background is now {rel}");
        Ok(name)
    }
}
