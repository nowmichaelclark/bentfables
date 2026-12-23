//! A scene with its rigs and pictures loaded, ready to draw.

use crate::anim::{Channel, Channels};
use crate::camera::Camera;
use crate::format::{self, Key, Pair, Scene, Shape};
use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use tiny_skia::{
    FillRule, FilterQuality, Paint, PathBuilder, Pixmap, PixmapPaint, Rect, Transform,
};

/// A part's picture: the grey PNG at full size, then halves of it. Each
/// level is half the size of the one before, so a part drawn small does
/// not shimmer.
pub struct Picture {
    /// Cast members with the same picture file share these levels (Arc),
    /// so a picture is in RAM one time.
    levels: Vec<Arc<Pixmap>>,
    /// The number of big levels that `keep_small_levels` dropped.
    dropped: usize,
}

impl Picture {
    /// The level to draw with transform `tr` (counted from full size).
    fn level_for(&self, tr: Transform) -> usize {
        // How much the picture shrinks on the screen.
        let det = (tr.sx * tr.sy - tr.kx * tr.ky).abs();
        let mut s = det.sqrt();
        let mut level = 0;
        while s < 0.5 && level + 1 < self.levels.len() + self.dropped {
            s *= 2.0;
            level += 1;
        }
        level
    }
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
    pub name: String,
    /// The rig, as the scene names it. A new rig loads the member anew.
    pub rig: String,
    pub at: [f32; 2],
    pub turn: f32,
    pub scale: [f32; 2],
    pub z: i32,
    /// Parents come before their children.
    pub parts: Vec<StagePart>,
    /// The parts in draw order.
    pub draw_order: Vec<usize>,
    pub ch: Channels,
    /// The point that stands on `at` (B-042).
    pub pin: [f32; 2],
    pub depth: f32,
    /// The camera of the scene (B-042).
    pub cam: Arc<Camera>,
    /// The member and the part that it sits on (B-048).
    pub on: Option<(String, String)>,
    pub inside: Option<format::Inside>,
    /// It repeats to both sides and runs past, in stage pixels a second (B-051).
    pub run: Option<f32>,
}

pub struct Stage {
    pub length: f32,
    pub drawn_fps: u32,
    pub seed: u64,
    pub paper_grey: f32,
    pub grain: f32,
    /// The music of the scene, if it has one (B-002).
    pub music: Option<crate::music::Music>,
    pub camera: Arc<Camera>,
    /// In draw order.
    pub cast: Vec<StageMember>,
    /// The puppet window's live value. It replaces one channel of one
    /// part (or of a whole member) while Mikey moves it.
    pub live: Option<Live>,
    /// Free poses (B-036, D22): with auto-key off, each part that Mikey
    /// moved keeps its pose here, also while the scene plays. They are
    /// never keyed or saved. `live` goes on top of them.
    pub free: Vec<Live>,
    /// The filter for pictures: bicubic for the video, bilinear for the
    /// puppet window, which must be fast.
    pub quality: FilterQuality,
    /// The part of the stage that a picture shows (the app's zoom, D30).
    /// The video always shows all of it.
    pub view: Zoom,
}

/// A zoom of the stage: `zoom` 1 shows all of it; `at` is the top left
/// of the part that shows, from 0 to 1 of the stage's width and height.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Zoom {
    pub zoom: f32,
    pub at: [f32; 2],
}

impl Default for Zoom {
    fn default() -> Self {
        Zoom {
            zoom: 1.0,
            at: [0.0, 0.0],
        }
    }
}

/// A live value of the puppet window (B-025): the member, the part (none:
/// the whole member), the channel and the value (a turn is `[turn, 0]`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Live {
    pub member: usize,
    pub part: Option<usize>,
    pub channel: Channel,
    pub v: [f32; 2],
}

#[cfg(test)]
impl Live {
    pub fn turn(member: usize, part: usize, v: f32) -> Live {
        Live {
            member,
            part: Some(part),
            channel: Channel::Turn,
            v: [v, 0.0],
        }
    }
}

impl Stage {
    pub fn load(scene_path: &Path) -> Result<Stage, String> {
        let scene: Scene = format::load_scene(scene_path)?;
        let mut cast = Vec::new();
        let mut names: HashMap<String, usize> = HashMap::new();
        let mut pictures = Pictures::new();
        let camera = Arc::new(Camera::new(&scene.camera));
        for m in &scene.cast {
            if names.insert(m.name.clone(), cast.len()).is_some() {
                return Err(format!("cast member {:?} is in the cast twice", m.name));
            }
            let rig_path = format::beside(scene_path, &m.rig);
            let mut sm = load_member(m, &rig_path, &mut pictures)?;
            sm.cam = camera.clone();
            cast.push(sm);
        }
        // A stable sort: same z, the order of the file.
        cast.sort_by_key(|m| m.z);
        let mut stage = Stage {
            length: scene.length,
            drawn_fps: scene.drawn_fps,
            seed: scene.seed,
            paper_grey: scene.paper.grey,
            grain: scene.paper.grain,
            music: scene.music.clone(),
            camera,
            cast,
            live: None,
            free: Vec::new(),
            quality: FilterQuality::Bicubic,
            view: Zoom::default(),
        };
        stage.set_keys(&scene.keys)?;
        stage.check_together()?;
        Ok(stage)
    }

