//! `bent cut limits` (B-021, D16): Claude's first limits for a new puppet.
//!
//! The rules come from Claude's first limits of the skunk
//! (`plan/limits-log.md`, B-014). Each joint gets a limit from its name.
//! A jaw opens downwards: the sign of its limit comes from the side that
//! the jaw points to. A paper shape (a mouth) is a joint too. A root
//! part has no limit. A part that has a limit
//! already keeps it, so Mikey's changes stay. The new limits go into the
//! rig file and into "Claude's first limits" in `plan/limits-log.md`.

use serde_json::{Value, json};
use std::path::{Path, PathBuf};

/// A first limit and the reason for it.
#[derive(Debug, PartialEq)]
pub struct First {
    pub lo: i64,
    pub hi: i64,
    pub why: &'static str,
}

const LIMBS: [&str; 10] = [
    "leg", "arm", "paw", "foot", "hand", "wing", "ear", "knee", "elbow", "fin",
];

/// The first limit of a joint from its name. `dx` is the centre of the
/// part's polygon minus its pin, in picture px (positive: the part points
/// to the right). A positive turn goes clockwise on the screen.
pub fn first(name: &str, dx: f64) -> First {
    let n = name.to_ascii_lowercase();
    let has = |w: &str| n.contains(w);
    if has("mouth") {
        First {
            lo: 0,
            hi: 0,
            why: "The inside of the mouth turns with the jaw, not alone.",
        }
    } else if has("jaw") {
        // A clockwise turn moves the tip of a part that points right
        // downwards: that opens the jaw.
        if dx >= 0.0 {
            First {
                lo: 0,
                hi: 30,
                why: "The jaw points right: a positive turn opens it. 0 is closed.",
            }
        } else {
            First {
                lo: -30,
                hi: 0,
                why: "The jaw points left: a negative turn opens it. 0 is closed.",
            }
        }
    } else if has("head") || has("neck") {
        First {
            lo: -20,
            hi: 20,
            why: "A nod down or up. Past 20 the neck cut can show.",
        }
    } else if has("tail") && (has("tip") || has("end")) {
        First {
            lo: -35,
            hi: 35,
            why: "The tip of a tail is light and flicks.",
        }
    } else if has("tail") {
        First {
            lo: -30,
            hi: 30,
            why: "A 60 degree range for each part of a tail (Mikey's example).",
        }
    } else if LIMBS.iter().any(|w| has(w)) {
        First {
            lo: -25,
            hi: 25,
            why: "A step or a reach. Past 25 the pad at the joint can show.",
        }
    } else {
        First {
            lo: -20,
            hi: 20,
            why: "No rule for this name: a small range to start.",
        }
    }
}

/// The centre of a list of points.
fn centre(pts: &[Value]) -> Option<(f64, f64)> {
    let xy: Vec<(f64, f64)> = pts
        .iter()
        .filter_map(|p| Some((p[0].as_f64()?, p[1].as_f64()?)))
        .collect();
    if xy.is_empty() {
        return None;
    }
    let n = xy.len() as f64;
    Some((
        xy.iter().map(|p| p.0).sum::<f64>() / n,
        xy.iter().map(|p| p.1).sum::<f64>() / n,
    ))
}

/// Sets the first limits in the rig: each part with a parent and no limit
/// gets one. Returns the joints that got a limit.
pub fn set_first(cut: &Value, rig: &mut Value) -> Vec<(String, First)> {
    let mut out = Vec::new();
    let empty = Vec::new();
    let cut_parts = cut["parts"].as_array().unwrap_or(&empty);
    let Some(parts) = rig["parts"].as_array_mut() else {
        return out;
    };
    for part in parts.iter_mut() {
        let Some(obj) = part.as_object_mut() else {
            continue;
        };
        if obj.get("parent").is_none() || obj.contains_key("limit") {
            continue;
        }
        let name = obj
            .get("name")
            .and_then(Value::as_str)
            .unwrap_or("")
            .to_string();
        let src = cut_parts.iter().find(|p| p["name"] == name.as_str());
        let dx = src
            .and_then(|p| {
                let c = centre(p["polygon"].as_array()?)?;
                Some(c.0 - p["pin"][0].as_f64()?)
            })
            .unwrap_or(0.0);
        let f = first(&name, dx);
        obj.insert("limit".into(), json!([f.lo, f.hi]));
        out.push((name, f));
    }
    out
}

/// `plan/limits-log.md` in the folder or a folder above it.
fn find_log(dir: &Path) -> Option<PathBuf> {
    let dir = std::fs::canonicalize(dir).ok()?;
    dir.ancestors()
        .map(|a| a.join("plan/limits-log.md"))
        .find(|p| p.is_file())
}

