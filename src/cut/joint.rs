//! `bent cut joint` (B-052): cuts and joints figures from a text file, such
//! as `assets/puppets.spec.txt`, and repairs the joints. The Repair button
//! of the app uses the same repairs (`repair`). It makes the same pixels
//! as the Python tool that it replaces, so the steps follow NumPy and Pillow.

use super::pil::{self, Filter, Img, Window};
use super::{load_source, py_round, read_json, read_png_file, sha256_file, write_png};
use crate::backdrop::write_json;
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

const BODY_Z: i64 = 4;
/// How far an outline moves out, in thousandths of the width.
const GROW: f64 = 14.0;
/// The points of the round end of a part.
pub const ROUND: usize = 11;

const FORMAT: &str = "\
A file for bent cut joint has blocks like this one:

  @opossum
  head body 5 -20 20 : 610,300 640,420 : 900,430 900,200
  trim : 0,900 1000,900 1000,1000 0,1000

A part line has the name, the parent, z, the lowest and the highest limit,
the two ends A and B of the joint, and the outline from B round the part and
back to A. Points are in thousandths of the picture's width. The pin is in
the middle of A and B, and the part gets a round end there. The body is the
rest of the figure, at z 4.
  wheel NAME PARENT Z : X,Y R  a round part that turns on its middle
  trim : X,Y ...               cut a region away (a branch, a caption)
  clear : X,Y ...              open a closed gap, from each point to the ink
  fill : X,Y ...               keep a region of the drawing's own paper";

type P = (f64, f64);

/// How a part is given in the text file.
#[derive(Debug, Clone, PartialEq)]
enum Shape {
    Wheel(P, f64),
    /// The joint, and the outline from its second end to its first.
    Cut([P; 2], Vec<P>),
}

#[derive(Debug, Clone, PartialEq)]
struct Given {
    name: String,
    parent: String,
    z: i64,
    limit: [i64; 2],
    shape: Shape,
}

#[derive(Debug, Clone, Default, PartialEq)]
struct Spec {
    name: String,
    parts: Vec<Given>,
    trim: Vec<Vec<P>>,
    clear: Vec<P>,
    fill: Vec<Vec<P>>,
}

/// A part with a joint, in picture pixels.
#[derive(Debug, Clone, PartialEq)]
pub struct Limb {
    pub name: String,
    pub parent: String,
    pub polygon: Vec<P>,
    /// What it takes from the body. None: its polygon.
    pub hole: Option<Vec<P>>,
    /// The ends of the joint. None: a wheel, which needs no repair.
    pub line: Option<[P; 2]>,
    /// The widest turn to one side, in degrees.
    pub most: f64,
}

fn read_points(text: &str) -> Option<Vec<P>> {
    text.split_whitespace()
        .map(|p| {
            let (x, y) = p.split_once(',')?;
            Some((x.parse().ok()?, y.parse().ok()?))
        })
        .collect()
}

fn read_line(f: &[&str], cur: &mut Spec) -> Option<()> {
    let head: Vec<&str> = f[0].split_whitespace().collect();
    match (head.as_slice(), &f[1..]) {
        (["trim"], [p]) => cur.trim.push(read_points(p)?),
        (["fill"], [p]) => cur.fill.push(read_points(p)?),
        (["clear"], [p]) => cur.clear.extend(read_points(p)?),
        (["wheel", name, parent, z], [p]) => {
            let (mid, r) = p.rsplit_once(char::is_whitespace)?;
            cur.parts.push(Given {
                name: name.to_string(),
                parent: parent.to_string(),
                z: z.parse().ok()?,
                limit: [-180, 180],
                shape: Shape::Wheel(*read_points(mid)?.first()?, r.parse().ok()?),
            });
        }
        ([name, parent, z, lo, hi], [line, out]) => {
            let [a, b] = read_points(line)?[..] else {
                return None;
            };
            let limit = [lo.parse().ok()?, hi.parse().ok()?];
            let out = read_points(out)?;
            if limit[0] > limit[1] || out.is_empty() {
                return None;
            }
            cur.parts.push(Given {
                name: name.to_string(),
                parent: parent.to_string(),
                z: z.parse().ok()?,
                limit,
                shape: Shape::Cut([a, b], out),
            });
        }
        _ => return None,
    }
    Some(())
}

