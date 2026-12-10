//! Cast work (B-019): add a puppet (a rig) to the scene, move it, scale
//! it, and put it in front of or behind another. Each change is a change
//! of the `cast` list of the scene file (`plan/format.md`, "Cast work"),
//! so the render and the game need nothing new.

use super::{
    Act, Input, Limit, STAGE_W, Session, Step, highlight, layers, mark, movable, rig_limits, round3,
};
use crate::format::{self, Pair};
use crate::stage::{Stage, StageMember};
use serde_json::{Value, json};
use std::path::{Component, Path, PathBuf};

pub const CAST_HELP: &str = "\
Cast mode: add, move and scale the puppets, and put them in front or behind.
Cast > Add a puppet  puts a rig in the scene, on top of the others.
Click a puppet to pick it. Drag it to move it.  Tab, Shift+Tab  the next or the last puppet
+ or the mouse wheel up  a bit bigger    - or the wheel down  a bit smaller
Page Up  one step to the front           Page Down  one step to the back
Z  undo     S  save the cast and the keys into the scene     Space  play or pause";

/// Each scale step changes the size by this part.
const SCALE_STEP: f32 = 1.05;
/// A new puppet is at most this part of the stage high and wide.
const NEW_FIT: f32 = 0.5;

/// The keys and the cast at one time, for undo.
pub struct Snap {
    pub keys: Vec<Value>,
    pub cast: Vec<Value>,
}

/// A drag of a cast member.
pub struct Drag {
    name: String,
    /// The mouse in picture pixels, and the member's `at`, at the press.
    from: (f32, f32),
    at: [f32; 2],
    moved: bool,
}

fn name_of(m: &Value) -> &str {
    m.get("name").and_then(Value::as_str).unwrap_or("")
}

fn z_of(m: &Value) -> i64 {
    m.get("z").and_then(Value::as_i64).unwrap_or(0)
}

/// The cast members in draw order: by `z`, then the order in the list.
pub fn draw_order(cast: &[Value]) -> Vec<usize> {
    let mut order: Vec<usize> = (0..cast.len()).collect();
    order.sort_by_key(|&i| z_of(&cast[i]));
    order
}

/// Moves member `name` one step to the front (or to the back) in the draw
/// order. It takes the `z` of the member that it passes, and goes just
/// after (or before) it in the list. So only these two change places.
/// Returns the name of the member that it passed.
pub fn one_step(cast: &mut Vec<Value>, name: &str, front: bool) -> Result<String, String> {
    let order = draw_order(cast);
    let p = order
        .iter()
        .position(|&i| name_of(&cast[i]) == name)
        .ok_or(format!("no cast member {name:?}"))?;
    let q = if front {
        order.get(p + 1).copied()
    } else {
        p.checked_sub(1).map(|k| order[k])
    };
    let Some(q) = q else {
        let side = if front { "front" } else { "back" };
        return Err(format!("{name} is already at the {side}"));
    };
    let other = name_of(&cast[q]).to_string();
    let z = z_of(&cast[q]);
    let mut m = cast.remove(order[p]);
    m["z"] = json!(z);
    let qi = cast
        .iter()
        .position(|c| name_of(c) == other)
        .expect("the other member stays");
    cast.insert(if front { qi + 1 } else { qi }, m);
    Ok(other)
}

/// `base`, or `base-2`, `base-3` and on: the first name not in the cast.
pub fn unique_name(cast: &[Value], base: &str) -> String {
    let free = |n: &str| cast.iter().all(|m| name_of(m) != n);
    if free(base) {
        return base.to_string();
    }
    (2..)
        .map(|k| format!("{base}-{k}"))
        .find(|n| free(n))
        .expect("a free name")
}

/// The path of `to` relative to the folder `from`, with `/`.
pub fn relative(from: &Path, to: &Path) -> String {
    let abs = |p: &Path| p.canonicalize().unwrap_or_else(|_| p.to_path_buf());
    let (from, to) = (abs(from), abs(to));
    let a: Vec<Component> = from.components().collect();
    let b: Vec<Component> = to.components().collect();
    let same = a.iter().zip(&b).take_while(|(x, y)| x == y).count();
    let mut parts: Vec<String> = vec!["..".into(); a.len() - same];
    parts.extend(
        b[same..]
            .iter()
            .map(|c| c.as_os_str().to_string_lossy().into_owned()),
    );
    parts.join("/")
}

