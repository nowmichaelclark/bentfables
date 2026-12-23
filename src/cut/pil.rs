//! Image steps that give the same pixels as Pillow 13.0, so that `bent cut`
//! makes the same parts as the old Python tool `tools/cut.py` (B-012).
//! Each function follows the C code
//! of Pillow (`src/libImaging`: Resample.c, BoxBlur.c, Draw.c), including its
//! fixed-point maths and its float types. Pillow is under the MIT-CMU licence
//! (THIRD-PARTY-NOTICES.md).

/// An 8-bit picture with `ch` channels (1: L, 2: LA, 3: RGB), row by row.
#[derive(Clone)]
pub struct Img {
    pub w: usize,
    pub h: usize,
    pub ch: usize,
    pub data: Vec<u8>,
}

impl Img {
    pub fn new(w: usize, h: usize, ch: usize) -> Img {
        Img {
            w,
            h,
            ch,
            data: vec![0; w * h * ch],
        }
    }

    pub fn filled(w: usize, h: usize, ch: usize, v: u8) -> Img {
        Img {
            w,
            h,
            ch,
            data: vec![v; w * h * ch],
        }
    }

    /// The box `[x0, x1) × [y0, y1)`; it must be inside the picture.
    pub fn crop(&self, x0: usize, y0: usize, x1: usize, y1: usize) -> Img {
        let (w, ch) = (x1 - x0, self.ch);
        let mut out = Img::new(w, y1 - y0, ch);
        for y in y0..y1 {
            let src = &self.data[(y * self.w + x0) * ch..(y * self.w + x1) * ch];
            out.data[(y - y0) * w * ch..(y - y0 + 1) * w * ch].copy_from_slice(src);
        }
        out
    }

    /// The box of the pixels that are not 0 (one channel), as Pillow's
    /// `getbbox`: `(x0, y0, x1, y1)` with the ends outside.
    pub fn bbox(&self) -> Option<(usize, usize, usize, usize)> {
        assert_eq!(self.ch, 1);
        let (mut x0, mut y0, mut x1, mut y1) = (usize::MAX, usize::MAX, 0, 0);
        for y in 0..self.h {
            let row = &self.data[y * self.w..(y + 1) * self.w];
            if let Some(a) = row.iter().position(|&v| v != 0) {
                let b = row.iter().rposition(|&v| v != 0).unwrap();
                x0 = x0.min(a);
                x1 = x1.max(b + 1);
                y0 = y0.min(y);
                y1 = y + 1;
            }
        }
        (x0 != usize::MAX).then_some((x0, y0, x1, y1))
    }

    /// `point(lambda v: 255 if v >= t else 0)`.
    pub fn threshold(&mut self, t: u8) {
        for v in &mut self.data {
            *v = if *v >= t { 255 } else { 0 };
        }
    }

    /// RGB to L with Pillow's weights (Convert.c, `L24`).
    pub fn to_l(&self) -> Img {
        assert_eq!(self.ch, 3);
        let data = self
            .data
            .chunks_exact(3)
            .map(|p| {
                ((p[0] as u32 * 19595 + p[1] as u32 * 38470 + p[2] as u32 * 7471 + 0x8000) >> 16)
                    as u8
            })
            .collect();
        Img {
            w: self.w,
            h: self.h,
            ch: 1,
            data,
        }
    }

    /// L to RGB.
    pub fn to_rgb(&self) -> Img {
        assert_eq!(self.ch, 1);
        let data = self.data.iter().flat_map(|&v| [v, v, v]).collect();
        Img {
            w: self.w,
            h: self.h,
            ch: 3,
            data,
        }
    }
}

// ------------------------------------------------------------------ resize

#[derive(Clone, Copy)]
pub enum Filter {
    Box,
    Bilinear,
    Bicubic,
    Lanczos,
}

impl Filter {
    fn support(self) -> f64 {
        match self {
            Filter::Box => 0.5,
            Filter::Bilinear => 1.0,
            Filter::Bicubic => 2.0,
            Filter::Lanczos => 3.0,
        }
    }

