use super::*;

fn repo() -> &'static Path {
    Path::new(env!("CARGO_MANIFEST_DIR"))
}

#[test]
fn a_line_has_a_kind_a_side_and_a_note() {
    let u = read_uses(
        "# words\nowl perch front-left\nbg-lake background none - 1150 : a lake # more\n",
    )
    .unwrap();
    assert_eq!(
        (u["owl"].kind.as_str(), u["owl"].faces.as_str()),
        ("perch", "front-left")
    );
    let g = u["bg-lake"].ground.clone().unwrap();
    assert_eq!((g.land, g.water), (None, Some(1150.0)));
    assert_eq!(u["bg-lake"].note, "a lake");
    assert!(read_uses("owl perch\nowl air\n").is_err());
    assert!(read_uses("owl sits\n").is_err());
    assert!(read_uses("owl perch up\n").is_err());
}

#[test]
fn the_library_of_the_repo_has_no_problems() {
    let lib = Library::load(repo()).unwrap();
    assert_eq!(lib.problems(repo()).unwrap(), Vec::<String>::new());
    assert!(lib.entries.len() > 1300);
}

#[test]
fn find_keeps_what_fits() {
    let lib = Library::load(repo()).unwrap();
    let find = |words: &str, kind: &str, faces: &str, fits: &str| -> Vec<String> {
        let w = Want {
            words: words.into(),
            kind: kind.into(),
            faces: faces.into(),
            fits: fits.into(),
        };
        lib.find(&w)
            .unwrap()
            .iter()
            .map(|(_, e)| e.name.clone())
            .collect()
    };
    let owls = find("owl", "", "", "");
    assert!(owls.contains(&"great-horned-owl".into()), "{owls:?}");
    assert!(
        owls.iter()
            .all(|n| !n.contains("bowl") && !n.contains("fowl")),
        "{owls:?}"
    );
    // A lake with no land has no place for a walker, but it has for a boat.
    assert!(find("", "stands", "", "bg-ga-lake").is_empty());
    assert!(!find("", "water", "", "bg-ga-lake").is_empty());
    let left = find("", "drives", "left", "");
    assert!(!left.is_empty() && left.len() < find("", "drives", "", "").len());
    assert!(find("mountain lake", "backgrounds", "", "").contains(&"bg-ga-lake".into()));
    assert!(
        lib.find(&Want {
            kind: "sings".into(),
            ..Default::default()
        })
        .is_err()
    );
}

/// The ears of the cat come before its head in the file.
#[test]
fn the_box_of_a_rig_does_not_need_the_parent_first() {
    let file = repo().join("assets/cat-face-black/cat-face-black.rig.json");
    let rig = crate::format::load_rig(&file).unwrap();
    let b = rest_box(&file, &rig).unwrap();
    let m = serde_json::from_value(
        serde_json::json!({"name": "cat", "rig": "cat-face-black.rig.json"}),
    );
    let sm = bentfables::stage::Stage::load_member(&file, &m.unwrap()).unwrap();
    let real = sm.bounds(0.0).unwrap();
    assert!(
        (0..4).all(|i| (b[i] - real[i]).abs() < 1.0),
        "{b:?} {real:?}"
    );
}
