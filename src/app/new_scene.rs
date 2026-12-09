//! Scene > New (B-027): a name, a length and a background. The new scene
//! has no puppets yet. It is the file `scenes/<name>.scene.json`.

use eframe::egui;
use serde_json::{Value, json};
use std::path::{Path, PathBuf};

/// The shortest and the longest scene, in seconds.
const LENGTH: (f32, f32) = (1.0, 600.0);

/// The background rigs: each `.rig.json` in each `assets/bg-<name>/`
/// folder (B-018), as `(label, path)`, by name.
pub fn backgrounds(root: &Path) -> Vec<(String, PathBuf)> {
    let mut dirs: Vec<PathBuf> = std::fs::read_dir(root.join("assets"))
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| {
            p.is_dir()
                && p.file_name()
                    .is_some_and(|n| n.to_string_lossy().starts_with("bg-"))
        })
        .collect();
    dirs.sort();
    let mut out = Vec::new();
    for dir in dirs {
        let mut rigs: Vec<PathBuf> = std::fs::read_dir(&dir)
            .into_iter()
            .flatten()
            .flatten()
            .map(|e| e.path())
            .filter(|p| p.to_string_lossy().ends_with(".rig.json"))
            .collect();
        rigs.sort();
        let folder = file_name(&dir);
        for rig in rigs {
            let label = format!(
                "{folder} / {}",
                file_name(&rig).trim_end_matches(".rig.json")
            );
            out.push((label, rig));
        }
    }
    out
}

fn file_name(p: &Path) -> String {
    p.file_name()
        .map_or(String::new(), |n| n.to_string_lossy().into_owned())
}

/// The text of a new scene. `bg` is the rig path as the scene writes it
/// (relative to `scenes/`), or none for plain paper.
pub fn scene_json(length: f32, bg: Option<&str>) -> Value {
    let cast: Vec<Value> = bg
        .map(|rig| json!({ "name": "background", "rig": rig, "at": [0, 0], "z": -1 }))
        .into_iter()
        .collect();
    json!({
        "format": "bentfables-scene 1",
        "length": length,
        // D11: Mikey chose 30 drawn fps.
        "drawn_fps": 30,
        "seed": 1,
        "paper": { "grey": 0.92, "grain": 0.05 },
        "cast": cast,
        "keys": [],
    })
}

