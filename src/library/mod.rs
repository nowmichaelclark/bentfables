//! The library (B-041, D41): every figure and background of `assets/`,
//! with what it can do (`assets/uses.txt`). `bent library` and the Library
//! panel of the app find figures with the same function (`Library::find`).
//! `looks.rs` checks a scene against the same lines.

mod looks;
#[cfg(test)]
mod tests;

pub use looks::{looks, looks_of, rest_box};

use crate::puppet::rig_files;
use std::collections::{HashMap, HashSet};
use std::path::{Path, PathBuf};

pub const USAGE: &str = "\
usage: bent library find [WORD ...] [--kind K] [--faces left|right|front] [--for BACKGROUND]
       bent library check
  find    print the figures and the backgrounds that fit: the name, the kind,
          the side that it faces, the note and the rig file
  WORD    each word must start a word of the name, the kind or the note
  --kind  a kind of assets/uses.txt (ground, wheels, cut, perch, air ...), or a
          group: stands, drives, waist, perches, flies, water, hangs, plants,
          things, places, backgrounds
  --for   only what fits this background (for example bg-ga-swamp)
  check   each puppet and each background has a line in assets/uses.txt";

/// The kinds of `uses.txt` in groups, for people: the word for the
/// command, the word on the button and the kinds.
pub const GROUPS: [(&str, &str, &[&str]); 11] = [
    ("stands", "Stands", &["ground"]),
    ("drives", "Drives", &["wheels"]),
    ("waist", "Cut at the waist", &["cut"]),
    ("perches", "Perches", &["perch"]),
    ("flies", "Flies", &["air"]),
    ("water", "On water", &["float", "water"]),
    ("hangs", "Hangs", &["hang"]),
    ("plants", "Plants", &["plant", "sprig"]),
    ("things", "Things", &["item", "flat"]),
    ("places", "Places", &["place"]),
    ("backgrounds", "Backgrounds", &["background"]),
];

const KINDS: [&str; 14] = [
    "ground",
    "wheels",
    "cut",
    "perch",
    "air",
    "water",
    "float",
    "flat",
    "hang",
    "plant",
    "sprig",
    "item",
    "place",
    "background",
];
const FACES: [&str; 5] = ["left", "right", "front", "front-left", "front-right"];

/// What a background allows: how vehicles can go, and the highest y of
/// the feet and of the hull.
#[derive(Debug, Clone, PartialEq)]
pub struct Ground {
    pub lane: String,
    pub land: Option<f32>,
    pub water: Option<f32>,
}

/// One line of `uses.txt`.
#[derive(Debug, Clone, PartialEq)]
pub struct Use {
    pub kind: String,
    /// The side that it looks to, or empty.
    pub faces: String,
    pub ground: Option<Ground>,
    pub note: String,
}

/// One figure or background that a scene can use.
#[derive(Debug, Clone)]
pub struct Entry {
    pub name: String,
    pub rig: PathBuf,
    /// None: it has no line in `uses.txt` yet.
    pub line: Option<Use>,
}

impl Entry {
    pub fn kind(&self) -> &str {
        self.line.as_ref().map_or("", |u| &u.kind)
    }
    pub fn is_background(&self) -> bool {
        self.kind() == "background"
    }
    /// What it can do, in a few words.
    pub fn about(&self) -> String {
        let Some(u) = &self.line else {
            return "no line in assets/uses.txt yet".into();
        };
        let mut out = GROUPS
            .iter()
            .find(|g| g.2.contains(&u.kind.as_str()))
            .map_or(u.kind.clone(), |g| g.1.to_lowercase());
        if !u.faces.is_empty() {
            out += &format!(", faces {}", u.faces);
        }
        if !u.note.is_empty() {
            out += &format!(": {}", u.note);
        }
        out
    }
}

/// What to find. An empty field asks for nothing.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Want {
    pub words: String,
    /// A kind or a group.
    pub kind: String,
    pub faces: String,
    /// The name of a background.
    pub fits: String,
}

pub struct Library {
    pub entries: Vec<Entry>,
    lines: HashMap<String, Use>,
}

