//! `bent scene`: commands for Claude to read and edit a scene file
//! without hand-written JSON (B-038, D24). The guide is
//! `plan/claude-tools.md`.
//!
//! Each command that changes the scene writes it with the app's own
//! writer (`SceneDoc::save`), so the file looks as if the app saved it.
//! A key that a command sets looks like a pose key of the app.

use crate::format::{self, Pair, STAGE_W};
use crate::puppet::SceneDoc;
use crate::stage::Stage;
use serde_json::{Map, Value, json};
use std::collections::HashMap;
use std::path::{Component, Path, PathBuf};

pub const USAGE: &str = "\
usage: bent scene show <scene>
       bent scene check <scene>
       bent scene key add <scene> <who>[/<part>] <channel> <time> <value> [--ease E] [--take LABEL]
       bent scene key move <scene> <who>[/<part>] <channel> <time> <new time>
       bent scene key delete <scene> <who>[/<part>] <channel> <time>
       bent scene cast add <scene> <rig file> [--name N] [--at X,Y] [--scale S] [--z Z]
       bent scene cast move <scene> <name> <X,Y> [--scale S] [--z Z]

  <who>/<part>  a part of a cast member, as kurd-man/larm; <who> alone is
                the whole member
  <channel>     turn (degrees), move (X,Y), scale (S or X,Y), show (true or false)
  <time>        seconds (1.933), or a drawing (d58)
  --ease E      step, linear or inout (default inout, as a pose key of the app)
  --take LABEL  the label of the key (default <part>-pose, as the app)
  --out FILE    each command that changes the scene: write FILE, not <scene>
                (FILE must be in the folder of <scene>, so the rig paths stay right)
The guide is plan/claude-tools.md.";

/// Runs `bent scene ...`. An empty error means: show the usage.
pub fn main(args: Vec<String>) -> Result<(), String> {
    let a = Args::parse(args)?;
    let pos: Vec<&str> = a.pos.iter().map(String::as_str).collect();
    match pos.as_slice() {
        ["show", scene] => {
            print!("{}", show(Path::new(scene))?);
            Ok(())
        }
        ["check", scene] => {
            let problems = check(Path::new(scene))?;
            if problems.is_empty() {
                println!("check: no problems");
                Ok(())
            } else {
                for p in &problems {
                    println!("problem: {p}");
                }
                Err(format!("{} problems", problems.len()))
            }
        }
        ["key", "add", scene, target, ch, t, v] => {
            edit(scene, &a, |s| s.key_add(target, ch, t, v, &a))
        }
        ["key", "move", scene, target, ch, t, to] => {
            edit(scene, &a, |s| s.key_move(target, ch, t, to))
        }
        ["key", "delete", scene, target, ch, t] => edit(scene, &a, |s| s.key_delete(target, ch, t)),
        ["cast", "add", scene, rig] => edit(scene, &a, |s| s.cast_add(Path::new(rig), &a)),
        ["cast", "move", scene, name, at] => edit(scene, &a, |s| s.cast_move(name, at, &a)),
        [] => Err(String::new()),
        _ => Err(format!("unknown command: bent scene {}", pos.join(" "))),
    }
}

/// The words and the `--` options of a command.
struct Args {
    pos: Vec<String>,
    opts: HashMap<String, String>,
}

impl Args {
    fn parse(args: Vec<String>) -> Result<Args, String> {
        const OPTS: [&str; 7] = ["ease", "take", "out", "name", "at", "scale", "z"];
        let mut it = args.into_iter();
        let (mut pos, mut opts) = (Vec::new(), HashMap::new());
        while let Some(a) = it.next() {
            if a == "-h" || a == "--help" {
                return Err(String::new());
            }
            if let Some(name) = a.strip_prefix("--") {
                if !OPTS.contains(&name) {
                    return Err(format!("unknown option {a}"));
                }
                let v = it.next().ok_or(format!("{a} needs a value"))?;
                opts.insert(name.to_string(), v);
            } else {
                // A word like -32 is a number, not an option.
                pos.push(a);
            }
        }
        Ok(Args { pos, opts })
    }

