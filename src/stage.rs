//! A scene with its rigs and pictures loaded, ready to draw.

use crate::anim::Channels;
use crate::format::{self, Pair, Scene, Shape};
use std::collections::HashMap;
use std::path::Path;
use tiny_skia::{
    FillRule, FilterQuality, Paint, PathBuilder, Pixmap, PixmapPaint, Rect, Transform,
};

/// A part's picture: the grey PNG at full size, then halves of it. Each
/// level is half the size of the one before, so a part drawn small does
/// not shimmer.
pub struct Picture {
    levels: Vec<Pixmap>,
}

pub enum Look {
    Picture(Picture),
    Shape(tiny_skia::Path, f32),
}

pub struct StagePart {
    pub name: String,
    pub parent: Option<usize>,
    pub pin: [f32; 2],
    pub at: [f32; 2],
    pub z: i32,
    pub swap: Option<String>,
    pub shown_at_start: bool,
    pub look: Look,
    pub ch: Channels,
}

pub struct StageMember {
    pub at: [f32; 2],
    pub turn: f32,
    pub scale: [f32; 2],
    pub z: i32,
    /// Parents come before their children.
    pub parts: Vec<StagePart>,
    /// The parts in draw order.
    pub draw_order: Vec<usize>,
    pub ch: Channels,
}

pub struct Stage {
    pub length: f32,
    pub drawn_fps: u32,
    pub seed: u64,
    pub paper_grey: f32,
    pub grain: f32,
    /// In draw order.
    pub cast: Vec<StageMember>,
}

impl Stage {
    pub fn load(scene_path: &Path) -> Result<Stage, String> {
        let scene: Scene = format::load_scene(scene_path)?;
        let mut cast = Vec::new();
        let mut names: HashMap<String, usize> = HashMap::new();
        for m in &scene.cast {
            if names.insert(m.name.clone(), cast.len()).is_some() {
                return Err(format!("cast member {:?} is in the cast twice", m.name));
            }
            let rig_path = format::beside(scene_path, &m.rig);
            cast.push(load_member(m, &rig_path)?);
        }
        for k in &scene.keys {
            let &mi = names
                .get(&k.who)
                .ok_or_else(|| format!("a key at t={} names {:?}, not in the cast", k.t, k.who))?;
            let member = &mut cast[mi];
            match &k.part {
                None => member.ch.add(k),
                Some(p) => {
                    let pi = member
                        .parts
                        .iter()
                        .position(|x| &x.name == p)
                        .ok_or_else(|| {
                            format!(
                                "a key at t={} names part {:?} of {:?}, not in its rig",
                                k.t, p, k.who
                            )
                        })?;
                    member.parts[pi].ch.add(k);
                }
            }
        }
        for m in &mut cast {
            m.ch.finish();
            for p in &mut m.parts {
                p.ch.finish();
            }
        }
        // A stable sort: same z, the order of the file.
        cast.sort_by_key(|m| m.z);
        Ok(Stage {
            length: scene.length,
            drawn_fps: scene.drawn_fps,
            seed: scene.seed,
            paper_grey: scene.paper.grey,
            grain: scene.paper.grain,
            cast,
        })
    }

    /// The number of video frames.
    pub fn frames(&self) -> u32 {
        (self.length * format::VIDEO_FPS as f32).round() as u32
    }

    /// Draws the stage at time `t` into `pix`, which can be any size with
    /// the 4:3 shape of the stage. The paper grain is added later.
    pub fn draw(&self, t: f32, pix: &mut Pixmap) {
        let g = grey_byte(self.paper_grey);
        pix.fill(tiny_skia::Color::from_rgba8(g, g, g, 255));
        let out_scale = pix.width() as f32 / format::STAGE_W;
        let view = Transform::from_scale(out_scale, out_scale);
        for m in &self.cast {
            self.draw_member(m, t, view, pix);
        }
    }

    fn draw_member(&self, m: &StageMember, t: f32, view: Transform, pix: &mut Pixmap) {
        let (turn, mv, sc) = m.ch.pose(t);
        let base = view
            .pre_translate(m.at[0] + mv[0], m.at[1] + mv[1])
            .pre_concat(Transform::from_rotate(m.turn + turn))
            .pre_scale(m.scale[0] * sc[0], m.scale[1] * sc[1]);

        let shown = shown_parts(m, t);
        let mut world = vec![Transform::identity(); m.parts.len()];
        let mut visible = vec![false; m.parts.len()];
        for (i, p) in m.parts.iter().enumerate() {
            let (turn, mv, sc) = p.ch.pose(t);
            let local = Transform::from_translate(p.at[0] + mv[0], p.at[1] + mv[1])
                .pre_concat(Transform::from_rotate(turn))
                .pre_scale(sc[0], sc[1])
                .pre_translate(-p.pin[0], -p.pin[1]);
            let (parent_world, parent_visible) = match p.parent {
                Some(pi) => (world[pi], visible[pi]),
                None => (base, true),
            };
            world[i] = parent_world.pre_concat(local);
            visible[i] = parent_visible && shown[i];
        }
        for &i in &m.draw_order {
            if visible[i] {
                draw_look(&m.parts[i].look, world[i], pix);
            }
        }
    }
}

