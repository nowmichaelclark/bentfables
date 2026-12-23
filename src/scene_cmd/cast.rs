//! `bent scene cast ...`: add, move, turn and remove cast members.

use super::*;

/// The points of an opening: two are the corners of a box or an oval.
pub(super) fn opening(points: &[&str], a: &Args) -> Result<Vec<[f32; 2]>, String> {
    let p: Result<Vec<[f32; 2]>, String> = points
        .iter()
        .map(|p| Ok(pair(p, "a point")?.map(|v| v as f32)))
        .collect();
    let p = p?;
    let oval = match a.opt("shape") {
        None | Some("box") => false,
        Some("oval") => true,
        Some(s) => return Err(format!("--shape: box or oval, not {s:?}")),
    };
    Ok(match p.as_slice() {
        [x, y] => crate::together::shape(*x, *y, oval),
        _ => p,
    })
}

impl Edit {
    /// Runs `f` with the stage, the cast, the keys and `--time` (B-048).
    pub(super) fn together(
        &mut self,
        a: &Args,
        f: impl FnOnce(
            &bentfables::stage::Stage,
            &mut Vec<Value>,
            &mut Vec<Value>,
            f32,
        ) -> Result<String, String>,
    ) -> Result<String, String> {
        let t = a.opt("time").map(|t| self.time(t)).transpose()?;
        let stage = bentfables::stage::Stage::load(&self.path)?;
        let mut keys = std::mem::take(self.list("keys"));
        let note = f(
            &stage,
            self.list("cast"),
            &mut keys,
            t.unwrap_or(0.0) as f32,
        )?;
        *self.list("keys") = keys;
        Ok(note)
    }

    /// `change`: a figure or a part of it turns into another figure.
    pub(super) fn change(&mut self, from: &str, into: &str, t: &str) -> Result<String, String> {
        let t = self.time(t)?;
        let stage = bentfables::stage::Stage::load(&self.path)?;
        let mut keys = std::mem::take(self.list("keys"));
        let path = self.path.clone();
        let target = crate::together::Target {
            stage: &stage,
            scene: &path,
            cast: self.list("cast"),
            keys: &mut keys,
        };
        crate::together::change(target, from, into, t as f32)?;
        *self.list("keys") = keys;
        Ok(format!("change: {from} is {into} from {t} s"))
    }

    /// `effect add`: rain, snow and others (`effects::add`, B-047).
    pub(super) fn effect_add(&mut self, word: &str, t: &str, a: &Args) -> Result<String, String> {
        use crate::effects;
        let from = self.time(t)? as f32;
        let or = |name: &str, v: f32| match a.opt(name) {
            Some(x) => num(x, name).map(|x| x as f32),
            None => Ok(v),
        };
        let d = effects::Do {
            word: word.to_string(),
            from,
            until: match a.opt("until") {
                Some(t) => self.time(t)? as f32,
                None => self.length() as f32,
            },
            amount: or("amount", 1.0)?,
            size: or("size", 1.0)?,
            at: match a.opt("at") {
                Some(v) => pair(v, "--at")?.map(|x| x as f32),
                None => [1440.0, 1700.0],
            },
            seed: or("seed", 1.0)? as u32,
        };
        let scene: format::Scene =
            serde_json::from_value(self.root.clone()).map_err(|e| e.to_string())?;
        let mut keys = std::mem::take(self.list("keys"));
        let path = self.path.clone();
        let label = effects::add(
            effects::Target {
                root: &crate::app::root_of(&path.canonicalize().unwrap_or(path.clone())),
                scene: &path,
                cast: self.list("cast"),
                keys: &mut keys,
                camera: &scene.camera,
                length: scene.length,
                fps: scene.drawn_fps as f32,
            },
            &d,
        )?;
        *self.list("keys") = keys;
        Ok(format!("effect: added {label}"))
    }

    pub(super) fn effect_remove(&mut self, label: &str) -> Result<String, String> {
        let mut keys = std::mem::take(self.list("keys"));
        let n = crate::effects::remove(self.list("cast"), &mut keys, label)?;
        *self.list("keys") = keys;
        Ok(format!("effect: removed {label} ({n} pieces)"))
    }