/// The rig files that the app can add, in groups for the menu: each
/// folder of `root/assets` (with its sub-folders), then `root/scenes`.
pub fn rig_files(root: &Path) -> Vec<(String, Vec<PathBuf>)> {
    fn walk(dir: &Path, out: &mut Vec<PathBuf>) {
        let Ok(rd) = std::fs::read_dir(dir) else {
            return;
        };
        let mut entries: Vec<PathBuf> = rd.flatten().map(|e| e.path()).collect();
        entries.sort();
        for p in entries {
            if p.is_dir() {
                walk(&p, out);
            } else if p.to_string_lossy().ends_with(".rig.json") {
                out.push(p);
            }
        }
    }
    let mut groups = Vec::new();
    let mut tops: Vec<PathBuf> = std::fs::read_dir(root.join("assets"))
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.is_dir())
        .collect();
    tops.sort();
    tops.push(root.join("scenes"));
    for top in tops {
        let mut files = Vec::new();
        if top.ends_with("scenes") {
            walk_flat(&top, &mut files);
        } else {
            walk(&top, &mut files);
        }
        if !files.is_empty() {
            let name = top
                .file_name()
                .map_or(String::new(), |f| f.to_string_lossy().into_owned());
            groups.push((name, files));
        }
    }
    groups
}

/// The rig files in `dir` itself, not in its sub-folders.
fn walk_flat(dir: &Path, out: &mut Vec<PathBuf>) {
    let mut files: Vec<PathBuf> = std::fs::read_dir(dir)
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.to_string_lossy().ends_with(".rig.json"))
        .collect();
    files.sort();
    out.extend(files);
}

/// A scale as the scene writes it: one number, or `[x, y]`.
fn scale_json(s: [f32; 2]) -> Value {
    if s[0] == s[1] {
        json!(round3(s[0]))
    } else {
        json!([round3(s[0]), round3(s[1])])
    }
}

fn at_json(at: [f32; 2]) -> Value {
    json!([at[0].round() as i64, at[1].round() as i64])
}

impl Session {
    /// Cast work on or off. On, the mouse picks and moves the members.
    pub fn set_place(&mut self, on: bool) {
        if on && !self.place {
            // A pose that waits for K stays (B-030).
            self.keep_pose_or_say();
        }
        self.place = on;
        self.place_drag = None;
        self.scaling = None;
        if on && self.picked_index().is_none() {
            self.picked = self.stage.cast.last().map(|m| m.name.clone());
        }
        self.keys_version += 1;
    }

    fn picked_index(&self) -> Option<usize> {
        self.stage.member(self.picked.as_deref()?)
    }

    /// The picked member, as text for the status line.
    pub fn picked_text(&self) -> String {
        let Some(mi) = self.picked_index() else {
            return "no puppet picked".into();
        };
        let m = &self.stage.cast[mi];
        let scale = if m.scale[0] == m.scale[1] {
            format!("{}", round3(m.scale[0]))
        } else {
            format!("{} × {}", round3(m.scale[0]), round3(m.scale[1]))
        };
        format!(
            "{} ({}/{}, front is {}): at {:.0}, {:.0}, scale {scale}, z {}",
            m.name,
            mi + 1,
            self.stage.cast.len(),
            self.stage.cast.len(),
            m.at[0],
            m.at[1],
            m.z
        )
    }

    /// The keys and the cast now, for undo.
    pub(super) fn snap(&self) -> Snap {
        Snap {
            keys: self.doc.keys_json(),
            cast: self.doc.cast_json(),
        }
    }

    /// Z: goes back to the keys and the cast before the last change.
    pub(super) fn undo_once(&mut self) -> Result<(), String> {
        let Some(snap) = self.undo.pop() else {
            self.note = "nothing to undo".into();
            return Ok(());
        };
        let cast_changed = snap.cast != self.doc.cast_json();
        self.doc.set_keys_json(snap.keys);
        if cast_changed {
            self.doc.set_cast_json(snap.cast);
            self.sync_cast()?;
        } else {
            self.stage.set_keys(&self.doc.keys()?)?;
        }
        self.keys_version += 1;
        self.unsaved += 1;
        self.scaling = None;
        self.note = "undone".into();
        Ok(())
    }