fn read_spec(text: &str) -> Result<Vec<Spec>, String> {
    let mut all: Vec<Spec> = Vec::new();
    let mut cur = None;
    for (n, raw) in text.lines().enumerate() {
        let line = raw.split('#').next().unwrap_or("").trim();
        if line.is_empty() {
            continue;
        }
        if let Some(name) = line.strip_prefix('@') {
            let name = name.trim();
            if !crate::backdrop::good_name(name) {
                return Err(format!("line {}: {name:?} is not a figure name", n + 1));
            }
            cur = Some(all.iter().position(|s| s.name == name).unwrap_or_else(|| {
                all.push(Spec {
                    name: name.into(),
                    ..Spec::default()
                });
                all.len() - 1
            }));
            continue;
        }
        let i = cur.ok_or(format!("line {}: it is before the first @figure", n + 1))?;
        let f: Vec<&str> = line.split(':').map(str::trim).collect();
        read_line(&f, &mut all[i]).ok_or(format!("line {}: cannot read {line:?}", n + 1))?;
    }
    Ok(all)
}

/// The pieces of a true/false picture that hang together, biggest first.
fn groups(on: &[bool], w: usize) -> Vec<Vec<usize>> {
    let mut left = on.to_vec();
    let mut out = Vec::new();
    for i in 0..on.len() {
        if !std::mem::take(&mut left[i]) {
            continue;
        }
        let (mut todo, mut got) = (vec![i], Vec::new());
        while let Some(i) = todo.pop() {
            got.push(i);
            let x = i % w;
            let near = [
                (x > 0).then(|| i - 1),
                (x + 1 < w).then_some(i + 1),
                i.checked_sub(w),
                (i + w < on.len()).then_some(i + w),
            ];
            for q in near.into_iter().flatten() {
                if std::mem::take(&mut left[q]) {
                    todo.push(q);
                }
            }
        }
        out.push(got);
    }
    out.sort_by_key(|g| std::cmp::Reverse(g.len()));
    out
}

/// Fills a polygon. Pillow cuts the fraction of a point off.
fn fill(img: &mut Img, pts: &[P], ink: u8) {
    let xy: Vec<(i32, i32)> = pts.iter().map(|&(x, y)| (x as i32, y as i32)).collect();
    let (w, h) = (img.w as i32, img.h as i32);
    let mut win = Window {
        img,
        x0: 0,
        y0: 0,
        full_w: w,
        full_h: h,
    };
    pil::fill_polygon(&mut win, &xy, ink);
}

/// Pillow's `resize(..., NEAREST)`, with its sums of floats.
fn nearest(img: &Img, w: usize, h: usize) -> Img {
    let table = |from: usize, to: usize| -> Vec<usize> {
        let step = from as f64 / to as f64;
        let mut at = step * 0.5;
        (0..to)
            .map(|_| {
                let i = (at as usize).min(from - 1);
                at += step;
                i
            })
            .collect()
    };
    let (xs, ys) = (table(img.w, w), table(img.h, h));
    let mut out = Img::new(w, h, 1);
    for (y, &sy) in ys.iter().enumerate() {
        for (x, &sx) in xs.iter().enumerate() {
            out.data[y * w + x] = img.data[sy * img.w + sx];
        }
    }
    out
}

/// The mask with only its biggest piece.
fn keep_biggest(mask: &Img) -> Result<Img, String> {
    let k = (mask.w.max(mask.h) / 480).max(1);
    let small = pil::resize(mask, mask.w / k + 1, mask.h / k + 1, Filter::Box);
    let on: Vec<bool> = small.data.iter().map(|&v| v > 40).collect();
    let all = groups(&on, small.w);
    let mut keep = Img::new(small.w, small.h, 1);
    for &i in all.first().ok_or("the mask is empty")? {
        keep.data[i] = 255;
    }
    pil::max_filter(&mut keep, 3);
    let mut out = nearest(&keep, mask.w, mask.h);
    for (o, &m) in out.data.iter_mut().zip(&mask.data) {
        *o = (*o).min(m);
    }
    Ok(out)
}

/// Takes the trims and each loose piece (grass, a caption) off the mask.
/// Then it does so for the body alone, without the limbs: a thin edge of a
/// leg must not stay behind. Returns the share that this took.
fn drop_strays(mask: &mut Img, trims: &[Vec<P>], limbs: &[&[P]]) -> Result<f64, String> {
    for t in trims {
        fill(mask, t, 0);
    }
    *mask = keep_biggest(mask)?;
    let mut body = mask.clone();
    for l in limbs {
        fill(&mut body, l, 0);
    }
    if body.data.iter().all(|&v| v == 0) {
        return Err("no body is left without the parts".into());
    }
    let kept = keep_biggest(&body)?;
    let whole = mask.data.iter().filter(|&&v| v > 0).count();
    let mut lost = 0;
    for ((m, k), b) in mask.data.iter_mut().zip(&kept.data).zip(&body.data) {
        if k < b {
            *m = 0;
            lost += 1;
        }
    }
    Ok(lost as f64 / whole.max(1) as f64)
}

