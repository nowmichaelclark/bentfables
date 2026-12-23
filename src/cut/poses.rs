//! `bent cut poses` (B-049): the puppet at rest, with each joint at its
//! lowest limit, and with each at its highest, side by side in poses.png.
//! It also says what is wrong: a pin that is off the paper, and paper that
//! comes loose when the parts turn. A copy of `check` of
//! `tools/puppets.py`.

use super::read_json;
use bentfables::format::Member;
use bentfables::stage::{Stage, StageMember};
use std::path::Path;
use tiny_skia::Pixmap;

/// The side of one pose.
const SIDE: u32 = 420;

/// The share of the paper that is not in its biggest piece.
fn loose(pix: &Pixmap) -> f32 {
    let (w, h) = (pix.width() as usize, pix.height() as usize);
    let on: Vec<bool> = pix.pixels().iter().map(|p| p.alpha() > 100).collect();
    let all = on.iter().filter(|&&v| v).count();
    let mut seen = vec![false; on.len()];
    let mut most = 0;
    for start in 0..on.len() {
        if !on[start] || seen[start] {
            continue;
        }
        let (mut todo, mut n) = (vec![start], 0);
        seen[start] = true;
        while let Some(i) = todo.pop() {
            n += 1;
            let (x, y) = (i % w, i / w);
            for (a, b) in [
                (x.wrapping_sub(1), y),
                (x + 1, y),
                (x, y.wrapping_sub(1)),
                (x, y + 1),
            ] {
                if a < w && b < h && on[b * w + a] && !seen[b * w + a] {
                    seen[b * w + a] = true;
                    todo.push(b * w + a);
                }
            }
        }
        most = most.max(n);
    }
    if all == 0 {
        0.0
    } else {
        (all - most) as f32 / all as f32
    }
}

/// Three pictures of the rig at `rig`, and its faults in plain words.
pub fn poses(rig: &Path) -> Result<(Vec<Pixmap>, Vec<String>), String> {
    let name = rig
        .file_name()
        .ok_or("no rig file")?
        .to_string_lossy()
        .into_owned();
    let v = read_json(rig)?;
    let limits: Vec<(String, [f32; 2])> = v["parts"]
        .as_array()
        .into_iter()
        .flatten()
        .filter_map(|p| {
            let l = serde_json::from_value(p["limit"].clone()).ok()?;
            Some((p["name"].as_str()?.to_string(), l))
        })
        .collect();
    let m: Member = serde_json::from_value(serde_json::json!({"name": "it", "rig": name}))
        .map_err(|e| e.to_string())?;
    let sm: StageMember = Stage::load_member(rig, &m)?;
    let mut out = Vec::new();
    let mut faults = Vec::new();
    let mut rest = 0.0;
    for (i, which) in [None, Some(0), Some(1)].into_iter().enumerate() {
        let turn = |part: &str| {
            let l = limits.iter().find(|l| l.0 == part);
            which.and_then(|w: usize| Some(l?.1[w])).unwrap_or(0.0)
        };
        let mut pix = Pixmap::new(SIDE, SIDE).ok_or("no picture")?;
        let off = sm.draw_turned(&turn, &mut pix);
        if i == 0 {
            for p in off {
                faults.push(format!("the pin of {p} is off its paper"));
            }
            rest = loose(&pix);
            if rest > 0.004 {
                faults.push(format!(
                    "{:.1}% of the paper is loose at rest: widen an outline",
                    100.0 * rest
                ));
            }
        } else if loose(&pix) > rest + 0.004 {
            faults.push(format!(
                "{:.1}% of the paper comes loose at the {} limits",
                100.0 * (loose(&pix) - rest),
                if i == 1 { "lowest" } else { "highest" }
            ));
        }
        out.push(pix);
    }
    Ok((out, faults))
}

pub fn cmd_poses(figure_dir: &Path) -> Result<(), String> {
    let figure = read_json(&figure_dir.join("cut.json"))?["figure"]
        .as_str()
        .ok_or("cut.json: no figure")?
        .to_string();
    let (pictures, faults) = poses(&figure_dir.join(format!("{figure}.rig.json")))?;
    let mut sheet = Pixmap::new(SIDE * 3, SIDE).ok_or("no picture")?;
    sheet.fill(tiny_skia::Color::from_rgba8(150, 160, 170, 255));
    for (i, p) in pictures.iter().enumerate() {
        sheet.draw_pixmap(
            (i as u32 * SIDE) as i32,
            0,
            p.as_ref(),
            &tiny_skia::PixmapPaint::default(),
            tiny_skia::Transform::identity(),
            None,
        );
    }
    let out = figure_dir.join("poses.png");
    sheet
        .save_png(&out)
        .map_err(|e| format!("{}: {e}", out.display()))?;
    for f in &faults {
        println!("fault: {f}");
    }
    println!("wrote {}: at rest, lowest, highest", out.display());
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_good_puppet_has_three_poses_and_no_faults() {
        let assets = Path::new(env!("CARGO_MANIFEST_DIR")).join("assets");
        for n in ["fox", "opossum"] {
            let (p, faults) = poses(&assets.join(format!("{n}/{n}.rig.json"))).unwrap();
            assert_eq!(faults, Vec::<String>::new(), "{n}");
            assert_ne!(p[0].data(), p[1].data());
            assert_ne!(p[1].data(), p[2].data());
        }
    }

    #[test]
    fn a_pin_off_the_paper_and_loose_paper_are_faults() {
        let dir = std::env::temp_dir().join(format!("bent-poses-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let rig = dir.join("a.rig.json");
        std::fs::write(
            &rig,
            r#"{"format": "bentfables-rig 1", "name": "a", "parts": [
            {"name": "body", "shape": {"kind": "rect", "size": [200, 200]}, "pin": [100, 100]},
            {"name": "arm", "shape": {"kind": "rect", "size": [150, 30]}, "parent": "body",
             "pin": [-60, 15], "at": [150, 100], "limit": [0, 90]}]}"#,
        )
        .unwrap();
        let (_, f) = poses(&rig).unwrap();
        assert!(f.iter().any(|f| f.contains("pin of arm")), "{f:?}");
        assert!(f.iter().any(|f| f.contains("loose")), "{f:?}");
        std::fs::remove_dir_all(dir).unwrap();
    }
}