fn grey_byte(v: f32) -> u8 {
    (v.clamp(0.0, 1.0) * 255.0).round() as u8
}

/// Which parts show at time `t`, from the rig and the `show` keys.
fn shown_parts(m: &StageMember, t: f32) -> Vec<bool> {
    let mut shown: Vec<bool> = m.parts.iter().map(|p| p.shown_at_start).collect();
    // All show events up to `t`, in time order, then part order.
    let mut events: Vec<(f32, usize, bool)> = Vec::new();
    for (i, p) in m.parts.iter().enumerate() {
        for &(kt, v) in &p.ch.show {
            if kt <= t {
                events.push((kt, i, v));
            }
        }
    }
    events.sort_by(|a, b| a.0.total_cmp(&b.0));
    for (_, i, v) in events {
        if v && let Some(group) = &m.parts[i].swap {
            for (j, q) in m.parts.iter().enumerate() {
                if q.swap.as_ref() == Some(group) {
                    shown[j] = false;
                }
            }
        }
        shown[i] = v;
    }
    shown
}

fn draw_look(look: &Look, tr: Transform, pix: &mut Pixmap) {
    match look {
        Look::Shape(path, grey) => {
            let mut paint = Paint::default();
            let g = grey_byte(*grey);
            paint.set_color_rgba8(g, g, g, 255);
            paint.anti_alias = true;
            pix.fill_path(path, &paint, FillRule::Winding, tr, None);
        }
        Look::Picture(pic) => {
            // How much the picture shrinks on the screen.
            let det = (tr.sx * tr.sy - tr.kx * tr.ky).abs();
            let shrink = det.sqrt();
            let mut level = 0;
            let mut s = shrink;
            while s < 0.5 && level + 1 < pic.levels.len() {
                s *= 2.0;
                level += 1;
            }
            let f = (1u32 << level) as f32;
            let paint = PixmapPaint {
                quality: FilterQuality::Bicubic,
                ..PixmapPaint::default()
            };
            pix.draw_pixmap(
                0,
                0,
                pic.levels[level].as_ref(),
                &paint,
                tr.pre_scale(f, f),
                None,
            );
        }
    }
}

fn load_member(m: &format::Member, rig_path: &Path) -> Result<StageMember, String> {
    let rig = format::load_rig(rig_path)?;
    let here = |msg: String| format!("{}: {msg}", rig_path.display());
    let mut index: HashMap<&str, usize> = HashMap::new();
    for (i, p) in rig.parts.iter().enumerate() {
        if index.insert(&p.name, i).is_some() {
            return Err(here(format!("part {:?} is in the rig twice", p.name)));
        }
    }
    // Order the parts so that each parent comes before its children.
    let mut order: Vec<usize> = Vec::new();
    let mut placed = vec![false; rig.parts.len()];
    while order.len() < rig.parts.len() {
        let before = order.len();
        for (i, p) in rig.parts.iter().enumerate() {
            if placed[i] {
                continue;
            }
            let ready = match &p.parent {
                None => true,
                Some(name) => {
                    let &pi = index.get(name.as_str()).ok_or_else(|| {
                        here(format!("part {:?} has an unknown parent {name:?}", p.name))
                    })?;
                    placed[pi]
                }
            };
            if ready {
                placed[i] = true;
                order.push(i);
            }
        }
        if order.len() == before {
            return Err(here("the parents of the parts make a loop".into()));
        }
    }
    let new_index: HashMap<usize, usize> = order
        .iter()
        .enumerate()
        .map(|(new, &old)| (old, new))
        .collect();

    let mut first_of_group: HashMap<&str, usize> = HashMap::new();
    for (i, p) in rig.parts.iter().enumerate() {
        if let Some(g) = &p.swap {
            first_of_group.entry(g.as_str()).or_insert(i);
        }
    }

    let mut parts = Vec::new();
    for &old in &order {
        let p = &rig.parts[old];
        let look = match (&p.file, &p.shape) {
            (Some(file), None) => {
                Look::Picture(load_picture(&format::beside(rig_path, file)).map_err(here)?)
            }
            (None, Some(shape)) => Look::Shape(
                shape_path(shape)
                    .ok_or_else(|| here(format!("part {:?} has an empty shape", p.name)))?,
                p.grey.unwrap_or(0.5),
            ),
            _ => unreachable!("checked in load_rig"),
        };
        let shown_at_start = match &p.swap {
            Some(g) => first_of_group[g.as_str()] == old,
            None => !p.hidden,
        };
        parts.push(StagePart {
            name: p.name.clone(),
            parent: p.parent.as_ref().map(|n| new_index[&index[n.as_str()]]),
            pin: p.pin,
            at: p.at,
            z: p.z,
            swap: p.swap.clone(),
            shown_at_start,
            look,
            ch: Channels::default(),
        });
    }
    // Draw order: by z, then the order of the rig file.
    let mut draw_order: Vec<usize> = (0..parts.len()).collect();
    draw_order.sort_by_key(|&i| (parts[i].z, order[i]));

    Ok(StageMember {
        at: m.at,
        turn: m.turn,
        scale: m.scale.unwrap_or(Pair::One(1.0)).xy(),
        z: m.z,
        parts,
        draw_order,
        ch: Channels::default(),
    })
}