/// B, the outline a little wider, A, and a half circle back to B, away from
/// the part. And the pin.
fn outline(line: [P; 2], out: &[P]) -> (Vec<P>, P) {
    let [(ax, ay), (bx, by)] = line;
    let (px, py) = ((ax + bx) / 2.0, (ay + by) / 2.0);
    let r = (ax - bx).hypot(ay - by) / 2.0;
    let n = out.len() as f64;
    let cx = out.iter().map(|p| p.0).sum::<f64>() / n;
    let cy = out.iter().map(|p| p.1).sum::<f64>() / n;
    // Move the outline out a little, so no thin edge of the part stays behind.
    let mut ring = vec![line[1]];
    ring.extend(out);
    ring.push(line[0]);
    let area: f64 = (0..ring.len())
        .map(|i| {
            let (p, q) = (ring[i], ring[(i + 1) % ring.len()]);
            p.0 * q.1 - q.0 * p.1
        })
        .sum();
    let side = if area > 0.0 { 1.0 } else { -1.0 };
    let mut poly = vec![line[1]];
    for v in ring.windows(3) {
        let (dx, dy) = (v[2].0 - v[0].0, v[2].1 - v[0].1);
        let n = match dx.hypot(dy) {
            0.0 => 1.0,
            n => n,
        };
        let (x, y) = v[1];
        poly.push((
            (x + side * GROW * dy / n).max(0.0),
            (y - side * GROW * dx / n).max(0.0),
        ));
    }
    poly.push(line[0]);
    let a0 = (ay - py).atan2(ax - px);
    let mid = a0 + std::f64::consts::FRAC_PI_2;
    let toward = mid.cos() * (cx - px) + mid.sin() * (cy - py) > 0.0;
    let step = std::f64::consts::PI / if toward { -12.0 } else { 12.0 };
    poly.extend((1..=ROUND).map(|i| {
        let a = a0 + step * i as f64;
        (px + r * a.cos(), py + r * a.sin())
    }));
    (poly, (px, py))
}

/// Opens closed gaps, such as the paper between two legs: from each seed the
/// white goes out of the mask, up to the ink. Returns what went wrong.
fn clear(mask: &mut Img, picture: &Img, seeds: &[P]) -> Vec<String> {
    let mut faults = Vec::new();
    let grey = picture.to_l();
    let w = grey.w.min(1200);
    let h = py_round((grey.h * w) as f64 / grey.w as f64).max(1) as usize;
    let mut ink = pil::resize(&grey, w, h, Filter::Box);
    for v in &mut ink.data {
        *v = if *v < 170 { 255 } else { 0 };
    }
    let mut wall = ink.clone();
    pil::max_filter(&mut wall, 3);
    for &(x, y) in seeds {
        let at = |v: f64| py_round(v * w as f64 / 1000.0);
        let (sx, sy) = (at(x), at(y));
        if !(0..w as i64).contains(&sx) || !(0..h as i64).contains(&sy) {
            faults.push(format!("the clear point {x},{y} is outside of the picture"));
            continue;
        }
        let i = sy as usize * w + sx as usize;
        match wall.data[i] {
            255 => faults.push(format!("the clear point {x},{y} is on ink")),
            0 => {
                let mut todo = vec![i];
                wall.data[i] = 128;
                while let Some(i) = todo.pop() {
                    let x = i % w;
                    let near = [
                        (x > 0).then(|| i - 1),
                        (x + 1 < w).then_some(i + 1),
                        i.checked_sub(w),
                        (i + w < w * h).then_some(i + w),
                    ];
                    for q in near.into_iter().flatten() {
                        if wall.data[q] == 0 {
                            wall.data[q] = 128;
                            todo.push(q);
                        }
                    }
                }
            }
            _ => {}
        }
    }
    for v in &mut wall.data {
        *v = if *v == 128 { 255 } else { 0 };
    }
    pil::max_filter(&mut wall, 3);
    for (g, &i) in wall.data.iter_mut().zip(&ink.data) {
        *g = if *g > 0 && i == 0 { 255 } else { 0 };
    }
    let gone = pil::resize(&wall, mask.w, mask.h, Filter::Bicubic);
    for (m, g) in mask.data.iter_mut().zip(gone.data) {
        if g > 127 {
            *m = 0;
        }
    }
    faults
}

/// A true/false picture.
#[derive(Clone)]
struct Region {
    w: usize,
    h: usize,
    on: Vec<bool>,
}