    fn opt(&self, name: &str) -> Option<&str> {
        self.opts.get(name).map(String::as_str)
    }
}

/// Loads the scene, makes one change, writes it (to `--out` if given),
/// prints what changed, and then prints the problems of `check`.
fn edit(
    scene: &str,
    a: &Args,
    change: impl FnOnce(&mut Edit) -> Result<String, String>,
) -> Result<(), String> {
    let path = PathBuf::from(scene);
    let mut e = Edit::load(&path)?;
    let note = change(&mut e)?;
    let out = match a.opt("out") {
        Some(o) => {
            let o = PathBuf::from(o);
            if folder(&o) != folder(&path) {
                return Err(format!(
                    "--out {} is not in the folder of {}: its rig paths would be wrong",
                    o.display(),
                    path.display()
                ));
            }
            o
        }
        None => path,
    };
    SceneDoc::from_value(e.root).save(&out)?;
    println!("{note}");
    println!("wrote {}", out.display());
    for p in check(&out)? {
        println!("problem: {p}");
    }
    Ok(())
}

fn folder(p: &Path) -> PathBuf {
    let dir = p.parent().filter(|d| !d.as_os_str().is_empty());
    let dir = dir.unwrap_or(Path::new("."));
    dir.canonicalize().unwrap_or_else(|_| dir.to_path_buf())
}

/// A scene in memory while a command changes it.
struct Edit {
    path: PathBuf,
    root: Value,
}

/// The channels a key can set, in the order that `show` lists them.
const CHANNELS: [&str; 4] = ["turn", "scale", "move", "show"];

/// Two key times are the same if they are this close (the app rounds
/// times to 0.001 s).
const SAME_T: f64 = 0.0005;

fn round_to(v: f64, k: f64) -> f64 {
    (v * k).round() / k
}

fn num(v: &str, what: &str) -> Result<f64, String> {
    v.parse::<f64>()
        .ok()
        .filter(|x| x.is_finite())
        .ok_or(format!("{what}: {v:?} is not a number"))
}

/// `X,Y` as two numbers.
fn pair(v: &str, what: &str) -> Result<[f64; 2], String> {
    let (x, y) = v
        .split_once(',')
        .ok_or(format!("{what}: give X,Y, not {v:?}"))?;
    Ok([num(x.trim(), what)?, num(y.trim(), what)?])
}

/// A scale: `S` or `X,Y`, to 0.001, as the app writes it.
fn scale_json(v: &str) -> Result<Value, String> {
    if v.contains(',') {
        let [x, y] = pair(v, "scale")?;
        Ok(json!([round_to(x, 1000.0), round_to(y, 1000.0)]))
    } else {
        Ok(json!(round_to(num(v, "scale")?, 1000.0)))
    }
}

/// The value of a key channel as JSON, rounded as the app rounds it: a
/// turn to 0.01 degree, a move to 0.01 pixel, a scale to 0.001.
fn channel_json(ch: &str, v: &str) -> Result<Value, String> {
    match ch {
        "turn" => Ok(json!(round_to(num(v, "turn")?, 100.0))),
        "move" => {
            let [x, y] = pair(v, "move")?;
            Ok(json!([round_to(x, 100.0), round_to(y, 100.0)]))
        }
        "scale" => scale_json(v),
        "show" => match v {
            "true" => Ok(json!(true)),
            "false" => Ok(json!(false)),
            _ => Err(format!("show: give true or false, not {v:?}")),
        },
        _ => Err(format!(
            "unknown channel {ch:?}: give turn, move, scale or show"
        )),
    }
}

fn split_target(target: &str) -> (&str, Option<&str>) {
    match target.split_once('/') {
        Some((w, p)) => (w, Some(p)),
        None => (target, None),
    }
}

fn same_target(k: &Map<String, Value>, who: &str, part: Option<&str>) -> bool {
    k.get("who").and_then(Value::as_str) == Some(who)
        && k.get("part").and_then(Value::as_str) == part
}

fn key_t(k: &Map<String, Value>) -> f64 {
    k.get("t").and_then(Value::as_f64).unwrap_or(f64::NAN)
}

