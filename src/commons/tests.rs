use super::*;
use serde_json::json;

#[test]
fn the_file_title_comes_from_each_kind_of_link() {
    let t = |l: &str| file_title(l);
    let kurd = Some("File:Kurd Man.png".to_string());
    assert_eq!(
        t("https://commons.wikimedia.org/wiki/File:Kurd_Man.png"),
        kurd
    );
    assert_eq!(
        t("  commons.wikimedia.org/wiki/File:Kurd_Man.png?uselang=de "),
        kurd
    );
    assert_eq!(
        t("https://commons.m.wikimedia.org/wiki/File:Kurd_Man.png"),
        kurd
    );
    assert_eq!(
        t("https://commons.wikimedia.org/w/index.php?title=File:Kurd_Man.png&oldid=1"),
        kurd
    );
    assert_eq!(
        t("https://upload.wikimedia.org/wikipedia/commons/4/48/Kurd_Man.png"),
        kurd
    );
    assert_eq!(
        t(
            "https://upload.wikimedia.org/wikipedia/commons/thumb/4/48/Kurd_Man.png/330px-Kurd_Man.png"
        ),
        kurd
    );
    assert_eq!(
        t("https://en.wikipedia.org/wiki/Kurds#/media/File:Kurd_Man.png"),
        kurd
    );
    assert_eq!(
        t("https://commons.wikimedia.org/wiki/File:Stinktier_%28Mephitis%29.jpg"),
        Some("File:Stinktier (Mephitis).jpg".into())
    );
    assert_eq!(
        t("https://commons.wikimedia.org/wiki/Image:Kurd_Man.png"),
        kurd
    );
    // Not a Commons file.
    assert_eq!(
        t("https://commons.wikimedia.org/wiki/Category:Skunks"),
        None
    );
    assert_eq!(t("https://www.pexels.com/photo/a-skunk-1234/"), None);
    assert_eq!(
        t("https://upload.wikimedia.org/wikipedia/en/4/48/Logo.png"),
        None
    );
    assert_eq!(t(""), None);
}

#[test]
fn the_api_address_names_the_file() {
    let u = api_url("File:Stinktier (Mephitis).jpg");
    assert!(u.starts_with("https://commons.wikimedia.org/w/api.php?"));
    assert!(
        u.ends_with("&titles=File%3AStinktier_%28Mephitis%29.jpg"),
        "{u}"
    );
    assert!(u.contains("prop=imageinfo%7Ccategories"));
}

/// An API answer in the shape of the Commons API (formatversion=2).
fn answer(license: &str, short: &str, artist: &str, categories: &[&str]) -> Value {
    json!({
        "batchcomplete": true,
        "query": {
            "pages": [{
                "pageid": 1,
                "ns": 6,
                "title": "File:Kurd Man.png",
                "categories": categories.iter()
                    .map(|c| json!({"ns": 14, "title": c})).collect::<Vec<_>>(),
                "imagerepository": "local",
                "imageinfo": [{
                    "size": 812345,
                    "width": 2152,
                    "height": 3524,
                    "url": "https://upload.wikimedia.org/wikipedia/commons/4/48/Kurd_Man.png",
                    "descriptionurl": "https://commons.wikimedia.org/wiki/File:Kurd_Man.png",
                    "mime": "image/png",
                    "extmetadata": {
                        "ObjectName": {"value": "Kurd Man", "source": "commons-desc-page"},
                        "Artist": {"value": artist, "source": "commons-desc-page"},
                        "LicenseShortName": {"value": short, "source": "commons-desc-page"},
                        "License": {"value": license, "source": "commons-templates"}
                    }
                }]
            }]
        }
    })
}

#[test]
fn a_public_domain_file_fills_every_field() {
    let v = answer(
        "pd",
        "Public domain",
        "<a href=\"https://en.wikipedia.org/wiki/Max_Tilke\" title=\"en:Max Tilke\">Max Karl Tilke</a>",
        &["Category:Max Tilke", "Category:Kurdish clothing"],
    );
    let (f, ok) = parse(&v, "File:Kurd Man.png").unwrap();
    assert!(ok);
    assert_eq!(
        f.page,
        "https://commons.wikimedia.org/wiki/File:Kurd_Man.png"
    );
    assert_eq!(f.author, "Max Karl Tilke");
    assert_eq!(f.what, "Kurd Man");
    assert_eq!(f.licence, "Public domain");
    assert_eq!((f.width, f.height, f.bytes), (2152, 3524, 812345));
    assert_eq!(f.note, "");
    assert_eq!(licence_index(&f), 2);
    assert_eq!(file_name(&f.url), "Kurd_Man.png");
}

