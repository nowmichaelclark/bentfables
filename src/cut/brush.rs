//! The brush (B-020): Mikey's fixes to the model's mask, as strokes. A
//! stroke adds to the figure or removes from it, with a round brush of
//! radius `r` along a line of points, all in picture pixels.
//!
//! The strokes are in `brush.json` in the figure folder, not baked into
//! mask.png. So a new run of `bent cut mask` keeps them, and Claude can
//! read and change them as text. `bent cut parts` and `preview` put them on
//! the mask, in order, before the fringe step and the trims. The brush only
//! says which pixels are figure: it makes no new pixels (D6).

use super::pil::Img;
use serde_json::{Value, json};
use std::path::Path;

/// The file name in the figure folder.
pub const FILE: &str = "brush.json";

#[derive(Debug, Clone, PartialEq)]
pub struct Stroke {
    /// True adds to the figure, false removes from it.
    pub add: bool,
    /// The radius of the brush in picture pixels.
    pub r: f64,
    /// The centre line of the stroke. One point makes a dot.
    pub points: Vec<(f64, f64)>,
}

impl Stroke {
    fn to_json(&self) -> Value {
        let pts: Vec<Value> = self.points.iter().map(|&(x, y)| json!([x, y])).collect();
        json!({"add": self.add, "r": self.r, "points": pts})
    }

    fn from_json(v: &Value) -> Result<Stroke, String> {
        let add = v["add"].as_bool().ok_or("brush: a stroke has no \"add\"")?;
        let r = v["r"]
            .as_f64()
            .filter(|r| *r > 0.0)
            .ok_or("brush: a stroke has no \"r\" above 0")?;
        let points = v["points"]
            .as_array()
            .ok_or("brush: a stroke has no \"points\"")?
            .iter()
            .map(|p| match (p[0].as_f64(), p[1].as_f64()) {
                (Some(x), Some(y)) => Ok((x, y)),
                _ => Err("brush: a point is not [x, y]".to_string()),
            })
            .collect::<Result<Vec<_>, _>>()?;
        if points.is_empty() {
            return Err("brush: a stroke has no points".into());
        }
        Ok(Stroke { add, r, points })
    }

    /// The same stroke in a picture that is `kx` times as wide and `ky`
    /// times as high (B-029). The radius takes the mean step.
    pub fn scaled_xy(&self, kx: f64, ky: f64) -> Stroke {
        Stroke {
            add: self.add,
            r: self.r * (kx * ky).sqrt(),
            points: self.points.iter().map(|&(x, y)| (x * kx, y * ky)).collect(),
        }
    }

    /// The same stroke in a picture that is `k` times the size.
    pub fn scaled(&self, k: f64) -> Stroke {
        Stroke {
            add: self.add,
            r: self.r * k,
            points: self.points.iter().map(|&(x, y)| (x * k, y * k)).collect(),
        }
    }
}

/// Reads the strokes of a figure folder. No file gives no strokes.
pub fn read(figure_dir: &Path) -> Result<Vec<Stroke>, String> {
    let path = figure_dir.join(FILE);
    if !path.exists() {
        return Ok(Vec::new());
    }
    let s = std::fs::read_to_string(&path).map_err(|e| format!("{}: {e}", path.display()))?;
    let v: Value = serde_json::from_str(&s).map_err(|e| format!("{}: {e}", path.display()))?;
    v["strokes"]
        .as_array()
        .ok_or(format!("{}: no \"strokes\" list", path.display()))?
        .iter()
        .map(Stroke::from_json)
        .collect::<Result<_, _>>()
        .map_err(|e| format!("{}: {e}", path.display()))
}

/// The text of brush.json: one stroke on each line, so that a diff shows
/// each stroke and the file stays short.
pub fn text(strokes: &[Stroke]) -> String {
    let mut s = String::from(
        "{\n \"how\": \"bent cut (B-020): each stroke adds to the figure (add true) or removes \
         from it, with a round brush of radius r along the points, in picture pixels. \
         The strokes go on mask.png in this order.\",\n \"strokes\": [",
    );
    for (i, st) in strokes.iter().enumerate() {
        s.push_str(if i == 0 { "\n  " } else { ",\n  " });
        s.push_str(&st.to_json().to_string());
    }
    s.push_str(if strokes.is_empty() {
        "]\n}\n"
    } else {
        "\n ]\n}\n"
    });
    s
}

pub fn write(figure_dir: &Path, strokes: &[Stroke]) -> Result<(), String> {
    let path = figure_dir.join(FILE);
    std::fs::write(&path, text(strokes)).map_err(|e| format!("{}: {e}", path.display()))
}

/// Puts the strokes on a one-channel mask, in order. Each pixel centre
/// that is within `r` of the stroke's line goes to 255 (add) or 0
/// (remove), with a soft step of one pixel at the edge.
pub fn apply(mask: &mut Img, strokes: &[Stroke]) {
    for s in strokes {
        paint(mask, s);
    }
}