    /// An error if a member sits on, or shows through, something that is
    /// not there, or if members sit on each other in a circle (B-048).
    pub fn check_together(&self) -> Result<(), String> {
        for m in &self.cast {
            if let Some(of) = m.inside.as_ref().and_then(|i| i.of.as_ref())
                && (self.member(of).is_none() || *of == m.name)
            {
                return Err(format!("{}: no cast member {of:?} for its opening", m.name));
            }
            let mut at = m;
            let mut steps = 0;
            while let Some((who, part)) = &at.on {
                let host = self.member(who).map(|i| &self.cast[i]);
                let Some(host) = host.filter(|h| h.part(part).is_some()) else {
                    return Err(format!(
                        "{}: it is on {who}/{part}, which is not there",
                        at.name
                    ));
                };
                at = host;
                steps += 1;
                if steps > self.cast.len() {
                    return Err(format!("{}: figures sit on each other in a circle", m.name));
                }
            }
        }
        Ok(())
    }

    /// What is outside of the figure's own place: the camera, or the part
    /// that the member sits on. The flag is false if that part is hidden.
    fn outside(&self, mi: usize, t: f32, view: Transform) -> (Transform, bool) {
        let m = &self.cast[mi];
        let host =
            m.on.as_ref()
                .and_then(|(who, part)| Some((self.member(who)?, part)))
                .and_then(|(h, part)| Some((h, self.cast[h].part(part)?)));
        match host {
            Some((h, p)) => {
                let (world, visible) = self.pose(h, t, view);
                (world[p], visible[p])
            }
            None => (m.through_camera(t, view), true),
        }
    }

    /// The transform of each part of a member at time `t`, and whether it
    /// shows.
    fn pose(&self, mi: usize, t: f32, view: Transform) -> (Vec<Transform>, Vec<bool>) {
        let (outside, shows) = self.outside(mi, t, view);
        let (world, mut visible) = pose_member(&self.cast[mi], t, outside, &self.live_for(mi));
        if !shows {
            visible.fill(false);
        }
        (world, visible)
    }

    /// Takes the figure's own pixels to the picture.
    fn figure_to(&self, mi: usize, t: f32, view: Transform) -> Transform {
        let (outside, _) = self.outside(mi, t, view);
        member_base(&self.cast[mi], t, outside, &self.live_for(mi))
    }

    /// The opening of a member as a mask of a picture `w` by `h`.
    fn opening(&self, mi: usize, t: f32, w: u32, h: u32) -> Option<Opening> {
        let i = self.cast[mi].inside.as_ref()?;
        let view = self.view_of(w);
        let to = match i.of.as_ref().and_then(|w| self.member(w)) {
            Some(d) => self.figure_to(d, t, view),
            None => self.outside(mi, t, view).0,
        };
        let mut mask = tiny_skia::Mask::new(w, h)?;
        let mut area = None;
        if let Some(path) = shape_path(&Shape::Polygon {
            points: i.points.clone(),
        }) {
            area = pixels_of(path.bounds(), to, w, h);
            if area.is_some() {
                mask.fill_path(&path, FillRule::Winding, true, to);
            }
        }
        Some(Opening { mask, area })
    }

    /// The box around member `mi` in the frame at time `t`, also when it
    /// sits on another one. None if no part shows.
    pub fn bounds(&self, mi: usize, t: f32) -> Option<[f32; 4]> {
        let (world, visible) = self.pose(mi, t, Transform::identity());
        let mut b = box_of(&self.cast[mi], &world, &visible)?;
        if self.cast[mi].run.is_some() {
            // Its copies fill the frame from side to side.
            (b[0], b[2]) = (0.0, format::STAGE_W);
        }
        Some(b)
    }

    /// The box around part `pi` and its children in the frame.
    pub fn part_bounds(&self, mi: usize, pi: usize, t: f32) -> Option<[f32; 4]> {
        let (world, mut visible) = self.pose(mi, t, Transform::identity());
        for (v, keep) in visible.iter_mut().zip(self.cast[mi].branch(pi)) {
            *v &= keep;
        }
        box_of(&self.cast[mi], &world, &visible)
    }

    /// Takes the space that the `at` of member `mi` is in to the frame:
    /// the stage through the camera, or the part that it sits on.
    pub fn space_of(&self, mi: usize, t: f32) -> Transform {
        self.outside(mi, t, Transform::identity()).0
    }

    /// Takes the pixels of the whole figure to the frame.
    pub fn figure_space(&self, mi: usize, t: f32) -> Transform {
        self.figure_to(mi, t, Transform::identity())
    }

    /// Takes the pixels of part `pi` to the frame.
    pub fn part_space(&self, mi: usize, pi: usize, t: f32) -> Transform {
        self.pose(mi, t, Transform::identity()).0[pi]
    }

    /// Replaces all the keys. The pictures stay loaded.
    pub fn set_keys(&mut self, keys: &[Key]) -> Result<(), String> {
        for m in &mut self.cast {
            m.ch = Channels::default();
            for p in &mut m.parts {
                p.ch = Channels::default();
            }
        }
        for k in keys {
            let mi = self
                .member(&k.who)
                .ok_or_else(|| format!("a key at t={} names {:?}, not in the cast", k.t, k.who))?;
            if k.fade.is_some() && k.part.is_some() {
                return Err(format!(
                    "a key at t={} fades a part of {:?}: only a whole figure can fade",
                    k.t, k.who
                ));
            }
            let member = &mut self.cast[mi];
            match &k.part {
                None => member.ch.add(k),
                Some(p) => {
                    let pi = member.part(p).ok_or_else(|| {
                        format!(
                            "a key at t={} names part {:?} of {:?}, not in its rig",
                            k.t, p, k.who
                        )
                    })?;
                    member.parts[pi].ch.add(k);
                }
            }
        }
        for m in &mut self.cast {
            m.ch.finish();
            for p in &mut m.parts {
                p.ch.finish();
            }
        }
        Ok(())
    }