    fn weight(self, x: f64) -> f64 {
        fn sinc(x: f64) -> f64 {
            if x == 0.0 {
                return 1.0;
            }
            let x = x * std::f64::consts::PI;
            x.sin() / x
        }
        match self {
            Filter::Box => f64::from(u8::from(x > -0.5 && x <= 0.5)),
            Filter::Bilinear => {
                let x = x.abs();
                if x < 1.0 { 1.0 - x } else { 0.0 }
            }
            Filter::Bicubic => {
                let a = -0.5;
                let x = x.abs();
                if x < 1.0 {
                    ((a + 2.0) * x - (a + 3.0)) * x * x + 1.0
                } else if x < 2.0 {
                    (((x - 5.0) * x + 8.0) * x - 4.0) * a
                } else {
                    0.0
                }
            }
            Filter::Lanczos => {
                if (-3.0..3.0).contains(&x) {
                    sinc(x) * sinc(x / 3.0)
                } else {
                    0.0
                }
            }
        }
    }
}

const PRECISION_BITS: u32 = 32 - 8 - 2;

/// The weights of each output pixel (Resample.c, `precompute_coeffs` and
/// `normalize_coeffs_8bpc`): for each, the first input pixel and the count,
/// and `ksize` fixed-point weights.
struct Coeffs {
    ksize: usize,
    bounds: Vec<(usize, usize)>,
    k: Vec<i32>,
}

fn coeffs(in_size: usize, out_size: usize, f: Filter) -> Coeffs {
    let (in0, in1) = (0f32, in_size as f32);
    let scale = (in1 - in0) as f64 / out_size as f64;
    let filterscale = scale.max(1.0);
    let support = f.support() * filterscale;
    let ksize = support.ceil() as usize * 2 + 1;
    let inv = 1.0 / filterscale;
    let mut bounds = Vec::with_capacity(out_size);
    let mut k = vec![0i32; out_size * ksize];
    let mut w = vec![0f64; ksize];
    for xx in 0..out_size {
        let center = in0 as f64 + (xx as f64 + 0.5) * scale;
        let xmin = ((center - support + 0.5) as i32).max(0);
        let xmax = ((center + support + 0.5) as i32).min(in_size as i32) - xmin;
        let n = xmax.max(0) as usize;
        let mut ww = 0.0;
        for (x, wx) in w[..n].iter_mut().enumerate() {
            // (x + xmin) is an int sum in C; it is exact in f64 too.
            *wx = f.weight(((x as i32 + xmin) as f64 - center + 0.5) * inv);
            ww += *wx;
        }
        for (x, &wx) in w[..n].iter().enumerate() {
            let v = if ww != 0.0 { wx / ww } else { wx };
            let s = (1i32 << PRECISION_BITS) as f64;
            k[xx * ksize + x] = if v < 0.0 {
                (-0.5 + v * s) as i32
            } else {
                (0.5 + v * s) as i32
            };
        }
        bounds.push((xmin as usize, n));
    }
    Coeffs { ksize, bounds, k }
}

fn clip8(ss: i32) -> u8 {
    (ss >> PRECISION_BITS).clamp(0, 255) as u8
}

fn resample_h(img: &Img, w: usize, rows: (usize, usize), c: &Coeffs) -> Img {
    let ch = img.ch;
    let mut out = Img::new(w, rows.1 - rows.0, ch);
    for yy in 0..out.h {
        let line = &img.data[(yy + rows.0) * img.w * ch..(yy + rows.0 + 1) * img.w * ch];
        for xx in 0..w {
            let (xmin, n) = c.bounds[xx];
            let k = &c.k[xx * c.ksize..xx * c.ksize + n];
            for b in 0..ch {
                let mut ss = 1i32 << (PRECISION_BITS - 1);
                for (x, &kx) in k.iter().enumerate() {
                    ss += line[(x + xmin) * ch + b] as i32 * kx;
                }
                out.data[(yy * w + xx) * ch + b] = clip8(ss);
            }
        }
    }
    out
}