fn shape_path(shape: &Shape) -> Option<tiny_skia::Path> {
    match shape {
        Shape::Rect { size } => Some(PathBuilder::from_rect(Rect::from_xywh(
            0.0, 0.0, size[0], size[1],
        )?)),
        Shape::Ellipse { size } => {
            PathBuilder::from_oval(Rect::from_xywh(0.0, 0.0, size[0], size[1])?)
        }
        Shape::Polygon { points } => {
            let mut pb = PathBuilder::new();
            let (first, rest) = points.split_first()?;
            pb.move_to(first[0], first[1]);
            for p in rest {
                pb.line_to(p[0], p[1]);
            }
            pb.close();
            pb.finish()
        }
    }
}

/// Loads a PNG, makes it grey (BT.709 weights) and builds its halves.
fn load_picture(path: &Path) -> Result<Picture, String> {
    let mut pix = Pixmap::load_png(path).map_err(|e| format!("{}: {e}", path.display()))?;
    for px in pix.pixels_mut() {
        // Premultiplied: the weighted sum of premultiplied values is the
        // premultiplied grey.
        let y = 0.2126 * px.red() as f32 + 0.7152 * px.green() as f32 + 0.0722 * px.blue() as f32;
        let y = (y.round() as u8).min(px.alpha());
        *px = tiny_skia::PremultipliedColorU8::from_rgba(y, y, y, px.alpha()).expect("y <= alpha");
    }
    let mut levels = vec![pix];
    loop {
        let last = levels.last().expect("one level");
        if last.width() < 64 || last.height() < 64 {
            break;
        }
        levels.push(half(last));
    }
    Ok(Picture { levels })
}

/// A picture at half the size: each pixel is the mean of a 2 × 2 block.
fn half(src: &Pixmap) -> Pixmap {
    let (w, h) = (src.width() / 2, src.height() / 2);
    let mut out = Pixmap::new(w, h).expect("non-zero size");
    let sw = src.width() as usize;
    let s = src.data();
    let d = out.data_mut();
    for y in 0..h as usize {
        for x in 0..w as usize {
            for c in 0..4 {
                let at = |xx: usize, yy: usize| s[(yy * sw + xx) * 4 + c] as u32;
                let sum = at(2 * x, 2 * y)
                    + at(2 * x + 1, 2 * y)
                    + at(2 * x, 2 * y + 1)
                    + at(2 * x + 1, 2 * y + 1);
                d[(y * w as usize + x) * 4 + c] = ((sum + 2) / 4) as u8;
            }
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn test_scene() -> Stage {
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("scenes/shapes.scene.json");
        Stage::load(&path).expect("the test scene loads")
    }

    fn shown_names(m: &StageMember, t: f32) -> Vec<&str> {
        let shown = shown_parts(m, t);
        m.parts
            .iter()
            .zip(shown)
            .filter(|(_, s)| *s)
            .map(|(p, _)| p.name.as_str())
            .collect()
    }

    #[test]
    fn swap_groups_show_one_part() {
        let stage = test_scene();
        let man = stage.cast.iter().find(|m| m.parts.len() > 1).unwrap();
        let at_start = shown_names(man, 0.0);
        assert!(at_start.contains(&"jaw_closed") && !at_start.contains(&"jaw_open"));
        assert!(!at_start.contains(&"mouth"));
        let open = shown_names(man, 2.0);
        assert!(open.contains(&"jaw_open") && !open.contains(&"jaw_closed"));
        assert!(open.contains(&"mouth"));
        let closed = shown_names(man, 2.9);
        assert!(closed.contains(&"jaw_closed") && !closed.contains(&"jaw_open"));
    }

    #[test]
    fn the_same_time_draws_the_same_pixels() {
        let stage = test_scene();
        let draw = || {
            let mut pix = Pixmap::new(320, 240).unwrap();
            stage.draw(1.6, &mut pix);
            pix.data().to_vec()
        };
        assert_eq!(draw(), draw());
    }
}
