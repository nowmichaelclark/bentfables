//! Camera work in the app (B-042): the frame of the camera on the whole
//! stage. A drag moves the frame, a drag of a corner makes it smaller
//! (closer) or bigger, and that sets the camera at the drawing on the
//! screen. The keys are the `camera` list of the scene file, changed with
//! the functions of `crate::camera`, as `bent scene camera` does.
//!
//! While the scene is paused, the picture shows more than the stage, so
//! that the frame has room (`overview`). While it plays, the picture is
//! what the viewer sees.

use super::{Act, Input, Session, Step, layers};
use crate::camera::{self, Camera, MIDDLE};
use crate::format::STAGE_W;
use crate::stage::Zoom;
use serde_json::{Map, Value, json};

pub const CAMERA_HELP: &str = "\
Camera mode: the yellow frame is what the viewer sees. Pause first (Space).
Drag inside the frame to move it. Drag a corner, or turn the mouse wheel, to go closer or farther.
Each change sets a camera mark at the time on the screen. The camera moves from mark to mark.
[ ]  the last or the next camera mark    X or Delete  delete the mark at this time
K  set a mark here without a move of the frame    Click a thing to pick it, for near or far
Z  undo     S  save     Space  play or pause: it plays what the viewer sees";

/// The name of the camera in the keys that the timeline shows.
pub const CAMERA_WHO: &str = "the camera";

const STAGE_H: f32 = STAGE_W * 3.0 / 4.0;
/// The overview shows this much more than the stage and the frame.
const ROOM: f32 = 1.16;
/// The overview is at most this many stages wide. A frame that is far
/// away from the stage shows without the stage.
const MOST: f32 = 2.6;
/// The closest and the farthest zoom that the frame can have.
const ZOOMS: (f32, f32) = (0.2, 12.0);
/// Each notch of the wheel zooms by this factor.
const ZOOM_STEP: f32 = 1.05;
/// How near the mouse must be to a corner, in picture pixels.
const CORNER: f32 = 14.0;
/// A press that moves less than this is a click.
const CLICK: f32 = 3.0;

/// The camera at one time: the stage point in the middle of the frame,
/// and the zoom.
type Shot = ([f32; 2], f32);

/// What a press on the picture holds.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Grab {
    /// The inside of the frame: a drag moves it.
    Frame,
    /// A corner: -1 or 1 for left or right, and for top or bottom.
    Corner(f32, f32),
}

/// A press in Camera mode.
pub struct CamDrag {
    grab: Option<Grab>,
    from: (f32, f32),
    start: Shot,
    moved: bool,
    /// The mouse at the last change.
    last: (f32, f32),
}

/// The part of the plane that the overview shows: the top left corner
/// and the width, in stage pixels.
#[derive(Debug, Clone, Copy, PartialEq)]
struct Region {
    at: [f32; 2],
    w: f32,
}

/// The overview for a frame: the stage and the frame, with some room.
fn region(([x, y], zoom): Shot) -> Region {
    let (fw, fh) = (STAGE_W / zoom, STAGE_H / zoom);
    let x0 = (x - fw / 2.0).min(0.0);
    let y0 = (y - fh / 2.0).min(0.0);
    let x1 = (x + fw / 2.0).max(STAGE_W);
    let y1 = (y + fh / 2.0).max(STAGE_H);
    let mut w = (x1 - x0).max((y1 - y0) * 4.0 / 3.0) * ROOM;
    let mut mid = [(x0 + x1) / 2.0, (y0 + y1) / 2.0];
    let most = MOST * STAGE_W.max(fw);
    if w > most {
        // Too far away: only the space around the frame.
        w = fw.max(STAGE_W / 2.0) * 1.8;
        mid = [x, y];
    }
    Region {
        at: [mid[0] - w / 2.0, mid[1] - w * 3.0 / 8.0],
        w,
    }
}

/// The view that shows `region` with the camera at `shot`. A member at
/// depth 1 stays where it is on the stage, and inside the frame the
/// picture is the picture of the video.
fn overview(r: Region, (at, zoom): Shot) -> Zoom {
    Zoom {
        zoom: STAGE_W / r.w / zoom,
        at: [
            (MIDDLE[0] - zoom * (at[0] - r.at[0])) / STAGE_W,
            (MIDDLE[1] - zoom * (at[1] - r.at[1])) / STAGE_H,
        ],
    }
}