/// Writes `root/scenes/<name>.scene.json`. It does not write over a
/// scene that is there.
pub fn write(root: &Path, name: &str, length: f32, bg: Option<&Path>) -> Result<PathBuf, String> {
    if !crate::backdrop::good_name(name) {
        return Err("the name: use only a to z, 0 to 9 and '-'".into());
    }
    if !(LENGTH.0..=LENGTH.1).contains(&length) {
        return Err(format!("the length: {} to {} seconds", LENGTH.0, LENGTH.1));
    }
    let dir = root.join("scenes");
    let path = dir.join(format!("{name}.scene.json"));
    if path.exists() {
        return Err(format!("the scene {name} is there already"));
    }
    // A scene in `scenes/` finds a rig in `assets/` at `../assets/...`.
    let rel = match bg {
        Some(rig) => {
            let r = rig
                .strip_prefix(root)
                .map_err(|_| format!("{} is not in the repo", rig.display()))?;
            Some(format!("../{}", r.to_string_lossy()))
        }
        None => None,
    };
    let doc = crate::puppet::SceneDoc::from_value(scene_json(length, rel.as_deref()));
    std::fs::create_dir_all(&dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    doc.save(&path)?;
    Ok(path)
}

/// The form of Scene > New.
pub struct Form {
    name: String,
    length: f32,
    /// The index in `bgs`, or none for plain paper.
    bg: Option<usize>,
    bgs: Vec<(String, PathBuf)>,
    error: Option<String>,
    /// The cursor is in the name field: once, when the form opens.
    focused: bool,
}

/// What the form gives back.
pub enum Done {
    Stay,
    Cancel,
    Made(PathBuf),
}

impl Form {
    pub fn new(root: &Path) -> Form {
        let bgs = backgrounds(root);
        Form {
            name: String::new(),
            length: 10.0,
            bg: if bgs.is_empty() { None } else { Some(0) },
            bgs,
            error: None,
            focused: false,
        }
    }

    pub fn show(&mut self, ctx: &egui::Context, root: &Path) -> Done {
        let mut done = Done::Stay;
        egui::Modal::new(egui::Id::unique("new-scene")).show(ctx, |ui| {
            ui.heading("A new scene");
            egui::Grid::new("new-scene-grid")
                .num_columns(2)
                .show(ui, |ui| {
                    ui.label("Name");
                    let r = ui.add(
                        egui::TextEdit::singleline(&mut self.name).hint_text("a to z, 0 to 9, -"),
                    );
                    if !self.focused {
                        r.request_focus();
                        self.focused = true;
                    }
                    ui.end_row();
                    ui.label("Length");
                    ui.add(
                        egui::DragValue::new(&mut self.length)
                            .range(LENGTH.0..=LENGTH.1)
                            .speed(0.5)
                            .suffix(" s"),
                    );
                    ui.end_row();
                    ui.label("Background");
                    let text = self
                        .bg
                        .and_then(|i| self.bgs.get(i))
                        .map_or("plain paper", |(l, _)| l.as_str())
                        .to_string();
                    egui::ComboBox::from_id_salt("new-scene-bg")
                        .selected_text(text)
                        .show_ui(ui, |ui| {
                            ui.selectable_value(&mut self.bg, None, "plain paper");
                            for (i, (label, _)) in self.bgs.iter().enumerate() {
                                ui.selectable_value(&mut self.bg, Some(i), label);
                            }
                        });
                    ui.end_row();
                });
            ui.label("No puppets yet: add them with Cast > Add a puppet.");
            if let Some(e) = &self.error {
                ui.colored_label(egui::Color32::from_rgb(230, 40, 40), e);
            }
            ui.horizontal(|ui| {
                if ui.button("Make the scene").clicked() {
                    let bg = self
                        .bg
                        .and_then(|i| self.bgs.get(i))
                        .map(|(_, p)| p.as_path());
                    match write(root, self.name.trim(), self.length, bg) {
                        Ok(p) => done = Done::Made(p),
                        Err(e) => self.error = Some(e),
                    }
                }
                if ui.button("Cancel").clicked() {
                    done = Done::Cancel;
                }
            });
        });
        done
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn temp_root(tag: &str) -> PathBuf {
        let d = std::env::temp_dir().join(format!("bent-new-scene-{tag}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&d);
        std::fs::create_dir_all(d.join("scenes")).unwrap();
        d
    }

    #[test]
    fn the_repo_has_a_background() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let labels: Vec<String> = backgrounds(root).into_iter().map(|(l, _)| l).collect();
        assert!(
            labels.contains(&"bg-georgia-woods / bg-quiet".to_string()),
            "{labels:?}"
        );
    }

    #[test]
    fn a_new_scene_opens_and_takes_a_puppet() {
        let repo = Path::new(env!("CARGO_MANIFEST_DIR"));
        let root = temp_root("open");
        // A copy of the woods background and the kurd-man in the temp repo.
        for a in ["bg-georgia-woods", "kurd-man"] {
            copy_dir(&repo.join("assets").join(a), &root.join("assets").join(a));
        }
        let bg = root.join("assets/bg-georgia-woods/bg-quiet.rig.json");
        let path = write(&root, "walk-1", 12.0, Some(&bg)).unwrap();
        assert_eq!(path, root.join("scenes/walk-1.scene.json"));
        let text = std::fs::read_to_string(&path).unwrap();
        assert!(
            text.contains("\"../assets/bg-georgia-woods/bg-quiet.rig.json\""),
            "{text}"
        );

        let mut s = crate::puppet::Session::open(&path, 320).unwrap();
        assert!(!s.has_joints());
        let rig = std::fs::read_dir(root.join("assets/kurd-man"))
            .unwrap()
            .flatten()
            .map(|e| e.path())
            .find(|p| p.to_string_lossy().ends_with(".rig.json"))
            .expect("a kurd-man rig");
        s.add_member(&rig).unwrap();
        s.save().unwrap();
        let s = crate::puppet::Session::open(&path, 320).unwrap();
        assert!(s.has_joints());
        let _ = std::fs::remove_dir_all(&root);
    }

    #[test]
    fn plain_paper_and_the_checks() {
        let root = temp_root("checks");
        let path = write(&root, "empty", 5.0, None).unwrap();
        crate::puppet::Session::open(&path, 320).unwrap();
        assert!(
            write(&root, "empty", 5.0, None)
                .unwrap_err()
                .contains("there already")
        );
        assert!(write(&root, "Big Name", 5.0, None).is_err());
        assert!(write(&root, "short", 0.0, None).is_err());
        let _ = std::fs::remove_dir_all(&root);
    }

    fn copy_dir(from: &Path, to: &Path) {
        std::fs::create_dir_all(to).unwrap();
        for e in std::fs::read_dir(from).unwrap().flatten() {
            let p = e.path();
            if p.is_dir() {
                copy_dir(&p, &to.join(e.file_name()));
            } else {
                std::fs::copy(&p, to.join(e.file_name())).unwrap();
            }
        }
    }
}