impl Region {
    fn with(&self, o: &Region, f: impl Fn(bool, bool) -> bool) -> Region {
        let on = self.on.iter().zip(&o.on).map(|(&a, &b)| f(a, b)).collect();
        Region { on, ..*self }
    }
    fn and(&self, o: &Region) -> Region {
        self.with(o, |a, b| a & b)
    }
    fn or(&self, o: &Region) -> Region {
        self.with(o, |a, b| a | b)
    }
    fn without(&self, o: &Region) -> Region {
        self.with(o, |a, b| a & !b)
    }
    fn any(&self) -> bool {
        self.on.contains(&true)
    }
    /// Only the cells for which `f(x, y)` is true.
    fn only(&self, f: impl Fn(usize, usize) -> bool) -> Region {
        let on = |(i, &v): (usize, &bool)| v && f(i % self.w, i / self.w);
        Region {
            on: self.on.iter().enumerate().map(on).collect(),
            ..*self
        }
    }
    fn of_polygon(pts: &[P], w: usize, h: usize, k: usize) -> Region {
        let mut page = Img::new(w, h, 1);
        let k = k as f64;
        let small: Vec<P> = pts.iter().map(|p| (p.0 / k, p.1 / k)).collect();
        fill(&mut page, &small, 255);
        let on = page.data.iter().map(|&v| v > 0).collect();
        Region { w, h, on }
    }
    /// `px` cells wider, or narrower below 0. Outside counts as the edge.
    fn grown(&self, px: i32) -> Region {
        let (w, h) = (self.w + 2, self.h + 2);
        let mut a = vec![false; w * h];
        for y in 0..self.h {
            for x in 0..self.w {
                a[(y + 1) * w + x + 1] = self.on[y * self.w + x] == (px > 0);
            }
        }
        for step in 0..px.unsigned_abs() {
            let mut b = a.clone();
            for i in 0..w * h {
                b[i] |= (i >= w && a[i - w]) || (i + w < w * h && a[i + w]);
            }
            // Turn about, so a corner stays round.
            let from = if step % 2 == 1 { a } else { b.clone() };
            for (row, old) in b.chunks_mut(w).zip(from.chunks(w)) {
                for x in 0..w {
                    row[x] |= (x > 0 && old[x - 1]) || (x + 1 < w && old[x + 1]);
                }
            }
            a = b;
        }
        let mut out = self.clone();
        for y in 0..self.h {
            for x in 0..self.w {
                out.on[y * self.w + x] = a[(y + 1) * w + x + 1] == (px >= 0);
            }
        }
        out
    }
    /// The pieces that touch `seed`. Corners count too.
    fn joined(&self, seed: &Region) -> Region {
        let mut out = seed.grown(2).and(self);
        let mut todo: Vec<usize> = (0..out.on.len()).filter(|&i| out.on[i]).collect();
        while let Some(i) = todo.pop() {
            let (x, y) = (i % self.w, i / self.w);
            for ny in y.saturating_sub(1)..(y + 2).min(self.h) {
                for nx in x.saturating_sub(1)..(x + 2).min(self.w) {
                    let q = ny * self.w + nx;
                    if self.on[q] && !std::mem::replace(&mut out.on[q], true) {
                        todo.push(q);
                    }
                }
            }
        }
        out
    }
    fn biggest(&self) -> Option<Region> {
        let mut out = Region {
            on: vec![false; self.on.len()],
            ..*self
        };
        for &i in groups(&self.on, self.w).first()? {
            out.on[i] = true;
        }
        Some(out)
    }
    /// The outer edge as a ring of corners.
    fn border(&self) -> Vec<(i32, i32)> {
        let (w, h) = (self.w as i32, self.h as i32);
        let on = |x: i32, y: i32| {
            (0..w).contains(&x) && (0..h).contains(&y) && self.on[(y * w + x) as usize]
        };
        let mut step: BTreeMap<(i32, i32), Vec<(i32, i32)>> = BTreeMap::new();
        // The neighbor (x, y), and the two corners of that side.
        for ((nx, ny), (x0, y0), (x1, y1)) in [
            ((0, -1), (0, 0), (1, 0)),
            ((1, 0), (1, 0), (1, 1)),
            ((0, 1), (1, 1), (0, 1)),
            ((-1, 0), (0, 1), (0, 0)),
        ] {
            for y in 0..h {
                for x in 0..w {
                    if on(x, y) && !on(x + nx, y + ny) {
                        let to = (x + x1, y + y1);
                        step.entry((x + x0, y + y0)).or_default().push(to);
                    }
                }
            }
        }
        let mut best: Vec<(i32, i32)> = Vec::new();
        while let Some(&first) = step.keys().next() {
            let (mut at, mut ring) = (first, Vec::new());
            while let Some(nexts) = step.get_mut(&at) {
                ring.push(at);
                let next = nexts.pop();
                if nexts.is_empty() {
                    step.remove(&at);
                }
                match next {
                    Some(n) if n != first => at = n,
                    _ => break,
                }
            }
            if ring.len() > best.len() {
                best = ring;
            }
        }
        best
    }
    /// The edge of the biggest piece, in pixels of a picture `k` times as big.
    fn ring(&self, k: usize) -> Option<Vec<P>> {
        let k = k as f64;
        let line = simple(&self.biggest()?.border(), 0.7);
        Some(
            line.iter()
                .map(|&(x, y)| (f64::from(x) * k, f64::from(y) * k))
                .collect(),
        )
    }
}