/// The keys of the camera as keys of the timeline: one for each time,
/// with all that the camera list has at that time.
fn wrap(camera: &[Value]) -> Vec<Value> {
    let mut out: Vec<(i64, Value)> = Vec::new();
    for k in camera.iter().filter_map(Value::as_object) {
        let Some(t) = k.get("t").and_then(Value::as_f64) else {
            continue;
        };
        let ms = (t * 1000.0).round() as i64;
        let mut one = k.clone();
        one.shift_remove("t");
        match out.iter_mut().find(|(m, _)| *m == ms) {
            Some((_, w)) => {
                if let Some(a) = w["camera"].as_array_mut() {
                    a.push(Value::Object(one));
                }
            }
            None => {
                let ease = k.get("ease").and_then(Value::as_str).unwrap_or("step");
                let w = json!({"t": t, "who": CAMERA_WHO, "ease": ease, "camera": [one]});
                out.push((ms, w));
            }
        }
    }
    out.into_iter().map(|(_, w)| w).collect()
}

fn ease_of(k: &Value) -> &str {
    k.get("ease").and_then(Value::as_str).unwrap_or("step")
}

/// Takes the camera keys out of `keys`, as the scene file keeps them.
fn unwrap(keys: &mut Vec<Value>) -> Vec<Value> {
    let mut out = Vec::new();
    keys.retain(|w| {
        let Some(list) = w.get("camera").and_then(Value::as_array) else {
            return true;
        };
        // A new ease of the mark is the ease of all that it holds.
        let new = list.first().is_some_and(|f| ease_of(f) != ease_of(w));
        for one in list.iter().filter_map(Value::as_object) {
            let mut k = Map::new();
            k.insert("t".into(), w["t"].clone());
            k.extend(one.clone());
            if new {
                k.insert("ease".into(), json!(ease_of(w)));
            }
            out.push(Value::Object(k));
        }
        false
    });
    camera::sort_keys(&mut out);
    out
}

impl Session {
    /// Camera work on or off. On, the mouse moves the camera's frame.
    pub fn set_camera_mode(&mut self, on: bool) {
        if on && !self.camera_on {
            // A pose that waits for K stays (B-030).
            self.keep_pose_or_say();
        }
        if on != self.camera_on {
            self.view_changed(Zoom::default());
        }
        self.camera_on = on;
        self.cam_drag = None;
        self.cam_light = false;
        self.scaling = None;
        self.keys_version += 1;
    }

    /// The keys and the camera keys, for the timeline (`CAMERA_WHO`).
    pub fn timeline_keys(&self) -> Vec<Value> {
        let mut keys = wrap(&self.doc.camera_json());
        keys.append(&mut self.doc.keys_json());
        keys
    }

    /// Splits the keys of the timeline into the camera and the others.
    pub(super) fn split_keys(mut keys: Vec<Value>) -> (Vec<Value>, Vec<Value>) {
        let camera = unwrap(&mut keys);
        (camera, keys)
    }

    /// The camera at the drawing on the screen.
    pub fn camera_now(&self) -> Shot {
        self.stage.camera.at(self.t)
    }

    fn drawing(&self, t: f64) -> i64 {
        (t * self.fps as f64).round() as i64
    }

    fn is_here(&self, k: &Value) -> bool {
        self.drawing(camera::key_time(k)) == self.drawing(self.t as f64)
    }

    /// The ease of the camera mark at the drawing on the screen, if there
    /// is one.
    pub fn camera_ease(&self) -> Option<String> {
        let keys = self.doc.camera_json();
        let k = keys.iter().find(|k| self.is_here(k))?;
        Some(ease_of(k).to_string())
    }

    /// The camera marks of the scene, as drawings, in time order.
    fn camera_drawings(&self) -> Vec<i64> {
        let mut v: Vec<i64> = self
            .doc
            .camera_json()
            .iter()
            .map(|k| self.drawing(camera::key_time(k)))
            .collect();
        v.dedup();
        v
    }

    /// The number of camera marks.
    pub fn camera_marks(&self) -> usize {
        self.camera_drawings().len()
    }

    /// Goes to the time `t` and pauses there (a click on the ruler of the
    /// timeline).
    pub fn go_to(&mut self, t: f32) {
        if self.take.is_some() {
            return;
        }
        self.keep_pose_or_say();
        self.drop_pose();
        self.playing = false;
        let last = (self.stage.length * self.fps - 1.0).max(0.0);
        self.playhead = (t * self.fps).round().clamp(0.0, last) / self.fps;
    }