    /// Puts a new camera in the scene, for each member (B-042).
    pub fn set_camera(&mut self, camera: Camera) {
        self.camera = Arc::new(camera);
        for m in &mut self.cast {
            m.cam = self.camera.clone();
        }
    }

    /// The index of a cast member in `cast`.
    pub fn member(&self, name: &str) -> Option<usize> {
        self.cast.iter().position(|m| m.name == name)
    }

    /// Drops the picture levels that are bigger than a picture of width
    /// `out_w` needs at time 0, so that a small window uses less RAM. One
    /// bigger level stays, for keys that scale a part up.
    pub fn keep_small_levels(&mut self, out_w: u32) {
        for m in &mut self.cast {
            m.keep_small_levels(out_w);
        }
    }

    /// Loads one cast member of the scene at `scene_path` (the app adds
    /// a puppet with it, B-019). Its keys come from `set_keys`, and its
    /// `cam` from the stage.
    pub fn load_member(scene_path: &Path, m: &format::Member) -> Result<StageMember, String> {
        load_member(m, &format::beside(scene_path, &m.rig), &mut Pictures::new())
    }

    /// Loads some members. Members with the same rig share its pictures.
    pub fn load_members(
        scene_path: &Path,
        members: &[&format::Member],
    ) -> Result<Vec<StageMember>, String> {
        let mut pictures = Pictures::new();
        members
            .iter()
            .map(|m| load_member(m, &format::beside(scene_path, &m.rig), &mut pictures))
            .collect()
    }

    /// Where the pin of a part is in a picture of width `out_w` at time `t`.
    pub fn pin_at(&self, member: usize, part: usize, t: f32, out_w: u32) -> (f32, f32) {
        let m = &self.cast[member];
        let (world, _) = self.pose(member, t, self.view_of(out_w));
        let pin = m.parts[part].pin;
        let mut pt = [tiny_skia::Point::from_xy(pin[0], pin[1])];
        world[part].map_points(&mut pt);
        (pt[0].x, pt[0].y)
    }

    /// True if the part shows mirrored at time `t` (a negative scale).
    /// Then a positive turn goes counterclockwise on the screen.
    pub fn is_mirrored(&self, member: usize, part: usize, t: f32) -> bool {
        let (world, _) = self.pose(member, t, self.view_of(1000));
        let w = world[part];
        w.sx * w.sy - w.kx * w.ky < 0.0
    }

    fn live_for(&self, member: usize) -> Vec<Live> {
        self.free
            .iter()
            .chain(&self.live)
            .filter(|l| l.member == member)
            .copied()
            .collect()
    }

    /// The value of one channel of a part (or of the whole member) at
    /// time `t`, from the keys only.
    pub fn keyed(&self, member: usize, part: Option<usize>, ch: Channel, t: f32) -> [f32; 2] {
        let m = &self.cast[member];
        match part {
            Some(pi) => m.parts[pi].ch.value(ch, t),
            None => m.ch.value(ch, t),
        }
    }

    /// The frame that a `move` of the part (or of the whole member) is
    /// in, in a picture of width `out_w`: the parent's picture, the
    /// figure's space for a part without a parent, the stage for a whole
    /// member (B-025).
    pub fn move_frame(&self, member: usize, part: Option<usize>, t: f32, out_w: u32) -> Transform {
        let m = &self.cast[member];
        let view = self.view_of(out_w);
        let Some(pi) = part else {
            return self.outside(member, t, view).0;
        };
        match m.parts[pi].parent {
            Some(pp) => self.pose(member, t, view).0[pp],
            None => self.figure_to(member, t, view),
        }
    }

    /// Where the pin of the figure is, in a picture of width `out_w`.
    pub fn origin_at(&self, member: usize, t: f32, out_w: u32) -> (f32, f32) {
        let m = &self.cast[member];
        let b = self.figure_to(member, t, self.view_of(out_w));
        let mut p = [tiny_skia::Point::from_xy(m.pin[0], m.pin[1])];
        b.map_points(&mut p);
        (p[0].x, p[0].y)
    }

    /// Takes stage pixels to the pixels of a picture `out_w` wide, through
    /// the zoom.
    pub fn view_of(&self, out_w: u32) -> Transform {
        let s = out_w as f32 / format::STAGE_W * self.view.zoom;
        let (w, h) = (out_w as f32, out_w as f32 * 3.0 / 4.0);
        let z = self.view.zoom;
        Transform::from_row(
            s,
            0.0,
            0.0,
            s,
            -self.view.at[0] * w * z,
            -self.view.at[1] * h * z,
        )
    }

    /// Picture pixels for each stage pixel, in a picture `out_w` wide.
    pub fn picture_per_stage(&self, out_w: u32) -> f32 {
        out_w as f32 / format::STAGE_W * self.view.zoom
    }

    /// The same for member `member` at time `t`, through the camera.
    pub fn picture_per_stage_of(&self, member: usize, t: f32, out_w: u32) -> f32 {
        let m = &self.cast[member];
        self.picture_per_stage(out_w) * m.cam.scale(t, m.depth)
    }

