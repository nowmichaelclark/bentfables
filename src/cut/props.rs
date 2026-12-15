//! `bent cut props <figure>`: one prop rig for each picture part of a
//! figure, in `<figure>/props/<part>.rig.json`. A prop is a rig with one
//! part (`plan/format.md`). B-006 wrote the leaf props with a script.

use super::read_json;
use serde_json::{Value, json};
use std::path::Path;

/// The prop rigs of a figure rig: the name of each and its text. The one
/// part of each prop is called `part_name`, or else the name of the part.
pub fn prop_rigs(rig: &Value, part_name: Option<&str>) -> Result<Vec<(String, String)>, String> {
    let parts = rig["parts"].as_array().ok_or("rig: no parts")?;
    let mut out = Vec::new();
    for p in parts {
        let Some(file) = p["file"].as_str() else {
            continue; // a shape, not a picture
        };
        let name = p["name"].as_str().ok_or("rig: a part has no name")?;
        let mut part = json!({
            "name": part_name.unwrap_or(name),
            "file": format!("../{file}"),
        });
        if let Some(pin) = p.get("pin") {
            part["pin"] = pin.clone();
        }
        let prop = json!({
            "format": "bentfables-rig 1",
            "name": name,
            "parts": [part],
        });
        let text = serde_json::to_string_pretty(&prop).map_err(|e| e.to_string())? + "\n";
        out.push((name.to_string(), text));
    }
    if out.is_empty() {
        return Err("rig: no picture parts".into());
    }
    Ok(out)
}

/// Writes the prop rigs of the one `*.rig.json` in `figure_dir`.
pub fn cmd_props(figure_dir: &Path, part_name: Option<&str>) -> Result<(), String> {
    let mut rigs: Vec<_> = std::fs::read_dir(figure_dir)
        .map_err(|e| format!("{}: {e}", figure_dir.display()))?
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.to_string_lossy().ends_with(".rig.json"))
        .collect();
    rigs.sort();
    let [rig_path] = rigs.as_slice() else {
        return Err(format!(
            "{}: give exactly one *.rig.json",
            figure_dir.display()
        ));
    };
    let rig = read_json(rig_path)?;
    let dir = figure_dir.join("props");
    std::fs::create_dir_all(&dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    for (name, text) in prop_rigs(&rig, part_name)? {
        let path = dir.join(format!("{name}.rig.json"));
        std::fs::write(&path, text).map_err(|e| format!("{}: {e}", path.display()))?;
        println!("wrote {}", path.display());
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_birch_props_come_out_the_same() {
        let dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets/leaves-birch");
        let rig = read_json(&dir.join("leaves-birch.rig.json")).unwrap();
        let props = prop_rigs(&rig, Some("leaf")).unwrap();
        assert_eq!(props.len(), 7);
        for (name, text) in props {
            let path = dir.join(format!("props/{name}.rig.json"));
            assert_eq!(text, std::fs::read_to_string(&path).unwrap(), "{name}");
        }
    }

    #[test]
    fn a_prop_keeps_the_part_name_and_skips_shapes() {
        let rig = json!({"parts": [
            {"name": "m1", "file": "parts/m1.png", "pin": [5, 6], "at": [1, 2], "z": 0},
            {"name": "box", "shape": {"kind": "rect", "size": [1, 1]}}
        ]});
        let props = prop_rigs(&rig, None).unwrap();
        assert_eq!(props.len(), 1);
        let v: Value = serde_json::from_str(&props[0].1).unwrap();
        assert_eq!(
            v,
            json!({"format": "bentfables-rig 1", "name": "m1",
                   "parts": [{"name": "m1", "file": "../parts/m1.png", "pin": [5, 6]}]})
        );
        assert!(prop_rigs(&json!({"parts": []}), None).is_err());
    }
}