/// Fewer points for a line, none more than `slack` from it.
fn simple(line: &[(i32, i32)], slack: f64) -> Vec<(i32, i32)> {
    let last = line.len() - 1;
    let mut keep = BTreeSet::from([0, last]);
    let mut todo = vec![(0, last)];
    let at = |i: usize| (f64::from(line[i].0), f64::from(line[i].1));
    while let Some((a, b)) = todo.pop() {
        if b - a < 2 {
            continue;
        }
        let (p, q) = (at(a), at(b));
        let d = (q.0 - p.0, q.1 - p.1);
        let n = d.0.hypot(d.1);
        let mut top = (0, -1.0);
        for m in a + 1..b {
            let v = (at(m).0 - p.0, at(m).1 - p.1);
            let far = match n > 0.0 {
                true => (d.0 * v.1 - d.1 * v.0).abs() / n,
                false => v.0.hypot(v.1),
            };
            if far > top.1 {
                top = (m, far);
            }
        }
        if top.1 > slack {
            keep.insert(top.0);
            todo.extend([(a, top.0), (top.0, b)]);
        }
    }
    keep.into_iter().map(|i| line[i]).collect()
}

/// The mask at `1 / k` of its size.
fn shrunk(mask: &Img, k: usize) -> Img {
    let (w, h) = (mask.w / k, mask.h / k);
    pil::resize(&mask.crop(0, 0, w * k, h * k), w, h, Filter::Box)
}

fn small_step(mask: &Img) -> usize {
    (mask.w.max(mask.h) / 700).max(1)
}

/// An outline that also holds scraps of a neighbor shrinks to its own
/// biggest piece. Without scraps it stays as it is.
fn tighten(small: &Img, k: usize, poly: &mut Vec<P>) {
    let (w, h) = (small.w, small.h);
    let inside = Region::of_polygon(poly, w, h, k);
    let paper = inside.only(|x, y| small.data[y * w + x] > 30);
    let found = groups(&paper.on, w);
    if found.len() < 2 {
        return;
    }
    let mut own = Img::new(w, h, 1);
    for &i in &found[0] {
        own.data[i] = 255;
    }
    // Clear paper stays round the piece: a tight edge leaves a film on the body.
    let wide = py_round(GROW * w as f64 / 1000.0).max(3) as usize;
    pil::max_filter(&mut own, 2 * wide + 1);
    for &i in found[1..].iter().flatten() {
        own.data[i] = 0;
    }
    if let Some(ring) = inside.only(|x, y| own.data[y * w + x] > 0).ring(k) {
        *poly = ring;
    }
}

/// The clear paper round a region: a tight edge leaves a film behind.
fn clear_edge(region: &Region, other: &Region) -> Region {
    region.grown(5).without(&other.grown(2))
}