impl Edit {
    fn load(path: &Path) -> Result<Edit, String> {
        // The renderer's checks first: the format, the length, drawn_fps.
        format::load_scene(path)?;
        let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
        let root: Value =
            serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
        Ok(Edit {
            path: path.to_path_buf(),
            root,
        })
    }

    fn length(&self) -> f64 {
        self.root["length"].as_f64().unwrap_or(0.0)
    }

    fn drawn_fps(&self) -> f64 {
        self.root["drawn_fps"].as_f64().unwrap_or(15.0)
    }

    fn list(&mut self, name: &str) -> &mut Vec<Value> {
        if !self.root[name].is_array() {
            self.root[name] = json!([]);
        }
        self.root[name].as_array_mut().expect("an array")
    }

    /// A time in seconds (`1.933`) or a drawing (`d58`), to 0.001 s. It
    /// must be inside the length of the scene.
    fn time(&self, v: &str) -> Result<f64, String> {
        let t = match v.strip_prefix('d') {
            Some(d) => num(d, "drawing")? / self.drawn_fps(),
            None => num(v, "time")?,
        };
        let t = round_to(t, 1000.0);
        if !(0.0..=self.length()).contains(&t) {
            return Err(format!(
                "time {t} is outside the scene (0 to {} s)",
                self.length()
            ));
        }
        Ok(t)
    }

    /// The rig of cast member `who`, and checks that `part` is in it.
    fn rig_of(&self, who: &str, part: Option<&str>) -> Result<format::Rig, String> {
        let cast = self.root["cast"].as_array().cloned().unwrap_or_default();
        let m = cast
            .iter()
            .find(|m| m["name"].as_str() == Some(who))
            .ok_or(format!("no cast member {who:?}"))?;
        let rig = m["rig"].as_str().ok_or(format!("{who} has no rig"))?;
        let rig = format::load_rig(&format::beside(&self.path, rig))?;
        if let Some(p) = part
            && !rig.parts.iter().any(|rp| rp.name == p)
        {
            let names: Vec<&str> = rig.parts.iter().map(|rp| rp.name.as_str()).collect();
            return Err(format!(
                "{who} has no part {p:?}; its parts: {}",
                names.join(", ")
            ));
        }
        Ok(rig)
    }

    /// Takes channel `ch` of the target away from the keys at time `t`.
    /// A key that still sets another channel stays. Returns the key as
    /// it was, if one had the channel.
    fn take_channel(&mut self, who: &str, part: Option<&str>, ch: &str, t: f64) -> Option<Value> {
        let mut found = None;
        self.list("keys").retain_mut(|k| {
            let Some(obj) = k.as_object_mut() else {
                return true;
            };
            if found.is_some()
                || !same_target(obj, who, part)
                || (key_t(obj) - t).abs() > SAME_T
                || !obj.contains_key(ch)
            {
                return true;
            }
            found = Some(Value::Object(obj.clone()));
            obj.remove(ch);
            CHANNELS.iter().any(|c| obj.contains_key(*c))
        });
        found
    }

    /// Adds a key of one channel, as the app adds a pose key. It replaces
    /// a value of the same channel at the same time.
    fn put_key(
        &mut self,
        (who, part): (&str, Option<&str>),
        ch: &str,
        t: f64,
        v: Value,
        ease: Option<Value>,
        take: Value,
    ) {
        self.take_channel(who, part, ch, t);
        let mut k = Map::new();
        k.insert("t".into(), json!(t));
        k.insert("who".into(), json!(who));
        if let Some(p) = part {
            k.insert("part".into(), json!(p));
        }
        k.insert(ch.into(), v);
        if let Some(e) = ease {
            k.insert("ease".into(), e);
        }
        k.insert("take".into(), take);
        self.list("keys").push(Value::Object(k));
    }

