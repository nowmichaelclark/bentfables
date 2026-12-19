//! Claude's copy of a scene, and live reload (B-039, D21).
//!
//! Claude never writes Mikey's scene file while Mikey works on it. It
//! writes a copy beside it, `<name>.claude.scene.json`, with
//! `bent scene ... --out` (B-038). The app looks at the copy each frame
//! (one `stat` of the file, no watch crate). When the copy is new or
//! changed, the app opens it as a second `Session` and offers it in a bar
//! under the menu. One switch goes between Mikey's version and Claude's,
//! also while the scene plays: the time, the play and the pick go with
//! it. Mikey's file changes only when he clicks "Take Claude's version".
//! Then the app keeps his old file in `out/`.

use crate::puppet::Session;
use eframe::egui;
use std::path::{Path, PathBuf};
use std::time::SystemTime;

/// The end of the file name of Claude's copy.
pub const COPY_END: &str = ".claude.scene.json";

/// The file of Claude's copy of `scene`: `x.scene.json` gives
/// `x.claude.scene.json` in the same folder, so the rig paths stay right.
pub fn copy_path(scene: &Path) -> PathBuf {
    let name = scene
        .file_name()
        .map_or(String::new(), |n| n.to_string_lossy().into_owned());
    let base = name.strip_suffix(".scene.json").unwrap_or(&name);
    scene.with_file_name(format!("{base}{COPY_END}"))
}

/// `path` is a copy of Claude's, not a scene of Mikey's.
pub fn is_copy(path: &Path) -> bool {
    path.to_string_lossy().ends_with(COPY_END)
}

/// When a file was last written, and its size. None: there is no file.
type Stamp = Option<(SystemTime, u64)>;

fn stamp_of(path: &Path) -> Stamp {
    let m = std::fs::metadata(path).ok()?;
    Some((m.modified().ok()?, m.len()))
}

/// What Mikey clicked in the bar.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Ask {
    /// Go to the other version.
    Switch,
    /// Keep Mikey's version, and stop the offer until Claude changes the
    /// copy again.
    Keep,
    /// Write Claude's version into Mikey's file.
    Take,
}

#[derive(Default)]
pub struct Claude {
    /// Mikey's scene file, which the copy belongs to.
    mine: Option<PathBuf>,
    /// The copy file when the app last looked at it.
    stamp: Stamp,
    /// The version that is not shown: Claude's copy while Mikey's version
    /// shows, or Mikey's while Claude's shows.
    other: Option<Session>,
    /// Claude's version shows now.
    showing: bool,
    /// The copy when Mikey last said "Keep mine" or took it.
    kept: Stamp,
    note: String,
}

impl Claude {
    /// The bar shows: there is a version of Claude's to look at.
    pub fn offer(&self) -> bool {
        self.showing || (self.other.is_some() && self.stamp != self.kept)
    }

    /// The changes of the version that is not shown.
    pub fn other_unsaved(&self) -> usize {
        self.other.as_ref().map_or(0, Session::unsaved)
    }

    /// The version that is not shown, for its unsaved changes.
    pub fn other_mut(&mut self) -> Option<&mut Session> {
        self.other.as_mut()
    }

    /// Looks at the copy of the open scene, and opens it again when it
    /// changed. Returns true when the shown session is a new one.
    pub fn poll(&mut self, session: &mut Option<Session>, width: u32) -> bool {
        let Some(s) = session.as_mut() else {
            *self = Claude::default();
            return false;
        };
        let mine = match (&self.mine, self.showing) {
            (Some(m), true) => m.clone(),
            _ => s.scene.clone(),
        };
        if is_copy(&mine) {
            // A copy that is open by itself has no copy of its own.
            *self = Claude::default();
            return false;
        }
        if self.mine.as_ref() != Some(&mine) {
            *self = Claude {
                mine: Some(mine.clone()),
                ..Claude::default()
            };
        }
        let copy = copy_path(&mine);
        let stamp = stamp_of(&copy);
        if stamp == self.stamp {
            return false;
        }
        let old = std::mem::replace(&mut self.stamp, stamp);
        if stamp.is_none() {
            let swapped = self.showing && self.switch(session);
            self.other = None;
            self.note = "Claude's copy is gone".into();
            return swapped;
        }
        if self.showing {
            // The shown session is Claude's version.
            if s.same_as_file(&copy) {
                // The app saved it itself.
                return false;
            }
            if s.unsaved() > 0 {
                // Look again in the next frame.
                self.stamp = old;
                self.note =
                    "Claude changed the copy: save or undo your changes in it to see them".into();
                return false;
            }
            match Session::open(&copy, width) {
                Ok(mut n) => {
                    n.carry_from(s);
                    *s = n;
                    self.note = "Claude changed the copy: you see the change".into();
                    true
                }
                Err(e) => {
                    self.note = format!("Claude's copy does not open: {e}");
                    false
                }
            }
        } else {
            if s.same_as_file(&copy) {
                // Claude's copy is Mikey's version: nothing to offer.
                self.other = None;
                return false;
            }
            match Session::open(&copy, width) {
                Ok(n) => {
                    self.other = Some(n);
                    self.note.clear();
                }
                Err(e) => {
                    self.other = None;
                    self.note = format!("Claude's copy does not open: {e}");
                }
            }
            false
        }
    }

