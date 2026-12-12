//! `bent commons <link>`: the source of a Wikimedia Commons picture. Mikey
//! asked for it on 2026-12-09 (it was in `plan/inbox.md`). It reads the
//! file page with the Commons API (the author, the license and the title)
//! and downloads the original file, the largest copy, to
//! `~/.cache/bentfables/sources/`. It prints one JSON object. The app's
//! source forms run this same command ("Fill in from Commons").
//!
//! It uses `curl`, so the app needs no TLS crate (`plan/tech.md`).
//! It does not tick "not AI-made" (D6): Mikey checks each picture. But it
//! refuses a file that Commons puts in an AI-generated category.

use crate::backdrop::{LICENCES, keep_source};
use crate::cut::sha256;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::path::Path;
use std::process::Command;

pub const USAGE: &str = "\
usage: bent commons <link> [--no-download]

  Reads a Wikimedia Commons file page with the Commons API: the author,
  the license and the title. Then it downloads the largest copy (the
  original file) to ~/.cache/bentfables/sources/. It prints one JSON
  object (page, author, what, licence, on_commons, note, width, height,
  bytes, url, picture). The app's source forms run this command.

  <link>          a Commons file page, an upload.wikimedia.org address,
                  or a Wikipedia page with #/media/File:...
  --no-download   only read the page";

const API: &str = "https://commons.wikimedia.org/w/api.php";
/// Wikimedia asks each tool to name itself and a contact.
const AGENT: &str = "BentFables/0.1 (https://github.com/nowmichaelclark/bentfables)";
/// The largest download, in bytes.
const MAX_BYTES: u64 = 200 * 1024 * 1024;

/// What the Commons page says. The app fills its source form from it.
#[derive(Debug, Clone, PartialEq, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Found {
    /// The file page on Commons (it goes in THIRD-PARTY-NOTICES.md).
    pub page: String,
    pub author: String,
    /// The title of the picture ("What it shows").
    pub what: String,
    /// One of `LICENCES`, or empty if the form must not pick one.
    pub licence: String,
    /// The license as Commons names it.
    pub on_commons: String,
    /// Why `licence` is empty, or what Mikey must fill in by hand.
    pub note: String,
    pub width: usize,
    pub height: usize,
    pub bytes: u64,
    /// The original file.
    pub url: String,
    /// The downloaded copy (`~/.cache/bentfables/sources/...`), or empty.
    pub picture: String,
}