fn resample_v(img: &Img, h: usize, c: &Coeffs) -> Img {
    let (w, ch) = (img.w, img.ch);
    let mut out = Img::new(w, h, ch);
    let mut ss = vec![0i32; w * ch];
    for yy in 0..h {
        let (ymin, n) = c.bounds[yy];
        let k = &c.k[yy * c.ksize..yy * c.ksize + n];
        ss.fill(1i32 << (PRECISION_BITS - 1));
        for (y, &ky) in k.iter().enumerate() {
            let line = &img.data[(y + ymin) * w * ch..(y + ymin + 1) * w * ch];
            for (s, &v) in ss.iter_mut().zip(line) {
                *s += v as i32 * ky;
            }
        }
        for (o, &s) in out.data[yy * w * ch..(yy + 1) * w * ch].iter_mut().zip(&ss) {
            *o = clip8(s);
        }
    }
    out
}

/// `Image.resize((w, h), filter)` for L and RGB (Resample.c,
/// `ImagingResampleInner`, with the same order of the two passes).
pub fn resize(img: &Img, w: usize, h: usize, f: Filter) -> Img {
    if (w, h) == (img.w, img.h) {
        return img.clone();
    }
    let need_h = w != img.w;
    let need_v = h != img.h;
    let (iw, ih) = (img.w as i64, img.h as i64);
    let h_first = !((ih - h as i64) > 0 && (ih - h as i64) > (iw - w as i64) * 2);
    let mut cv = coeffs(img.h, h, f);
    if h_first {
        let mut tmp = None;
        if need_h {
            let first = cv.bounds[0].0;
            let last = cv.bounds[h - 1].0 + cv.bounds[h - 1].1;
            for b in &mut cv.bounds {
                b.0 -= first;
            }
            tmp = Some(resample_h(img, w, (first, last), &coeffs(img.w, w, f)));
        }
        let src = tmp.as_ref().unwrap_or(img);
        if need_v {
            resample_v(src, h, &cv)
        } else {
            tmp.unwrap_or_else(|| img.clone())
        }
    } else {
        let tmp = resample_v(img, h, &cv);
        if need_h {
            resample_h(&tmp, w, (0, h), &coeffs(img.w, w, f))
        } else {
            tmp
        }
    }
}

// ------------------------------------------------------------------- blur

/// One line of Pillow's box blur (BoxBlur.c, `ImagingLineBoxBlur8`), with
/// the same unsigned wrap-around sums.
fn line_box_blur(out: &mut [u8], line: &[u8], radius: i32, ww: u32, fw: u32) {
    let n = line.len() as i32;
    let lastx = n - 1;
    let edge_a = (radius + 1).min(n);
    let edge_b = (n - radius - 1).max(0);
    let px = |i: i32| line[i as usize] as u32;
    let mut acc: u32 = px(0).wrapping_mul((radius + 1) as u32);
    for x in 0..edge_a - 1 {
        acc = acc.wrapping_add(px(x));
    }
    acc = acc.wrapping_add(px(lastx).wrapping_mul((radius - edge_a + 1) as u32));
    let mut step = |x: i32, sub: i32, add: i32, left: i32, right: i32| {
        acc = acc.wrapping_add((px(add) as i32 - px(sub) as i32) as u32);
        let bulk = acc
            .wrapping_mul(ww)
            .wrapping_add((px(left) + px(right)).wrapping_mul(fw));
        out[x as usize] = (bulk.wrapping_add(1 << 23) >> 24) as u8;
    };
    if edge_a <= edge_b {
        for x in 0..edge_a {
            step(x, 0, x + radius, 0, x + radius + 1);
        }
        for x in edge_a..edge_b {
            step(
                x,
                x - radius - 1,
                x + radius,
                x - radius - 1,
                x + radius + 1,
            );
        }
        for x in edge_b..=lastx {
            step(x, x - radius - 1, lastx, x - radius - 1, lastx);
        }
    } else {
        for x in 0..edge_b {
            step(x, 0, x + radius, 0, x + radius + 1);
        }
        for x in edge_b..edge_a {
            step(x, 0, lastx, 0, lastx);
        }
        for x in edge_a..=lastx {
            step(x, x - radius - 1, lastx, x - radius - 1, lastx);
        }
    }
}

