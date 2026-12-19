//! `bent backdrop`: a background from a picture (B-018). It does the steps
//! that B-009 and B-010 did by hand with Pillow: crop the picture to 4:3,
//! scale it to the stage (2880 × 2160) with Lanczos, make it grey, and make
//! a quiet copy (lighter, less contrast, a little soft). Only simple
//! filters: no new pixels (D6).
//!
//! It writes `assets/bg-<name>/`: `backdrop.json` (the source, its sha256,
//! the crop and the settings), `parts/bg.png`, `parts/bg-quiet.png` and a
//! rig for each, and it puts the source and the licence in
//! `THIRD-PARTY-NOTICES.md` (D5). The app runs this same command.

use crate::cut::pil::{self, Filter, Img};
use crate::cut::{decode, sha256, write_png};
use serde_json::{Value, json};
use std::path::{Path, PathBuf};

pub const USAGE: &str = "\
usage: bent backdrop <picture> --name NAME --crop X0,Y0,X1,Y1
                     --licence LICENCE --page URL --author TEXT --what TEXT
                     --not-ai [--lift 0.42] [--soft 5]

  Makes assets/bg-NAME/ from the picture: crop the box (source pixels,
  4:3), scale it to 2880 x 2160 (Lanczos), make it grey, and make a quiet
  copy (lift and soften). Writes the source and the licence to
  THIRD-PARTY-NOTICES.md.

  --licence   one of: Pexels licence, Unsplash licence, Public domain,
              CC0, CC BY 2.0, CC BY 3.0, CC BY 4.0, Mikey's own picture
  --page      the page of the picture (its licence shows there)
  --author    who made the picture
  --what      a few words: what the picture shows
  --not-ai    you checked that the picture is not AI-made (D6)
  --lift N    1 keeps the grey picture, 0 makes it all white (default 0.42)
  --soft N    the blur radius in stage pixels (default 5)";

/// The stage size in pixels (`format::STAGE_W`, at 4:3).
pub const SIZE: (usize, usize) = (2880, 2160);

/// The licences that allow changes and commercial use (CLAUDE.md, D5).
/// CC BY-SA is not here: Mikey decides each one first.
pub const LICENCES: [&str; 8] = [
    "Pexels licence",
    "Unsplash licence",
    "Public domain",
    "CC0",
    "CC BY 2.0",
    "CC BY 3.0",
    "CC BY 4.0",
    "Mikey's own picture",
];

pub const LIFT: f64 = 0.42;
pub const SOFT: f32 = 5.0;

/// Everything that makes one background.
#[derive(Debug, Clone, PartialEq)]
pub struct Spec {
    pub picture: PathBuf,
    pub name: String,
    /// `(x0, y0, x1, y1)` in source pixels, the ends outside.
    pub crop: [usize; 4],
    pub licence: String,
    pub page: String,
    pub author: String,
    pub what: String,
    pub not_ai: bool,
    pub lift: f64,
    pub soft: f32,
}

impl Spec {
    /// The arguments after `bent backdrop`, so the app can run the same
    /// command that Claude runs.
    pub fn args(&self) -> Vec<String> {
        let [x0, y0, x1, y1] = self.crop;
        let mut a = vec![
            self.picture.display().to_string(),
            "--name".into(),
            self.name.clone(),
            "--crop".into(),
            format!("{x0},{y0},{x1},{y1}"),
            "--licence".into(),
            self.licence.clone(),
            "--page".into(),
            self.page.clone(),
            "--author".into(),
            self.author.clone(),
            "--what".into(),
            self.what.clone(),
            "--lift".into(),
            format!("{}", self.lift),
            "--soft".into(),
            format!("{}", self.soft),
        ];
        if self.not_ai {
            a.push("--not-ai".into());
        }
        a
    }

    pub fn source(&self) -> Source {
        Source {
            licence: self.licence.clone(),
            page: self.page.clone(),
            author: self.author.clone(),
            what: self.what.clone(),
            not_ai: self.not_ai,
        }
    }

    /// Finds the first thing that is wrong, before any work starts.
    pub fn check(&self, w: usize, h: usize) -> Result<(), String> {
        if !good_name(&self.name) {
            return Err("the name: use only a to z, 0 to 9 and '-'".into());
        }
        let [x0, y0, x1, y1] = self.crop;
        if x1 <= x0 || y1 <= y0 || x1 > w || y1 > h {
            return Err(format!(
                "the crop box is not inside the picture ({w} x {h})"
            ));
        }
        if !is_4_3(x1 - x0, y1 - y0) {
            return Err(format!(
                "the crop box is {} x {}, not 4:3",
                x1 - x0,
                y1 - y0
            ));
        }
        self.source().check()?;
        if !(0.0..=1.0).contains(&self.lift) || !(0.0..=50.0).contains(&self.soft) {
            return Err("lift is from 0 to 1, soft from 0 to 50".into());
        }
        Ok(())
    }
}