/// What the license rules (CLAUDE.md, D5) say about a Commons license.
#[derive(Debug, PartialEq)]
enum Verdict {
    Use(&'static str),
    /// CC BY-SA: Mikey decides each one first.
    Ask,
    /// NC or ND.
    Never,
    /// Not in the list (for example a ported CC BY 3.0 de, or CC BY 2.5).
    Unknown,
}

/// Runs `bent commons ...` with the arguments after `commons`.
pub fn main(args: Vec<String>) -> Result<(), String> {
    let (mut link, mut download) = (None, true);
    for a in args {
        match a.as_str() {
            "--no-download" => download = false,
            "-h" | "--help" => return Err(String::new()),
            s if s.starts_with("--") => return Err(format!("unknown option {s}")),
            s => {
                if link.replace(s.to_string()).is_some() {
                    return Err("give one link".into());
                }
            }
        }
    }
    let link = link.ok_or("give a Commons link")?;
    let title = file_title(&link)
        .ok_or_else(|| format!("not a link to a Wikimedia Commons file: {link}"))?;
    let body = curl(&["--max-time", "30", "--", &api_url(&title)])?;
    let v: Value =
        serde_json::from_slice(&body).map_err(|e| format!("Commons sent no JSON: {e}"))?;
    let (mut found, ok) = parse(&v, &title)?;
    if download && ok {
        found.picture = fetch(&found)?;
    }
    println!(
        "{}",
        serde_json::to_string(&found).map_err(|e| e.to_string())?
    );
    Ok(())
}

/// The file title (`File:Kurd Man.png`) in a link, or None.
pub fn file_title(link: &str) -> Option<String> {
    let s = link.trim();
    let s = s
        .strip_prefix("https://")
        .or_else(|| s.strip_prefix("http://"))
        .unwrap_or(s);
    let (host, rest) = s.split_once('/').unwrap_or((s, ""));
    let host = host.to_ascii_lowercase();
    let wiki = host == "commons.wikimedia.org"
        || host == "commons.m.wikimedia.org"
        || host.ends_with(".wikipedia.org");
    if wiki && let Some((_, media)) = rest.split_once("#/media/") {
        return name_of(media);
    }
    if host == "upload.wikimedia.org" {
        // wikipedia/commons/a/ab/Name.jpg, or
        // wikipedia/commons/thumb/a/ab/Name.jpg/800px-Name.jpg
        let path = rest.split(['?', '#']).next()?;
        let p: Vec<&str> = path.split('/').collect();
        if p.first() != Some(&"wikipedia") || p.get(1) != Some(&"commons") {
            return None;
        }
        let i = if p.get(2) == Some(&"thumb") { 3 } else { 2 };
        let name = p.get(i + 2).filter(|n| !n.is_empty())?;
        return name_of(&format!("File:{name}"));
    }
    if !wiki {
        return None;
    }
    let rest = rest.split('#').next().unwrap_or("");
    if let Some(t) = rest.strip_prefix("wiki/") {
        return name_of(t.split('?').next().unwrap_or(""));
    }
    // w/index.php?title=File:...&...
    let (_, query) = rest.split_once('?')?;
    let t = query.split('&').find_map(|kv| kv.strip_prefix("title="))?;
    name_of(&t.replace('+', " "))
}

/// `File:Name.jpg` from a percent-encoded `File:Name.jpg` (or `Image:`).
fn name_of(t: &str) -> Option<String> {
    let t = percent_decode(t);
    let (ns, name) = t.split_once(':')?;
    let ns = ns.trim();
    if !ns.eq_ignore_ascii_case("file") && !ns.eq_ignore_ascii_case("image") {
        return None;
    }
    let name = name.replace('_', " ");
    let name = name.trim();
    if name.is_empty() || name.contains(['/', '\\', '|', '#', '<', '>', '[', ']', '{', '}']) {
        return None;
    }
    Some(format!("File:{name}"))
}

fn percent_decode(s: &str) -> String {
    let b = s.as_bytes();
    let mut out = Vec::with_capacity(b.len());
    let mut i = 0;
    while i < b.len() {
        let hex = |c: u8| (c as char).to_digit(16);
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

fn percent_encode(s: &str) -> String {
    s.bytes()
        .map(|c| match c {
            b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'-' | b'.' | b'_' | b'~' => {
                (c as char).to_string()
            }
            b' ' => "_".into(),
            _ => format!("%{c:02X}"),
        })
        .collect()
}

/// The API address for one file: its page, its categories (for the AI
/// check) and the original file with its size and metadata.
pub fn api_url(title: &str) -> String {
    format!(
        "{API}?action=query&format=json&formatversion=2&redirects=1\
         &prop=imageinfo%7Ccategories&cllimit=max\
         &iiprop=url%7Csize%7Cmime%7Cextmetadata\
         &iiextmetadatafilter=ObjectName%7CArtist%7CLicenseShortName%7CLicense\
         &iiextmetadatalanguage=en&titles={}",
        percent_encode(title)
    )
}

/// Reads the API answer. The bool says if the original may be downloaded:
/// not for an NC or ND license, and not if the app cannot read the file.
fn parse(v: &Value, title: &str) -> Result<(Found, bool), String> {
    if let Some(e) = v["error"]["info"].as_str() {
        return Err(format!("Commons: {e}"));
    }
    let page = v["query"]["pages"]
        .get(0)
        .ok_or("Commons sent no page for the link")?;
    if page["missing"] == true || page["invalid"] == true || page["imageinfo"].get(0).is_none() {
        return Err(format!("Commons has no file \"{title}\""));
    }
    let ai = page["categories"]
        .as_array()
        .into_iter()
        .flatten()
        .filter_map(|c| c["title"].as_str())
        .find(|c| is_ai(c));
    if let Some(c) = ai {
        return Err(format!(
            "Commons puts this picture in \"{c}\". AI-made pictures are not allowed (D6)"
        ));
    }
    let ii = &page["imageinfo"][0];
    let meta = &ii["extmetadata"];
    let text = |k: &str| meta[k]["value"].as_str().map(plain).unwrap_or_default();
    let name = page["title"].as_str().unwrap_or(title);
    let stem = name.strip_prefix("File:").unwrap_or(name);
    let stem = stem.rsplit_once('.').map_or(stem, |(s, _)| s);
    let mut f = Found {
        page: ii["descriptionurl"].as_str().unwrap_or("").to_string(),
        author: short(&text("Artist")),
        what: short(&text("ObjectName")),
        on_commons: text("LicenseShortName"),
        width: ii["width"].as_u64().unwrap_or(0) as usize,
        height: ii["height"].as_u64().unwrap_or(0) as usize,
        bytes: ii["size"].as_u64().unwrap_or(0),
        url: ii["url"].as_str().unwrap_or("").to_string(),
        ..Found::default()
    };
    if f.what.is_empty() {
        f.what = stem.to_string();
    }
    if !f.page.starts_with("https://commons.wikimedia.org/") {
        return Err("Commons sent no file page address".into());
    }
    let mut notes = Vec::new();
    let mut ok = true;
    let shown = if f.on_commons.is_empty() {
        "no license".to_string()
    } else {
        f.on_commons.clone()
    };
    match verdict(&text("License"), &f.on_commons) {
        Verdict::Use(l) => f.licence = l.to_string(),
        Verdict::Ask => notes.push(format!(
            "Commons says {shown}. CC BY-SA needs a yes first: ask in a Claude session."
        )),
        Verdict::Never => {
            ok = false;
            notes.push(format!(
                "Commons says {shown}. NC and ND are never allowed, so nothing was downloaded."
            ));
        }
        Verdict::Unknown => notes.push(format!(
            "Commons says {shown}, which is not in the list. Pick a license only if it \
             allows changes and commercial use."
        )),
    }
    if f.author.is_empty() {
        notes.push("Commons gives no author: fill it in.".into());
    }
    let mime = ii["mime"].as_str().unwrap_or("");
    if ok && mime != "image/jpeg" && mime != "image/png" {
        ok = false;
        notes.push(format!(
            "The original is {mime}. The app reads only JPEG and PNG, so nothing was downloaded."
        ));
    }
    if ok && !f.url.starts_with("https://upload.wikimedia.org/") {
        ok = false;
        notes.push("Commons sent no file address, so nothing was downloaded.".into());
    }
    if ok && f.bytes > MAX_BYTES {
        ok = false;
        notes.push(format!(
            "The original is {} MB, more than {} MB, so nothing was downloaded.",
            f.bytes / (1024 * 1024),
            MAX_BYTES / (1024 * 1024)
        ));
    }
    f.note = notes.join(" ");
    Ok((f, ok))
}

/// True for a category that marks a picture as AI-made.
fn is_ai(category: &str) -> bool {
    let c = category.to_lowercase();
    [
        "ai-generated",
        "generated by ai",
        "created with ai",
        "made with ai",
        "stable diffusion",
        "dall-e",
        "midjourney",
    ]
    .iter()
    .any(|k| c.contains(k))
}

/// The machine-readable license (`cc-by-4.0`) first, then the short name.
fn verdict(code: &str, short: &str) -> Verdict {
    for s in [code, short] {
        let v = one_verdict(s);
        if v != Verdict::Unknown {
            return v;
        }
    }
    Verdict::Unknown
}

fn one_verdict(s: &str) -> Verdict {
    let n: String = s
        .trim()
        .to_lowercase()
        .chars()
        .map(|c| if c == ' ' || c == '_' { '-' } else { c })
        .collect();
    if n == "pd" || n.starts_with("pd-") || n.starts_with("public-domain") {
        return Verdict::Use("Public domain");
    }
    if n == "cc0" || n.starts_with("cc0-") || n == "cc-zero" {
        return Verdict::Use("CC0");
    }
    if !n.starts_with("cc-by") {
        return Verdict::Unknown;
    }
    if n.contains("-nc") || n.contains("-nd") {
        return Verdict::Never;
    }
    if n.contains("-sa") {
        return Verdict::Ask;
    }
    match n.as_str() {
        "cc-by-2.0" => Verdict::Use("CC BY 2.0"),
        "cc-by-3.0" => Verdict::Use("CC BY 3.0"),
        "cc-by-4.0" => Verdict::Use("CC BY 4.0"),
        _ => Verdict::Unknown,
    }
}

/// Plain text from the HTML of a metadata field.
fn plain(html: &str) -> String {
    let mut text = String::new();
    let mut tag: Option<String> = None;
    for c in html.chars() {
        match (&mut tag, c) {
            (None, '<') => tag = Some(String::new()),
            (Some(t), '>') => {
                // A block or a line break is a space; a link or bold is not.
                let name: String = t
                    .trim_start_matches('/')
                    .chars()
                    .take_while(|c| c.is_ascii_alphanumeric())
                    .collect::<String>()
                    .to_ascii_lowercase();
                if ["br", "p", "div", "li", "td", "tr", "table", "ul"].contains(&name.as_str()) {
                    text.push(' ');
                }
                tag = None;
            }
            (Some(t), c) => t.push(c),
            (None, c) => text.push(c),
        }
    }
    let text = entities(&text);
    text.split_whitespace().collect::<Vec<_>>().join(" ")
}

fn entities(s: &str) -> String {
    let mut out = String::new();
    let mut rest = s;
    while let Some(i) = rest.find('&') {
        out.push_str(&rest[..i]);
        rest = &rest[i..];
        let Some(end) = rest[..rest.len().min(12)].find(';') else {
            out.push('&');
            rest = &rest[1..];
            continue;
        };
        let name = &rest[1..end];
        let c = match name {
            "amp" => Some('&'),
            "lt" => Some('<'),
            "gt" => Some('>'),
            "quot" => Some('"'),
            "apos" => Some('\''),
            "nbsp" => Some(' '),
            _ => name
                .strip_prefix("#x")
                .or_else(|| name.strip_prefix("#X"))
                .and_then(|h| u32::from_str_radix(h, 16).ok())
                .or_else(|| name.strip_prefix('#').and_then(|d| d.parse().ok()))
                .and_then(char::from_u32),
        };
        match c {
            Some(c) => {
                out.push(c);
                rest = &rest[end + 1..];
            }
            None => {
                out.push('&');
                rest = &rest[1..];
            }
        }
    }
    out.push_str(rest);
    out
}

/// At most 120 characters, cut at a space.
fn short(s: &str) -> String {
    const MAX: usize = 120;
    if s.chars().count() <= MAX {
        return s.to_string();
    }
    let cut: String = s.chars().take(MAX).collect();
    let cut = cut.rsplit_once(' ').map_or(cut.as_str(), |(a, _)| a);
    format!("{} ...", cut.trim_end_matches([',', ';', ':']))
}

/// Runs curl and returns what it wrote on stdout.
fn curl(args: &[&str]) -> Result<Vec<u8>, String> {
    let out = Command::new("curl")
        .args(["-sS", "-f", "-L", "--proto", "=https", "-A", AGENT])
        .args(args)
        .output()
        .map_err(|e| format!("cannot run curl: {e}"))?;
    if !out.status.success() {
        let err = String::from_utf8_lossy(&out.stderr);
        let first = err
            .lines()
            .find(|l| !l.trim().is_empty())
            .unwrap_or("it stopped");
        return Err(format!("curl: {}", first.trim_start_matches("curl: ")));
    }
    Ok(out.stdout)
}

/// Downloads the original into `~/.cache/bentfables/sources/` and returns
/// its path with `~/`.
fn fetch(f: &Found) -> Result<String, String> {
    let home = std::path::PathBuf::from(std::env::var("HOME").unwrap_or_default());
    let dir = home.join(".cache/bentfables/sources");
    std::fs::create_dir_all(&dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    let part = dir.join(format!(".commons-{}.part", std::process::id()));
    let got = curl(&[
        "--max-time",
        "900",
        "--max-filesize",
        &MAX_BYTES.to_string(),
        "-o",
        &part.display().to_string(),
        "--",
        &f.url,
    ])
    .and_then(|_| std::fs::read(&part).map_err(|e| format!("{}: {e}", part.display())));
    let _ = std::fs::remove_file(&part);
    let bytes = got?;
    if f.bytes > 0 && bytes.len() as u64 != f.bytes {
        return Err(format!(
            "the download stopped early ({} of {} bytes)",
            bytes.len(),
            f.bytes
        ));
    }
    if !bytes.starts_with(&[0xFF, 0xD8]) && !bytes.starts_with(b"\x89PNG") {
        return Err("the download is not a JPEG or a PNG".into());
    }
    keep_source(Path::new(&file_name(&f.url)), &bytes, &sha256(&bytes))
}

/// A safe file name from the last part of the file address.
fn file_name(url: &str) -> String {
    let last = url.rsplit('/').next().unwrap_or("");
    let name: String = percent_decode(last.split(['?', '#']).next().unwrap_or(""))
        .chars()
        .map(|c| {
            if c.is_control() || "/\\:".contains(c) {
                '_'
            } else {
                c
            }
        })
        .collect();
    let name = name.trim_start_matches('.');
    if name.is_empty() {
        "commons-picture".into()
    } else {
        name.to_string()
    }
}

/// The licence list index of a `Found`, or `LICENCES.len()` (none picked).
pub fn licence_index(f: &Found) -> usize {
    LICENCES
        .iter()
        .position(|l| *l == f.licence)
        .unwrap_or(LICENCES.len())
}

#[cfg(test)]
mod tests;