    /// Adds the rig at `rig` to the cast, on top of the others, and picks
    /// it. A rig that is in the cast already gets the same scale. Another
    /// rig gets a scale that fits it in half the stage, at most 1. The
    /// new member is in the middle of the stage.
    pub fn add_member(&mut self, rig: &Path) -> Result<String, String> {
        let r = format::load_rig(rig)?;
        let dir = self.scene.parent().unwrap_or(Path::new("."));
        let rel = relative(dir, rig);
        let mut cast = self.doc.cast_json();
        let base = if r.name.is_empty() { "puppet" } else { &r.name };
        let name = unique_name(&cast, base);
        let same: Option<[f32; 2]> = cast
            .iter()
            .find(|m| m.get("rig").and_then(Value::as_str) == Some(rel.as_str()))
            .map(|m| {
                m.get("scale")
                    .and_then(|v| serde_json::from_value::<Pair>(v.clone()).ok())
                    .map_or([1.0, 1.0], Pair::xy)
            });
        let z = cast.iter().map(z_of).max().map_or(0, |z| z + 1);
        let member = format::Member {
            name: name.clone(),
            rig: rel.clone(),
            at: [0.0, 0.0],
            turn: 0.0,
            scale: None,
            z: z as i32,
        };
        let mut sm: StageMember = Stage::load_member(&self.scene, &member)?;
        sm.scale = same.unwrap_or([1.0, 1.0]);
        let b = sm.bounds(0.0).unwrap_or([0.0, 0.0, 0.0, 0.0]);
        let (bw, bh) = (b[2] - b[0], b[3] - b[1]);
        let stage_h = STAGE_W * 3.0 / 4.0;
        let fit = if same.is_some() || bw <= 0.0 || bh <= 0.0 {
            1.0
        } else {
            (NEW_FIT * STAGE_W / bw)
                .min(NEW_FIT * stage_h / bh)
                .min(1.0)
        };
        let fit = round3(fit) as f32;
        sm.scale = [sm.scale[0] * fit, sm.scale[1] * fit];
        let at = [
            (STAGE_W / 2.0 - (b[0] + b[2]) / 2.0 * fit).round(),
            (stage_h / 2.0 - (b[1] + b[3]) / 2.0 * fit).round(),
        ];
        sm.at = at;
        sm.keep_small_levels(self.w);
        let mut entry = json!({ "name": name, "rig": rel, "at": at_json(at) });
        if sm.scale != [1.0, 1.0] {
            entry["scale"] = scale_json(sm.scale);
        }
        entry["z"] = json!(z);
        cast.push(entry);
        self.undo.push(self.snap());
        self.doc.set_cast_json(cast);
        self.stage.cast.push(sm);
        self.sync_cast()?;
        self.picked = Some(name.clone());
        self.unsaved += 1;
        self.quit_warned = false;
        self.scaling = None;
        self.note = format!("added {name} ({rel})");
        Ok(name)
    }

    /// Makes the stage match the cast of the scene: keeps the members that
    /// stay (their pictures stay loaded), loads new ones, drops the others,
    /// and sorts them in draw order. Then the joints, the limits and the
    /// still layers again. A limit change that is not saved stays.
    fn sync_cast(&mut self) -> Result<(), String> {
        let members = self.doc.cast()?;
        for (i, m) in members.iter().enumerate() {
            if members[..i].iter().any(|o| o.name == m.name) {
                return Err(format!("cast member {:?} is in the cast twice", m.name));
            }
        }
        // Load the new members first, so that an error changes nothing.
        let mut new: Vec<StageMember> = Vec::new();
        for m in &members {
            if self.stage.member(&m.name).is_none() {
                let mut sm = Stage::load_member(&self.scene, m)?;
                sm.keep_small_levels(self.w);
                new.push(sm);
            }
        }
        let mut old = std::mem::take(&mut self.stage.cast);
        old.append(&mut new);
        let mut cast = Vec::new();
        for m in &members {
            let i = old
                .iter()
                .position(|o| o.name == m.name)
                .expect("loaded above");
            let mut sm = old.swap_remove(i);
            sm.at = m.at;
            sm.turn = m.turn;
            sm.scale = m.scale.unwrap_or(Pair::One(1.0)).xy();
            sm.z = m.z;
            cast.push(sm);
        }
        // A stable sort: same z, the order of the list.
        cast.sort_by_key(|m| m.z);
        self.stage.cast = cast;
        self.stage.live = None;
        // The member numbers may change: the free poses go (B-036).
        self.stage.free.clear();
        self.pose = None;
        self.pose_drag = None;
        self.stage.set_keys(&self.doc.keys()?)?;

        let kept: Vec<(PathBuf, String, Option<Limit>)> = self
            .joints
            .iter()
            .zip(&self.saved)
            .zip(&self.limits)
            .map(|((j, (p, _)), l)| (p.clone(), j.name.clone(), *l))
            .collect();
        let was = self
            .joints
            .get(self.ji)
            .map(|j| (j.who.clone(), j.name.clone()));
        self.joints = movable(&self.stage);
        self.saved = rig_limits(&self.scene, &members, &self.stage, &self.joints)?;
        self.limits = self
            .joints
            .iter()
            .zip(&self.saved)
            .map(|(j, (p, l))| {
                kept.iter()
                    .find(|(kp, kn, _)| kp == p && *kn == j.name)
                    .map_or(*l, |k| k.2)
            })
            .collect();
        self.ji = was
            .and_then(|(who, name)| {
                self.joints
                    .iter()
                    .position(|j| j.who == who && j.name == name)
            })
            .unwrap_or(0);
        self.layers = layers(&self.stage, self.w, self.h);
        self.keys_version += 1;
        Ok(())
    }

