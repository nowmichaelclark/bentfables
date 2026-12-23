//! Cast work (B-019): add a puppet (a rig) to the scene, move it, scale
//! it, and put it in front of or behind another. Each change is a change
//! of the `cast` list of the scene file (`plan/format.md`, "Cast work"),
//! so the render and the game need nothing new.

use super::{
    Act, Input, Limit, STAGE_W, Session, Step, apply_channel_take, cycle, highlight, is_prop,
    layers, mark, movable, rig_limits, round3, sharp_width,
};
use crate::format::{self, Pair};
use crate::stage::{Stage, StageMember};
use serde_json::{Value, json};
use std::path::{Component, Path, PathBuf};

pub const CAST_HELP: &str = "\
Cast mode: add, move and scale the puppets, and put them in front or behind.
Cast > Add a puppet  puts a rig in the scene, on top of the others.
Click a puppet or a prop to pick it. Drag it to move it (with auto-key on, a drag while it plays records move keys).  Tab, Shift+Tab  the next or the last puppet
P, Shift+P  the next or the last prop (a one-part figure, such as a leaf)
+ or the mouse wheel up  a bit bigger    - or the wheel down  a bit smaller
R, Shift+R  turn it 5 degrees one way or the other    F  flip it left to right
Page Up  one step to the front           Page Down  one step to the back
Delete  remove the picked puppet and all of its keys
A click on an empty part of the stage picks the background. B lets it move with a drag, or holds it still again.
Z  undo     S  save the cast and the keys into the scene     Space  play or pause";

/// Each scale step changes the size by this part.
const SCALE_STEP: f32 = 1.05;
/// A new puppet is at most this part of the stage high and wide.
const NEW_FIT: f32 = 0.5;

/// The keys and the cast at one time, for undo.
pub struct Snap {
    pub keys: Vec<Value>,
    /// The camera keys (B-042).
    pub camera: Vec<Value>,
    pub cast: Vec<Value>,
    /// The limits of the joints, by rig file and joint (D34).
    pub limits: Vec<(PathBuf, String, Option<Limit>)>,
}

/// A drag of a cast member.
pub struct Drag {
    name: String,
    /// The mouse in picture pixels, and the member's `at`, at the press.
    from: (f32, f32),
    at: [f32; 2],
    moved: bool,
    /// With auto-key on, a drag while the scene plays records a take of
    /// the move of the whole member (D27): the move at the press, and the
    /// samples. Otherwise the drag places the member for the whole scene.
    take: Option<([f32; 2], Vec<Sample>)>,
}

/// One drawing of a take: its time and the value of the channel.
type Sample = (f32, [f32; 2]);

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