/// The source of a picture: what the licence rules check (CLAUDE.md, D5,
/// D6). `bent backdrop` and `bent cut new` (B-020) use the same rules.
#[derive(Debug, Clone, PartialEq, Default)]
pub struct Source {
    pub licence: String,
    pub page: String,
    pub author: String,
    pub what: String,
    pub not_ai: bool,
}

impl Source {
    pub fn check(&self) -> Result<(), String> {
        if !LICENCES.contains(&self.licence.as_str()) {
            return Err(format!(
                "the licence \"{}\" is not one that allows changes and commercial use \
                 ({}). For CC BY-SA, ask Mikey first",
                self.licence,
                LICENCES.join(", ")
            ));
        }
        if self.licence != "Mikey's own picture" && !self.page.starts_with("http") {
            return Err("give the page of the picture (a web address)".into());
        }
        if self.author.trim().is_empty() || self.what.trim().is_empty() {
            return Err("give the author and a few words on what it shows".into());
        }
        if !self.not_ai {
            return Err("check that the picture is not AI-made (D6), then say so".into());
        }
        Ok(())
    }

    /// The source flags of a command line: `--licence`, `--page`,
    /// `--author`, `--what` and `--not-ai`.
    pub fn args(&self) -> Vec<String> {
        let mut a = vec![
            "--licence".into(),
            self.licence.clone(),
            "--page".into(),
            self.page.clone(),
            "--author".into(),
            self.author.clone(),
            "--what".into(),
            self.what.clone(),
        ];
        if self.not_ai {
            a.push("--not-ai".into());
        }
        a
    }

    /// Reads one source flag. Returns false if `flag` is not one.
    pub fn take(
        &mut self,
        flag: &str,
        it: &mut impl Iterator<Item = String>,
    ) -> Result<bool, String> {
        let mut val = |what: &str| it.next().ok_or(format!("{flag} needs {what}"));
        match flag {
            "--licence" | "--license" => self.licence = val("a licence")?,
            "--page" => self.page = val("a web address")?,
            "--author" => self.author = val("a name")?,
            "--what" => self.what = val("a few words")?,
            "--not-ai" => self.not_ai = true,
            _ => return Ok(false),
        }
        Ok(true)
    }

    /// The row of `THIRD-PARTY-NOTICES.md` for the folder `key`
    /// (`assets/<name>/`). `how` says what the tool did with the picture.
    pub fn row(&self, size: &str, how: &str, key: &str) -> String {
        let clean = |s: &str| s.replace('|', "/").replace('\n', " ").trim().to_string();
        let size = if size.is_empty() {
            String::new()
        } else {
            format!(", {size}")
        };
        let source = if self.page.is_empty() {
            "Mikey".to_string()
        } else {
            clean(&self.page)
        };
        let licence = match self.licence.as_str() {
            "CC BY 2.0" => "CC BY 2.0 (https://creativecommons.org/licenses/by/2.0/)".into(),
            "CC BY 3.0" => "CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/)".into(),
            "CC BY 4.0" => "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)".into(),
            l => l.to_string(),
        };
        format!(
            "| Picture: {} by {}{size}; {how}. Checked: not AI-made | {source} | {licence} | {key} |",
            clean(&self.what),
            clean(&self.author),
        )
    }

    /// Puts the row in `root/THIRD-PARTY-NOTICES.md`, in place of a row
    /// for the same folder.
    pub fn note(&self, root: &Path, size: &str, how: &str, key: &str) -> Result<(), String> {
        let path = root.join("THIRD-PARTY-NOTICES.md");
        let text =
            std::fs::read_to_string(&path).map_err(|e| format!("{}: {e}", path.display()))?;
        let row = self.row(size, how, key);
        std::fs::write(&path, put_row(&text, &row, key))
            .map_err(|e| format!("{}: {e}", path.display()))
    }
}

/// A file and folder name: a to z, 0 to 9 and '-', not empty.
pub fn good_name(name: &str) -> bool {
    !name.is_empty()
        && !name.starts_with('-')
        && name
            .chars()
            .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-')
}

/// True if `w × h` is 4:3 within one source pixel either way.
pub fn is_4_3(w: usize, h: usize) -> bool {
    (w as i64 * 3 - h as i64 * 4).abs() <= 4
}