    /// The number of video frames.
    pub fn frames(&self) -> u32 {
        (self.length * format::VIDEO_FPS as f32).round() as u32
    }

    /// Draws the stage at time `t` into `pix`, which can be any size with
    /// the 4:3 shape of the stage. The paper grain is added later.
    pub fn draw(&self, t: f32, pix: &mut Pixmap) {
        self.fill_paper(pix);
        for mi in 0..self.cast.len() {
            self.draw_member(mi, t, pix);
        }
    }

    /// Fills `pix` with the paper, without grain.
    pub fn fill_paper(&self, pix: &mut Pixmap) {
        let g = grey_byte(self.paper_grey);
        pix.fill(tiny_skia::Color::from_rgba8(g, g, g, 255));
    }

    /// Draws only one part of a member at time `t` on top of `pix`. The
    /// puppet window uses it on a clear picture to light the picked part.
    /// Returns false if the part does not show at `t`.
    pub fn draw_part(&self, mi: usize, pi: usize, t: f32, pix: &mut Pixmap) -> bool {
        let m = &self.cast[mi];
        let (world, visible) = self.pose(mi, t, self.view_of(pix.width()));
        if visible[pi] {
            let mask = self.opening(mi, t, pix.width(), pix.height());
            draw_look(
                &m.parts[pi].look,
                world[pi],
                self.quality,
                mask.as_ref(),
                pix,
            );
        }
        visible[pi]
    }

    /// How much of a member shows at time `t`, 0 to 1 (B-057). A member
    /// that sits on another one fades with it.
    pub fn fade_of(&self, mi: usize, t: f32) -> f32 {
        let mut at = &self.cast[mi];
        let mut fade = at.ch.fade_at(t);
        // `check_together` lets no circle through. The count is for safety.
        for _ in 0..self.cast.len() {
            let host = at.on.as_ref().and_then(|(who, _)| self.member(who));
            let Some(h) = host else { break };
            at = &self.cast[h];
            fade *= at.ch.fade_at(t);
        }
        fade
    }

    /// Draws one cast member at time `t` on top of `pix`.
    pub fn draw_member(&self, mi: usize, t: f32, pix: &mut Pixmap) {
        let fade = self.fade_of(mi, t);
        if fade <= 0.0 {
            return;
        }
        let m = &self.cast[mi];
        // One part lies on nothing of its own, so it can go straight on
        // the picture. More parts first make one whole figure, so that
        // they do not show through each other.
        if fade >= 1.0 || (m.parts.len() == 1 && m.run.is_none()) {
            self.draw_whole(mi, t, fade, pix);
            return;
        }
        let Some(mut sheet) = Pixmap::new(pix.width(), pix.height()) else {
            return;
        };
        self.draw_whole(mi, t, 1.0, &mut sheet);
        // Only the part of the sheet that the figure covers.
        let (w, h) = (pix.width(), pix.height());
        let area = if m.run.is_some() {
            Rect::from_xywh(0.0, 0.0, w as f32, h as f32)
        } else {
            let (world, visible) = self.pose(mi, t, self.view_of(w));
            box_of(m, &world, &visible)
                .and_then(|b| Rect::from_ltrb(b[0], b[1], b[2], b[3]))
                .and_then(|b| pixels_of(b, Transform::identity(), w, h))
        };
        if let Some(area) = area {
            let paint = picture_paint(
                sheet.as_ref(),
                FilterQuality::Nearest,
                fade,
                Transform::identity(),
            );
            pix.fill_rect(area, &paint, Transform::identity(), None);
        }
    }

    /// Draws each part of a member that shows, with the same `opacity`.
    fn draw_whole(&self, mi: usize, t: f32, opacity: f32, pix: &mut Pixmap) {
        let m = &self.cast[mi];
        let view = self.view_of(pix.width());
        let mask = self.opening(mi, t, pix.width(), pix.height());
        let size = [pix.width() as f32, pix.height() as f32];
        let mut one = |world: &[Transform], visible: &[bool]| {
            for &i in &m.draw_order {
                if visible[i] {
                    let look = &m.parts[i].look;
                    draw_faint(look, world[i], self.quality, mask.as_ref(), opacity, pix);
                }
            }
        };
        if m.run.is_none() {
            let (world, visible) = self.pose(mi, t, view);
            one(&world, &visible);
            return;
        }
        let (outside, shows) = self.outside(mi, t, view);
        let live = self.live_for(mi);
        for copy in copies(m, t, outside, &live, size) {
            let (world, visible) = pose_member(m, t, copy, &live);
            if shows {
                one(&world, &visible);
            }
        }
    }

    /// Draws part `pi` of member `mi` and its children at time `t` on top
    /// of `pix`. `view` takes stage pixels to picture pixels. The joint
    /// view of the app uses it (B-024).
    pub fn draw_branch(&self, mi: usize, pi: usize, t: f32, view: Transform, pix: &mut Pixmap) {
        let m = &self.cast[mi];
        let (world, visible) = self.pose(mi, t, view);
        let keep = m.branch(pi);
        for &i in &m.draw_order {
            if visible[i] && keep[i] {
                draw_look(&m.parts[i].look, world[i], self.quality, None, pix);
            }
        }
    }

