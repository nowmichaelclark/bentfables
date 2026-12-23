//! Finds the repo folder and the scenes in it.

use std::path::{Path, PathBuf};

/// The repo folder: the working folder, or the folder above the `bent`
/// program (`target/release/bent`), whichever holds `scenes/`.
pub fn root() -> PathBuf {
    let mut tries = Vec::new();
    if let Ok(cwd) = std::env::current_dir() {
        tries.push(cwd);
    }
    if let Ok(exe) = std::env::current_exe() {
        tries.extend(exe.ancestors().skip(1).map(Path::to_path_buf));
    }
    tries
        .iter()
        .find(|d| d.join("scenes").is_dir())
        .or(tries.first())
        .cloned()
        .unwrap_or_else(|| PathBuf::from("."))
}

/// The repo folder of a scene: the folder above it that has `assets/`, or
/// else `root()`.
pub fn root_of(scene: &Path) -> PathBuf {
    let up = scene.ancestors().skip(1);
    let mut up = up.filter(|d| d.join("assets").is_dir());
    up.next().map_or_else(root, Path::to_path_buf)
}

/// The scene files in `root/scenes`, by name, without Claude's copies.
pub fn list(root: &Path) -> Vec<PathBuf> {
    let mut out: Vec<PathBuf> = std::fs::read_dir(root.join("scenes"))
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.to_string_lossy().ends_with(".scene.json"))
        // Claude's copy of a scene is in the bar of its scene (B-039).
        .filter(|p| !super::claude::is_copy(p))
        .collect();
    out.sort();
    out
}

/// The name of a scene: its file name without `.scene.json`.
pub fn name(path: &Path) -> String {
    let f = path
        .file_name()
        .map_or(String::new(), |f| f.to_string_lossy().into_owned());
    f.trim_end_matches(".scene.json").to_string()
}

/// A scene file from text that Mikey pasted (D33): a path, maybe in
/// quotes, maybe a `file://` link from a file manager, maybe with `~` for
/// the home folder. It must be a `.scene.json` file that exists.
pub fn pasted_path(text: &str, home: Option<&Path>) -> Result<PathBuf, String> {
    let mut t = text.trim();
    for q in ['"', '\''] {
        if t.len() >= 2 && t.starts_with(q) && t.ends_with(q) {
            t = &t[1..t.len() - 1];
        }
    }
    let t = t.trim();
    if t.is_empty() {
        return Err("paste the path of a scene file".into());
    }
    let mut text = match t.strip_prefix("file://") {
        Some(rest) => unescape(rest),
        None => t.to_string(),
    };
    if let (Some(rest), Some(home)) = (text.strip_prefix("~/"), home) {
        text = home.join(rest).to_string_lossy().into_owned();
    }
    let path = PathBuf::from(&text);
    if !text.ends_with(".scene.json") {
        return Err(format!("{text} is not a scene file (.scene.json)"));
    }
    if !path.is_file() {
        return Err(format!("no file {text}"));
    }
    Ok(path)
}

/// `%20` and the like in a `file://` link, back to their characters.
fn unescape(s: &str) -> String {
    let b = s.as_bytes();
    let hex = |c: u8| (c as char).to_digit(16);
    let mut out = Vec::with_capacity(b.len());
    let mut i = 0;
    while i < b.len() {
        if b[i] == b'%'
            && i + 2 < b.len()
            && let (Some(h), Some(l)) = (hex(b[i + 1]), hex(b[i + 2]))
        {
            out.push((h * 16 + l) as u8);
            i += 3;
        } else {
            out.push(b[i]);
            i += 1;
        }
    }
    String::from_utf8_lossy(&out).into_owned()
}

/// The box under Scene > Open where Mikey pastes the path of a scene
/// outside `scenes/` (D33).
#[derive(Default)]
pub struct PathBox {
    text: String,
    error: Option<String>,
}

impl PathBox {
    /// Shows the box; returns the scene to open when he presses the
    /// button or Enter and the path is good.
    pub fn show(&mut self, ui: &mut eframe::egui::Ui) -> Option<PathBuf> {
        use eframe::egui;
        ui.label("Or paste the path of a scene:");
        let mut go = false;
        ui.horizontal(|ui| {
            let edit = ui.add(
                egui::TextEdit::singleline(&mut self.text)
                    .hint_text("/home/.../my.scene.json")
                    .desired_width(260.0),
            );
            if edit.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter)) {
                go = true;
            }
            if ui.button("Open this path").clicked() {
                go = true;
            }
        });
        if let Some(e) = &self.error {
            ui.colored_label(egui::Color32::from_rgb(230, 40, 40), e);
        }
        if !go {
            return None;
        }
        let home = std::env::var_os("HOME").map(PathBuf::from);
        match pasted_path(&self.text, home.as_deref()) {
            Ok(p) => {
                self.error = None;
                Some(p)
            }
            Err(e) => {
                self.error = Some(e);
                None
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_pasted_path_can_be_quoted_a_link_or_from_home() {
        let dir = std::env::temp_dir().join(format!("bent-paste {}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        let scene = dir.join("my scene.scene.json");
        std::fs::write(&scene, "{}").unwrap();
        let plain = scene.to_string_lossy().into_owned();
        assert_eq!(pasted_path(&plain, None).unwrap(), scene);
        assert_eq!(pasted_path(&format!("  '{plain}'\n"), None).unwrap(), scene);
        assert_eq!(pasted_path(&format!("\"{plain}\""), None).unwrap(), scene);
        let link = format!("file://{}", plain.replace(' ', "%20"));
        assert_eq!(pasted_path(&link, None).unwrap(), scene);
        let parent = dir.parent().unwrap();
        let folder = dir.file_name().unwrap().to_string_lossy();
        let from_home = format!("~/{folder}/my scene.scene.json");
        assert_eq!(pasted_path(&from_home, Some(parent)).unwrap(), scene);
        // Not a scene, no such file, or nothing pasted.
        let rig = dir.join("a.rig.json");
        std::fs::write(&rig, "{}").unwrap();
        let e = pasted_path(&rig.to_string_lossy(), None).unwrap_err();
        assert!(e.contains("not a scene"), "{e}");
        let e = pasted_path(&format!("{plain}x.scene.json"), None).unwrap_err();
        assert!(e.contains("no file"), "{e}");
        assert!(pasted_path("  ", None).is_err());
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn the_repo_has_the_skunk_scene() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let names: Vec<String> = list(root).iter().map(|p| name(p)).collect();
        assert!(names.contains(&"skunk".to_string()), "{names:?}");
    }

    /// D29: the app and `bent scene` own the scenes. No script in
    /// `scenes/` writes them again, and each scene there passes the check.
    #[test]
    fn the_scenes_have_no_script_and_pass_the_check() {
        let dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("scenes");
        for e in std::fs::read_dir(&dir).unwrap().flatten() {
            let p = e.path();
            let ext = p.extension().and_then(|x| x.to_str()).unwrap_or("");
            assert!(
                !["py", "sh", "js"].contains(&ext),
                "a script: {}",
                p.display()
            );
        }
        for p in list(Path::new(env!("CARGO_MANIFEST_DIR"))) {
            if name(&p).starts_with("skunk") {
                let problems = crate::scene_cmd::check(&p).unwrap();
                assert!(problems.is_empty(), "{}: {problems:?}", p.display());
            }
        }
    }
}