/// Takes member `name` out of `cast`, and each key of it out of `keys`
/// (a key whose `who` is `name`). The other members and keys do not
/// change. Returns the number of keys that went. The app and
/// `bent scene cast remove` both use it.
pub fn remove_member_json(
    cast: &mut Vec<Value>,
    keys: &mut Vec<Value>,
    name: &str,
) -> Result<usize, String> {
    let i = cast
        .iter()
        .position(|m| name_of(m) == name)
        .ok_or(format!("no cast member {name:?}"))?;
    cast.remove(i);
    let before = keys.len();
    keys.retain(|k| k.get("who").and_then(Value::as_str) != Some(name));
    let mut gone = before - keys.len();
    // An opening of it goes too, and so does what sits on it (B-048).
    for m in cast.iter_mut().filter_map(Value::as_object_mut) {
        let of = m.get("inside").and_then(|i| i.get("of"));
        if of.and_then(Value::as_str) == Some(name) {
            m.shift_remove("inside");
        }
    }
    let rider = |m: &Value| {
        let on = m.get("on").and_then(Value::as_str)?;
        (on.split('/').next() == Some(name)).then(|| name_of(m).to_string())
    };
    while let Some(r) = cast.iter().find_map(rider) {
        gone += remove_member_json(cast, keys, &r)?;
    }
    Ok(gone)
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

    pub(super) fn picked_index(&self) -> Option<usize> {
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
            camera: self.doc.camera_json(),
            cast: self.doc.cast_json(),
            limits: self.limits_now(),
        }
    }

    /// The limit of each joint, by rig file and joint, for undo (D34).
    pub(super) fn limits_now(&self) -> Vec<(PathBuf, String, Option<Limit>)> {
        self.joints
            .iter()
            .zip(&self.saved)
            .zip(&self.limits)
            .map(|((j, (p, _)), l)| (p.clone(), j.name.clone(), *l))
            .collect()
    }

    /// Z: goes back to the keys and the cast before the last change.
    pub(super) fn undo_once(&mut self) -> Result<(), String> {
        let Some(snap) = self.undo.pop() else {
            self.note = "nothing to undo".into();
            return Ok(());
        };
        let cast_changed = snap.cast != self.doc.cast_json();
        self.doc.set_keys_json(snap.keys);
        if snap.camera != self.doc.camera_json() {
            self.put_camera(snap.camera)?;
        }
        if cast_changed {
            self.doc.set_cast_json(snap.cast);
            self.sync_cast()?;
        } else {
            self.stage.set_keys(&self.doc.keys()?)?;
        }
        // The limits as they were (D34). The joints are the same rig
        // parts after the cast came back, so a rig and a name find them.
        let mut limits_back = false;
        for k in 0..self.joints.len() {
            let key = (&self.saved[k].0, &self.joints[k].name);
            if let Some((_, _, l)) = snap.limits.iter().find(|(p, n, _)| (p, n) == key)
                && self.limits[k] != *l
            {
                self.limits[k] = *l;
                limits_back = true;
            }
        }
        self.keys_version += 1;
        self.unsaved += 1;
        self.scaling = None;
        self.note = if limits_back {
            "undone (with the limit)".into()
        } else {
            "undone".into()
        };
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
            pin: [0.0, 0.0],
            depth: format::default_depth(),
            on: None,
            inside: None,
            run: None,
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
        // In the middle of what the camera shows now.
        let (look, _) = self.stage.camera.at(self.t);
        let at = [
            (look[0] - (b[0] + b[2]) / 2.0 * fit).round(),
            (look[1] - (b[1] + b[3]) / 2.0 * fit).round(),
        ];
        sm.at = at;
        sm.cam = self.stage.camera.clone();
        sm.keep_small_levels(sharp_width(self.w));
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

    /// Takes member `name` out of the cast, with all of its keys
    /// (`remove_member_json`). Z puts both back. The member that was
    /// next in the draw order is picked, or else the one behind it.
    /// Returns the number of keys that went.
    pub fn remove_member(&mut self, name: &str) -> Result<usize, String> {
        let was = self.stage.member(name);
        let mut cast = self.doc.cast_json();
        let mut keys = self.doc.keys_json();
        let gone = remove_member_json(&mut cast, &mut keys, name)?;
        let snap = self.snap();
        self.doc.set_cast_json(cast);
        self.doc.set_keys_json(keys);
        if let Err(e) = self.sync_cast() {
            // Put the scene back as it was, so that an error changes nothing.
            self.doc.set_cast_json(snap.cast);
            self.doc.set_keys_json(snap.keys);
            self.sync_cast()?;
            return Err(e);
        }
        self.undo.push(snap);
        let n = self.stage.cast.len();
        self.picked = was
            .filter(|_| n > 0)
            .map(|i| self.stage.cast[i.min(n - 1)].name.clone());
        self.place_drag = None;
        self.scaling = None;
        self.unsaved += 1;
        self.quit_warned = false;
        let s = if gone == 1 { "" } else { "s" };
        self.note = format!("removed {name} and its {gone} key{s} (Z puts them back)");
        Ok(gone)
    }

    /// Makes the stage match the cast of the scene: keeps the members that
    /// stay (their pictures stay loaded), loads new ones, drops the others,
    /// and sorts them in draw order. Then the joints, the limits and the
    /// still layers again. A limit change that is not saved stays, also
    /// when its puppet leaves the cast and Z brings it back.
    pub(super) fn sync_cast(&mut self) -> Result<(), String> {
        let members = self.doc.cast()?;
        for (i, m) in members.iter().enumerate() {
            if members[..i].iter().any(|o| o.name == m.name) {
                return Err(format!("cast member {:?} is in the cast twice", m.name));
            }
        }
        // Load the new members first, so that an error changes nothing.
        let fresh: Vec<&format::Member> = members
            .iter()
            .filter(|m| {
                let mut cast = self.stage.cast.iter();
                !cast.any(|o| o.name == m.name && o.rig == m.rig)
            })
            .collect();
        let mut new = Stage::load_members(&self.scene, &fresh)?;
        for sm in &mut new {
            sm.keep_small_levels(sharp_width(self.w));
        }
        let mut old = std::mem::take(&mut self.stage.cast);
        // A member with a new rig (D32) loads anew: the old one goes.
        old.retain(|o| members.iter().any(|m| m.name == o.name && m.rig == o.rig));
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
            sm.pin = m.pin;
            sm.depth = m.depth;
            sm.on = m.on.as_ref().map(|on| {
                let (who, part) = on.split_once('/').unwrap_or((on, ""));
                (who.to_string(), part.to_string())
            });
            sm.inside = m.inside.clone();
            sm.run = m.run;
            sm.cam = self.stage.camera.clone();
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
        self.stage.check_together()?;

        let kept: Vec<(PathBuf, String, Option<Limit>, Option<Limit>)> = self
            .joints
            .iter()
            .zip(&self.saved)
            .zip(&self.limits)
            .map(|((j, (p, saved)), l)| (p.clone(), j.name.clone(), *l, *saved))
            .collect();
        let was = self
            .joints
            .get(self.ji)
            .map(|j| (j.who.clone(), j.name.clone()));
        self.joints = movable(&self.stage);
        self.saved = rig_limits(&self.scene, &members, &self.stage, &self.joints)?;
        // Park the unsaved changes of joints that are gone.
        for (p, name, l, saved) in &kept {
            let stays = self
                .joints
                .iter()
                .zip(&self.saved)
                .any(|(j, (sp, _))| sp == p && j.name == *name);
            if !stays && l != saved {
                self.parked_limits
                    .retain(|(pp, pn, _)| !(pp == p && pn == name));
                self.parked_limits.push((p.clone(), name.clone(), *l));
            }
        }
        let parked = std::mem::take(&mut self.parked_limits);
        self.limits = self
            .joints
            .iter()
            .zip(&self.saved)
            .map(|(j, (p, l))| {
                kept.iter()
                    .find(|(kp, kn, _, _)| kp == p && *kn == j.name)
                    .map(|k| k.2)
                    .or_else(|| {
                        parked
                            .iter()
                            .find(|(pp, pn, _)| pp == p && *pn == j.name)
                            .map(|k| k.2)
                    })
                    .unwrap_or(*l)
            })
            .collect();
        // A parked change stays parked until its joint is back.
        self.parked_limits = parked
            .into_iter()
            .filter(|(p, name, _)| {
                !self
                    .joints
                    .iter()
                    .zip(&self.saved)
                    .any(|(j, (sp, _))| sp == p && j.name == *name)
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
    pub(super) fn member_at(&mut self, x: f32, y: f32) -> Option<usize> {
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
        // Tab picks among the puppets, P among the props (D26). A scene
        // with no puppet lets Tab pick the props too.
        let tab = input.has(Act::NextJoint) || input.has(Act::LastJoint);
        let p = input.has(Act::NextProp) || input.has(Act::LastProp);
        if self.place_drag.is_none() && (tab || p) {
            let n = self.stage.cast.len();
            let of = |prop: bool| -> Vec<usize> {
                (0..n)
                    .filter(|&i| {
                        let m = &self.stage.cast[i];
                        if prop { is_prop(m) } else { m.parts.len() >= 2 }
                    })
                    .collect()
            };
            let pick = match (tab, of(false)) {
                (true, v) if v.is_empty() => (0..n).collect(),
                (true, v) => v,
                (false, _) => of(true),
            };
            let forward = input.has(Act::NextJoint) || input.has(Act::NextProp);
            // Without a pick, Tab and P start at the top of the stack.
            let now = self.picked_index();
            let i = match now {
                Some(_) => cycle(&pick, now, forward),
                None => pick.last().copied(),
            };
            match i {
                Some(i) => {
                    self.picked = Some(self.stage.cast[i].name.clone());
                    self.scaling = None;
                    self.keys_version += 1;
                }
                None if p => self.note = "this scene has no props".into(),
                None => {}
            }
        }

        // A press picks the top member under the mouse; a drag moves it.
        let press = input.mouse_down && !self.was_down;
        self.was_down = input.mouse_down;
        let (x, y) = (input.mouse_x, input.mouse_y);
        let fps = self.fps;
        let now_t = {
            let length = self.stage.length;
            ((self.playhead * fps + 1e-3).floor() as u32).min((length * fps) as u32 - 1) as f32
                / fps
        };
        if input.has(Act::FreeBackground) {
            self.bg_free = !self.bg_free;
            self.note = if self.bg_free {
                "the background can move now: drag it (B holds it still)".into()
            } else {
                "the background is held still (B lets it move)".into()
            };
        }
        if press {
            match self.member_at(x, y) {
                Some(mi) if self.stage.cast[mi].z < 0 && !self.bg_free => {
                    // The background: picked, but held still.
                    self.picked = Some(self.stage.cast[mi].name.clone());
                    self.scaling = None;
                    self.keys_version += 1;
                    self.note = format!(
                        "picked {}: it is held still (B lets it move)",
                        self.stage.cast[mi].name
                    );
                }
                Some(mi) => {
                    let m = &self.stage.cast[mi];
                    let name = m.name.clone();
                    let at = m.at;
                    self.picked = Some(name.clone());
                    // With auto-key on and the scene playing, the drag is
                    // a take of the move of the whole member (D27).
                    let ji = self.joints.iter().position(|j| j.member == mi);
                    let take = match ji {
                        Some(ji) if self.playing && self.auto_key => {
                            self.ji = ji;
                            self.whole = true;
                            self.channel = crate::anim::Channel::Move;
                            let base =
                                self.stage
                                    .keyed(mi, None, crate::anim::Channel::Move, now_t);
                            Some((base, Vec::new()))
                        }
                        _ => None,
                    };
                    self.place_drag = Some(Drag {
                        name,
                        from: (x, y),
                        at,
                        moved: false,
                        take,
                    });
                    self.scaling = None;
                    self.keys_version += 1;
                }
                None => self.note = "no puppet there".into(),
            }
        }
        let taking = self.place_drag.as_ref().is_some_and(|d| d.take.is_some());
        if taking {
            self.step_cast_take(input, now_t)?;
        } else if let Some(drag) = &self.place_drag {
            if input.mouse_down {
                // The drag in the space of the place: the stage through the
                // camera, or the part that the figure sits on.
                let d = [x - drag.from.0, y - drag.from.1];
                let d = self
                    .stage
                    .member(&drag.name)
                    .and_then(|mi| self.stage.move_frame(mi, None, now_t, self.w).invert())
                    .map_or(d, |b| {
                        [b.sx * d[0] + b.kx * d[1], b.ky * d[0] + b.sy * d[1]]
                    });
                let at = [(drag.at[0] + d[0]).round(), (drag.at[1] + d[1]).round()];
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

        if input.has(Act::Remove) && self.place_drag.is_none() {
            match self.picked.clone() {
                Some(name) => {
                    self.remove_member(&name)?;
                }
                None => self.note = "no puppet picked".into(),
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
            self.turn_or_flip(&name, input);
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
        let m = &self.stage.cast[mi];
        let mut p = [tiny_skia::Point::from_xy(m.at[0], m.at[1])];
        self.stage.move_frame(mi, None, t, w).map_points(&mut p);
        mark(
            &mut self.buf,
            w,
            h,
            p[0].x,
            p[0].y,
            self.place_drag.is_some(),
        );
    }
}

mod background;
#[cfg(test)]
mod tests;
mod turn;

impl Session {
    /// One step of a Cast-mode take (D27): while the button is held and
    /// the scene plays, the member follows the mouse and each drawing is a
    /// sample. At the release, the pause or the end of the loop, the
    /// samples become move keys of the whole member, as a Puppet-mode take
    /// does (B-031).
    fn step_cast_take(&mut self, input: &Input, t: f32) -> Result<(), String> {
        use crate::anim::Channel;
        let Some(drag) = self.place_drag.as_ref() else {
            return Ok(());
        };
        let Some((base, samples)) = drag.take.as_ref() else {
            return Ok(());
        };
        let wrapped = samples.last().is_some_and(|s| t < s.0);
        if input.mouse_down && self.playing && !wrapped {
            let v = self.dragged(
                *base,
                input.mouse_x - drag.from.0,
                input.mouse_y - drag.from.1,
                t,
            );
            let member = self.joints[self.ji].member;
            if let Some(d) = self.place_drag.as_mut()
                && let Some((_, s)) = d.take.as_mut()
                && s.last().is_none_or(|s| s.0 != t)
            {
                s.push((t, v));
            }
            self.stage.live = Some(crate::stage::Live {
                member,
                part: None,
                channel: Channel::Move,
                v,
            });
            return Ok(());
        }
        let drag = self.place_drag.take().expect("a take records");
        self.stage.live = None;
        let samples = drag.take.map(|(_, s)| s).unwrap_or_default();
        if samples.is_empty() {
            return Ok(());
        }
        let mut keys = self.doc.keys_json();
        self.undo.push(self.snap());
        apply_channel_take(&mut keys, &drag.name, None, Channel::Move, &samples);
        self.doc.set_keys_json(keys);
        self.stage.set_keys(&self.doc.keys()?)?;
        self.keys_version += 1;
        self.unsaved += 1;
        self.quit_warned = false;
        self.note = format!(
            "take of all of {} (move): {:.2} s to {:.2} s",
            drag.name,
            samples[0].0,
            samples[samples.len() - 1].0
        );
        Ok(())
    }
}