    /// The part of the branch of part `pi` (the part and its children)
    /// that shows at the stage point `at` at time `t`: the top one, where
    /// its picture is not clear. The joint view picks it on a click
    /// (B-037).
    pub fn branch_part_at(&self, mi: usize, pi: usize, t: f32, at: [f32; 2]) -> Option<usize> {
        let m = &self.cast[mi];
        let (world, visible) = self.pose(mi, t, Transform::identity());
        let keep = m.branch(pi);
        m.draw_order.iter().rev().copied().find(|&i| {
            let Some(inv) = world[i].invert() else {
                return false;
            };
            if !visible[i] || !keep[i] {
                return false;
            }
            let mut p = [tiny_skia::Point::from_xy(at[0], at[1])];
            inv.map_points(&mut p);
            let (x, y) = (p[0].x, p[0].y);
            match &m.parts[i].look {
                Look::Shape(path, _) => {
                    let r = path.bounds();
                    x >= r.left() && x <= r.right() && y >= r.top() && y <= r.bottom()
                }
                Look::Picture(pic) => {
                    let f = (1u32 << pic.dropped) as f32;
                    let l = &pic.levels[0];
                    let (px, py) = ((x / f).floor(), (y / f).floor());
                    px >= 0.0
                        && py >= 0.0
                        && l.pixel(px as u32, py as u32)
                            .is_some_and(|c| c.alpha() > 32)
                }
            }
        })
    }

    /// The pin of part `pi`, and how far the corners of the part and its
    /// children reach from the pin, at time `t`, in stage pixels. The
    /// reach does not change when the part turns. Also the centre of the
    /// part, to find the direction that it points in.
    pub fn branch_reach(&self, mi: usize, pi: usize, t: f32) -> ([f32; 2], f32, [f32; 2]) {
        let m = &self.cast[mi];
        let (world, visible) = self.pose(mi, t, Transform::identity());
        let map = |i: usize, x: f32, y: f32| {
            let mut p = [tiny_skia::Point::from_xy(x, y)];
            world[i].map_points(&mut p);
            [p[0].x, p[0].y]
        };
        let pin = map(pi, m.parts[pi].pin[0], m.parts[pi].pin[1]);
        let mut centre = pin;
        let mut reach: f32 = 1.0;
        let keep = m.branch(pi);
        for (i, p) in m.parts.iter().enumerate() {
            if !keep[i] || !visible[i] {
                continue;
            }
            let Some(r) = look_rect(&p.look) else {
                continue;
            };
            if i == pi {
                centre = map(
                    i,
                    (r.left() + r.right()) / 2.0,
                    (r.top() + r.bottom()) / 2.0,
                );
            }
            for (x, y) in [
                (r.left(), r.top()),
                (r.right(), r.top()),
                (r.left(), r.bottom()),
                (r.right(), r.bottom()),
            ] {
                let c = map(i, x, y);
                reach = reach.max(((c[0] - pin[0]).powi(2) + (c[1] - pin[1]).powi(2)).sqrt());
            }
        }
        (pin, reach, centre)
    }
}

/// The box of a look in its own pixels.
fn look_rect(look: &Look) -> Option<Rect> {
    match look {
        Look::Shape(path, _) => Some(path.bounds()),
        Look::Picture(pic) => {
            let f = (1u32 << pic.dropped) as f32;
            let l = &pic.levels[0];
            Rect::from_xywh(0.0, 0.0, l.width() as f32 * f, l.height() as f32 * f)
        }
    }
}

impl StageMember {
    /// Draws the member alone, with no keys and no camera, in the middle
    /// of `pix`, as large as it fits. For a small picture of a rig.
    pub fn draw_fitted(&self, pix: &mut Pixmap) {
        let Some(b) = self.bounds(0.0) else { return };
        let (w, h) = (pix.width() as f32, pix.height() as f32);
        let k = (w / (b[2] - b[0]).max(1.0)).min(h / (b[3] - b[1]).max(1.0));
        let view = Transform::from_translate(w / 2.0, h / 2.0)
            .pre_scale(k, k)
            .pre_translate(-(b[0] + b[2]) / 2.0, -(b[1] + b[3]) / 2.0);
        let (world, visible) = pose_member(self, 0.0, self.through_camera(0.0, view), &[]);
        for &i in &self.draw_order {
            if visible[i] {
                draw_look(
                    &self.parts[i].look,
                    world[i],
                    FilterQuality::Bilinear,
                    None,
                    pix,
                );
            }
        }
    }

    /// Draws the member alone in the middle of `pix`, with room round it, and
    /// each part turned by `turn` of its name (`bent cut poses`). Returns
    /// the parts whose pin is not on their own paper, or not on the paper
    /// of their parent.
    pub fn draw_turned(&self, turn: &dyn Fn(&str) -> f32, pix: &mut Pixmap) -> Vec<String> {
        let Some(b) = self.bounds(0.0) else {
            return Vec::new();
        };
        let side = pix.width().min(pix.height()) as f32;
        let k = side / ((b[2] - b[0]).max(b[3] - b[1]).max(1.0) * 1.25);
        let view = Transform::from_translate(side / 2.0, side / 2.0)
            .pre_scale(k, k)
            .pre_translate(-(b[0] + b[2]) / 2.0, -(b[1] + b[3]) / 2.0);
        let live: Vec<Live> = (0..self.parts.len())
            .map(|i| Live {
                member: 0,
                part: Some(i),
                channel: Channel::Turn,
                v: [turn(&self.parts[i].name), 0.0],
            })
            .collect();
        let (world, visible) = pose_member(self, 0.0, view, &live);
        let one = |i: usize, pix: &mut Pixmap| {
            let q = FilterQuality::Bilinear;
            draw_look(&self.parts[i].look, world[i], q, None, pix);
        };
        for &i in self.draw_order.iter().filter(|&&i| visible[i]) {
            one(i, pix);
        }
        let mut off = Vec::new();
        for (i, p) in self.parts.iter().enumerate() {
            let Some(up) = p.parent else { continue };
            let mut pin = [tiny_skia::Point::from_xy(p.pin[0], p.pin[1])];
            world[i].map_points(&mut pin);
            // The parent has a round socket there, so look farther out.
            for (part, far) in [(i, side / 60.0), (up, side / 8.0)] {
                let mut alone = Pixmap::new(pix.width(), pix.height()).expect("a size");
                one(part, &mut alone);
                let w = alone.width();
                let near = alone.pixels().iter().enumerate().any(|(n, c)| {
                    let (x, y) = ((n as u32 % w) as f32, (n as u32 / w) as f32);
                    c.alpha() > 128 && (x - pin[0].x).hypot(y - pin[0].y) <= far.max(3.0)
                });
                if !near && !off.contains(&p.name) {
                    off.push(p.name.clone());
                }
            }
        }
        off
    }