#[test]
fn each_license_gets_the_rule_of_claude_md() {
    let licence = |code: &str, short: &str| {
        let (f, ok) = parse(&answer(code, short, "A", &[]), "File:Kurd Man.png").unwrap();
        (f.licence, ok, f.note)
    };
    assert_eq!(licence("cc-by-4.0", "CC BY 4.0").0, "CC BY 4.0");
    assert_eq!(licence("cc-by-2.0", "CC BY 2.0").0, "CC BY 2.0");
    assert_eq!(licence("cc0", "CC0").0, "CC0");
    // The short name is enough when the code is missing.
    assert_eq!(licence("", "CC BY 3.0").0, "CC BY 3.0");
    assert_eq!(licence("", "PD-old-70").0, "Public domain");
    // CC BY-SA: downloaded, but the form picks no license (ask first).
    let (l, ok, note) = licence("cc-by-sa-4.0", "CC BY-SA 4.0");
    assert_eq!((l.as_str(), ok), ("", true));
    assert!(
        note.contains("CC BY-SA 4.0") && note.contains("Claude session"),
        "{note}"
    );
    // NC and ND: never, and no download.
    let (l, ok, _) = licence("cc-by-nc-2.0", "CC BY-NC 2.0");
    assert_eq!((l.as_str(), ok), ("", false));
    let (l, ok, _) = licence("cc-by-nd-4.0", "CC BY-ND 4.0");
    assert_eq!((l.as_str(), ok), ("", false));
    // Not in the list: Mikey picks.
    let (l, ok, note) = licence("cc-by-3.0-de", "CC BY 3.0 de");
    assert_eq!((l.as_str(), ok), ("", true));
    assert!(note.contains("not in the list"), "{note}");
    let (l, _, _) = licence("cc-by-2.5", "CC BY 2.5");
    assert_eq!(l, "");
}

#[test]
fn an_ai_made_picture_is_refused() {
    let v = answer("cc0", "CC0", "Someone", &["Category:AI-generated images"]);
    let e = parse(&v, "File:Kurd Man.png").unwrap_err();
    assert!(e.contains("D6"), "{e}");
    let v = answer(
        "cc0",
        "CC0",
        "Someone",
        &["Category:Images by Stable Diffusion"],
    );
    assert!(parse(&v, "File:Kurd Man.png").is_err());
}

#[test]
fn a_missing_file_and_an_odd_file_say_why() {
    let v = json!({"query": {"pages": [{"ns": 6, "title": "File:Nope.jpg", "missing": true}]}});
    let e = parse(&v, "File:Nope.jpg").unwrap_err();
    assert!(e.contains("no file"), "{e}");
    let mut v = answer("pd", "Public domain", "", &[]);
    v["query"]["pages"][0]["imageinfo"][0]["mime"] = json!("image/tiff");
    let (f, ok) = parse(&v, "File:Kurd Man.png").unwrap();
    assert!(!ok);
    assert!(f.note.contains("image/tiff"), "{}", f.note);
    assert!(f.note.contains("no author"), "{}", f.note);
    let v = json!({"error": {"code": "x", "info": "Bad title"}});
    assert_eq!(parse(&v, "File:x").unwrap_err(), "Commons: Bad title");
}

#[test]
fn html_becomes_plain_text() {
    assert_eq!(
        plain("<span class=\"fn\">Jos&eacute; &amp; <b>Ann</b>&#39;s&nbsp;photo</span><br>Paris\n"),
        "Jos&eacute; & Ann's photo Paris"
    );
    assert_eq!(plain("Unknown author"), "Unknown author");
    assert_eq!(plain("&#x4E2D;&#25991;"), "中文");
    let long = "word ".repeat(40);
    let s = short(long.trim());
    assert!(s.ends_with(" ...") && s.chars().count() <= 124, "{s}");
}