/// The largest 4:3 box in the middle of a picture.
pub fn largest_box(w: usize, h: usize) -> [usize; 4] {
    let (bw, bh) = if w * 3 >= h * 4 {
        (h * 4 / 3, h)
    } else {
        (w, w * 3 / 4)
    };
    let (x0, y0) = ((w - bw) / 2, (h - bh) / 2);
    [x0, y0, x0 + bw, y0 + bh]
}

/// The quiet copy: `point(lambda v: round(255 - (255 - v) * lift))`, then
/// `GaussianBlur(soft)`, as the old `scenes/skunk_scene.py` did (B-010).
pub fn quiet(grey: &Img, lift: f64, soft: f32) -> Img {
    // Python's float maths in f64, and round() ties to even.
    let lut: Vec<u8> = (0..=255)
        .map(|v: i32| (255.0 - (255 - v) as f64 * lift).round_ties_even() as u8)
        .collect();
    let mut out = grey.clone();
    for v in &mut out.data {
        *v = lut[*v as usize];
    }
    pil::gaussian_blur(&mut out, soft);
    out
}

/// Crop, scale with Lanczos, make grey (`crop(box).resize(SIZE,
/// LANCZOS).convert("L")`, as B-009).
pub fn grey(rgb: &Img, crop: [usize; 4]) -> Img {
    let [x0, y0, x1, y1] = crop;
    let part = rgb.crop(x0, y0, x1, y1);
    pil::resize(&part, SIZE.0, SIZE.1, Filter::Lanczos).to_l()
}

/// The repo folder that holds `assets/` (the working folder).
fn repo() -> PathBuf {
    std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
}

fn home() -> PathBuf {
    PathBuf::from(std::env::var("HOME").unwrap_or_default())
}

/// Runs `bent backdrop ...` with the arguments after `backdrop`.
pub fn main(args: Vec<String>) -> Result<(), String> {
    let spec = parse(args)?;
    let made = make(&spec, &repo())?;
    eprintln!("bent backdrop: made {}", made.display());
    Ok(())
}

fn parse(args: Vec<String>) -> Result<Spec, String> {
    let mut it = args.into_iter();
    let mut picture = None;
    let mut s = Spec {
        picture: PathBuf::new(),
        name: String::new(),
        crop: [0; 4],
        licence: String::new(),
        page: String::new(),
        author: String::new(),
        what: String::new(),
        not_ai: false,
        lift: LIFT,
        soft: SOFT,
    };
    let mut crop = false;
    while let Some(a) = it.next() {
        let mut val = |what: &str| it.next().ok_or(format!("{a} needs {what}"));
        match a.as_str() {
            "--name" => s.name = val("a name")?,
            "--crop" => {
                let v: Vec<usize> = val("X0,Y0,X1,Y1")?
                    .split(',')
                    .map(|n| n.trim().parse())
                    .collect::<Result<_, _>>()
                    .map_err(|_| "--crop needs four whole numbers: X0,Y0,X1,Y1")?;
                s.crop = v
                    .try_into()
                    .map_err(|_| "--crop needs four numbers: X0,Y0,X1,Y1")?;
                crop = true;
            }
            "--licence" | "--license" => s.licence = val("a licence")?,
            "--page" => s.page = val("a web address")?,
            "--author" => s.author = val("a name")?,
            "--what" => s.what = val("a few words")?,
            "--lift" => {
                s.lift = val("a number")?
                    .parse()
                    .map_err(|_| "--lift needs a number")?
            }
            "--soft" => {
                s.soft = val("a number")?
                    .parse()
                    .map_err(|_| "--soft needs a number")?
            }
            "--not-ai" => s.not_ai = true,
            "-h" | "--help" => return Err(String::new()),
            x if x.starts_with('-') => return Err(format!("unknown option {x}")),
            x => {
                if picture.replace(PathBuf::from(x)).is_some() {
                    return Err("give one picture".into());
                }
            }
        }
    }
    s.picture = picture.ok_or("give a picture file")?;
    if !crop {
        return Err("give --crop X0,Y0,X1,Y1".into());
    }
    Ok(s)
}