    /// Puts `keys` in the scene and on the stage. The caller keeps the
    /// scene before it, for Z.
    pub(super) fn put_camera(&mut self, keys: Vec<Value>) -> Result<(), String> {
        let old = self.doc.camera_json();
        self.doc.set_camera_json(keys);
        let read = match self.doc.camera() {
            Ok(k) => k,
            Err(e) => {
                self.doc.set_camera_json(old);
                return Err(e);
            }
        };
        self.stage.set_camera(Camera::new(&read));
        self.layers = layers(&self.stage, self.w, self.h);
        self.drawn = None;
        Ok(())
    }

    /// One change for Z. Changes of one `group` after each other (a
    /// drag, a slider, the wheel) are one change.
    fn one_change(&mut self, group: Option<String>) {
        if group.is_none() || self.scaling != group {
            self.undo.push(self.snap());
            self.unsaved += 1;
            // A new mark shows on the timeline at once.
            self.keys_version += 1;
        }
        self.scaling = group;
        self.quit_warned = false;
    }

    /// Sets the camera at the drawing on the screen: a mark on the
    /// timeline. A mark that is there already keeps its ease.
    pub fn set_camera(&mut self, (at, zoom): Shot) {
        if self.playing {
            self.note = "pause first (Space): a camera mark is at one time".into();
            return;
        }
        let zoom = zoom.clamp(ZOOMS.0, ZOOMS.1);
        let ease = self.camera_ease();
        let mut keys = self.doc.camera_json();
        // The new mark takes the place of a mark of the same drawing.
        keys.retain(|k| !self.is_here(k));
        // Not after the drawing, so that a cut shows on this drawing.
        let t = ((self.t as f64 * 1000.0) + 0.01).floor() / 1000.0;
        let set = camera::set_key(
            &mut keys,
            t,
            Some(at.map(f64::from)),
            Some(zoom as f64),
            ease.as_deref().unwrap_or("inout"),
        );
        self.one_change(Some(format!("the camera at {t}")));
        let done = set.and_then(|()| self.put_camera(keys));
        self.note = match done {
            Ok(()) => format!("camera mark at {t:.2} s, zoom {zoom:.2} (Z undoes it)"),
            Err(e) => format!("the camera did not change: {e}"),
        };
    }

    /// Shows the whole stage at the drawing on the screen.
    pub fn reset_camera(&mut self) {
        self.set_camera((MIDDLE, 1.0));
    }

    /// Takes away the camera mark at the drawing on the screen.
    pub fn delete_camera_mark(&mut self) {
        let mut keys = self.doc.camera_json();
        let n = keys.len();
        keys.retain(|k| !self.is_here(k));
        if keys.len() == n {
            self.note = format!("no camera mark at {:.2} s", self.t);
            return;
        }
        self.one_change(None);
        self.note = match self.put_camera(keys) {
            Ok(()) => format!("deleted the camera mark at {:.2} s (Z undoes it)", self.t),
            Err(e) => format!("the camera did not change: {e}"),
        };
    }

    /// Takes all the camera marks away: the camera shows the whole stage.
    pub fn delete_camera(&mut self) {
        let n = self.camera_marks();
        if n == 0 {
            return;
        }
        self.one_change(None);
        self.note = match self.put_camera(Vec::new()) {
            Ok(()) => format!("deleted {n} camera marks (Z puts them back)"),
            Err(e) => format!("the camera did not change: {e}"),
        };
    }

    /// How the camera gets to the mark at the drawing on the screen:
    /// "step" (a cut), "linear" or "inout".
    pub fn set_camera_ease(&mut self, ease: &str) {
        let mut keys = self.doc.camera_json();
        let before = keys.clone();
        for k in keys.iter_mut().filter(|k| self.is_here(k)) {
            k["ease"] = json!(ease);
        }
        if keys == before {
            return;
        }
        self.one_change(None);
        if let Err(e) = self.put_camera(keys) {
            self.note = format!("the camera did not change: {e}");
        }
    }

    /// Goes to the next (or the last) camera mark.
    pub fn go_to_camera_mark(&mut self, forward: bool) {
        let now = self.drawing(self.t as f64);
        let marks = self.camera_drawings();
        let to = if forward {
            marks.into_iter().find(|&d| d > now)
        } else {
            marks.into_iter().rev().find(|&d| d < now)
        };
        match to {
            Some(d) => self.go_to(d as f32 / self.fps),
            None => self.note = "no more camera marks that way".into(),
        }
    }