/// Two repairs of the joints, so nothing breaks when a part turns.
/// 1. A thin sliver of the body beside a cut goes to the part: it would stay
///    behind as a spike.
/// 2. Under a head the body keeps a strip of its own paper where the head
///    touches it past the ends of the cut: a crack would open there.
fn mend(small: &Img, k: usize, limbs: &mut [Limb]) {
    let (w, h) = (small.w, small.h);
    let paper = Region {
        w,
        h,
        on: small.data.iter().map(|&v| v > 100).collect(),
    };
    let of = |p: &[P]| Region::of_polygon(p, w, h, k);
    let mut own: Vec<Region> = limbs
        .iter()
        .map(|l| of(l.hole.as_ref().unwrap_or(&l.polygon)))
        .collect();
    for i in 0..limbs.len() {
        let Some(line) = limbs[i].line.filter(|_| limbs[i].parent == "body") else {
            continue;
        };
        let [(ax, ay), (bx, by)] = line.map(|p| (p.0 / k as f64, p.1 / k as f64));
        let (cx, cy) = ((ax + bx) / 2.0, (ay + by) / 2.0);
        let r = (ax - bx).hypot(ay - by) / 2.0;
        let hole = own[i].and(&paper);
        if r < 3.0 || !hole.any() {
            continue;
        }
        let away = |x: usize, y: usize| (x as f64 - cx).hypot(y as f64 - cy);
        // The part's side of the cut line.
        let (nx, ny) = (by - ay, ax - bx);
        let side = |x: usize, y: usize| (x as f64 - cx) * nx + (y as f64 - cy) * ny;
        let sum: f64 = (0..w * h)
            .filter(|&j| hole.on[j])
            .map(|j| side(j % w, j / w))
            .sum();
        let flip = if sum > 0.0 { 1.0 } else { -1.0 };
        let mut rest = own.iter().fold(paper.clone(), |r, o| r.without(o));
        let thin = py_round(0.13 * r).max(1) as i32;
        let fat = rest.grown(-thin).grown(thin + 1);
        let sliver = rest
            .without(&fat)
            .only(|x, y| flip * side(x, y) > 0.0 && away(x, y) < 1.7 * r);
        if sliver.any() {
            let near = own[i].grown(2).and(&paper).and(&own[i]);
            let sliver = sliver.or(&near).joined(&hole).and(&sliver).grown(1);
            own[i] = own[i].or(&sliver);
            let whole = of(&limbs[i].polygon).or(&sliver);
            let other = paper.without(&own[i]).without(&whole);
            if let Some(ring) = whole.or(&clear_edge(&whole, &other)).ring(k) {
                limbs[i].polygon = ring;
            }
        }
        if limbs[i].name.starts_with("head") {
            rest = rest.without(&own[i]);
            rest = rest.and(&rest.grown(-2).grown(3)); // not from the film at an edge
            let wide = limbs[i].most.to_radians().sin() * 1.15;
            let need = |x: usize, y: usize| (away(x, y) * wide + 1.0).clamp(0.0, 0.45 * r);
            let top = (0..w * h).map(|j| need(j % w, j / w)).fold(0.0, f64::max);
            let mut strip = Region {
                w,
                h,
                on: vec![false; w * h],
            };
            for step in 1..=top as i32 {
                let more = rest.grown(step).only(|x, y| need(x, y) >= f64::from(step));
                strip = strip.or(&more);
            }
            let strip = strip.and(&own[i]).only(|x, y| away(x, y) > 0.85 * r);
            let left = own[i].without(&strip);
            if left.any() {
                own[i] = left;
            }
        }
        let edge = clear_edge(&own[i], &paper.without(&own[i]));
        if let Some(ring) = own[i].or(&edge).ring(k) {
            limbs[i].hole = Some(ring);
        }
    }
}

/// Repairs the outlines of the parts, so that no scrap of a neighbor comes
/// with a part and nothing breaks when it turns.
pub fn repair(mask: &Img, limbs: &mut [Limb]) {
    let k = small_step(mask);
    let small = shrunk(mask, k);
    for l in limbs.iter_mut().filter(|l| l.line.is_some()) {
        tighten(&small, k, &mut l.polygon);
        if let Some(h) = &mut l.hole {
            tighten(&small, k, h);
        }
    }
    mend(&small, k, limbs);
}

fn ints(pts: &[P]) -> Value {
    let one = |p: &P| json!([p.0.round() as i64, p.1.round() as i64]);
    pts.iter().map(one).collect()
}

