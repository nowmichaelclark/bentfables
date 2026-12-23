//! Tidy (B-050, D41): the pictures in the folders of `scenes/` that no scene
//! uses, and the figures of `assets/` without a line in
//! `THIRD-PARTY-NOTICES.md`. `bent tidy` and the Tidy window of the app use
//! the same functions. Nothing is deleted: a file goes to `out/tidy/`, and
//! `put_back` brings it back.

use serde_json::Value;
use std::collections::BTreeSet;
use std::path::{Component, Path, PathBuf};

pub const USAGE: &str = "\
usage: bent tidy                      list the pictures that no scene uses, and
                                      the figures without a notice
       bent tidy away [NAME ...] --yes
                                      put them (or only these) into out/tidy/
       bent tidy back                 bring back what went away last
Ask Mikey before you use --yes. The figures of assets/ always stay.";

const NOTICES: &str = "THIRD-PARTY-NOTICES.md";

/// A cut figure that no scene uses, or a picture alone.
#[derive(Debug, Clone, PartialEq)]
pub struct Spare {
    pub name: String,
    /// The rig comes first, when there is one.
    pub files: Vec<PathBuf>,
    pub bytes: u64,
}

#[derive(Debug, Clone, Default)]
pub struct Found {
    pub spare: Vec<Spare>,
    /// All the figures and backgrounds of `assets/`.
    pub figures: usize,
    /// How many of them are in a scene.
    pub in_scenes: usize,
    /// The folders of `assets/` without a full line in the notices.
    pub no_notice: Vec<String>,
}

/// `a/b/../c` as `a/c`. It does not follow links.
fn flat(p: &Path) -> PathBuf {
    let mut out = PathBuf::new();
    for c in p.components() {
        match c {
            Component::CurDir => {}
            Component::ParentDir if out.file_name().is_some() => {
                out.pop();
            }
            c => out.push(c),
        }
    }
    out
}

/// The files under `dir`, in order. A folder that is a link is not read.
fn walk(dir: &Path, out: &mut Vec<PathBuf>) -> Result<(), String> {
    let bad = |e: std::io::Error| format!("{}: {e}", dir.display());
    let mut all = Vec::new();
    for e in std::fs::read_dir(dir).map_err(bad)? {
        let e = e.map_err(bad)?;
        all.push((e.path(), e.file_type().map_err(bad)?.is_dir()));
    }
    all.sort();
    for (p, is_dir) in all {
        match is_dir {
            true => walk(&p, out)?,
            false => out.push(p),
        }
    }
    Ok(())
}

fn ends(p: &Path, end: &str) -> bool {
    p.to_string_lossy().ends_with(end)
}

fn read(p: &Path) -> Result<Value, String> {
    let text = std::fs::read_to_string(p).map_err(|e| format!("{}: {e}", p.display()))?;
    serde_json::from_str(&text).map_err(|e| format!("{}: {e}", p.display()))
}

/// The files that `list` of `v` names in `field`, relative to `dir`.
fn named(v: &Value, list: &str, field: &str, dir: &Path) -> Vec<PathBuf> {
    let items = v[list].as_array().into_iter().flatten();
    items
        .filter_map(|m| m[field].as_str())
        .map(|f| flat(&dir.join(f)))
        .collect()
}

fn folder(p: &Path) -> &Path {
    p.parent().unwrap_or(Path::new("."))
}

/// The figures of `assets/`: how many, how many of them `rigs` names, and
/// the ones without a full line in the notices. It does not read `scenes/`.
fn library(root: &Path, rigs: &BTreeSet<PathBuf>) -> Result<Found, String> {
    let mut out = Found::default();
    let notices = root.join(NOTICES);
    let notices =
        std::fs::read_to_string(&notices).map_err(|e| format!("{}: {e}", notices.display()))?;
    let noted = noted(&notices);
    let assets = root.join("assets");
    let bad = |e: std::io::Error| format!("{}: {e}", assets.display());
    for e in std::fs::read_dir(&assets).map_err(bad)? {
        let dir = e.map_err(bad)?.path();
        if !dir.is_dir() {
            continue;
        }
        let name = dir
            .file_name()
            .map_or(String::new(), |n| n.to_string_lossy().into_owned());
        out.figures += 1;
        out.in_scenes += usize::from(rigs.iter().any(|r| r.starts_with(&dir)));
        if !noted.contains(&name) {
            out.no_notice.push(name);
        }
    }
    out.no_notice.sort();
    Ok(out)
}