/// Reads the text of `uses.txt`: a name and its line.
pub fn read_uses(text: &str) -> Result<HashMap<String, Use>, String> {
    let mut out = HashMap::new();
    for (i, raw) in text.lines().enumerate() {
        let line = raw.split('#').next().unwrap_or("");
        let (head, note) = line.split_once(':').unwrap_or((line, ""));
        let f: Vec<&str> = head.split_whitespace().collect();
        let bad = || format!("uses.txt:{}: cannot read this line", i + 1);
        let (name, mut u) = match f.as_slice() {
            [] => continue,
            [
                name,
                "background",
                lane @ ("across" | "away" | "none"),
                land,
                water,
            ] => {
                let y = |v: &str| match v {
                    "-" => Ok(None),
                    v => v.parse::<f32>().map(Some).map_err(|_| bad()),
                };
                let ground = Ground {
                    lane: lane.to_string(),
                    land: y(land)?,
                    water: y(water)?,
                };
                let u = Use {
                    kind: "background".into(),
                    faces: String::new(),
                    ground: Some(ground),
                    note: String::new(),
                };
                (name, u)
            }
            [name, kind, faces @ ..]
                if KINDS[..13].contains(kind)
                    && (faces.is_empty() || faces.len() == 1)
                    && faces.iter().all(|f| FACES.contains(f)) =>
            {
                let u = Use {
                    kind: kind.to_string(),
                    faces: faces.concat(),
                    ground: None,
                    note: String::new(),
                };
                (name, u)
            }
            _ => return Err(bad()),
        };
        u.note = note.trim().to_string();
        if out.insert(name.to_string(), u).is_some() {
            return Err(format!("uses.txt:{}: {name} is here twice", i + 1));
        }
    }
    Ok(out)
}

/// The name of a rig file in `uses.txt`: a background has the name of its
/// folder, another rig has the name of its file.
pub fn home(rig: &Path) -> String {
    let part =
        |p: Option<&std::ffi::OsStr>| p.map_or(String::new(), |n| n.to_string_lossy().into_owned());
    let folder = part(rig.parent().and_then(Path::file_name));
    let file = part(rig.file_name());
    match folder.starts_with("bg-") {
        true => folder,
        false => file.trim_end_matches(".rig.json").to_string(),
    }
}

/// True if `word` is the start of a word of `text`.
fn starts_word(text: &str, word: &str) -> bool {
    text.match_indices(word).any(|(i, _)| {
        !text[..i]
            .chars()
            .next_back()
            .is_some_and(char::is_alphanumeric)
    })
}

/// True if a figure with the line `u` has a place on background `g`.
fn fits(u: &Use, g: &Ground) -> bool {
    match u.kind.as_str() {
        "ground" | "plant" => g.land.is_some(),
        "wheels" => g.lane == "across" || (g.lane == "away" && u.faces == "front"),
        "float" | "water" => g.water.is_some(),
        "background" => false,
        _ => true,
    }
}

/// The line of the rig file `rig` in the `uses.txt` of the repo.
pub fn line_of(rig: &Path) -> Option<Use> {
    let text = std::fs::read_to_string(crate::app::root().join("assets/uses.txt")).ok()?;
    read_uses(&text).ok()?.remove(&home(rig))
}

impl Library {
    pub fn load(root: &Path) -> Result<Library, String> {
        let path = root.join("assets/uses.txt");
        let text =
            std::fs::read_to_string(&path).map_err(|e| format!("{}: {e}", path.display()))?;
        let lines = read_uses(&text)?;
        let mut entries = Vec::new();
        let mut seen = HashSet::new();
        for (_, files) in rig_files(root) {
            for rig in files {
                let name = home(&rig);
                // The quiet copy of a background is the same place, and the
                // copies of a leaf are the same leaf.
                if rig.ends_with("bg-quiet.rig.json") || !seen.insert(name.clone()) {
                    continue;
                }
                let line = lines.get(&name).cloned();
                entries.push(Entry { name, rig, line });
            }
        }
        entries.sort_by(|a, b| a.name.cmp(&b.name));
        Ok(Library { entries, lines })
    }

    /// The line of a rig file.
    pub fn line(&self, rig: &Path) -> Option<&Use> {
        self.lines.get(&home(rig))
    }

    /// True if `name` is a background with a line.
    pub fn has_ground(&self, name: &str) -> bool {
        self.lines.get(name).is_some_and(|u| u.ground.is_some())
    }

