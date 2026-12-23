//! The scene doctor (B-045, D41): faults that a viewer sees. It draws the
//! scene small, ten times a second, and looks for a time when nothing
//! moves, an empty picture, a slow start and a weak end. It also finds a cut
//! edge that shows, a figure that nobody sees, and a biggest figure that goes
//! away for good. `bent scene doctor` and the Check window of the app both use it.

use crate::format::Scene;
use bentfables::stage::Stage;
use std::path::Path;
use tiny_skia::Pixmap;

/// A fault, and the time to look at.
#[derive(Debug, Clone, PartialEq)]
pub struct Fault {
    pub t: f32,
    pub text: String,
}

/// Pictures each second.
const RATE: f32 = 10.0;
const W: u32 = 160;
const H: u32 = 120;
/// Side of a block of pixels: noise smaller than this does not count.
const BLOCK: usize = 4;
/// Two pictures with a mean change below this many greys look the same.
const SAME: f32 = 0.25;
/// Still for longer than this looks like a fault, in seconds.
const STILL: f32 = 1.0;
/// A picture whose greys differ by less than this is empty.
const EMPTY: f32 = 1.5;
/// A shorter empty picture is a flash or a cut, in seconds.
const FLASH: f32 = 0.3;

/// The picture at `t`, as the mean grey of each block.
fn small(stage: &Stage, t: f32, pix: &mut Pixmap) -> Vec<f32> {
    stage.draw(t, pix);
    let (w, h) = (W as usize, H as usize);
    let mut out = vec![0.0f32; (w / BLOCK) * (h / BLOCK)];
    for (i, p) in pix.pixels().iter().enumerate() {
        let (x, y) = (i % w / BLOCK, i / w / BLOCK);
        out[y * (w / BLOCK) + x] += f32::from(p.green());
    }
    for v in &mut out {
        *v /= (BLOCK * BLOCK) as f32;
    }
    out
}

fn mean(v: impl ExactSizeIterator<Item = f32>) -> f32 {
    let n = v.len().max(1) as f32;
    v.sum::<f32>() / n
}

/// The runs of `true` in `v`: the first and the one after the last.
fn runs(v: &[bool]) -> Vec<(usize, usize)> {
    let mut out = Vec::new();
    let mut from = None;
    for (i, &on) in v.iter().chain([&false]).enumerate() {
        match (on, from) {
            (true, None) => from = Some(i),
            (false, Some(a)) => {
                out.push((a, i));
                from = None;
            }
            _ => {}
        }
    }
    out
}

/// The faults of the scene at `path`, in time order. `stage` and `scene`
/// are the same scene, as it is now.
pub fn faults(stage: &mut Stage, scene: &Scene, path: &Path) -> Result<Vec<Fault>, String> {
    let view = std::mem::take(&mut stage.view);
    let mut out = pictures(stage);
    stage.view = view;
    out.append(&mut figures(stage));
    for l in crate::library::looks_of(path, scene)? {
        if l.edge {
            out.push(Fault {
                t: l.t,
                text: format!("{}: {}", l.who, l.text),
            });
        }
    }
    out.sort_by(|a, b| a.t.total_cmp(&b.t));
    Ok(out)
}

/// The faults of the whole picture.
fn pictures(stage: &Stage) -> Vec<Fault> {
    let n = ((stage.length * RATE) as usize).max(1);
    let mut pix = Pixmap::new(W, H).expect("non-zero size");
    let (mut same, mut empty) = (Vec::new(), Vec::new());
    let mut last: Option<Vec<f32>> = None;
    for i in 0..n {
        let now = small(stage, i as f32 / RATE, &mut pix);
        if let Some(old) = &last {
            let change = mean(old.iter().zip(&now).map(|(a, b)| (a - b).abs()));
            same.push(change < SAME);
        }
        let m = mean(now.iter().copied());
        empty.push(mean(now.iter().map(|v| (v - m).abs())) < EMPTY);
        last = Some(now);
    }
    let mut out = Vec::new();
    for (a, b) in runs(&empty) {
        let (t, long) = (a as f32 / RATE, (b - a) as f32 / RATE);
        if long < FLASH - 0.05 {
            continue;
        }
        out.push(Fault {
            t,
            text: format!("the picture is empty for {long:.1} s"),
        });
    }
    for (a, b) in runs(&same) {
        let (t, long) = (a as f32 / RATE, (b - a) as f32 / RATE);
        // An empty picture is still too: one fault is enough.
        if long < STILL - 0.05 || empty[a..=b].iter().all(|&e| e) {
            continue;
        }
        let text = if a == 0 {
            format!("a slow start: almost nothing moves for {long:.1} s")
        } else if b == same.len() {
            format!("a weak end: almost nothing moves for the last {long:.1} s")
        } else {
            format!("almost nothing moves for {long:.1} s")
        };
        out.push(Fault { t, text });
    }
    out
}