/// Looks through the repo at `root`. `open` holds the rigs of the scene that
/// is open in the app, saved or not. A scene or a rig that cannot be read is
/// an error, because its pictures would look like spare ones.
pub fn look(root: &Path, open: &[PathBuf]) -> Result<Found, String> {
    let root = &flat(root);
    let scenes = root.join("scenes");
    let mut files = Vec::new();
    walk(&scenes, &mut files)?;

    let mut rigs: BTreeSet<PathBuf> = open.iter().map(|p| flat(p)).collect();
    for f in files.iter().filter(|f| ends(f, ".scene.json")) {
        rigs.extend(named(&read(f)?, "cast", "rig", folder(f)));
    }
    // The old copies that the app keeps in out/ name files as in scenes/.
    for e in std::fs::read_dir(root.join("out"))
        .into_iter()
        .flatten()
        .flatten()
    {
        if ends(&e.path(), ".scene.json")
            && let Ok(v) = read(&e.path())
        {
            rigs.extend(named(&v, "cast", "rig", &scenes));
        }
    }

    let mut out = library(root, &rigs)?;
    // A rig directly in scenes/ (the ground, the sea) is for new scenes.
    let stock = |f: &PathBuf| folder(f) == scenes;
    let is_rig = |f: &&PathBuf| ends(f, ".rig.json");
    rigs.extend(files.iter().filter(is_rig).filter(|f| stock(f)).cloned());
    let mut pictures = BTreeSet::new();
    for r in rigs.iter().filter(|r| r.exists()) {
        pictures.extend(named(&read(r)?, "parts", "file", folder(r)));
    }
    let picture = |f: &PathBuf| [".png", ".jpg", ".jpeg"].iter().any(|e| ends(f, e));
    let mut left: BTreeSet<PathBuf> = files
        .iter()
        .filter(|f| !stock(f) && picture(f) && !pictures.contains(*f))
        .cloned()
        .collect();
    for r in files.iter().filter(is_rig).filter(|f| !rigs.contains(*f)) {
        let mut all = vec![r.clone()];
        for p in named(&read(r)?, "parts", "file", folder(r)) {
            all.extend(left.take(&p));
        }
        out.spare.push(spare(all));
    }
    out.spare.extend(left.into_iter().map(|p| spare(vec![p])));
    out.spare.sort_by(|a, b| a.name.cmp(&b.name));
    Ok(out)
}

fn spare(files: Vec<PathBuf>) -> Spare {
    let name = files[0].file_name().map_or(String::new(), |n| {
        n.to_string_lossy()
            .trim_end_matches(".rig.json")
            .to_string()
    });
    let size = |f: &PathBuf| std::fs::metadata(f).map_or(0, |m| m.len());
    Spare {
        name,
        bytes: files.iter().map(size).sum(),
        files,
    }
}

/// The folders of `assets/` that have a row with a source and a licence.
fn noted(text: &str) -> BTreeSet<String> {
    let mut out = BTreeSet::new();
    for row in text.lines().filter(|l| l.starts_with('|')) {
        let cells: Vec<&str> = row.trim_matches('|').split('|').map(str::trim).collect();
        let [_, source, licence, used] = cells.as_slice() else {
            continue;
        };
        if source.is_empty() || licence.is_empty() {
            continue;
        }
        for part in used.split("assets/").skip(1) {
            if let Some((name, _)) = part.split_once('/') {
                out.insert(name.to_string());
            }
        }
    }
    out
}

/// The numbered folders of `out/tidy/`: each one went away in one go.
fn goes(root: &Path) -> Vec<u32> {
    let rd = std::fs::read_dir(root.join("out/tidy"));
    let mut out: Vec<u32> = rd
        .into_iter()
        .flatten()
        .flatten()
        .filter_map(|e| e.file_name().to_str()?.parse().ok())
        .collect();
    out.sort_unstable();
    out
}

/// True: `put_back` has something to bring back.
pub fn can_put_back(root: &Path) -> bool {
    !goes(root).is_empty()
}

fn carry(from: &Path, to: &Path) -> Result<(), String> {
    let bad = |e: std::io::Error| format!("{}: {e}", from.display());
    std::fs::create_dir_all(folder(to)).map_err(bad)?;
    std::fs::rename(from, to).map_err(bad)
}