/// Puts one stroke on the mask and returns the box that changed
/// (`x0, y0, x1, y1`, the ends outside), if any. Each segment paints its
/// own box: the max (or min) over segments is the same as the cover of
/// the nearest segment, and a long stroke stays fast.
pub fn paint(mask: &mut Img, s: &Stroke) -> Option<(usize, usize, usize, usize)> {
    debug_assert_eq!(mask.ch, 1);
    let segs: Vec<((f64, f64), (f64, f64))> = if s.points.len() == 1 {
        vec![(s.points[0], s.points[0])]
    } else {
        s.points.windows(2).map(|p| (p[0], p[1])).collect()
    };
    let mut changed: Option<(usize, usize, usize, usize)> = None;
    for (a, b) in segs {
        let Some(bx) = segment(mask, s, a, b) else {
            continue;
        };
        changed = Some(match changed {
            None => bx,
            Some(c) => (c.0.min(bx.0), c.1.min(bx.1), c.2.max(bx.2), c.3.max(bx.3)),
        });
    }
    changed
}

fn segment(
    mask: &mut Img,
    s: &Stroke,
    a: (f64, f64),
    b: (f64, f64),
) -> Option<(usize, usize, usize, usize)> {
    let (w, h) = (mask.w as f64, mask.h as f64);
    let reach = s.r + 0.5;
    let x0 = (a.0.min(b.0) - reach).floor().max(0.0);
    let x1 = (a.0.max(b.0) + reach).ceil().min(w);
    let y0 = (a.1.min(b.1) - reach).floor().max(0.0);
    let y1 = (a.1.max(b.1) + reach).ceil().min(h);
    if x0 >= x1 || y0 >= y1 {
        return None;
    }
    let (x0, x1, y0, y1) = (x0 as usize, x1 as usize, y0 as usize, y1 as usize);
    for y in y0..y1 {
        let py = y as f64 + 0.5;
        for x in x0..x1 {
            let d = dist(x as f64 + 0.5, py, a, b);
            // 1 inside, 0 outside, a one-pixel ramp at the edge.
            let cover = (s.r + 0.5 - d).clamp(0.0, 1.0);
            if cover <= 0.0 {
                continue;
            }
            let v = &mut mask.data[y * mask.w + x];
            let c = (cover * 255.0).round() as u8;
            *v = if s.add {
                (*v).max(c)
            } else {
                (*v).min(255 - c)
            };
        }
    }
    Some((x0, y0, x1, y1))
}

/// The distance from `(px, py)` to the segment `a`–`b`.
fn dist(px: f64, py: f64, a: (f64, f64), b: (f64, f64)) -> f64 {
    let (dx, dy) = (b.0 - a.0, b.1 - a.1);
    let len2 = dx * dx + dy * dy;
    let t = if len2 > 0.0 {
        (((px - a.0) * dx + (py - a.1) * dy) / len2).clamp(0.0, 1.0)
    } else {
        0.0
    };
    let (cx, cy) = (a.0 + t * dx - px, a.1 + t * dy - py);
    (cx * cx + cy * cy).sqrt()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn add_then_remove() {
        let mut m = Img::new(40, 20, 1);
        let add = Stroke {
            add: true,
            r: 4.0,
            points: vec![(5.0, 10.0), (35.0, 10.0)],
        };
        apply(&mut m, std::slice::from_ref(&add));
        assert_eq!(m.data[10 * 40 + 20], 255);
        assert_eq!(m.data[10 * 40 + 5], 255);
        assert_eq!(m.data[2 * 40 + 20], 0, "too far from the line");
        let cut = Stroke {
            add: false,
            r: 3.0,
            points: vec![(20.0, 10.0)],
        };
        apply(&mut m, &[cut]);
        assert_eq!(m.data[10 * 40 + 20], 0);
        assert_eq!(m.data[10 * 40 + 30], 255);
    }

    #[test]
    fn the_file_reads_back_the_same() {
        let strokes = vec![
            Stroke {
                add: true,
                r: 12.5,
                points: vec![(1.0, 2.0), (30.0, 40.0)],
            },
            Stroke {
                add: false,
                r: 3.0,
                points: vec![(7.0, 8.0)],
            },
        ];
        let dir = std::env::temp_dir().join(format!("bent-brush-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        write(&dir, &strokes).unwrap();
        assert_eq!(read(&dir).unwrap(), strokes);
        assert_eq!(text(&strokes).lines().count(), 7);
        write(&dir, &[]).unwrap();
        assert!(read(&dir).unwrap().is_empty());
        std::fs::remove_dir_all(&dir).unwrap();
        assert!(read(&dir).unwrap().is_empty(), "no file: no strokes");
    }

    #[test]
    fn a_stroke_off_the_picture_changes_nothing() {
        let mut m = Img::new(10, 10, 1);
        let s = Stroke {
            add: true,
            r: 2.0,
            points: vec![(-50.0, -50.0)],
        };
        assert_eq!(paint(&mut m, &s), None);
        assert!(m.data.iter().all(|&v| v == 0));
    }
}