    fn key_add(
        &mut self,
        target: &str,
        ch: &str,
        t: &str,
        v: &str,
        a: &Args,
    ) -> Result<String, String> {
        let (who, part) = split_target(target);
        let rig = self.rig_of(who, part)?;
        let t = self.time(t)?;
        let value = channel_json(ch, v)?;
        if ch == "turn"
            && let Some(p) = part
            && let Some(l) = rig
                .parts
                .iter()
                .find(|rp| rp.name == p)
                .and_then(locked_limit)
            && let Some(msg) = past_limit(value.as_f64().unwrap_or(0.0), l)
        {
            return Err(format!("{who}/{p}: {msg}"));
        }
        let ease = match a.opt("ease") {
            Some(e @ ("step" | "linear" | "inout")) => Some(json!(e)),
            Some(e) => return Err(format!("--ease: give step, linear or inout, not {e:?}")),
            // `show` is always a step, so it needs no ease.
            None if ch == "show" => None,
            None => Some(json!("inout")),
        };
        let take = json!(
            a.opt("take")
                .map(str::to_string)
                .unwrap_or(format!("{}-pose", part.unwrap_or(who)))
        );
        self.put_key((who, part), ch, t, value.clone(), ease, take);
        Ok(format!("key: {target} {ch} {value} at {t} s"))
    }

    fn key_move(&mut self, target: &str, ch: &str, t: &str, to: &str) -> Result<String, String> {
        let (who, part) = split_target(target);
        if !CHANNELS.contains(&ch) {
            return Err(format!("unknown channel {ch:?}"));
        }
        let t = round_to(num_or_drawing(self, t)?, 1000.0);
        let to = self.time(to)?;
        let old = self
            .take_channel(who, part, ch, t)
            .ok_or(format!("no {ch} key of {target} at {t} s"))?;
        let take = old
            .get("take")
            .cloned()
            .unwrap_or(json!(format!("{}-pose", part.unwrap_or(who))));
        self.put_key(
            (who, part),
            ch,
            to,
            old[ch].clone(),
            old.get("ease").cloned(),
            take,
        );
        Ok(format!("key: {target} {ch} from {t} s to {to} s"))
    }

    fn key_delete(&mut self, target: &str, ch: &str, t: &str) -> Result<String, String> {
        let (who, part) = split_target(target);
        if !CHANNELS.contains(&ch) {
            return Err(format!("unknown channel {ch:?}"));
        }
        let t = round_to(num_or_drawing(self, t)?, 1000.0);
        self.take_channel(who, part, ch, t)
            .ok_or(format!("no {ch} key of {target} at {t} s"))?;
        Ok(format!("key: deleted {target} {ch} at {t} s"))
    }