/// Moves the spare figures with these names to `out/tidy/<number>/`. It
/// looks again first, so a figure that a scene uses by now stays. Returns
/// the number of files.
pub fn put_away(root: &Path, open: &[PathBuf], names: &[String]) -> Result<usize, String> {
    let root = &flat(root);
    let found = look(root, open)?;
    let mut files = Vec::new();
    for n in names {
        let s = found.spare.iter().find(|s| s.name == *n);
        let s = s.ok_or(format!("{n} is not a picture that no scene uses"))?;
        files.extend(&s.files);
    }
    let go = goes(root).last().map_or(1, |n| n + 1);
    let to = root.join("out/tidy").join(go.to_string());
    for f in &files {
        let rel = f.strip_prefix(root).map_err(|e| e.to_string())?;
        carry(f, &to.join(rel))?;
    }
    Ok(files.len())
}

/// Brings back the files that went away last. It never writes over a file.
pub fn put_back(root: &Path) -> Result<usize, String> {
    let root = &flat(root);
    let go = goes(root);
    let go = go.last().ok_or("nothing went away")?;
    let from = root.join("out/tidy").join(go.to_string());
    let mut files = Vec::new();
    walk(&from, &mut files)?;
    let mut pairs = Vec::new();
    for f in &files {
        let to = root.join(f.strip_prefix(&from).map_err(|e| e.to_string())?);
        if to.exists() {
            return Err(format!("{} is there again: nothing moved", to.display()));
        }
        pairs.push((f, to));
    }
    for (f, to) in &pairs {
        carry(f, to)?;
    }
    // Only empty folders are left in it.
    std::fs::remove_dir_all(&from).map_err(|e| format!("{}: {e}", from.display()))?;
    Ok(files.len())
}

/// A size for people.
pub fn size_text(bytes: u64) -> String {
    match bytes {
        0..1_000_000 => format!("{} KB", bytes.div_ceil(1000)),
        b => format!("{:.1} MB", b as f64 / 1e6),
    }
}

pub fn main(args: Vec<String>) -> Result<(), String> {
    let root = crate::app::root();
    let yes = args.iter().any(|a| a == "--yes");
    let words: Vec<&str> = args
        .iter()
        .map(String::as_str)
        .filter(|a| *a != "--yes")
        .collect();
    if words.iter().any(|w| w.starts_with('-')) {
        return Err(String::new());
    }
    match words.as_slice() {
        [] => print(&look(&root, &[])?),
        ["back"] => println!("{} files are back", put_back(&root)?),
        ["away", names @ ..] => {
            let mut names: Vec<String> = names.iter().map(|n| n.to_string()).collect();
            if names.is_empty() {
                let found = look(&root, &[])?;
                names = found.spare.into_iter().map(|s| s.name).collect();
            }
            if names.is_empty() {
                println!("nothing to put away");
            } else if !yes {
                return Err(format!(
                    "this puts away {}. Ask Mikey, then add --yes",
                    names.join(", ")
                ));
            } else {
                let n = put_away(&root, &[], &names)?;
                println!("{n} files are in out/tidy/ (bent tidy back)");
            }
        }
        _ => return Err(String::new()),
    }
    Ok(())
}

fn print(f: &Found) {
    for s in &f.spare {
        println!(
            "spare: {} ({} files, {})",
            s.name,
            s.files.len(),
            size_text(s.bytes)
        );
    }
    for n in &f.no_notice {
        println!("no notice: assets/{n}/ has no source and licence in {NOTICES}");
    }
    println!(
        "{} spare, {} without a notice; {} of the {} figures in assets/ are in a scene",
        f.spare.len(),
        f.no_notice.len(),
        f.in_scenes,
        f.figures
    );
}

#[cfg(test)]
mod tests {
    use super::*;

    struct Repo(PathBuf);
    impl Drop for Repo {
        fn drop(&mut self) {
            let _ = std::fs::remove_dir_all(&self.0);
        }
    }