/// The block for "Claude's first limits" in the log.
pub fn log_block(figure: &str, rig_rel: &str, date: &str, set: &[(String, First)]) -> String {
    let mut s = format!(
        "The {figure} (`{rig_rel}`), {date}. `bent cut limits` set these \
         from the joint names (B-021).\n\n| Joint | Limit | Why |\n|---|---|---|\n"
    );
    for (name, f) in set {
        s += &format!("| {name} | {} to {} | {} |\n", f.lo, f.hi, f.why);
    }
    s + "\n"
}

/// Puts the block in front of "## Mikey's changes", or at the end.
pub fn insert_block(log: &str, block: &str) -> String {
    match log.find("## Mikey's changes") {
        Some(at) => format!("{}{block}{}", &log[..at], &log[at..]),
        None => format!("{}\n{block}", log.trim_end_matches('\n').to_string() + "\n"),
    }
}

/// `bent cut limits <figure>`.
pub fn cmd_limits(figure_dir: &Path) -> Result<(), String> {
    let cut = super::read_json(&figure_dir.join("cut.json"))?;
    let figure = cut["figure"].as_str().ok_or("cut.json: no figure")?;
    let rig_path = figure_dir.join(format!("{figure}.rig.json"));
    let mut rig = super::read_json(&rig_path)?;
    let set = set_first(&cut, &mut rig);
    if set.is_empty() {
        println!("every joint has a limit: no change");
        return Ok(());
    }
    crate::backdrop::write_json(&rig_path, &rig)?;
    let rel = format!(
        "{}/{figure}.rig.json",
        figure_dir.display().to_string().trim_end_matches('/')
    );
    let block = log_block(figure, &rel, &crate::puppet::today(), &set);
    print!("{block}");
    match find_log(figure_dir) {
        Some(log) => {
            let text =
                std::fs::read_to_string(&log).map_err(|e| format!("{}: {e}", log.display()))?;
            std::fs::write(&log, insert_block(&text, &block))
                .map_err(|e| format!("{}: {e}", log.display()))?;
            println!("wrote {} and {}", rig_path.display(), log.display());
        }
        None => println!("wrote {}; no plan/limits-log.md found", rig_path.display()),
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_rules_give_the_skunks_limits() {
        // The skunk faces left: its jaw points left of its pin.
        let skunk = [
            ("jaw", -200.0, (-30, 0)),
            ("head", -300.0, (-20, 20)),
            ("tail", 300.0, (-30, 30)),
            ("tail_2", 0.0, (-30, 30)),
            ("tail_tip", 0.0, (-35, 35)),
            ("front_leg", 0.0, (-25, 25)),
            ("hind_leg", 0.0, (-25, 25)),
            ("mouth", 0.0, (0, 0)),
        ];
        for (name, dx, (lo, hi)) in skunk {
            let f = first(name, dx);
            assert_eq!((f.lo, f.hi), (lo, hi), "{name}");
        }
        assert_eq!((first("jaw", 50.0).lo, first("jaw", 50.0).hi), (0, 30));
    }

    #[test]
    fn a_limit_that_is_there_stays() {
        let cut = json!({"parts": [
            {"name": "jaw", "pin": [100, 100], "polygon": [[150, 100], [170, 120], [160, 130]]}
        ]});
        let mut rig = json!({"parts": [
            {"name": "body", "pin": [0, 0]},
            {"name": "jaw", "parent": "body", "pin": [0, 0]},
            {"name": "leg", "parent": "body", "pin": [0, 0], "limit": [-5, 40]},
            {"name": "eye", "parent": "body", "shape": {}, "pin": [0, 0]}
        ]});
        let set = set_first(&cut, &mut rig);
        assert_eq!(set.len(), 2, "the jaw and the eye get a limit");
        assert_eq!(
            rig["parts"][1]["limit"],
            json!([0, 30]),
            "the jaw points right"
        );
        assert_eq!(rig["parts"][2]["limit"], json!([-5, 40]));
        assert!(
            rig["parts"][0].get("limit").is_none(),
            "a root has no limit"
        );
        assert_eq!(
            rig["parts"][3]["limit"],
            json!([-20, 20]),
            "a shape is a joint too; no rule for an eye"
        );
    }

    #[test]
    fn the_block_goes_before_mikeys_changes() {
        let log = "# Log\n\n## Claude's first limits\n\nold\n\n## Mikey's changes\n\n| a |\n";
        let set = vec![("tail".to_string(), first("tail", 0.0))];
        let block = log_block("fox", "assets/fox/fox.rig.json", "2026-12-09", &set);
        let out = insert_block(log, &block);
        let a = out.find("The fox").unwrap();
        assert!(a > out.find("old").unwrap() && a < out.find("## Mikey's").unwrap());
        assert!(out.contains("| tail | -30 to 30 |"));
        assert!(out.ends_with("| a |\n"));
    }
}