    /// Adds a rig to the cast as the app's Cast > Add a puppet does
    /// (`plan/format.md`, "Cast work in the app"). The options change
    /// the name, the place, the scale and the z.
    fn cast_add(&mut self, rig_path: &Path, a: &Args) -> Result<String, String> {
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

    fn cast_move(&mut self, name: &str, at: &str, a: &Args) -> Result<String, String> {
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
}

/// A time for a key that is there already: seconds or a drawing. It is
/// not held to the length, so a key past the end can still move or go.
fn num_or_drawing(e: &Edit, v: &str) -> Result<f64, String> {
    match v.strip_prefix('d') {
        Some(d) => Ok(num(d, "drawing")? / e.drawn_fps()),
        None => num(v, "time"),
    }
}

/// The limit of a part, if it is locked.
fn locked_limit(p: &format::Part) -> Option<[f32; 2]> {
    p.limit.filter(|_| !p.limit_unlocked)
}

/// Why a turn is outside a locked limit, if it is. A turn is first moved
/// by whole turns near the middle of the limit, as the app does (B-024).
fn past_limit(v: f64, [lo, hi]: [f32; 2]) -> Option<String> {
    let (lo, hi) = (lo as f64, hi as f64);
    let mid = (lo + hi) / 2.0;
    let w = v - ((v - mid) / 360.0).round() * 360.0;
    if w < lo - 1e-3 || w > hi + 1e-3 {
        Some(format!("turn {v} is outside the locked limit [{lo}, {hi}]"))
    } else {
        None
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

/// A number as the scene file has it, without a long tail.
fn n(v: &Value) -> String {
    match v {
        Value::Number(x) => {
            let f = x.as_f64().unwrap_or(0.0);
            let s = format!("{:.3}", f);
            let s = s.trim_end_matches('0').trim_end_matches('.');
            if s == "-0" { "0".into() } else { s.into() }
        }
        Value::Array(a) => format!("[{}]", a.iter().map(n).collect::<Vec<_>>().join(", ")),
        other => other.to_string(),
    }
}

/// The drawing of time `t`: `d58`, or `d~58` if `t` is between drawings.
fn drawing(t: f64, fps: f64) -> String {
    let d = t * fps;
    if (d - d.round()).abs() < 0.02 {
        format!("d{}", d.round() as i64)
    } else {
        format!("d~{}", d.round() as i64)
    }
}

/// A plain text view of the scene: the cast in draw order with the parts
/// of each rig, then the keys by member, part and channel, in time order.
pub fn show(path: &Path) -> Result<String, String> {
    let e = Edit::load(path)?;
    let fps = e.drawn_fps();
    let length = e.length();
    let mut out = String::new();
    let file = path
        .file_name()
        .map_or(path.display().to_string(), |f| f.to_string_lossy().into());
    out += &format!(
        "scene {file}: {} s, {} drawings each second ({} drawings, d0 to d{}), seed {}\n",
        n(&json!(length)),
        fps,
        (length * fps).round() as i64,
        (length * fps).round() as i64 - 1,
        e.root["seed"].as_u64().unwrap_or(0)
    );
    let cast = e.root["cast"].as_array().cloned().unwrap_or_default();
    let keys = e.root["keys"].as_array().cloned().unwrap_or_default();
    let mut order: Vec<usize> = (0..cast.len()).collect();
    order.sort_by_key(|&i| cast[i]["z"].as_i64().unwrap_or(0));
    out += "\ncast, from the back to the front:\n";
    let mut rigs: HashMap<String, Option<format::Rig>> = HashMap::new();
    for &i in &order {
        let m = &cast[i];
        let name = m["name"].as_str().unwrap_or("?").to_string();
        let mut line = format!("  {name}: rig {}", m["rig"].as_str().unwrap_or("?"));
        for f in ["at", "turn", "scale", "z"] {
            if let Some(v) = m.get(f) {
                line += &format!(", {f} {}", n(v));
            }
        }
        out += &line;
        out += "\n";
        let rig = m["rig"]
            .as_str()
            .map(|r| format::load_rig(&format::beside(path, r)));
        match &rig {
            Some(Ok(r)) => {
                let parts: Vec<String> = r
                    .parts
                    .iter()
                    .map(|p| match p.limit {
                        Some([lo, hi]) => format!(
                            "{} [{}, {}{}]",
                            p.name,
                            n(&json!(lo)),
                            n(&json!(hi)),
                            if p.limit_unlocked { ", unlocked" } else { "" }
                        ),
                        None => p.name.clone(),
                    })
                    .collect();
                out += &format!("    parts: {}\n", parts.join(", "));
            }
            Some(Err(err)) => out += &format!("    the rig does not load: {err}\n"),
            None => {}
        }
        rigs.insert(name, rig.and_then(Result::ok));
    }

    out += &format!("\nkeys ({}), by member, part and channel:\n", keys.len());
    if keys.is_empty() {
        out += "  none\n";
    }
    // The members in draw order, then any name that is not in the cast.
    let mut whos: Vec<String> = order
        .iter()
        .filter_map(|&i| cast[i]["name"].as_str().map(str::to_string))
        .collect();
    for k in &keys {
        let w = k["who"].as_str().unwrap_or("?").to_string();
        if !whos.contains(&w) {
            whos.push(w);
        }
    }
    for who in &whos {
        let mine: Vec<&Value> = keys
            .iter()
            .filter(|k| k["who"].as_str() == Some(who))
            .collect();
        if mine.is_empty() {
            continue;
        }
        out += &format!("  {who}\n");
        // The whole member first, then the parts in rig order, then any
        // part that is not in the rig.
        let mut parts: Vec<Option<String>> = vec![None];
        if let Some(Some(r)) = rigs.get(who) {
            parts.extend(r.parts.iter().map(|p| Some(p.name.clone())));
        }
        for k in &mine {
            let p = k["part"].as_str().map(str::to_string);
            if !parts.contains(&p) {
                parts.push(p);
            }
        }
        for part in &parts {
            let of_part: Vec<&Value> = mine
                .iter()
                .copied()
                .filter(|k| k["part"].as_str() == part.as_deref())
                .collect();
            if of_part.is_empty() {
                continue;
            }
            out += &format!("    {}\n", part.as_deref().unwrap_or("(whole member)"));
            for ch in CHANNELS {
                let mut rows: Vec<&Value> = of_part
                    .iter()
                    .copied()
                    .filter(|k| k.get(ch).is_some())
                    .collect();
                rows.sort_by(|a, b| {
                    a["t"]
                        .as_f64()
                        .unwrap_or(0.0)
                        .total_cmp(&b["t"].as_f64().unwrap_or(0.0))
                });
                for k in rows {
                    let t = k["t"].as_f64().unwrap_or(f64::NAN);
                    let mut line = format!(
                        "      {ch:<5} {:>7} s  {:<6} {}",
                        format!("{t:.3}"),
                        drawing(t, fps),
                        n(&k[ch])
                    );
                    if ch != "show" {
                        line += &format!("  {}", k["ease"].as_str().unwrap_or("step"));
                    }
                    if let Some(take) = k["take"].as_str() {
                        line += &format!("  ({take})");
                    }
                    out += line.trim_end();
                    out += "\n";
                }
            }
        }
    }
    Ok(out)
}

/// The problems of a scene: each part name exists, each key is inside
/// the length and inside a locked limit, and no two keys set the same
/// channel of the same part at the same time. An error: the scene does
/// not load at all.
pub fn check(path: &Path) -> Result<Vec<String>, String> {
    let e = Edit::load(path)?;
    let length = e.length();
    let mut problems = Vec::new();
    let cast = e.root["cast"].as_array().cloned().unwrap_or_default();
    let mut rigs: HashMap<String, Option<format::Rig>> = HashMap::new();
    for (i, m) in cast.iter().enumerate() {
        let member: format::Member = match serde_json::from_value(m.clone()) {
            Ok(x) => x,
            Err(err) => {
                problems.push(format!("cast member {}: {err}", i + 1));
                continue;
            }
        };
        if rigs.contains_key(&member.name) {
            problems.push(format!(
                "cast member {:?} is in the cast twice",
                member.name
            ));
            continue;
        }
        let rig = match format::load_rig(&format::beside(path, &member.rig)) {
            Ok(r) => Some(r),
            Err(err) => {
                problems.push(format!("cast member {:?}: {err}", member.name));
                None
            }
        };
        rigs.insert(member.name, rig);
    }
    let keys = e.root["keys"].as_array().cloned().unwrap_or_default();
    let mut seen: HashMap<(String, Option<String>, &str, i64), usize> = HashMap::new();
    for (i, kv) in keys.iter().enumerate() {
        let here = format!("key {} (t {})", i + 1, n(&kv["t"]));
        let k: format::Key = match serde_json::from_value(kv.clone()) {
            Ok(k) => k,
            Err(err) => {
                problems.push(format!("{here}: {err}"));
                continue;
            }
        };
        let target = match &k.part {
            Some(p) => format!("{}/{p}", k.who),
            None => k.who.clone(),
        };
        let here = format!("{here}, {target}");
        if !(k.t.is_finite() && k.t >= 0.0 && k.t as f64 <= length + 1e-6) {
            problems.push(format!(
                "{here}: the time is outside the scene (0 to {length} s)"
            ));
        }
        let chans: Vec<&str> = CHANNELS
            .iter()
            .copied()
            .filter(|c| kv.get(*c).is_some())
            .collect();
        if chans.is_empty() {
            problems.push(format!("{here}: the key sets no channel"));
        }
        for c in &chans {
            let slot = (
                k.who.clone(),
                k.part.clone(),
                *c,
                (k.t as f64 * 1000.0).round() as i64,
            );
            if let Some(j) = seen.insert(slot, i) {
                problems.push(format!(
                    "{here}: key {} sets the same {c} at the same time",
                    j + 1
                ));
            }
        }
        let Some(rig) = rigs.get(&k.who) else {
            problems.push(format!("{here}: {:?} is not in the cast", k.who));
            continue;
        };
        let (Some(rig), Some(p)) = (rig, &k.part) else {
            continue;
        };
        let Some(part) = rig.parts.iter().find(|rp| &rp.name == p) else {
            problems.push(format!("{here}: {:?} has no part {p:?}", k.who));
            continue;
        };
        if let (Some(v), Some(l)) = (k.turn, locked_limit(part))
            && let Some(msg) = past_limit(v as f64, l)
        {
            problems.push(format!("{here}: {msg}"));
        }
    }
    Ok(problems)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A folder in the temp dir with a two-part shape rig and an empty
    /// scene of 2 s at 15 drawings each second.
    fn setup(name: &str) -> (PathBuf, PathBuf) {
        let dir = std::env::temp_dir().join(format!("bent-scene-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(dir.join("rigs")).unwrap();
        std::fs::write(
            dir.join("rigs/stick.rig.json"),
            format!(
                r#"{{"format": "{}", "name": "stick", "parts": [
                {{"name": "body", "shape": {{"kind": "rect", "size": [100, 300]}}, "pin": [50, 150]}},
                {{"name": "arm", "shape": {{"kind": "rect", "size": [20, 120]}}, "parent": "body",
                  "pin": [10, 0], "at": [50, 20], "limit": [-40, 40]}}]}}"#,
                format::RIG_FORMAT
            ),
        )
        .unwrap();
        std::fs::create_dir_all(dir.join("scenes")).unwrap();
        let scene = dir.join("scenes/s.scene.json");
        std::fs::write(
            &scene,
            format!(
                r#"{{"format": "{}", "length": 2.0, "drawn_fps": 15, "seed": 3, "cast": []}}"#,
                format::SCENE_FORMAT
            ),
        )
        .unwrap();
        (dir, scene)
    }

    fn run(words: &str) -> Result<(), String> {
        main(words.split_whitespace().map(String::from).collect())
    }

    #[test]
    fn the_commands_alone_make_a_short_scene() {
        let (dir, scene) = setup("make");
        let s = scene.display().to_string();
        let rig = dir.join("rigs/stick.rig.json").display().to_string();
        run(&format!("cast add {s} {rig}")).unwrap();
        run(&format!("cast add {s} {rig} --at 2000,1000")).unwrap();
        run(&format!("key add {s} stick/arm turn 0 -30")).unwrap();
        run(&format!("key add {s} stick/arm turn d15 30 --ease linear")).unwrap();
        run(&format!("key add {s} stick-2 move 0.5 120,-4")).unwrap();
        run(&format!("key add {s} stick-2/body scale 1.2 1,1.1")).unwrap();
        run(&format!("key add {s} stick/arm show 1.8 false")).unwrap();
        // The same channel at the same time replaces the value.
        run(&format!("key add {s} stick/arm turn 0 -35")).unwrap();
        run(&format!("key move {s} stick-2 move 0.5 d12")).unwrap();
        run(&format!("key delete {s} stick/arm show 1.8")).unwrap();
        run(&format!("cast move {s} stick 1000,1100 --z 5")).unwrap();

        // The renderer reads it, and check finds no problem.
        assert!(check(&scene).unwrap().is_empty());
        let stage = Stage::load(&scene).unwrap();
        assert_eq!(stage.cast.len(), 2);

        let root: Value = serde_json::from_str(&std::fs::read_to_string(&scene).unwrap()).unwrap();
        assert_eq!(root["cast"][0]["name"], "stick");
        assert_eq!(root["cast"][0]["rig"], "../rigs/stick.rig.json");
        assert_eq!(root["cast"][0]["at"], json!([1000, 1100]));
        assert_eq!(root["cast"][0]["z"], 5);
        assert_eq!(root["cast"][1]["name"], "stick-2");
        assert_eq!(root["cast"][1]["at"], json!([2000, 1000]));
        // The same rig gets the same scale as the first one.
        assert_eq!(root["cast"][0].get("scale"), root["cast"][1].get("scale"));
        let keys = root["keys"].as_array().unwrap();
        assert_eq!(keys.len(), 4);
        assert_eq!(
            keys[0],
            json!({"t": 1.0, "who": "stick", "part": "arm", "turn": 30.0,
                   "ease": "linear", "take": "arm-pose"})
        );
        // A replaced or moved key goes to the end, as in the app.
        assert_eq!(keys[2]["turn"], -35.0);
        assert_eq!(keys[3]["t"], 0.8);
        assert_eq!(keys[3]["move"], json!([120.0, -4.0]));
        assert_eq!(keys[3]["take"], "stick-2-pose");

        let text = show(&scene).unwrap();
        assert!(text.contains("    parts: body, arm [-40, 40]"), "{text}");
        assert!(
            text.contains("      turn    0.000 s  d0     -35  inout  (arm-pose)"),
            "{text}"
        );
        assert!(
            text.contains("      turn    1.000 s  d15    30  linear  (arm-pose)"),
            "{text}"
        );
        assert!(
            text.contains("    (whole member)\n      move    0.800 s  d12    [120, -4]"),
            "{text}"
        );
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn a_command_refuses_a_wrong_key() {
        let (dir, scene) = setup("refuse");
        let s = scene.display().to_string();
        let rig = dir.join("rigs/stick.rig.json").display().to_string();
        run(&format!("cast add {s} {rig}")).unwrap();
        let before = std::fs::read_to_string(&scene).unwrap();
        for bad in [
            "key add {s} stick/leg turn 0 10",  // no such part
            "key add {s} nobody turn 0 10",     // no such member
            "key add {s} stick/arm turn 2.5 0", // after the end
            "key add {s} stick/arm turn 0 50",  // past the locked limit
            "key add {s} stick/arm spin 0 50",  // no such channel
            "key move {s} stick/arm turn 1 0",  // no key there
        ] {
            assert!(run(&bad.replace("{s}", &s)).is_err(), "{bad}");
        }
        assert_eq!(std::fs::read_to_string(&scene).unwrap(), before);
        // A turn of 370 is 10 after a whole turn: inside the limit.
        run(&format!("key add {s} stick/arm turn 0 370")).unwrap();
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn check_lists_each_problem() {
        let (dir, scene) = setup("check");
        std::fs::write(
            &scene,
            format!(
                r#"{{"format": "{}", "length": 2.0, "cast": [
                  {{"name": "a", "rig": "../rigs/stick.rig.json"}}],
                 "keys": [
                  {{"t": 0, "who": "a", "part": "leg", "turn": 1}},
                  {{"t": 3, "who": "a", "part": "arm", "turn": 1}},
                  {{"t": 1, "who": "a", "part": "arm", "turn": 60}},
                  {{"t": 1, "who": "a", "part": "arm", "turn": 2, "ease": "linear"}},
                  {{"t": 1, "who": "b", "turn": 2}},
                  {{"t": 1, "who": "a"}}]}}"#,
                format::SCENE_FORMAT
            ),
        )
        .unwrap();
        let p = check(&scene).unwrap();
        assert_eq!(p.len(), 6, "{p:#?}");
        assert!(p[0].contains("no part \"leg\""));
        assert!(p[1].contains("outside the scene"));
        assert!(p[2].contains("outside the locked limit"));
        assert!(p[3].contains("the same turn at the same time"));
        assert!(p[4].contains("not in the cast"));
        assert!(p[5].contains("sets no channel"));
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn out_writes_a_copy_and_keeps_the_scene() {
        let (dir, scene) = setup("out");
        let s = scene.display().to_string();
        let rig = dir.join("rigs/stick.rig.json").display().to_string();
        let before = std::fs::read_to_string(&scene).unwrap();
        let copy = dir.join("scenes/s.claude.scene.json");
        run(&format!("cast add {s} {rig} --out {}", copy.display())).unwrap();
        assert_eq!(std::fs::read_to_string(&scene).unwrap(), before);
        assert!(std::fs::read_to_string(&copy).unwrap().contains("stick"));
        let away = dir.join("rigs/s.scene.json");
        assert!(run(&format!("cast add {s} {rig} --out {}", away.display())).is_err());
        std::fs::remove_dir_all(&dir).unwrap();
    }
}