    impl Repo {
        fn new(name: &str) -> Repo {
            let root =
                std::env::temp_dir().join(format!("bent-tidy-{name}-{}", std::process::id()));
            let _ = std::fs::remove_dir_all(&root);
            let r = Repo(root);
            r.put("scenes/a.scene.json", r#"{"cast": [{"rig": "shots/drumback.rig.json"}, {"rig": "../assets/owl/owl.rig.json"}]}"#);
            r.put("scenes/ground.rig.json", r#"{"parts": []}"#);
            r.put(
                "scenes/shots/drumback.rig.json",
                r#"{"parts": [{"file": "back.png"}, {"file": "both.png"}]}"#,
            );
            // The name is a piece of a name in use, as in the shot drum-bounce.
            r.put(
                "scenes/shots/drum.rig.json",
                r#"{"parts": [{"file": "skin.png"}, {"file": "both.png"}]}"#,
            );
            for p in ["back", "both", "skin", "alone"] {
                r.put(&format!("scenes/shots/{p}.png"), "1234");
            }
            for a in ["owl", "fox", "hen"] {
                r.put(&format!("assets/{a}/{a}.rig.json"), r#"{"parts": []}"#);
            }
            r.put(NOTICES, "| What | Source | Licence | Used in |\n| Picture: owl | https://x | CC0 | `assets/owl/` |\n| Picture: hen | https://x |  | `assets/hen/` |\n");
            r
        }
        fn put(&self, file: &str, text: &str) {
            let p = self.0.join(file);
            std::fs::create_dir_all(p.parent().unwrap()).unwrap();
            std::fs::write(p, text).unwrap();
        }
        fn names(&self, open: &[PathBuf]) -> Vec<String> {
            let f = look(&self.0, open).unwrap();
            f.spare.into_iter().map(|s| s.name).collect()
        }
    }

    #[test]
    fn it_finds_what_no_scene_uses_and_what_has_no_notice() {
        let r = Repo::new("find");
        let f = look(&r.0, &[]).unwrap();
        assert_eq!(r.names(&[]), ["alone.png", "drum"]);
        // The picture that a used figure shares stays.
        assert_eq!(f.spare[1].files.len(), 2);
        assert!(ends(&f.spare[1].files[1], "skin.png"));
        assert_eq!((f.figures, f.in_scenes), (3, 1));
        assert_eq!(f.no_notice, ["fox", "hen"]);
        // The open scene, a Claude copy and an old copy in out/ count too.
        let drum = r.0.join("scenes/../scenes/shots/drum.rig.json");
        assert_eq!(r.names(&[drum]), ["alone.png"]);
        r.put(
            "out/a.before-claude.scene.json",
            r#"{"cast": [{"rig": "shots/drum.rig.json"}]}"#,
        );
        assert_eq!(r.names(&[]), ["alone.png"]);
    }

    #[test]
    fn a_scene_that_it_cannot_read_stops_it() {
        let r = Repo::new("bad");
        r.put("scenes/b.scene.json", "{");
        assert!(look(&r.0, &[]).is_err());
        assert!(put_away(&r.0, &[], &["drum".into()]).is_err());
        assert!(r.0.join("scenes/shots/drum.rig.json").exists());
    }

    #[test]
    fn files_go_away_and_come_back() {
        let r = Repo::new("away");
        assert!(put_away(&r.0, &[], &["drumback".into()]).is_err());
        assert_eq!(put_away(&r.0, &[], &["drum".into()]), Ok(2));
        assert_eq!(put_away(&r.0, &[], &["alone.png".into()]), Ok(1));
        assert!(r.names(&[]).is_empty());
        assert!(r.0.join("out/tidy/1/scenes/shots/skin.png").exists());
        // It does not write over a new file with the same name.
        r.put("scenes/shots/alone.png", "new");
        assert!(put_back(&r.0).is_err());
        std::fs::remove_file(r.0.join("scenes/shots/alone.png")).unwrap();
        assert_eq!(put_back(&r.0), Ok(1));
        assert_eq!(put_back(&r.0), Ok(2));
        assert!(!can_put_back(&r.0));
        assert_eq!(r.names(&[]), ["alone.png", "drum"]);
    }

    /// The rule of CLAUDE.md: a source and a licence for each picture.
    #[test]
    fn each_figure_of_the_repo_has_a_notice() {
        // Other tests write scenes in scenes/ at the same time: not `look`.
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let f = library(root, &BTreeSet::new()).unwrap();
        assert!(f.figures > 1000);
        assert_eq!(f.no_notice, [""; 0]);
    }
}