/// Makes the background in `root/assets/bg-<name>/` and returns that folder.
pub fn make(spec: &Spec, root: &Path) -> Result<PathBuf, String> {
    let bytes =
        std::fs::read(&spec.picture).map_err(|e| format!("{}: {e}", spec.picture.display()))?;
    let rgb = decode(&bytes).map_err(|e| format!("{}: {e}", spec.picture.display()))?;
    spec.check(rgb.w, rgb.h)?;
    let sum = sha256(&bytes);
    // Keep the source outside the repo, as B-009 did, so that the steps
    // can run again. Copy it only if it is not there already.
    let source = keep_source(&spec.picture, &bytes, &sum)?;

    let size = format!("{} x {} px", rgb.w, rgb.h);
    let bg = grey(&rgb, spec.crop);
    drop(rgb);
    let soft = quiet(&bg, spec.lift, spec.soft);

    let dir = root.join("assets").join(format!("bg-{}", spec.name));
    let parts = dir.join("parts");
    std::fs::create_dir_all(&parts).map_err(|e| format!("{}: {e}", parts.display()))?;
    write_png(&parts.join("bg.png"), &bg)?;
    write_png(&parts.join("bg-quiet.png"), &soft)?;

    let name = format!("bg-{}", spec.name);
    write_json(
        &dir.join(format!("{name}.rig.json")),
        &rig(&name, "parts/bg.png"),
    )?;
    write_json(
        &dir.join("bg-quiet.rig.json"),
        &rig(&format!("{name}-quiet"), "parts/bg-quiet.png"),
    )?;
    let backdrop = json!({
        "name": name,
        "source": {
            "path": source,
            "page": spec.page,
            "author": spec.author,
            "licence": spec.licence,
            "not_ai": spec.not_ai,
            "sha256": sum,
        },
        "crop": spec.crop,
        "size": [SIZE.0, SIZE.1],
        "lift": spec.lift,
        "soft": spec.soft,
        "how": "bent backdrop (B-018): crop the box (x0, y0, x1, y1) in source pixels, \
                scale it to size with Lanczos, make it grey (ITU-R 601 luma, Pillow 'L'): \
                bg.png. bg-quiet.png: v -> round(255 - (255 - v) * lift), then a \
                Gaussian blur of radius soft (Pillow's maths). No other change.",
    });
    write_json(&dir.join("backdrop.json"), &backdrop)?;
    note(root, spec, &name, &size)?;
    Ok(dir)
}

fn rig(name: &str, file: &str) -> Value {
    json!({
        "format": crate::format::RIG_FORMAT,
        "name": name,
        "parts": [{"name": "bg", "file": file, "pin": [0, 0]}],
    })
}

pub(crate) fn write_json(path: &Path, v: &Value) -> Result<(), String> {
    let text = serde_json::to_string_pretty(v).map_err(|e| e.to_string())? + "\n";
    std::fs::write(path, text).map_err(|e| format!("{}: {e}", path.display()))
}