/// `n` passes along each row, then `n` along each column
/// (BoxBlur.c, `ImagingBoxBlur`). One channel.
fn box_blur_passes(img: &mut Img, radius: f32, n: usize) {
    assert_eq!(img.ch, 1);
    if radius == 0.0 {
        return;
    }
    let r = radius as i32;
    let ww = (16_777_216f32 / (radius * 2.0 + 1.0)) as u32;
    let fw = (16_777_216u32.wrapping_sub(((r * 2 + 1) as u32).wrapping_mul(ww))) / 2;
    let (w, h) = (img.w, img.h);
    let mut tmp = vec![0u8; w.max(h)];
    for _ in 0..n {
        for y in 0..h {
            let row = &mut img.data[y * w..(y + 1) * w];
            line_box_blur(&mut tmp[..w], row, r, ww, fw);
            row.copy_from_slice(&tmp[..w]);
        }
    }
    let mut col = vec![0u8; h];
    for x in 0..w {
        for (y, c) in col.iter_mut().enumerate() {
            *c = img.data[y * w + x];
        }
        for _ in 0..n {
            line_box_blur(&mut tmp[..h], &col, r, ww, fw);
            col.copy_from_slice(&tmp[..h]);
        }
        for (y, &c) in col.iter().enumerate() {
            img.data[y * w + x] = c;
        }
    }
}

/// `ImageFilter.BoxBlur(radius)`.
pub fn box_blur(img: &mut Img, radius: f32) {
    box_blur_passes(img, radius, 1);
}

/// `ImageFilter.GaussianBlur(radius)`: three box blurs
/// (BoxBlur.c, `_gaussian_blur_radius`, in single precision as there).
pub fn gaussian_blur(img: &mut Img, radius: f32) {
    if radius == 0.0 {
        return;
    }
    let passes = 3;
    let sigma2: f32 = radius * radius / passes as f32;
    let big_l = (12.0f64 * sigma2 as f64 + 1.0).sqrt() as f32;
    let l = ((big_l as f64 - 1.0) / 2.0).floor() as f32;
    let mut a: f32 = (2.0 * l + 1.0) * (l * (l + 1.0) - 3.0 * sigma2);
    a /= 6.0 * (sigma2 - (l + 1.0) * (l + 1.0));
    box_blur_passes(img, l + a, passes);
}

/// `ImageFilter.MaxFilter(size)`: the largest value in a square of `size`
/// px, with the edge pixels repeated outside the picture. One channel.
pub fn max_filter(img: &mut Img, size: usize) {
    assert_eq!(img.ch, 1);
    let r = (size / 2) as i64;
    let (w, h) = (img.w as i64, img.h as i64);
    let mut tmp = vec![0u8; img.data.len()];
    for y in 0..h {
        for x in 0..w {
            let mut m = 0;
            for d in -r..=r {
                m = m.max(img.data[(y * w + (x + d).clamp(0, w - 1)) as usize]);
            }
            tmp[(y * w + x) as usize] = m;
        }
    }
    for y in 0..h {
        for x in 0..w {
            let mut m = 0;
            for d in -r..=r {
                m = m.max(tmp[((y + d).clamp(0, h - 1) * w + x) as usize]);
            }
            img.data[(y * w + x) as usize] = m;
        }
    }
}

// ---------------------------------------------------------------- polygon

/// Pillow's rounding of a float coordinate (Draw.c).
fn round_up(f: f32) -> i32 {
    if f >= 0.0 {
        (f + 0.5).floor() as i32
    } else {
        -((f.abs() + 0.5).floor() as i32)
    }
}

fn round_down(f: f32) -> i32 {
    if f >= 0.0 {
        (f - 0.5).ceil() as i32
    } else {
        -((f.abs() - 0.5).ceil() as i32)
    }
}

/// A point of `cut.json` as Pillow takes it (`_imaging.c`, ROUND_UP on a
/// double).
pub fn pil_coord(v: f64) -> i32 {
    if v >= 0.0 {
        (v + 0.5).floor() as i32
    } else {
        -((v.abs() + 0.5).floor() as i32)
    }
}

#[derive(Clone, Copy)]
struct Edge {
    xmin: i32,
    ymin: i32,
    xmax: i32,
    ymax: i32,
    x0: i32,
    y0: i32,
    dx: f32,
}

fn edge(x0: i32, y0: i32, x1: i32, y1: i32) -> Edge {
    Edge {
        xmin: x0.min(x1),
        xmax: x0.max(x1),
        ymin: y0.min(y1),
        ymax: y0.max(y1),
        x0,
        y0,
        dx: if y0 == y1 {
            0.0
        } else {
            (x1 - x0) as f32 / (y1 - y0) as f32
        },
    }
}

