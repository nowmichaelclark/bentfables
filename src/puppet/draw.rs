//! The picture: the still layers, the stage overlay (the highlight, the
//! limit lines, the key strip, the time bar) and `Session::draw`.

use super::*;

/// The window draws the members that never move once, into layers.
pub(super) enum Layer {
    /// Still members, drawn on a clear picture (or on the paper, when it
    /// is the first layer).
    Still(Pixmap),
    Moving(usize),
}

pub(super) fn layers(stage: &Stage, w: u32, h: u32) -> Vec<Layer> {
    let mut out: Vec<Layer> = Vec::new();
    for (mi, m) in stage.cast.iter().enumerate() {
        if !m.is_still() {
            out.push(Layer::Moving(mi));
            continue;
        }
        if !matches!(out.last(), Some(Layer::Still(_))) {
            let mut p = Pixmap::new(w, h).expect("non-zero size");
            if out.is_empty() {
                stage.fill_paper(&mut p);
            }
            out.push(Layer::Still(p));
        }
        if let Some(Layer::Still(p)) = out.last_mut() {
            stage.draw_member(mi, 0.0, p);
        }
    }
    out
}

/// Draws the stage at time `t` from the layers. Without grain.
pub(super) fn draw_layers(stage: &Stage, layers: &[Layer], t: f32, pix: &mut Pixmap) {
    for (i, layer) in layers.iter().enumerate() {
        match layer {
            Layer::Still(p) if i == 0 => pix.data_mut().copy_from_slice(p.data()),
            Layer::Still(p) => pix.draw_pixmap(
                0,
                0,
                p.as_ref(),
                &tiny_skia::PixmapPaint::default(),
                tiny_skia::Transform::identity(),
                None,
            ),
            Layer::Moving(mi) => {
                if i == 0 {
                    stage.fill_paper(pix);
                }
                stage.draw_member(*mi, t, pix);
            }
        }
    }
    if layers.is_empty() {
        stage.fill_paper(pix);
    }
}

/// The centre of the part in the mask (the mean of its pixels), or None
/// if the part has no pixels.
pub(super) fn centre(mask: &Pixmap) -> Option<(f32, f32)> {
    let w = mask.width();
    let (mut sx, mut sy, mut n) = (0.0f64, 0.0f64, 0.0f64);
    for (i, p) in mask.pixels().iter().enumerate() {
        let a = p.alpha() as f64;
        if a > 0.0 {
            sx += a * (i as u32 % w) as f64;
            sy += a * (i as u32 / w) as f64;
            n += a;
        }
    }
    (n > 0.0).then(|| ((sx / n) as f32, (sy / n) as f32))
}

/// Two yellow lines from the pin: where the part points at the lowest and
/// the highest turn of the limit, with a dot at the end to drag. Solid
/// lines: locked. Broken: unlocked.
pub(super) fn limit_lines(buf: &mut [u32], w: u32, h: u32, e: &Edges, locked: bool) {
    let mut put = |x: i32, y: i32| {
        if x >= 0 && y >= 0 && x < w as i32 && y < h as i32 {
            buf[(y as u32 * w + x as u32) as usize] = LIMIT;
        }
    };
    for edge in [e.lo, e.hi] {
        let a = e.angle(edge);
        let steps = e.len as i32;
        for s in EDGE_GAP as i32..steps {
            if !locked && (s / 6) % 2 == 1 {
                continue;
            }
            let x = e.pin.0 + a.cos() * s as f32;
            let y = e.pin.1 + a.sin() * s as f32;
            for (ox, oy) in [(0, 0), (1, 0), (0, 1), (1, 1)] {
                put(x as i32 + ox, y as i32 + oy);
            }
        }
        let (x, y) = (e.pin.0 + a.cos() * e.len, e.pin.1 + a.sin() * e.len);
        for oy in -4..=4 {
            for ox in -4..=4 {
                if ox * ox + oy * oy <= 16 {
                    put(x as i32 + ox, y as i32 + oy);
                }
            }
        }
    }
}

/// The pixmap to the window's 0RGB buffer. The paper is opaque, so the
/// premultiplied colours are the colours.
pub(super) fn to_buffer(pix: &Pixmap, buf: &mut [u32]) {
    for (o, p) in buf.iter_mut().zip(pix.pixels()) {
        *o = (p.red() as u32) << 16 | (p.green() as u32) << 8 | p.blue() as u32;
    }
}

pub(super) const RED: u32 = 0xE0_2020;

/// A red ring on the pin of the joint. A filled dot while recording.
pub(super) fn mark(buf: &mut [u32], w: u32, h: u32, x: f32, y: f32, filled: bool) {
    let r = 7.0f32;
    for dy in -9..=9 {
        for dx in -9..=9 {
            let (px, py) = (x as i32 + dx, y as i32 + dy);
            if px < 0 || py < 0 || px >= w as i32 || py >= h as i32 {
                continue;
            }
            let dist = ((dx * dx + dy * dy) as f32).sqrt();
            if (filled && dist <= r) || (dist - r).abs() < 1.2 {
                buf[(py as u32 * w + px as u32) as usize] = RED;
            }
        }
    }
}

pub(super) const OUTLINE: u32 = 0xFF_6A50;
/// The colour of the limit lines: yellow, so that it shows on the red light.
pub(super) const LIMIT: u32 = 0xFF_D400;