    /// Sets the `at` or the scale of member `name`, in the scene and on
    /// the stage. Faster than `sync_cast`, for a drag.
    fn set_place_of(&mut self, name: &str, at: Option<[f32; 2]>, scale: Option<[f32; 2]>) {
        let mut cast = self.doc.cast_json();
        let Some(entry) = cast.iter_mut().find(|m| name_of(m) == name) else {
            return;
        };
        if let Some(at) = at {
            entry["at"] = at_json(at);
        }
        if let Some(s) = scale {
            entry["scale"] = scale_json(s);
        }
        self.doc.set_cast_json(cast);
        let Some(mi) = self.stage.member(name) else {
            return;
        };
        let m = &mut self.stage.cast[mi];
        if let Some(at) = at {
            m.at = [at[0].round(), at[1].round()];
        }
        if let Some(s) = scale {
            m.scale = [round3(s[0]) as f32, round3(s[1]) as f32];
        }
        if m.is_still() {
            self.layers = layers(&self.stage, self.w, self.h);
        }
        self.keys_version += 1;
    }

    /// The top member under the picture point (x, y), by its pixels.
    fn member_at(&mut self, x: f32, y: f32) -> Option<usize> {
        let (xi, yi) = (x as u32, y as u32);
        if xi >= self.w || yi >= self.h {
            return None;
        }
        let at = (yi * self.w + xi) as usize;
        for mi in (0..self.stage.cast.len()).rev() {
            self.mask.fill(tiny_skia::Color::TRANSPARENT);
            self.stage.draw_member(mi, self.t, &mut self.mask);
            if self.mask.pixels()[at].alpha() > 24 {
                return Some(mi);
            }
        }
        None
    }