    /// Shows the other version, at the same time and play. Returns true
    /// when it did.
    pub fn switch(&mut self, session: &mut Option<Session>) -> bool {
        let (Some(s), Some(o)) = (session.as_mut(), self.other.as_mut()) else {
            return false;
        };
        std::mem::swap(s, o);
        s.carry_from(o);
        self.showing = !self.showing;
        self.note.clear();
        true
    }

    /// "Keep mine": shows Mikey's version and forgets Claude's, until
    /// Claude changes the copy again. Returns true when the shown session
    /// changed.
    pub fn keep(&mut self, session: &mut Option<Session>) -> bool {
        let swapped = self.showing && self.switch(session);
        self.other = None;
        self.kept = self.stamp;
        self.note = "you keep your version".into();
        swapped
    }

    /// "Take Claude's version": writes Claude's copy (with Mikey's changes
    /// in it, saved first) into Mikey's file. His old file goes to
    /// `root/out/<name>.before-claude.scene.json`.
    pub fn take(
        &mut self,
        session: &mut Option<Session>,
        root: &Path,
        width: u32,
    ) -> Result<bool, String> {
        let Some(mine) = self.mine.clone() else {
            return Ok(false);
        };
        if !self.showing && !self.switch(session) {
            return Ok(false);
        }
        let Some(s) = session.as_mut() else {
            return Ok(false);
        };
        let copy = copy_path(&mine);
        if s.unsaved() > 0 {
            s.save()?;
            self.stamp = stamp_of(&copy);
        }
        let out = root.join("out");
        std::fs::create_dir_all(&out).map_err(|e| format!("{}: {e}", out.display()))?;
        let name = super::scenes::name(&mine);
        let backup = out.join(format!("{name}.before-claude.scene.json"));
        std::fs::copy(&mine, &backup).map_err(|e| format!("{}: {e}", backup.display()))?;
        std::fs::copy(&copy, &mine).map_err(|e| format!("{}: {e}", mine.display()))?;
        let mut n = Session::open(&mine, width)?;
        n.carry_from(s);
        *s = n;
        self.other = None;
        self.showing = false;
        self.kept = self.stamp;
        self.note = format!(
            "your version is Claude's now (your old one is {})",
            backup.display()
        );
        Ok(true)
    }

    /// The bar under the menu: the switch, and the answers.
    pub fn bar(&mut self, ui: &mut egui::Ui) -> Option<Ask> {
        let mut ask = None;
        ui.horizontal_wrapped(|ui| {
            ui.label(if self.showing {
                "You see Claude's copy. Your version does not change."
            } else {
                "Claude has a version of this scene."
            });
            if ui.selectable_label(!self.showing, "My version").clicked() && self.showing {
                ask = Some(Ask::Switch);
            }
            if ui
                .selectable_label(self.showing, "Claude's version")
                .clicked()
                && !self.showing
            {
                ask = Some(Ask::Switch);
            }
            ui.small("V switches");
            // V goes back and forth too, unless a text box has the keys.
            let v = ui.input(|i| i.key_pressed(egui::Key::V) && i.modifiers.is_none());
            if v && !ui.ctx().text_edit_focused() {
                ask = Some(Ask::Switch);
            }
            ui.separator();
            if ui.button("Take Claude's version").clicked() {
                ask = Some(Ask::Take);
            }
            if ui.button("Keep mine").clicked() {
                ask = Some(Ask::Keep);
            }
            if !self.note.is_empty() {
                ui.separator();
                ui.label(&self.note);
            }
        });
        ask
    }

    /// A line after an answer, while the bar does not show.
    pub fn note(&self) -> &str {
        &self.note
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_copy_sits_beside_the_scene() {
        let p = copy_path(Path::new("scenes/skunk.scene.json"));
        assert_eq!(p, Path::new("scenes/skunk.claude.scene.json"));
        assert!(is_copy(&p));
        assert!(!is_copy(Path::new("scenes/skunk.scene.json")));
    }
}