/// Lights the picked part: a soft tint inside it and a thin line on its
/// edge. `mask` holds only that part, on a clear picture. The window only:
/// the video does not change.
pub(super) fn highlight(buf: &mut [u32], w: u32, h: u32, mask: &Pixmap) {
    let a: Vec<u8> = mask.pixels().iter().map(|p| p.alpha()).collect();
    let inside = |x: i32, y: i32| {
        x >= 0
            && y >= 0
            && x < w as i32
            && y < h as i32
            && a[(y as u32 * w + x as u32) as usize] >= 128
    };
    for y in 0..h as i32 {
        for x in 0..w as i32 {
            let i = (y as u32 * w + x as u32) as usize;
            if a[i] == 0 {
                continue;
            }
            if inside(x, y)
                && !(inside(x - 1, y) && inside(x + 1, y) && inside(x, y - 1) && inside(x, y + 1))
            {
                buf[i] = OUTLINE;
                continue;
            }
            let k = TINT * a[i] as f32 / 255.0;
            let p = buf[i];
            let ch = |shift: u32, c: f32| {
                let v = ((p >> shift) & 0xFF) as f32;
                ((v + (c - v) * k).round() as u32) << shift
            };
            buf[i] = ch(16, TINT_RGB[0]) | ch(8, TINT_RGB[1]) | ch(0, TINT_RGB[2]);
        }
    }
}

/// The height of the key strip, in pixels.
pub(super) const STRIP: u32 = 14;

/// A dark strip above the time bar with a mark for each turn key of the
/// picked part. Pose keys are tall marks, keys of takes are short. The
/// key at the drawing on the screen is white.
pub(super) fn key_strip(
    buf: &mut [u32],
    w: u32,
    h: u32,
    keys: &[(f32, bool)],
    length: f32,
    fps: f32,
    d: u32,
) {
    let bottom = h.saturating_sub(4);
    let top = bottom.saturating_sub(STRIP);
    for y in top..bottom {
        for x in 0..w {
            let p = &mut buf[(y * w + x) as usize];
            *p = (*p >> 1) & 0x7F_7F7F;
        }
    }
    for &(kt, pose) in keys {
        let x = ((kt / length).clamp(0.0, 1.0) * (w - 1) as f32) as u32;
        let colour = if (kt * fps).round() as u32 == d {
            0xFF_FFFF
        } else {
            RED
        };
        let (y0, width) = if pose {
            (top + 1, 3)
        } else {
            (top + STRIP / 2, 1)
        };
        for y in y0..bottom.saturating_sub(1) {
            for xx in x.saturating_sub(width / 2)..(x + width / 2 + 1).min(w) {
                buf[(y * w + xx) as usize] = colour;
            }
        }
    }
}

/// A thin bar on the bottom edge: how far the scene has played.
pub(super) fn time_bar(buf: &mut [u32], w: u32, h: u32, p: f32) {
    let end = (p.clamp(0.0, 1.0) * w as f32) as u32;
    for y in h.saturating_sub(4)..h {
        for x in 0..end {
            buf[(y * w + x) as usize] = RED;
        }
    }
}

impl Session {
    /// Draws drawing `d` into `buf`, only if the picture changes.
    pub(super) fn draw(&mut self, d: u32) -> bool {
        let state = (
            d,
            self.stage.live,
            self.ji,
            self.keys_version,
            self.light,
            self.tools,
            self.channel,
            self.whole,
        );
        if self.drawn == Some(state) {
            return false;
        }
        let (w, h, t) = (self.w, self.h, self.t);
        draw_layers(&self.stage, &self.layers, t, &mut self.pix);
        self.grain.apply(&mut self.pix);
        to_buffer(&self.pix, &mut self.buf);
        self.edges = None;
        if self.place && !self.camera_on || self.cam_light {
            self.light_member(t);
        }
        if let Some(j) = self
            .joints
            .get(self.ji)
            .filter(|_| self.tools && !self.place && !self.camera_on)
        {
            let (px, py) = if self.whole {
                self.stage.origin_at(j.member, t, w)
            } else {
                self.stage.pin_at(j.member, j.part, t, w)
            };
            // Limit lines only for the turn of a part (B-025).
            let turning = self.channel == Channel::Turn && !self.whole;
            let limit = self.limits[self.ji].filter(|_| turning);
            if self.light || limit.is_some() {
                self.mask.fill(tiny_skia::Color::TRANSPARENT);
                let drawn = if self.whole {
                    self.stage.draw_member(j.member, t, &mut self.mask);
                    true
                } else {
                    self.stage.draw_part(j.member, j.part, t, &mut self.mask)
                };
                if drawn {
                    if self.light {
                        highlight(&mut self.buf, w, h, &self.mask);
                    }
                    if let (Some(l), Some(c)) = (limit, centre(&self.mask)) {
                        let sign = if self.stage.is_mirrored(j.member, j.part, t) {
                            -1.0
                        } else {
                            1.0
                        };
                        let e = Edges::new((px, py), c, self.cur, l, sign);
                        limit_lines(&mut self.buf, w, h, &e, l.locked);
                        self.edges = Some(e);
                    }
                }
            }
            mark(&mut self.buf, w, h, px, py, self.take.is_some());
            if self.strip {
                let part = (!self.whole).then_some(j.name.as_str());
                let keys = channel_keys(&self.doc.keys_json(), &j.who, part, self.channel);
                key_strip(&mut self.buf, w, h, &keys, self.stage.length, self.fps, d);
            }
        }
        self.draw_opening();
        time_bar(&mut self.buf, w, h, t / self.stage.length);
        self.drawn = Some(state);
        true
    }
}