    /// The picked member and its depth.
    pub fn picked_depth(&self) -> Option<(String, f32)> {
        let m = &self.stage.cast[self.picked_index()?];
        Some((m.name.clone(), m.depth))
    }

    pub fn pick_member(&mut self, name: &str) {
        if self.stage.member(name).is_some() {
            self.picked = Some(name.to_string());
            self.scaling = None;
            self.drawn = None;
        }
    }

    /// Sets how much the camera moves the picked member: 0 is fixed to
    /// the frame, 0.35 is far away, 1 is the stage, more is nearer.
    pub fn set_picked_depth(&mut self, depth: f32) {
        let Some((name, old)) = self.picked_depth() else {
            return;
        };
        let mut cast = self.doc.cast_json();
        match camera::set_depth(&mut cast, &name, depth as f64) {
            Ok(d) if d as f32 == old => {}
            Ok(d) => {
                self.one_change(Some(format!("{name} depth")));
                self.doc.set_cast_json(cast);
                if let Some(mi) = self.stage.member(&name) {
                    self.stage.cast[mi].depth = d as f32;
                }
                self.layers = layers(&self.stage, self.w, self.h);
                self.drawn = None;
                self.note = format!("{name}: depth {d} (Z undoes it)");
            }
            Err(e) => self.note = e,
        }
    }

    /// Lights the picked member in Camera mode, while the mouse is on its
    /// depth in the panel.
    pub fn light_picked(&mut self, on: bool) {
        if self.cam_light != on {
            self.cam_light = on;
            self.drawn = None;
        }
    }

    /// The frame of the camera on the picture: left, top, width and
    /// height, in picture pixels. None while the scene plays, and outside
    /// of Camera mode.
    pub fn camera_frame(&self) -> Option<[f32; 4]> {
        if !self.camera_on || self.playing {
            return None;
        }
        let v = self.stage.view_of(self.w);
        Some([v.tx, v.ty, v.sx * STAGE_W, v.sy * STAGE_H])
    }

    /// What a press at the picture point (x, y) would hold.
    pub fn camera_grab(&self, x: f32, y: f32) -> Option<Grab> {
        let [l, t, w, h] = self.camera_frame()?;
        let near = |a: f32, b: f32| (a - b).abs() <= CORNER;
        for sx in [-1.0, 1.0] {
            for sy in [-1.0, 1.0] {
                let cx = if sx < 0.0 { l } else { l + w };
                let cy = if sy < 0.0 { t } else { t + h };
                if near(x, cx) && near(y, cy) {
                    return Some(Grab::Corner(sx, sy));
                }
            }
        }
        (x >= l && x <= l + w && y >= t && y <= t + h).then_some(Grab::Frame)
    }

    /// What the drag now holds.
    pub fn camera_dragging(&self) -> Option<Grab> {
        self.cam_drag.as_ref()?.grab
    }

    fn view_changed(&mut self, view: Zoom) {
        if self.stage.view != view {
            self.stage.view = view;
            self.layers = layers(&self.stage, self.w, self.h);
            self.drawn = None;
        }
    }

    /// The camera after a drag of `d` from its press.
    fn dragged_camera(&self, d: &CamDrag, x: f32, y: f32) -> Option<Shot> {
        let k = self.cam_region / self.w as f32;
        let (dx, dy) = ((x - d.from.0) * k, (y - d.from.1) * k);
        let ([cx, cy], zoom) = d.start;
        match d.grab? {
            Grab::Frame => Some(([cx + dx, cy + dy], zoom)),
            Grab::Corner(sx, sy) => {
                // The other corner stays. The frame stays 4:3.
                let (w, h) = (STAGE_W / zoom, STAGE_H / zoom);
                let (ox, oy) = (cx - sx * w / 2.0, cy - sy * h / 2.0);
                let nw = (w + sx * dx).max((h + sy * dy) * 4.0 / 3.0);
                let z = (STAGE_W / nw.max(1.0)).clamp(ZOOMS.0, ZOOMS.1);
                let (w, h) = (STAGE_W / z, STAGE_H / z);
                Some(([ox + sx * w / 2.0, oy + sy * h / 2.0], z))
            }
        }
    }