    /// The box around all the parts at rest, through `base`.
    fn rest_box(&self, base: Transform) -> Option<[f32; 4]> {
        let mut world = Vec::with_capacity(self.parts.len());
        for p in &self.parts {
            let up = p.parent.map_or(base, |i: usize| world[i]);
            world.push(up.pre_translate(p.at[0] - p.pin[0], p.at[1] - p.pin[1]));
        }
        box_of(self, &world, &vec![true; self.parts.len()])
    }

    /// `view` with the camera before it, as this member sees it.
    pub fn through_camera(&self, t: f32, view: Transform) -> Transform {
        if self.cam.is_empty() {
            return view;
        }
        view.pre_concat(self.cam.view(t, self.depth))
    }

    /// The corners of each part in the frame at time `t`, with its name.
    /// None for a part that does not show. To compare two scenes.
    pub fn corners(&self, t: f32) -> Vec<(String, Option<[[f32; 2]; 4]>)> {
        let (world, visible) =
            pose_member(self, t, self.through_camera(t, Transform::identity()), &[]);
        let part = |i: usize| {
            let r = look_rect(&self.parts[i].look).filter(|_| visible[i])?;
            let (x0, y0, x1, y1) = (r.left(), r.top(), r.right(), r.bottom());
            Some([[x0, y0], [x1, y0], [x0, y1], [x1, y1]].map(|[x, y]| {
                let mut p = [tiny_skia::Point::from_xy(x, y)];
                world[i].map_points(&mut p);
                [p[0].x, p[0].y]
            }))
        };
        (0..self.parts.len())
            .map(|i| (self.parts[i].name.clone(), part(i)))
            .collect()
    }

    /// The box around the member at time `t`, in pixels of the frame:
    /// `[x0, y0, x1, y1]`. None if no part shows. For a member that sits on
    /// another one, use `Stage::bounds`.
    pub fn bounds(&self, t: f32) -> Option<[f32; 4]> {
        let outside = self.through_camera(t, Transform::identity());
        let (world, visible) = pose_member(self, t, outside, &[]);
        box_of(self, &world, &visible)
    }

    /// Drops the picture levels that are bigger than a picture of width
    /// `out_w` needs at time 0. Call it one time for each member.
    pub fn keep_small_levels(&mut self, out_w: u32) {
        let (world, _) = pose_member(self, 0.0, self.through_camera(0.0, view_of(out_w)), &[]);
        for (p, tr) in self.parts.iter_mut().zip(world) {
            if let Look::Picture(pic) = &mut p.look {
                let level = pic.level_for(tr);
                pic.levels.drain(..level.saturating_sub(1));
                pic.dropped += level.saturating_sub(1);
            }
        }
    }

    /// A member with no keys and one part looks the same at each time.
    pub fn is_still(&self) -> bool {
        let camera_moves = !self.cam.is_empty() && self.depth != 0.0;
        !camera_moves
            && self.run.is_none_or(|v| v == 0.0)
            && self.on.is_none()
            && self.inside.as_ref().is_none_or(|i| i.of.is_none())
            && self.parts.len() == 1
            && self.ch.is_empty()
            && self.parts.iter().all(|p| p.ch.is_empty())
    }

    /// True for part `pi` and each part under it (its children, their
    /// children and on).
    pub fn branch(&self, pi: usize) -> Vec<bool> {
        let mut keep = vec![false; self.parts.len()];
        // A parent comes before its children in the parts (pose_member
        // needs that too).
        for (i, p) in self.parts.iter().enumerate() {
            keep[i] = i == pi || p.parent.is_some_and(|q| keep[q]);
        }
        keep
    }

    pub fn part(&self, name: &str) -> Option<usize> {
        self.parts.iter().position(|p| p.name == name)
    }
}

/// At most this many copies of a member are drawn side by side.
const COPIES: usize = 200;