/// How much of the frame a figure covers at `t`, from 0 to 1.
fn covers(stage: &Stage, mi: usize, t: f32) -> f32 {
    let Some(b) = stage.bounds(mi, t) else {
        return 0.0;
    };
    let w = b[2].min(2880.0) - b[0].max(0.0);
    let h = b[3].min(2160.0) - b[1].max(0.0);
    // A figure that is faint counts less (B-057).
    w.max(0.0) * h.max(0.0) / (2880.0 * 2160.0) * stage.fade_of(mi, t)
}

/// Figures that nobody sees, and the biggest figure if it goes away for
/// good. The others go out of the picture on purpose in most scenes.
fn figures(stage: &Stage) -> Vec<Fault> {
    let n = ((stage.length * RATE) as usize).max(1);
    let mut out = Vec::new();
    let mut main: Option<(f32, usize, &str)> = None;
    for (mi, m) in stage.cast.iter().enumerate() {
        // A prop or a background can be anywhere.
        if m.parts.len() < 2 {
            continue;
        }
        let area: Vec<f32> = (0..n).map(|i| covers(stage, mi, i as f32 / RATE)).collect();
        let Some(last) = area.iter().rposition(|&a| a > 0.0) else {
            out.push(Fault {
                t: 0.0,
                text: format!("{} is never in the picture", m.name),
            });
            continue;
        };
        // The figure that takes the most of the picture over the scene.
        let sum: f32 = area.iter().sum();
        if main.is_none_or(|(s, _, _)| sum > s) {
            main = Some((sum, last, &m.name));
        }
    }
    if let Some((_, i, name)) = main
        && (n - 1 - i) as f32 / RATE >= STILL
    {
        let t = i as f32 / RATE;
        let text = format!("{name}, the biggest figure, goes out and does not come back");
        out.push(Fault { t, text });
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::{Value, json};

    fn of(name: &str, cast: Value, keys: Value) -> Vec<String> {
        let dir = std::env::temp_dir().join(format!("bent-doctor-{name}-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let man = Path::new(env!("CARGO_MANIFEST_DIR")).join("scenes/shapes.rig.json");
        std::fs::copy(man, dir.join("man.rig.json")).unwrap();
        let path = dir.join("s.scene.json");
        let v = json!({"format": "bentfables-scene 1", "length": 6.0, "drawn_fps": 30,
            "cast": cast, "keys": keys});
        std::fs::write(&path, v.to_string()).unwrap();
        let mut stage = Stage::load(&path).unwrap();
        let scene = crate::format::load_scene(&path).unwrap();
        let f = faults(&mut stage, &scene, &path).unwrap();
        std::fs::remove_dir_all(dir).unwrap();
        f.iter().map(|f| format!("{:.1} {}", f.t, f.text)).collect()
    }

    fn man() -> Value {
        json!([{"name": "man", "rig": "man.rig.json", "at": [1300, 1200]}])
    }

    #[test]
    fn it_finds_an_empty_picture_and_a_figure_that_goes() {
        assert_eq!(
            of("empty", json!([]), json!([])),
            ["0.0 the picture is empty for 6.0 s"]
        );
        let go = json!([{"t": 3.0, "who": "man", "move": [4000, 0], "ease": "linear"}]);
        let f = of("goes", man(), go);
        assert!(
            f.iter()
                .any(|f| f.contains("man, the biggest figure, goes out")),
            "{f:?}"
        );
        assert!(f.iter().any(|f| f.contains("empty")), "{f:?}");
        assert!(!f.iter().any(|f| f.contains("nothing moves")), "{f:?}");
    }

    #[test]
    fn it_finds_the_times_when_nothing_moves() {
        // It moves from 1.5 to 2 s and from 4 to 4.2 s.
        let keys = json!([
            {"t": 1.5, "who": "man", "move": [0, 0]},
            {"t": 2.0, "who": "man", "move": [500, 0], "ease": "linear"},
            {"t": 4.0, "who": "man", "move": [500, 0]},
            {"t": 4.2, "who": "man", "move": [0, 0], "ease": "linear"}
        ]);
        assert_eq!(
            of("still", man(), keys),
            [
                "0.0 a slow start: almost nothing moves for 1.5 s",
                "2.0 almost nothing moves for 2.0 s",
                "4.2 a weak end: almost nothing moves for the last 1.7 s"
            ]
        );
    }
}