/// One figure. Returns what a person should look at.
fn joint(dir: &Path, spec: &Spec) -> Result<Vec<String>, String> {
    let (mask_path, cut_path) = (dir.join("mask.png"), dir.join("cut.json"));
    let mut cut = read_json(&cut_path)?;
    // This step cuts into the mask, so a second run would cut twice.
    if cut["options"]["jointed"].as_str() == Some(&sha256_file(&mask_path)?) {
        return Err("the mask has its joints already: make it again first (bent cut ink)".into());
    }
    let mut says = Vec::new();
    let mut mask = read_png_file(&mask_path)?;
    if mask.ch != 1 {
        return Err("mask.png is not a grey picture".into());
    }
    let k = mask.w as f64 / 1000.0;
    let px = |ps: &[P]| -> Vec<P> {
        let one = |v: f64| py_round(v * k) as f64;
        ps.iter().map(|p| (one(p.0), one(p.1))).collect()
    };
    let mut limbs = Vec::new();
    let mut pins = Vec::new();
    for g in &spec.parts {
        let (polygon, hole, line, pin) = match &g.shape {
            Shape::Wheel(mid, r) => {
                let turn = |a: i32| f64::from(a) * std::f64::consts::PI / 24.0;
                let ring: Vec<P> = (0..48)
                    .map(|a| (mid.0 + r * turn(a).cos(), mid.1 + r * turn(a).sin()))
                    .collect();
                (px(&ring), None, None, *mid)
            }
            Shape::Cut(line, out) => {
                let (poly, pin) = outline(*line, out);
                // Without the round end.
                let hole = px(&poly[..poly.len() - ROUND]);
                let line = line.map(|p| (p.0 * k, p.1 * k));
                (px(&poly), Some(hole), Some(line), pin)
            }
        };
        pins.push(px(&[pin])[0]);
        limbs.push(Limb {
            name: g.name.clone(),
            parent: g.parent.clone(),
            polygon,
            hole,
            line,
            most: g.limit[0].abs().max(g.limit[1].abs()) as f64,
        });
    }
    for f in &spec.fill {
        fill(&mut mask, &px(f), 255);
    }
    if !spec.clear.is_empty() {
        says = clear(&mut mask, &load_source(&cut, dir)?, &spec.clear);
    }
    let trims: Vec<Vec<P>> = spec.trim.iter().map(|t| px(t)).collect();
    let mut trimmed = mask.clone();
    for t in &trims {
        fill(&mut trimmed, t, 0);
    }
    repair(&trimmed, &mut limbs);

    // The round ends need no big pad, and a pad takes in thin rims of the limbs.
    let mut parts = vec![json!({"name": "body", "polygon": "rest", "z": BODY_Z, "pad_px": 2})];
    for ((l, g), pin) in limbs.iter().zip(&spec.parts).zip(&pins) {
        let mut p = json!({"name": l.name, "parent": l.parent,
            "pin": ints(&[*pin])[0], "polygon": ints(&l.polygon)});
        if let Some(h) = &l.hole {
            p["hole"] = ints(h);
        }
        p["z"] = json!(g.z);
        parts.push(p);
    }
    let takes: Vec<&[P]> = limbs
        .iter()
        .map(|l| l.hole.as_deref().unwrap_or(&l.polygon))
        .collect();
    let lost = drop_strays(&mut mask, &trims, &takes)?;
    if lost > 0.01 {
        says.push(format!(
            "dropped {:.1}% loose bits of the body: see if a part is short",
            100.0 * lost
        ));
    }
    cut["parts"] = json!(parts);
    cut["trim"] = match trims.is_empty() {
        true => Value::Null,
        false => trims.iter().map(|t| ints(t)).collect(),
    };
    write_png(&mask_path, &mask)?;
    cut["options"]["jointed"] = json!(sha256_file(&mask_path)?);
    write_json(&cut_path, &cut)?;
    // The pictures of parts that an earlier run of this tool made.
    for f in std::fs::read_dir(dir.join("parts"))
        .into_iter()
        .flatten()
        .flatten()
    {
        let f = f.path();
        let stem = f.file_stem().map(|s| s.to_string_lossy().into_owned());
        let known = |s: &String| s == "body" || limbs.iter().any(|l| l.name == *s);
        if f.extension().is_some_and(|e| e == "png") && !stem.as_ref().is_some_and(known) {
            std::fs::remove_file(&f).map_err(|e| format!("{}: {e}", f.display()))?;
        }
    }
    super::cmd_parts(dir)?;
    let rig_path = dir.join(format!("{}.rig.json", spec.name));
    let mut rig = read_json(&rig_path)?;
    for p in rig["parts"].as_array_mut().into_iter().flatten() {
        let g = spec
            .parts
            .iter()
            .find(|g| Some(g.name.as_str()) == p["name"].as_str());
        if let Some(g) =
            g.filter(|_| p.get("limit_unlocked").and_then(Value::as_bool) != Some(true))
        {
            p["limit"] = json!(g.limit);
        }
    }
    write_json(&rig_path, &rig)?;
    Ok(says)
}

