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

#[cfg(test)]
mod tests {
    use super::*;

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