    /// One step of camera work. The play acts are done already.
    pub(super) fn step_camera(&mut self, input: &Input) -> Result<Step, String> {
        let mut out = Step::default();
        if input.has(Act::Undo) {
            self.cam_drag = None;
            self.undo_once()?;
        }
        if input.has(Act::Save) {
            self.save()?;
        }
        if !self.playing && (input.has(Act::LastKey) || input.has(Act::NextKey)) {
            self.go_to_camera_mark(input.has(Act::NextKey));
        }
        let last = (self.stage.length * self.fps) as u32;
        let d = ((self.playhead * self.fps + 1e-3).floor() as u32).min(last.saturating_sub(1));
        let t = d as f32 / self.fps;
        if t != self.t {
            // The next change is at another time.
            self.scaling = None;
        }
        self.t = t;

        let press = input.mouse_down && !self.was_down;
        self.was_down = input.mouse_down;
        if self.playing {
            self.cam_drag = None;
            self.view_changed(Zoom::default());
        } else {
            let (x, y) = (input.mouse_x, input.mouse_y);
            if press {
                self.scaling = None;
                self.cam_drag = Some(CamDrag {
                    grab: self.camera_grab(x, y),
                    from: (x, y),
                    start: self.camera_now(),
                    moved: false,
                    last: (x, y),
                });
            }
            if let Some(mut drag) = self.cam_drag.take() {
                let far = (x - drag.from.0).abs().max((y - drag.from.1).abs()) >= CLICK;
                drag.moved |= far;
                if input.mouse_down {
                    if drag.moved
                        && drag.last != (x, y)
                        && let Some(shot) = self.dragged_camera(&drag, x, y)
                    {
                        drag.last = (x, y);
                        self.set_camera(shot);
                    }
                    self.cam_drag = Some(drag);
                } else {
                    self.scaling = None;
                    if !drag.moved
                        && let Some(mi) = self.member_at(x, y)
                    {
                        let name = self.stage.cast[mi].name.clone();
                        self.pick_member(&name);
                        self.note = format!("picked {name}");
                    }
                }
            }
            if self.cam_drag.is_none() {
                let steps = |a: Act| input.acts.iter().filter(|&&b| b == a).count() as i32;
                let n = steps(Act::Bigger) - steps(Act::Smaller);
                if n != 0 {
                    let (at, zoom) = self.camera_now();
                    self.set_camera((at, zoom * ZOOM_STEP.powi(n)));
                }
                if input.has(Act::SetKey) {
                    self.set_camera(self.camera_now());
                }
                if input.has(Act::DeleteKey) {
                    self.delete_camera_mark();
                }
            }
            // The overview holds still during a drag.
            let shot = self.camera_now();
            let r = match &self.cam_drag {
                Some(_) => Region {
                    at: self.cam_region_at,
                    w: self.cam_region,
                },
                None => region(shot),
            };
            (self.cam_region_at, self.cam_region) = (r.at, r.w);
            self.view_changed(overview(r, shot));
        }
        out.redrawn = self.draw(d);
        self.count_rate(out.redrawn);
        Ok(out)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_timeline_keeps_each_camera_key_as_it_was() {
        let cam = vec![
            json!({"t": 0.0, "zoom": 1.2, "ease": "step"}),
            json!({"t": 4.8333, "at": [1380, 1012.77], "ease": "inout"}),
            json!({"t": 4.8333, "zoom": 1.0743, "ease": "linear"}),
        ];
        let mut keys = wrap(&cam);
        assert_eq!(keys.len(), 2, "one mark for each time");
        keys.push(json!({"t": 1.0, "who": "owl", "turn": 3}));
        let (back, rest) = Session::split_keys(keys.clone());
        assert_eq!(back, cam);
        assert_eq!(rest.len(), 1);
        // A new ease of the mark is the ease of both values.
        keys[1]["ease"] = json!("step");
        let (back, _) = Session::split_keys(keys);
        assert_eq!(back[1]["ease"], "step");
        assert_eq!(back[2]["ease"], "step");
        assert_eq!(back[0], cam[0]);
    }

    #[test]
    fn the_overview_shows_the_stage_and_a_frame_that_is_outside_of_it() {
        let r = region((MIDDLE, 1.0));
        assert!((r.w - STAGE_W * ROOM).abs() < 1.0);
        let r = region(([3000.0, 1080.0], 2.0));
        assert!(r.at[0] < 0.0 && r.at[0] + r.w > 3000.0 + 720.0);
        // Very far away: the frame alone.
        let r = region(([30000.0, 1080.0], 1.0));
        assert!(r.at[0] > 20000.0);
    }
}