/// A window of a bigger picture: the pixels of `img` are the pixels
/// `[x0, x0 + w) × [y0, y0 + h)` of a picture of `full_w × full_h`.
pub struct Window<'a> {
    pub img: &'a mut Img,
    pub x0: i32,
    pub y0: i32,
    pub full_w: i32,
    pub full_h: i32,
}

impl Window<'_> {
    /// Draw.c, `hline8`: the clip is to the full picture, then only the
    /// pixels inside the window are written.
    fn hline(&mut self, mut x0: i32, y: i32, mut x1: i32, ink: u8) {
        if y < 0 || y >= self.full_h {
            return;
        }
        if x0 < 0 {
            x0 = 0;
        } else if x0 >= self.full_w {
            return;
        }
        if x1 < 0 {
            return;
        } else if x1 >= self.full_w {
            x1 = self.full_w - 1;
        }
        let (wx0, wy0) = (self.x0, self.y0);
        let (ww, wh) = (self.img.w as i32, self.img.h as i32);
        if y < wy0 || y >= wy0 + wh {
            return;
        }
        let a = x0.max(wx0);
        let b = x1.min(wx0 + ww - 1);
        if a <= b {
            let row = ((y - wy0) * ww) as usize;
            self.img.data[row + (a - wx0) as usize..=row + (b - wx0) as usize].fill(ink);
        }
    }
}

/// `ImageDraw.polygon(pts, fill=ink)` (Draw.c, `ImagingDrawPolygon` and
/// `polygon_generic`), in the full picture's pixels.
pub fn fill_polygon(win: &mut Window, xy: &[(i32, i32)], ink: u8) {
    let count = xy.len();
    if count == 0 {
        return;
    }
    let mut e: Vec<Edge> = Vec::with_capacity(count);
    let mut i = 0;
    while i < count - 1 {
        let (x0, y0) = xy[i];
        let (x1, y1) = xy[i + 1];
        if y0 == y1 && i != 0 && y0 == xy[i - 1].1 {
            // A horizontal line right after another one.
            let last = e.last_mut().unwrap();
            if x1 > x0 && x0 > xy[i - 1].0 {
                last.xmax = x1;
                i += 1;
                continue;
            } else if x1 < x0 && x0 < xy[i - 1].0 {
                last.xmin = x1;
                i += 1;
                continue;
            }
        }
        e.push(edge(x0, y0, x1, y1));
        i += 1;
    }
    if xy[i] != xy[0] {
        e.push(edge(xy[i].0, xy[i].1, xy[0].0, xy[0].1));
    }

    let mut ymin = win.full_h - 1;
    let mut ymax = 0;
    let mut table: Vec<Edge> = Vec::new();
    for ed in &e {
        ymin = ymin.min(ed.ymin);
        ymax = ymax.max(ed.ymax);
        if ed.ymin == ed.ymax {
            win.hline(ed.xmin, ed.ymin, ed.xmax, ink);
            continue;
        }
        table.push(*ed);
    }
    ymin = ymin.max(0);
    ymax = ymax.min(win.full_h);
    let at = |ed: &Edge, y: i32| (y - ed.y0) as f32 * ed.dx + ed.x0 as f32;
    let mut xx: Vec<f32> = Vec::with_capacity(table.len() * 2);
    let mut y = ymin;
    while y <= ymax {
        xx.clear();
        for i in 0..table.len() {
            let cur = table[i];
            if y < cur.ymin || y > cur.ymax {
                continue;
            }
            xx.push(at(&cur, y));
            if y == cur.ymax && y < ymax {
                // Needed to draw consistent polygons.
                let last = *xx.last().unwrap();
                xx.push(last);
            } else if (y == cur.ymin || y == cur.ymax) && cur.dx != 0.0 {
                // Connect discontiguous corners.
                for other in &table[..i] {
                    if (y != other.ymin && y != other.ymax) || other.dx == 0.0 {
                        continue;
                    }
                    let j = xx.len() - 1;
                    if xx[j].round() == at(other, y).round() {
                        let offset = if y == cur.ymax { -1 } else { 1 };
                        let adj = at(&cur, y + offset);
                        if y + offset >= other.ymin && y + offset <= other.ymax {
                            let adj_other = at(other, y + offset);
                            if xx[j] > adj + 1.0 && xx[j] > adj_other + 1.0 {
                                xx[j] = adj.max(adj_other).round() + 1.0;
                            } else if xx[j] < adj - 1.0 && xx[j] < adj_other - 1.0 {
                                xx[j] = adj.min(adj_other).round() - 1.0;
                            }
                            break;
                        }
                    }
                }
            }
        }
        xx.sort_by(|a, b| a.partial_cmp(b).unwrap());
        let mut i = 1;
        while i < xx.len() {
            win.hline(round_up(xx[i - 1]), y, round_down(xx[i]), ink);
            i += 2;
        }
        y += 1;
    }
}