    /// `do`: a ready move as plain keys (`moves::apply`, B-043).
    pub(super) fn ready_move(
        &mut self,
        who: &str,
        word: &str,
        t: &str,
        a: &Args,
    ) -> Result<String, String> {
        use crate::moves;
        let t = self.time(t)? as f32;
        let normal = moves::MOVES.iter().find(|m| m.word == word);
        let or = |name: &str, v: f32| match a.opt(name) {
            Some(x) => num(x, name).map(|x| x as f32),
            None => Ok(v),
        };
        let d = moves::Do {
            word: word.to_string(),
            t,
            length: or("length", normal.map_or(1.0, |m| m.length))?,
            strength: or("strength", 1.0)?,
            far: match a.opt("by") {
                Some(v) => pair(v, "--by")?.map(|x| x as f32),
                None => [0.0, 0.0],
            },
        };
        let (length, fps) = (self.length() as f32, self.drawn_fps() as f32);
        let mut keys = std::mem::take(self.list("keys"));
        let path = self.path.clone();
        let target = moves::Target {
            scene: &path,
            cast: self.list("cast"),
            keys: &mut keys,
            length,
            fps,
        };
        let end = moves::apply(target, who, &d)?;
        *self.list("keys") = keys;
        Ok(format!("do: {who} {word}, {t} s to {end:.3} s"))
    }

    /// Adds a rig to the cast as the app's Cast > Add a puppet does
    /// (`plan/format.md`, "Cast work in the app"). The options change
    /// the name, the place, the scale and the z.
    pub(super) fn cast_add(&mut self, rig_path: &Path, a: &Args) -> Result<String, String> {
        let rig = format::load_rig(rig_path)?;
        let rel = relative(&folder(&self.path), rig_path);
        let cast = self.list("cast").clone();
        let base = if rig.name.is_empty() {
            "puppet"
        } else {
            &rig.name
        };
        let name = match a.opt("name") {
            Some(n) if cast.iter().any(|m| m["name"].as_str() == Some(n)) => {
                return Err(format!("{n:?} is in the cast already"));
            }
            Some(n) => n.to_string(),
            None => unique_name(&cast, base),
        };
        let z = match a.opt("z") {
            Some(z) => z
                .parse::<i64>()
                .map_err(|_| format!("--z: {z:?} is not a whole number"))?,
            None => cast
                .iter()
                .map(|m| m["z"].as_i64().unwrap_or(0))
                .max()
                .map_or(0, |z| z + 1),
        };
        // The scale: from --scale, or the scale of the same rig in the
        // cast, or a scale that fits the rig in half the stage, at most 1.
        let same = cast
            .iter()
            .find(|m| m["rig"].as_str() == Some(rel.as_str()))
            .map(|m| {
                serde_json::from_value::<Pair>(m["scale"].clone()).map_or([1.0, 1.0], Pair::xy)
            });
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
        let mut sm = Stage::load_member(&self.path, &member)?;
        let given = a.opt("scale").map(scale_json).transpose()?;
        sm.scale = match &given {
            Some(s) => serde_json::from_value::<Pair>(s.clone()).map_or([1.0, 1.0], Pair::xy),
            None => same.unwrap_or([1.0, 1.0]),
        };
        let b = sm.bounds(0.0).unwrap_or([0.0; 4]);
        let (bw, bh) = (b[2] - b[0], b[3] - b[1]);
        let stage_h = STAGE_W * 3.0 / 4.0;
        let fit = if given.is_some() || same.is_some() || bw <= 0.0 || bh <= 0.0 {
            1.0
        } else {
            (0.5 * STAGE_W / bw).min(0.5 * stage_h / bh).min(1.0)
        };
        let fit = round_to(fit as f64, 1000.0) as f32;
        let scale = [sm.scale[0] * fit, sm.scale[1] * fit];
        let at = match a.opt("at") {
            Some(at) => pair(at, "--at")?.map(|v| v.round() as i64),
            None => [
                (STAGE_W / 2.0 - (b[0] + b[2]) / 2.0 * fit).round() as i64,
                (stage_h / 2.0 - (b[1] + b[3]) / 2.0 * fit).round() as i64,
            ],
        };
        let mut entry = json!({ "name": name, "rig": rel, "at": at });
        if scale != [1.0, 1.0] {
            let r = |v: f32| round_to(v as f64, 1000.0);
            entry["scale"] = if scale[0] == scale[1] {
                json!(r(scale[0]))
            } else {
                json!([r(scale[0]), r(scale[1])])
            };
        }
        entry["z"] = json!(z);
        self.list("cast").push(entry);
        Ok(format!("cast: added {name} ({rel}) at {at:?}, z {z}"))
    }