    /// The figures and backgrounds that fit `want`, by name, with their
    /// numbers in `entries`.
    pub fn find(&self, want: &Want) -> Result<Vec<(usize, &Entry)>, String> {
        let kinds: Vec<&str> = match GROUPS.iter().find(|g| g.0 == want.kind) {
            // `water` is a group and a kind: the group has both.
            Some(g) => g.2.to_vec(),
            None if want.kind.is_empty() => Vec::new(),
            None if KINDS.contains(&want.kind.as_str()) => vec![&want.kind],
            None => return Err(format!("no kind {:?}", want.kind)),
        };
        if !want.faces.is_empty() && !["left", "right", "front"].contains(&want.faces.as_str()) {
            return Err(format!(
                "--faces: left, right or front, not {:?}",
                want.faces
            ));
        }
        let ground = match want.fits.as_str() {
            "" => None,
            name => Some(
                self.lines
                    .get(name)
                    .and_then(|u| u.ground.as_ref())
                    .ok_or(format!("no background {name:?} in assets/uses.txt"))?,
            ),
        };
        let words = want.words.to_lowercase();
        let words: Vec<&str> = words.split_whitespace().collect();
        Ok(self
            .entries
            .iter()
            .enumerate()
            .filter(|(_, e)| kinds.is_empty() || kinds.contains(&e.kind()))
            .filter(|(_, e)| {
                let side = e.line.as_ref().map_or("", |u| &u.faces);
                want.faces.is_empty() || side.split('-').any(|s| s == want.faces)
            })
            .filter(|(_, e)| match (ground, &e.line) {
                (None, _) => true,
                (Some(g), Some(u)) => fits(u, g),
                (Some(_), None) => true,
            })
            .filter(|(_, e)| {
                words.is_empty() || {
                    let text = format!("{} {} {}", e.name, e.kind(), e.about()).to_lowercase();
                    words.iter().all(|w| starts_word(&text, w))
                }
            })
            .collect())
    }

    /// Puppets and backgrounds with no line in `uses.txt`, and lines with
    /// no picture.
    fn problems(&self, root: &Path) -> Result<Vec<String>, String> {
        let path = root.join("assets/puppets.spec.txt");
        let spec =
            std::fs::read_to_string(&path).map_err(|e| format!("{}: {e}", path.display()))?;
        let mut out: Vec<String> = spec
            .lines()
            .filter_map(|l| l.strip_prefix('@')?.split_whitespace().next())
            .filter(|n| !self.lines.contains_key(*n))
            .map(|n| format!("{n}: no line in assets/uses.txt"))
            .collect();
        for e in &self.entries {
            if e.line.is_none() && e.name.starts_with("bg-") {
                out.push(format!("{}: no line in assets/uses.txt", e.name));
            }
        }
        let have: HashSet<&str> = self.entries.iter().map(|e| e.name.as_str()).collect();
        for n in self.lines.keys() {
            if !have.contains(n.as_str()) {
                out.push(format!("{n}: in uses.txt, but it has no rig in assets"));
            }
        }
        out.sort();
        Ok(out)
    }
}

/// Runs `bent library ...`. An empty error means: show the usage.
pub fn main(args: Vec<String>) -> Result<(), String> {
    let root = crate::app::root();
    let mut it = args.into_iter();
    match it.next().as_deref() {
        Some("find") => {
            let mut want = Want::default();
            while let Some(a) = it.next() {
                let mut value = || it.next().ok_or(format!("{a} needs a value"));
                match a.as_str() {
                    "--kind" => want.kind = value()?,
                    "--faces" => want.faces = value()?,
                    "--for" => want.fits = value()?,
                    "-h" | "--help" => return Err(String::new()),
                    o if o.starts_with('-') => return Err(format!("unknown option {o}")),
                    w => want.words += &format!("{w} "),
                }
            }
            let lib = Library::load(&root)?;
            let found = lib.find(&want)?;
            for (_, e) in &found {
                let rig = e.rig.strip_prefix(&root).unwrap_or(&e.rig);
                println!("{}  {}  {}", e.name, e.about(), rig.display());
            }
            println!("{} found", found.len());
            Ok(())
        }
        Some("check") => {
            let lib = Library::load(&root)?;
            let bad = lib.problems(&root)?;
            for b in &bad {
                println!("{b}");
            }
            if !bad.is_empty() {
                return Err(format!("{} problems", bad.len()));
            }
            println!("library: {} figures and backgrounds OK", lib.entries.len());
            Ok(())
        }
        _ => Err(String::new()),
    }
}