/// Copies the source to `~/.cache/bentfables/sources/` if no file there has
/// the same bytes, and returns its path with `~/`.
pub(crate) fn keep_source(picture: &Path, bytes: &[u8], sum: &str) -> Result<String, String> {
    let dir = home().join(".cache/bentfables/sources");
    std::fs::create_dir_all(&dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    let file = picture
        .file_name()
        .map_or("picture".into(), |f| f.to_string_lossy().into_owned());
    let mut target = dir.join(&file);
    if target.exists() {
        let old = std::fs::read(&target).map_err(|e| format!("{}: {e}", target.display()))?;
        if sha256(&old) != sum {
            target = dir.join(format!("{}-{file}", &sum[..8]));
        }
    }
    if !target.exists() {
        std::fs::write(&target, bytes).map_err(|e| format!("{}: {e}", target.display()))?;
    }
    let rel = target.strip_prefix(home()).unwrap_or(&target);
    Ok(format!("~/{}", rel.display()))
}

/// The `how` of a background's notice row.
const HOW: &str = "`bent backdrop` (B-018) cropped it to 4:3, made it grey, and made a \
                   lighter, softer copy (`bg-quiet.png`)";

/// The row of the background in `THIRD-PARTY-NOTICES.md`. A row for the
/// same folder is replaced, so a second run does not add a second row.
fn note(root: &Path, spec: &Spec, name: &str, size: &str) -> Result<(), String> {
    spec.source()
        .note(root, size, HOW, &format!("`assets/{name}/`"))
}

/// Puts `row` in the first table of `text`: in place of the row that ends
/// with `key |`, or after the last row of the table.
pub fn put_row(text: &str, row: &str, key: &str) -> String {
    let mut lines: Vec<&str> = text.lines().collect();
    let end = format!("{key} |");
    if let Some(i) = lines
        .iter()
        .position(|l| l.starts_with('|') && l.trim_end().ends_with(&end))
    {
        lines[i] = row;
    } else {
        let first = lines.iter().position(|l| l.starts_with('|'));
        let last = first.map(|f| f + lines[f..].iter().take_while(|l| l.starts_with('|')).count());
        match last {
            Some(at) => lines.insert(at, row),
            None => {
                lines.push("");
                lines.push(row);
            }
        }
    }
    let mut out = lines.join("\n");
    if text.ends_with('\n') {
        out.push('\n');
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn spec() -> Spec {
        Spec {
            picture: PathBuf::from("x.jpg"),
            name: "test-woods".into(),
            crop: [222, 0, 3778, 2667],
            licence: "Pexels licence".into(),
            page: "https://www.pexels.com/photo/14067412/".into(),
            author: "Cole Kitchen".into(),
            what: "a waterfall in fall woods".into(),
            not_ai: true,
            lift: LIFT,
            soft: SOFT,
        }
    }

    #[test]
    fn the_args_read_back_the_same() {
        let s = spec();
        let mut back = parse(s.args()).unwrap();
        back.picture = s.picture.clone();
        assert_eq!(back, s);
    }

    #[test]
    fn the_checks_refuse_bad_specs() {
        let s = spec();
        assert!(s.check(4000, 2667).is_ok());
        let mut b = s.clone();
        b.crop = [0, 0, 4000, 2667];
        assert!(b.check(4000, 2667).unwrap_err().contains("4:3"));
        let mut b = s.clone();
        b.licence = "CC BY-NC 4.0".into();
        assert!(b.check(4000, 2667).is_err());
        let mut b = s.clone();
        b.licence = "CC BY-SA 4.0".into();
        assert!(b.check(4000, 2667).unwrap_err().contains("ask Mikey"));
        let mut b = s.clone();
        b.not_ai = false;
        assert!(b.check(4000, 2667).is_err());
        let mut b = s;
        b.name = "Woods 2".into();
        assert!(b.check(4000, 2667).is_err());
    }

    #[test]
    fn the_largest_box_is_4_3_and_in_the_middle() {
        let b = largest_box(4000, 2667);
        assert!(is_4_3(b[2] - b[0], b[3] - b[1]), "{b:?}");
        assert_eq!(b, [222, 0, 3778, 2667]);
        let b = largest_box(3000, 4000);
        assert_eq!(b, [0, 875, 3000, 3125]);
    }

    #[test]
    fn the_row_reads_as_before_b020() {
        let s = Source {
            licence: "CC BY 2.0".into(),
            page: "https://example.org/p".into(),
            author: "A | B".into(),
            what: "a tree".into(),
            not_ai: true,
        };
        assert_eq!(
            s.row("10 x 20 px", HOW, "`assets/bg-t/`"),
            "| Picture: a tree by A / B, 10 x 20 px; `bent backdrop` (B-018) cropped it to 4:3, \
             made it grey, and made a lighter, softer copy (`bg-quiet.png`). Checked: not \
             AI-made | https://example.org/p | CC BY 2.0 \
             (https://creativecommons.org/licenses/by/2.0/) | `assets/bg-t/` |"
        );
    }

    #[test]
    fn a_second_run_replaces_the_row() {
        let text = "# T\n\n| What | Source |\n|---|---|\n| a | `x/` |\n\n## Credits\n";
        let once = put_row(text, "| new | `assets/bg-w/` |", "`assets/bg-w/`");
        assert_eq!(
            once,
            "# T\n\n| What | Source |\n|---|---|\n| a | `x/` |\n| new | `assets/bg-w/` |\n\n## Credits\n"
        );
        let twice = put_row(&once, "| newer | `assets/bg-w/` |", "`assets/bg-w/`");
        assert_eq!(twice, once.replace("| new |", "| newer |"));
    }

    /// The steps give the pixels of B-009 and B-010 (Pillow) from the same
    /// source. Runs only where the source is in the cache.
    #[test]
    fn the_woods_come_out_as_in_b009_and_b010() {
        let src = home().join(".cache/bentfables/sources/pexels-14067412-georgia-waterfall.jpg");
        let Ok(bytes) = std::fs::read(&src) else {
            eprintln!("skipped: no {}", src.display());
            return;
        };
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets/bg-georgia-woods/parts");
        let read = |f: &str| {
            let img = decode(&std::fs::read(root.join(f)).unwrap()).unwrap();
            img.to_l()
        };
        let bg = grey(&decode(&bytes).unwrap(), [222, 0, 3778, 2667]);
        assert!(bg.data == read("bg.png").data, "bg.png differs");
        let soft = quiet(&bg, LIFT, SOFT);
        assert!(
            soft.data == read("bg-quiet.png").data,
            "bg-quiet.png differs"
        );
    }
}