    pub(super) fn cast_move(&mut self, name: &str, at: &str, a: &Args) -> Result<String, String> {
        let at = pair(at, "the place")?.map(|v| v.round() as i64);
        let scale = a.opt("scale").map(scale_json).transpose()?;
        let z = a
            .opt("z")
            .map(|z| {
                z.parse::<i64>()
                    .map_err(|_| format!("--z: {z:?} is not a whole number"))
            })
            .transpose()?;
        let m = self
            .list("cast")
            .iter_mut()
            .find(|m| m["name"].as_str() == Some(name))
            .ok_or(format!("no cast member {name:?}"))?;
        m["at"] = json!(at);
        if let Some(s) = scale {
            m["scale"] = s;
        }
        if let Some(z) = z {
            m["z"] = json!(z);
        }
        Ok(format!("cast: {name} at {at:?}"))
    }

    /// Takes member `name` out of the cast, with every key of it, as
    /// Delete does in Cast mode of the app (`puppet::remove_member_json`).
    pub(super) fn cast_remove(&mut self, name: &str) -> Result<String, String> {
        let mut cast = self.list("cast").clone();
        let mut keys = self.list("keys").clone();
        let gone = crate::puppet::remove_member_json(&mut cast, &mut keys, name)?;
        *self.list("cast") = cast;
        *self.list("keys") = keys;
        let s = if gone == 1 { "" } else { "s" };
        Ok(format!("cast: removed {name} and its {gone} key{s}"))
    }

    /// Sets the `turn` of member `name`, in degrees, to 0.01. The whole
    /// member turns on its `at`. A turn of 0 takes the field away, since
    /// 0 is its default.
    pub(super) fn cast_turn(&mut self, name: &str, turn: &str) -> Result<String, String> {
        let turn = round_to(num(turn, "turn")?, 100.0);
        let m = self
            .list("cast")
            .iter_mut()
            .find(|m| m["name"].as_str() == Some(name))
            .ok_or(format!("no cast member {name:?}"))?;
        let Some(obj) = m.as_object_mut() else {
            return Err(format!("cast member {name:?} is not an object"));
        };
        if turn == 0.0 {
            obj.remove("turn");
        } else {
            // After `at`, as the format lists the fields.
            let mut new = Map::new();
            for (k, v) in std::mem::take(obj) {
                if k == "turn" {
                    continue;
                }
                let after_at = k == "at";
                new.insert(k, v);
                if after_at {
                    new.insert("turn".into(), json!(turn));
                }
            }
            new.entry("turn").or_insert(json!(turn));
            *obj = new;
        }
        Ok(format!("cast: {name} turn {turn}"))
    }
}

/// `base`, or `base-2`, `base-3` and on: the first name not in the cast.
fn unique_name(cast: &[Value], base: &str) -> String {
    let free = |n: &str| cast.iter().all(|m| m["name"].as_str() != Some(n));
    if free(base) {
        return base.to_string();
    }
    (2..)
        .map(|k| format!("{base}-{k}"))
        .find(|n| free(n))
        .expect("a free name")
}

/// The path of `to` relative to the folder `from`, with `/`.
fn relative(from: &Path, to: &Path) -> String {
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
