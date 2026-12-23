//! The shot board (B-046, D40, D41): a mark and a note for each scene, in
//! `scenes/board.json`, one line for each scene. Claude gives a mark with
//! `bent board mark`, and Mikey gives his on the Board page of the app. His
//! mark wins. `bent board notes` prints what he wrote.

use crate::puppet::scene_text;
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::path::{Path, PathBuf};

pub const USAGE: &str = "\
usage: bent board list [WORD ...]
       bent board notes
       bent board mark <scene> <mark> [--view VIEW] [--weak WEAK SPOT]
  list   the mark, the view and the weak spot of each scene, the best first
  notes  the scenes that Mikey gave a mark or a note
  mark   Claude's mark of a scene, 0 to 10 (tools/shots/README.md)";

const FORMAT: &str = "bentfables-board 1";

/// What the board knows of one scene.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Row {
    /// The name of the scene file, without `.scene.json`.
    pub scene: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub view: String,
    /// Claude's five marks: pictures, frame, motion, idea, finish (D40).
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub marks: Vec<f64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub claude: Option<f64>,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub weak: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub mikey: Option<f64>,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub note: String,
}

impl Row {
    /// The mark that counts: Mikey's, or else Claude's.
    pub fn mark(&self) -> Option<f64> {
        self.mikey.or(self.claude)
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct File {
    format: String,
    scenes: Vec<Row>,
}

fn path(root: &Path) -> PathBuf {
    root.join("scenes/board.json")
}

/// The rows of the board. No file is an empty board.
pub fn load(root: &Path) -> Result<Vec<Row>, String> {
    let p = path(root);
    if !p.exists() {
        return Ok(Vec::new());
    }
    let text = std::fs::read_to_string(&p).map_err(|e| format!("{}: {e}", p.display()))?;
    let f: File = serde_json::from_str(&text).map_err(|e| format!("{}: {e}", p.display()))?;
    if f.format != FORMAT {
        return Err(format!("{}: the format is {:?}", p.display(), f.format));
    }
    Ok(f.scenes)
}

/// Changes the row of `scene` in the file. It reads the file again first,
/// so that a change by the app and one by a command both stay.
pub fn change(root: &Path, scene: &str, f: impl FnOnce(&mut Row)) -> Result<Vec<Row>, String> {
    let mut rows = load(root)?;
    let i = match rows.iter().position(|r| r.scene == scene) {
        Some(i) => i,
        None => {
            rows.push(Row {
                scene: scene.to_string(),
                ..Row::default()
            });
            rows.len() - 1
        }
    };
    f(&mut rows[i]);
    rows.sort_by(|a, b| a.scene.cmp(&b.scene));
    let text = scene_text(&json!({"format": FORMAT, "scenes": rows}))?;
    let p = path(root);
    let tmp = p.with_extension("json.tmp");
    std::fs::write(&tmp, text).map_err(|e| format!("{}: {e}", tmp.display()))?;
    std::fs::rename(&tmp, &p).map_err(|e| format!("{}: {e}", p.display()))?;
    Ok(rows)
}

/// A mark from text: 0 to 10.
fn mark(v: &str) -> Result<f64, String> {
    v.parse::<f64>()
        .ok()
        .filter(|m| (0.0..=10.0).contains(m))
        .ok_or(format!("{v:?} is not a mark from 0 to 10"))
}

/// The name of a scene from a name or a path of its file.
pub fn name_of(scene: &str) -> String {
    let file = scene.rsplit('/').next().unwrap_or(scene);
    file.trim_end_matches(".scene.json").to_string()
}

fn line(r: &Row) -> String {
    let m = |v: Option<f64>| v.map_or("-".to_string(), |v| format!("{v}"));
    let mut out = format!("{:>4}  {}", m(r.mark()), r.scene);
    if r.mikey.is_some() {
        out += &format!("  (Mikey {}, Claude {})", m(r.mikey), m(r.claude));
    }
    for (what, text) in [("view", &r.view), ("weak", &r.weak), ("note", &r.note)] {
        if !text.is_empty() {
            out += &format!("  {what}: {}", text.replace('\n', " / "));
        }
    }
    out
}

/// Runs `bent board ...`. An empty error means: show the usage.
pub fn main(args: Vec<String>) -> Result<(), String> {
    let root = crate::app::root();
    let words: Vec<&str> = args.iter().map(String::as_str).collect();
    match words.as_slice() {
        ["list", words @ ..] => {
            let mut rows = load(&root)?;
            rows.sort_by(|a, b| {
                b.mark()
                    .unwrap_or(-1.0)
                    .total_cmp(&a.mark().unwrap_or(-1.0))
            });
            let lines: Vec<String> = rows.iter().map(line).collect();
            for l in lines.iter().filter(|l| words.iter().all(|w| l.contains(w))) {
                println!("{l}");
            }
            Ok(())
        }
        ["notes"] => {
            let rows = load(&root)?;
            let his: Vec<&Row> = rows
                .iter()
                .filter(|r| r.mikey.is_some() || !r.note.is_empty())
                .collect();
            for r in &his {
                println!("{}", line(r));
            }
            println!("{} scenes with a mark or a note of Mikey", his.len());
            Ok(())
        }
        ["mark", scene, m, rest @ ..] => {
            let name = name_of(scene);
            if !root.join(format!("scenes/{name}.scene.json")).exists() {
                return Err(format!("no scene {name:?} in scenes/"));
            }
            let m = mark(m)?;
            let (mut view, mut weak) = (None, None);
            for pair in rest.chunks(2) {
                match pair {
                    ["--view", v] => view = Some(v.to_string()),
                    ["--weak", v] => weak = Some(v.to_string()),
                    _ => return Err(String::new()),
                }
            }
            change(&root, &name, |r| {
                r.claude = Some(m);
                // The five marks were for the old total.
                r.marks.clear();
                r.view = view.unwrap_or(std::mem::take(&mut r.view));
                r.weak = weak.unwrap_or(std::mem::take(&mut r.weak));
            })?;
            println!("board: {name} {m}");
            Ok(())
        }
        _ => Err(String::new()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn mikeys_mark_wins_and_a_change_keeps_the_rest() {
        let root = std::env::temp_dir().join(format!("bent-board-{}", std::process::id()));
        std::fs::create_dir_all(root.join("scenes")).unwrap();
        assert!(load(&root).unwrap().is_empty());
        change(&root, "b", |r| r.claude = Some(8.0)).unwrap();
        change(&root, "a", |r| r.note = "more\n\"wind\"".into()).unwrap();
        let rows = change(&root, "b", |r| r.mikey = Some(5.5)).unwrap();
        assert_eq!(rows, load(&root).unwrap());
        assert_eq!(rows[0].note, "more\n\"wind\"");
        assert_eq!((rows[1].mark(), rows[1].claude), (Some(5.5), Some(8.0)));
        let text = std::fs::read_to_string(path(&root)).unwrap();
        assert_eq!(text.lines().count(), 7, "one line for each scene: {text}");
        std::fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn the_board_of_the_repo_reads_and_names_real_scenes() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let rows = load(root).unwrap();
        assert!(rows.len() > 200);
        for r in &rows {
            let f = root.join(format!("scenes/{}.scene.json", r.scene));
            assert!(f.exists(), "{}", r.scene);
        }
        assert!(mark("11").is_err() && mark("x").is_err());
        assert_eq!(name_of("scenes/shot-a.scene.json"), "shot-a");
    }
}