/// The places of the copies of a running member that a picture of `size`
/// shows, as what is outside of each (B-051). Each second copy is mirrored,
/// so that the same edges meet and no line shows.
fn copies(
    m: &StageMember,
    t: f32,
    outside: Transform,
    live: &[Live],
    size: [f32; 2],
) -> Vec<Transform> {
    let base = member_base(m, t, Transform::identity(), live);
    let (Some(b), Some(back)) = (m.rest_box(base), outside.invert()) else {
        return Vec::new();
    };
    let (w, middle) = (b[2] - b[0], (b[0] + b[2]) / 2.0);
    if w < 1.0 {
        return Vec::new();
    }
    // What the picture shows, in the space that the member stands in.
    let mut p = [[0.0, 0.0], [size[0], 0.0], [0.0, size[1]], size]
        .map(|[x, y]| tiny_skia::Point::from_xy(x, y));
    back.map_points(&mut p);
    let lo = p.iter().map(|p| p.x).fold(f32::INFINITY, f32::min);
    let hi = p.iter().map(|p| p.x).fold(f32::NEG_INFINITY, f32::max);
    // Each copy is 1.5 pixels of the picture wider, so that no paper shows
    // between two soft edges.
    let pixel = outside.sx.hypot(outside.ky).max(1e-6);
    let wide = 1.0 + 1.5 / (pixel * w);
    let first = ((lo - b[2]) / w).ceil() as i32;
    let last = ((hi - b[0]) / w).floor() as i32;
    (first..=last)
        .take(COPIES)
        .map(|i| {
            let flip = if i.rem_euclid(2) == 1 { -wide } else { wide };
            outside
                .pre_translate(middle + i as f32 * w, 0.0)
                .pre_scale(flip, 1.0)
                .pre_translate(-middle, 0.0)
        })
        .collect()
}

/// The box around the parts that show.
fn box_of(m: &StageMember, world: &[Transform], visible: &[bool]) -> Option<[f32; 4]> {
    let mut b: Option<[f32; 4]> = None;
    for (i, p) in m.parts.iter().enumerate() {
        if !visible[i] {
            continue;
        }
        let r = match &p.look {
            Look::Shape(path, _) => path.bounds(),
            Look::Picture(pic) => {
                let f = (1u32 << pic.dropped) as f32;
                let l = &pic.levels[0];
                match Rect::from_xywh(0.0, 0.0, l.width() as f32 * f, l.height() as f32 * f) {
                    Some(r) => r,
                    None => continue,
                }
            }
        };
        let mut pts = [
            tiny_skia::Point::from_xy(r.left(), r.top()),
            tiny_skia::Point::from_xy(r.right(), r.top()),
            tiny_skia::Point::from_xy(r.left(), r.bottom()),
            tiny_skia::Point::from_xy(r.right(), r.bottom()),
        ];
        world[i].map_points(&mut pts);
        for pt in pts {
            let v = b.get_or_insert([pt.x, pt.y, pt.x, pt.y]);
            v[0] = v[0].min(pt.x);
            v[1] = v[1].min(pt.y);
            v[2] = v[2].max(pt.x);
            v[3] = v[3].max(pt.y);
        }
    }
    b
}

/// The stage to a picture of width `out_w`.
fn view_of(out_w: u32) -> Transform {
    let s = out_w as f32 / format::STAGE_W;
    Transform::from_scale(s, s)
}

/// (turn, move, scale) of a part (or of the whole member, `None`) at time
/// `t`, with the live value in place of its channel.
fn pose_with(ch: &Channels, t: f32, me: Option<usize>, live: &[Live]) -> (f32, [f32; 2], [f32; 2]) {
    let (mut turn, mut mv, mut sc) = ch.pose(t);
    for l in live.iter().filter(|l| l.part == me) {
        match l.channel {
            Channel::Turn => turn = l.v[0],
            Channel::Move => mv = l.v,
            Channel::Scale => sc = l.v,
        }
    }
    (turn, mv, sc)
}

/// The transform of the figure's space of a member at time `t`. `outside`
/// is the camera, or the part that it sits on (`Stage::outside`).
fn member_base(m: &StageMember, t: f32, outside: Transform, live: &[Live]) -> Transform {
    let (turn, mv, sc) = pose_with(&m.ch, t, None, live);
    let run = m.run.unwrap_or(0.0) * t;
    outside
        .pre_translate(m.at[0] + mv[0] + run, m.at[1] + mv[1])
        .pre_concat(Transform::from_rotate(m.turn + turn))
        .pre_scale(m.scale[0] * sc[0], m.scale[1] * sc[1])
        .pre_translate(-m.pin[0], -m.pin[1])
}