// --------------------------------------------------------------- composite

/// `(a * b) / 255` as Pillow rounds it (`DIV255`).
fn div255(a: u32) -> u8 {
    let t = a + 128;
    (((t >> 8) + t) >> 8) as u8
}

/// `Image.composite(fg, bg, mask)` for one channel.
pub fn composite(fg: &Img, bg: &Img, mask: &Img) -> Img {
    let mut out = bg.clone();
    for ((o, &f), &m) in out.data.iter_mut().zip(&fg.data).zip(&mask.data) {
        *o = div255(*o as u32 * (255 - m as u32) + f as u32 * m as u32);
    }
    out
}

/// Pastes grey `g` with alpha `a` (both one channel) on an RGB picture at
/// `(x, y)`, with Pillow's blend.
pub fn paste_ga(dst: &mut Img, g: &Img, a: &Img, x: i64, y: i64) {
    for sy in 0..g.h as i64 {
        let dy = y + sy;
        if dy < 0 || dy >= dst.h as i64 {
            continue;
        }
        for sx in 0..g.w as i64 {
            let dx = x + sx;
            if dx < 0 || dx >= dst.w as i64 {
                continue;
            }
            let s = (sy * g.w as i64 + sx) as usize;
            let (v, m) = (g.data[s] as u32, a.data[s] as u32);
            let d = ((dy * dst.w as i64 + dx) * 3) as usize;
            for c in 0..3 {
                let o = dst.data[d + c] as u32;
                dst.data[d + c] = div255(o * (255 - m) + v * m);
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn full(img: &mut Img) -> Window<'_> {
        let (w, h) = (img.w as i32, img.h as i32);
        Window {
            img,
            x0: 0,
            y0: 0,
            full_w: w,
            full_h: h,
        }
    }

    #[test]
    fn square_polygon_fills_its_corners() {
        let mut img = Img::new(10, 10, 1);
        fill_polygon(&mut full(&mut img), &[(2, 2), (6, 2), (6, 5), (2, 5)], 255);
        assert_eq!(img.bbox(), Some((2, 2, 7, 6)));
        assert_eq!(img.data.iter().filter(|&&v| v == 255).count(), 20);
    }

    #[test]
    fn a_window_gets_the_same_pixels_as_the_full_picture() {
        let pts = [(3, 1), (17, 6), (9, 15), (1, 9)];
        let mut all = Img::new(20, 20, 1);
        fill_polygon(&mut full(&mut all), &pts, 200);
        let mut part = Img::new(8, 9, 1);
        fill_polygon(
            &mut Window {
                img: &mut part,
                x0: 5,
                y0: 4,
                full_w: 20,
                full_h: 20,
            },
            &pts,
            200,
        );
        assert_eq!(part.data, all.crop(5, 4, 13, 13).data);
    }

    #[test]
    fn box_blur_keeps_a_flat_picture() {
        let mut img = Img::filled(30, 20, 1, 77);
        box_blur(&mut img, 5.0);
        gaussian_blur(&mut img, 2.0);
        assert!(img.data.iter().all(|&v| v == 77));
    }

    #[test]
    fn resize_keeps_a_flat_picture() {
        let img = Img::filled(50, 40, 3, 123);
        for f in [Filter::Bilinear, Filter::Bicubic, Filter::Lanczos] {
            let r = resize(&img, 17, 61, f);
            assert!(r.data.iter().all(|&v| v == 123));
        }
    }
}