    /// One step of cast work. The play acts are done already.
    pub(super) fn step_place(&mut self, input: &Input) -> Result<Step, String> {
        let mut out = Step::default();
        if input.has(Act::Undo) {
            self.undo_once()?;
        }
        if input.has(Act::Save) {
            self.save()?;
        }
        if input.has(Act::Quit) {
            if self.unsaved == 0 || self.quit_warned {
                out.quit = true;
                return Ok(out);
            }
            self.quit_warned = true;
            self.note = "not saved: S saves, Esc again quits".into();
        }
        let n = self.stage.cast.len();
        let next = input.has(Act::NextJoint);
        if n > 0 && self.place_drag.is_none() && (next || input.has(Act::LastJoint)) {
            let i = match (self.picked_index(), next) {
                (Some(i), true) => (i + 1) % n,
                (Some(i), false) => (i + n - 1) % n,
                (None, _) => n - 1,
            };
            self.picked = Some(self.stage.cast[i].name.clone());
            self.scaling = None;
            self.keys_version += 1;
        }

        // A press picks the top member under the mouse; a drag moves it.
        let press = input.mouse_down && !self.was_down;
        self.was_down = input.mouse_down;
        let (x, y) = (input.mouse_x, input.mouse_y);
        if press {
            match self.member_at(x, y) {
                Some(mi) => {
                    let m = &self.stage.cast[mi];
                    self.picked = Some(m.name.clone());
                    self.place_drag = Some(Drag {
                        name: m.name.clone(),
                        from: (x, y),
                        at: m.at,
                        moved: false,
                    });
                    self.scaling = None;
                    self.keys_version += 1;
                }
                None => self.note = "no puppet there".into(),
            }
        }
        if let Some(drag) = &self.place_drag {
            if input.mouse_down {
                let k = STAGE_W / self.w as f32;
                let at = [
                    (drag.at[0] + (x - drag.from.0) * k).round(),
                    (drag.at[1] + (y - drag.from.1) * k).round(),
                ];
                let name = drag.name.clone();
                let now = self.stage.member(&name).map(|mi| self.stage.cast[mi].at);
                if now != Some(at) {
                    if !drag.moved {
                        self.undo.push(self.snap());
                        self.unsaved += 1;
                        self.quit_warned = false;
                    }
                    if let Some(d) = &mut self.place_drag {
                        d.moved = true;
                    }
                    self.set_place_of(&name, Some(at), None);
                    self.note = format!("moved {name} to {:.0}, {:.0}", at[0], at[1]);
                }
            } else {
                self.place_drag = None;
            }
        }

        if let Some(name) = self.picked.clone().filter(|_| self.place_drag.is_none()) {
            let front = input.has(Act::Front);
            if front || input.has(Act::Behind) {
                let mut cast = self.doc.cast_json();
                match one_step(&mut cast, &name, front) {
                    Ok(other) => {
                        self.undo.push(self.snap());
                        self.doc.set_cast_json(cast);
                        self.sync_cast()?;
                        self.unsaved += 1;
                        self.quit_warned = false;
                        self.scaling = None;
                        let side = if front { "in front of" } else { "behind" };
                        self.note = format!("{name} is now {side} {other}");
                    }
                    Err(e) => self.note = e,
                }
            }
            let bigger = input.has(Act::Bigger);
            if (bigger || input.has(Act::Smaller))
                && let Some(mi) = self.stage.member(&name)
            {
                let f = if bigger { SCALE_STEP } else { 1.0 / SCALE_STEP };
                let s = self.stage.cast[mi].scale;
                let s = [s[0] * f, s[1] * f];
                // Many steps of one scale are one change.
                if self.scaling.as_deref() != Some(name.as_str()) {
                    self.undo.push(self.snap());
                    self.unsaved += 1;
                    self.quit_warned = false;
                    self.scaling = Some(name.clone());
                }
                self.set_place_of(&name, None, Some(s));
                self.note = format!("{name}: scale {}", round3(s[0].abs()));
            }
        }

        let fps = self.fps;
        let length = self.stage.length;
        let d = ((self.playhead * fps + 1e-3).floor() as u32).min((length * fps) as u32 - 1);
        self.t = d as f32 / fps;
        out.redrawn = self.draw(d);
        self.count_rate(out.redrawn);
        Ok(out)
    }

    /// Lights the picked member on the picture and marks its `at`.
    pub(super) fn light_member(&mut self, t: f32) {
        let Some(mi) = self.picked_index() else {
            return;
        };
        let (w, h) = (self.w, self.h);
        if self.light {
            self.mask.fill(tiny_skia::Color::TRANSPARENT);
            self.stage.draw_member(mi, t, &mut self.mask);
            highlight(&mut self.buf, w, h, &self.mask);
        }
        let k = w as f32 / STAGE_W;
        let at = self.stage.cast[mi].at;
        mark(
            &mut self.buf,
            w,
            h,
            at[0] * k,
            at[1] * k,
            self.place_drag.is_some(),
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn cast(v: Value) -> Vec<Value> {
        v.as_array().unwrap().clone()
    }

    fn names(cast: &[Value]) -> Vec<&str> {
        draw_order(cast)
            .iter()
            .map(|&i| name_of(&cast[i]))
            .collect()
    }

    #[test]
    fn one_step_swaps_only_two_members() {
        let mut c = cast(json!([
            { "name": "bg", "z": -1 },
            { "name": "a" }, { "name": "b" }, { "name": "c" },
            { "name": "top", "z": 2 }
        ]));
        assert_eq!(names(&c), ["bg", "a", "b", "c", "top"]);
        assert_eq!(one_step(&mut c, "a", true).unwrap(), "b");
        assert_eq!(names(&c), ["bg", "b", "a", "c", "top"]);
        assert_eq!(one_step(&mut c, "c", true).unwrap(), "top");
        assert_eq!(names(&c), ["bg", "b", "a", "top", "c"]);
        assert_eq!(z_of(&c[4]), 2);
        assert_eq!(one_step(&mut c, "b", false).unwrap(), "bg");
        assert_eq!(names(&c), ["b", "bg", "a", "top", "c"]);
        assert!(one_step(&mut c, "c", true).is_err());
        assert!(one_step(&mut c, "b", false).is_err());
    }

    #[test]
    fn a_new_name_is_free() {
        let c = cast(json!([{ "name": "skunk" }, { "name": "skunk-2" }]));
        assert_eq!(unique_name(&c, "skunk"), "skunk-3");
        assert_eq!(unique_name(&c, "man"), "man");
    }

    #[test]
    fn a_rig_path_is_relative_to_the_scene() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        assert_eq!(
            relative(
                &root.join("scenes"),
                &root.join("assets/skunk/skunk.rig.json")
            ),
            "../assets/skunk/skunk.rig.json"
        );
        assert_eq!(
            relative(&root.join("scenes"), &root.join("scenes/shapes.rig.json")),
            "shapes.rig.json"
        );
    }

    #[test]
    fn the_menu_lists_the_rigs() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let groups = rig_files(root);
        let has = |g: &str, f: &str| {
            groups
                .iter()
                .any(|(n, fs)| n == g && fs.iter().any(|p| p.ends_with(f)))
        };
        assert!(has("skunk", "skunk.rig.json"), "{groups:?}");
        assert!(has("scenes", "shapes.rig.json"), "{groups:?}");
    }