/// The transform of each part of a member at time `t`, and whether it
/// shows. `live` replaces one channel of one part, or of the member.
fn pose_member(
    m: &StageMember,
    t: f32,
    outside: Transform,
    live: &[Live],
) -> (Vec<Transform>, Vec<bool>) {
    let base = member_base(m, t, outside, live);

    let shown = shown_parts(m, t);
    let mut world = vec![Transform::identity(); m.parts.len()];
    let mut visible = vec![false; m.parts.len()];
    for (i, p) in m.parts.iter().enumerate() {
        let (turn, mv, sc) = pose_with(&p.ch, t, Some(i), live);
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
    (world, visible)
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

fn draw_look(
    look: &Look,
    tr: Transform,
    quality: FilterQuality,
    mask: Option<&Opening>,
    pix: &mut Pixmap,
) {
    draw_faint(look, tr, quality, mask, 1.0, pix);
}

/// The opening of a member (`inside`) as a mask of the picture, and the
/// pixels that it can show. No area: it shows nothing.
struct Opening {
    mask: tiny_skia::Mask,
    area: Option<Rect>,
}

/// The whole pixels of a picture `w` by `h` that `tr` puts `r` on, with a
/// soft edge of 2 pixels. None if it is all outside of the picture.
fn pixels_of(r: Rect, tr: Transform, w: u32, h: u32) -> Option<Rect> {
    let mut p = [
        tiny_skia::Point::from_xy(r.left(), r.top()),
        tiny_skia::Point::from_xy(r.right(), r.top()),
        tiny_skia::Point::from_xy(r.left(), r.bottom()),
        tiny_skia::Point::from_xy(r.right(), r.bottom()),
    ];
    tr.map_points(&mut p);
    let low = |v: fn(&tiny_skia::Point) -> f32| p.iter().map(v).fold(f32::INFINITY, f32::min);
    let high = |v: fn(&tiny_skia::Point) -> f32| p.iter().map(v).fold(f32::NEG_INFINITY, f32::max);
    Rect::from_ltrb(
        (low(|p| p.x).floor() - 2.0).max(0.0),
        (low(|p| p.y).floor() - 2.0).max(0.0),
        (high(|p| p.x).ceil() + 2.0).min(w as f32),
        (high(|p| p.y).ceil() + 2.0).min(h as f32),
    )
    .filter(|r| r.width() > 0.0 && r.height() > 0.0)
}

/// True if a picture that `tr` puts on the frame covers all of `area`, and
/// one pixel more on each side.
fn covers(picture: tiny_skia::PixmapRef, tr: Transform, area: Rect) -> bool {
    let Some(back) = tr.invert() else {
        return false;
    };
    let (l, t, r, b) = (
        area.left() - 1.0,
        area.top() - 1.0,
        area.right() + 1.0,
        area.bottom() + 1.0,
    );
    let mut p = [(l, t), (r, t), (l, b), (r, b)].map(|(x, y)| tiny_skia::Point::from_xy(x, y));
    back.map_points(&mut p);
    let (w, h) = (picture.width() as f32, picture.height() as f32);
    p.iter()
        .all(|p| p.x >= 0.0 && p.y >= 0.0 && p.x <= w && p.y <= h)
}

/// The paint that `Pixmap::draw_pixmap` uses for a picture, so that a part
/// of it gets the same pixels.
fn picture_paint(
    picture: tiny_skia::PixmapRef,
    quality: FilterQuality,
    opacity: f32,
    tr: Transform,
) -> Paint {
    Paint {
        shader: tiny_skia::Pattern::new(picture, tiny_skia::SpreadMode::Pad, quality, opacity, tr),
        anti_alias: false,
        ..Paint::default()
    }
}

/// Draws a look with an `opacity` of 0 to 1.
fn draw_faint(
    look: &Look,
    tr: Transform,
    quality: FilterQuality,
    mask: Option<&Opening>,
    opacity: f32,
    pix: &mut Pixmap,
) {
    // The part of the picture that the opening can show.
    let area = match mask.map(|o| o.area) {
        Some(None) => return,
        Some(Some(area)) => Some(area),
        None => None,
    };
    let mask = mask.map(|o| &o.mask);
    match look {
        Look::Shape(path, grey) => {
            let mut paint = Paint::default();
            let g = grey_byte(*grey);
            let mut color = tiny_skia::Color::from_rgba8(g, g, g, 255);
            color.apply_opacity(opacity);
            paint.set_color(color);
            paint.anti_alias = true;
            pix.fill_path(path, &paint, FillRule::Winding, tr, mask);
        }
        Look::Picture(pic) => {
            let level = pic.level_for(tr).max(pic.dropped);
            let f = (1u32 << level) as f32;
            let picture = (*pic.levels[level - pic.dropped]).as_ref();
            let tr = tr.pre_scale(f, f);
            // A picture that covers the whole opening is drawn only there:
            // the same pixels, but much faster.
            if let Some(area) = area.filter(|a| covers(picture, tr, *a)) {
                let paint = picture_paint(picture, quality, opacity, tr);
                pix.fill_rect(area, &paint, Transform::identity(), mask);
                return;
            }
            let paint = PixmapPaint {
                quality,
                opacity,
                ..PixmapPaint::default()
            };
            pix.draw_pixmap(0, 0, picture, &paint, tr, mask);
        }
    }
}

/// The pictures that are loaded, by file, so that cast members with the
/// same file share one copy.
type Pictures = HashMap<PathBuf, Vec<Arc<Pixmap>>>;

fn load_member(
    m: &format::Member,
    rig_path: &Path,
    pictures: &mut Pictures,
) -> Result<StageMember, String> {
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
                let path = format::beside(rig_path, file);
                let key = path.canonicalize().unwrap_or_else(|_| path.clone());
                let levels = match pictures.get(&key) {
                    Some(levels) => levels.clone(),
                    None => {
                        let levels = load_picture(&path).map_err(here)?;
                        pictures.insert(key, levels.clone());
                        levels
                    }
                };
                Look::Picture(Picture { levels, dropped: 0 })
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
        name: m.name.clone(),
        rig: m.rig.clone(),
        at: m.at,
        turn: m.turn,
        scale: m.scale.unwrap_or(Pair::One(1.0)).xy(),
        z: m.z,
        parts,
        draw_order,
        ch: Channels::default(),
        pin: m.pin,
        depth: m.depth,
        on: m.on.as_ref().map(|on| {
            // Without a `/` it is an unknown part (`check_together`).
            let (who, part) = on.split_once('/').unwrap_or((on, ""));
            (who.to_string(), part.to_string())
        }),
        inside: m.inside.clone(),
        run: m.run,
        cam: Arc::default(),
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
fn load_picture(path: &Path) -> Result<Vec<Arc<Pixmap>>, String> {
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
    Ok(levels.into_iter().map(Arc::new).collect())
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
mod tests;