/// `bent cut joint FILE [FIGURE ...]`.
pub fn main(root: &Path, args: &[String]) -> Result<(), String> {
    let Some((file, only)) = args.split_first().filter(|(f, _)| !f.starts_with('-')) else {
        println!("usage: bent cut joint <text file> [<figure> ...]\n\n{FORMAT}");
        return Ok(());
    };
    let text = std::fs::read_to_string(file).map_err(|e| format!("{file}: {e}"))?;
    let all = read_spec(&text).map_err(|e| format!("{file}: {e}"))?;
    let only: Vec<&str> = only
        .iter()
        .map(|n| n.trim_end_matches('/').rsplit('/').next().unwrap_or(n))
        .collect();
    if let Some(n) = only.iter().find(|n| all.iter().all(|s| s.name != **n)) {
        return Err(format!("{file} has no @{n}"));
    }
    let mut bad = 0;
    for s in all
        .iter()
        .filter(|s| only.is_empty() || only.contains(&s.name.as_str()))
    {
        match joint(&root.join("assets").join(&s.name), s) {
            Ok(says) => says.iter().for_each(|f| println!("{}: {f}", s.name)),
            Err(e) => {
                bad += 1;
                println!("{}: {e}", s.name);
            }
        }
    }
    match bad {
        0 => Ok(()),
        n => Err(format!("{n} figures did not work")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn square(m: &mut Img, x: std::ops::Range<usize>, y: std::ops::Range<usize>, v: u8) {
        for y in y {
            for x in x.clone() {
                m.data[y * m.w + x] = v;
            }
        }
    }

    #[test]
    fn it_reads_the_file_of_the_puppets() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let text = std::fs::read_to_string(root.join("assets/puppets.spec.txt")).unwrap();
        let all = read_spec(&text).unwrap();
        assert!(all.len() > 1200, "{}", all.len());
        let fox = all.iter().find(|s| s.name == "fox").unwrap();
        assert_eq!(fox.parts[0].limit, [-12, 12]);
        let Shape::Cut(line, _) = &fox.parts[0].shape else {
            panic!("a cut")
        };
        assert_eq!(line[0], (155.0, 38.0));
    }

    #[test]
    fn a_bad_line_gives_its_number() {
        for (bad, says) in [
            ("head body 5 0 1 : 1,1 2,2 : 3,3", "line 1: it is before"),
            ("@fox\nhead body 5 9 1 : 1,1 2,2 : 3,3", "line 2: cannot"),
            ("@fox\n\ntrim 1,1", "line 3: cannot"),
            ("@../fox", "line 1"),
        ] {
            let e = read_spec(bad).unwrap_err();
            assert!(e.starts_with(says), "{e}");
        }
    }

    /// A box with a head, and a scrap of an ear of another figure in the
    /// outline of the head.
    #[test]
    fn a_scrap_goes_out_of_an_outline_and_the_part_stays() {
        let mut m = Img::new(700, 700, 1);
        square(&mut m, 200..500, 300..600, 255);
        square(&mut m, 280..420, 100..300, 255);
        square(&mut m, 460..480, 100..140, 255);
        let hole = vec![(420.0, 300.0), (490.0, 90.0), (270.0, 90.0), (280.0, 300.0)];
        let head = Limb {
            name: "head".into(),
            parent: "body".into(),
            polygon: hole.clone(),
            hole: Some(hole.clone()),
            line: Some([hole[3], hole[0]]),
            most: 20.0,
        };
        let mut limbs = [head];
        repair(&m, &mut limbs);
        let of = Region::of_polygon(&limbs[0].polygon, 700, 700, 1);
        let at = |x: usize, y: usize| of.on[y * 700 + x];
        assert!(at(350, 200) && at(300, 110), "the head");
        assert!(!at(470, 120), "the scrap");
    }

    #[test]
    fn a_figure_is_cut_from_its_lines_one_time() {
        let root = std::env::temp_dir().join(format!("bent-joint-{}", std::process::id()));
        let dir = root.join("assets/box");
        std::fs::create_dir_all(&dir).unwrap();
        let (w, h) = (500, 500);
        let mut mask = Img::new(w, h, 1);
        square(&mut mask, 100..350, 200..400, 255);
        square(&mut mask, 170..280, 60..200, 255);
        square(&mut mask, 420..460, 420..460, 255);
        let mut rgb = Img::filled(w, h, 3, 250);
        for (i, &v) in mask.data.iter().enumerate() {
            if v > 0 {
                rgb.data[i * 3..i * 3 + 3].fill(if i % 7 < 3 { 40 } else { 220 });
            }
        }
        write_png(&dir.join("photo.png"), &rgb).unwrap();
        write_png(&dir.join("mask.png"), &mask).unwrap();
        let cut = json!({"figure": "box", "source": {"path": "photo.png"},
            "options": {"mask": "ink", "fringe": false}, "parts": []});
        write_json(&dir.join("cut.json"), &cut).unwrap();
        let file = root.join("box.txt");
        let text = "@box\nhead body 5 -20 15 : 340,400 560,400 : 570,100 330,100\n";
        std::fs::write(&file, text).unwrap();
        let args = [file.to_string_lossy().into_owned(), "box".into()];
        main(&root, &args).unwrap();
        let rig = read_json(&dir.join("box.rig.json")).unwrap();
        assert_eq!(rig["parts"].as_array().unwrap().len(), 2);
        let head = rig["parts"]
            .as_array()
            .unwrap()
            .iter()
            .find(|p| p["name"] == "head");
        assert_eq!(head.unwrap()["limit"], json!([-20, 15]));
        let m = read_png_file(&dir.join("mask.png")).unwrap();
        assert_eq!(m.data[440 * w + 440], 0, "the loose piece is gone");
        assert_eq!(m.data[300 * w + 200], 255);
        // The mask is cut now: a second run stops.
        assert!(main(&root, &args).is_err());
        assert_eq!(read_png_file(&dir.join("mask.png")).unwrap().data, m.data);
        std::fs::remove_dir_all(&root).unwrap();
    }
}