    fn step(s: &mut Session, acts: &[Act], down: bool, x: f32, y: f32) {
        let input = Input {
            acts: acts.to_vec(),
            mouse_down: down,
            mouse_x: x,
            mouse_y: y,
            ..Default::default()
        };
        s.step(0.02, &input).unwrap();
    }

    #[test]
    fn cast_work_adds_moves_scales_and_saves() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        let path = root.join(format!(
            "scenes/test-cast-{}.scene.json",
            std::process::id()
        ));
        std::fs::copy(root.join("scenes/shapes.scene.json"), &path).unwrap();
        let mut s = Session::open(&path, 320).unwrap();
        s.set_place(true);
        step(&mut s, &[Act::PlayPause], false, 0.0, 0.0);
        let joints_before = s.joints.len();
        let name = s.add_member(&root.join("scenes/shapes.rig.json")).unwrap();
        assert_eq!(name, "shapes");
        // The same rig: the same scale, more joints, and it is on top.
        assert_eq!(s.joints.len(), joints_before * 2);
        assert_eq!(s.stage.cast.last().unwrap().name, "shapes");
        // Drag it 32 picture pixels right: 288 stage pixels.
        let at = s.stage.cast[s.picked_index().unwrap()].at;
        let b = s.stage.cast[s.picked_index().unwrap()].bounds(0.0).unwrap();
        let (cx, cy) = ((b[0] + b[2]) / 2.0 / 9.0, (b[1] + b[3]) / 2.0 / 9.0);
        step(&mut s, &[], true, cx, cy);
        step(&mut s, &[], true, cx + 32.0, cy);
        step(&mut s, &[], false, cx + 32.0, cy);
        let now = s.stage.cast[s.picked_index().unwrap()].at;
        assert_eq!(now, [at[0] + 288.0, at[1]]);
        // Three steps bigger are one change; one step to the back.
        for _ in 0..3 {
            step(&mut s, &[Act::Bigger], false, 0.0, 0.0);
        }
        step(&mut s, &[Act::Behind], false, 0.0, 0.0);
        assert_eq!(s.unsaved(), 4);
        assert_eq!(s.stage.cast.last().unwrap().name, "man");
        s.save().unwrap();
        let back = Session::open(&path, 320).unwrap();
        std::fs::remove_file(&path).unwrap();
        let names: Vec<&str> = back.stage.cast.iter().map(|m| m.name.as_str()).collect();
        assert_eq!(names, ["ground", "shapes", "man"]);
        let m2 = &back.stage.cast[1];
        assert_eq!(m2.at, now);
        assert!((m2.scale[0] - 1.157).abs() < 1e-3, "{:?}", m2.scale);
        // Undo goes back over the order, the scale and the move.
        let mut s = s;
        step(&mut s, &[Act::Undo], false, 0.0, 0.0);
        assert_eq!(s.stage.cast.last().unwrap().name, "shapes");
        step(&mut s, &[Act::Undo], false, 0.0, 0.0);
        step(&mut s, &[Act::Undo], false, 0.0, 0.0);
        step(&mut s, &[Act::Undo], false, 0.0, 0.0);
        assert_eq!(s.stage.cast.len(), 2);
        assert_eq!(s.joints.len(), joints_before);
    }
}
