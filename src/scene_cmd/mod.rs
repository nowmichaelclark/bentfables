//! `bent scene`: commands for Claude to read and edit a scene file
//! without hand-written JSON (B-038, D24). The guide is
//! `plan/claude-tools.md`.
//!
//! Each command that changes the scene writes it with the app's own
//! writer (`SceneDoc::save`), so the file looks as if the app saved it.
//! A key that a command sets looks like a pose key of the app.
//!
//! The files: `mod.rs` reads the command and holds a scene while it
//! changes (`Edit`), `keys.rs` and `cast.rs` are the commands that
//! change it, and `show.rs` has `show` and `check`.

mod beats;
mod camera;
mod cast;
mod keys;
mod show;
#[cfg(test)]
mod tests;

pub use show::{check, show, show_only};

use crate::format::{self, Pair, STAGE_W};
use crate::puppet::SceneDoc;
use crate::stage::Stage;
use serde_json::{Map, Value, json};
use std::collections::HashMap;
use std::path::{Component, Path, PathBuf};

pub const USAGE: &str = "\
usage: bent scene list [<word> ...]      the scenes of the folder scenes/
       bent scene show <scene> [<who>[/<part>]]
       bent scene check <scene>
       bent scene key add <scene> <who>[/<part>] <channel> <time> <value> [--ease E] [--take LABEL]
       bent scene key move <scene> <who>[/<part>] <channel> <time> <new time>
       bent scene key delete <scene> <who>[/<part>] <channel> <time>
       bent scene key pose <scene> <who> <time> <part>=<value> ... [--channel C] [--ease E] [--take LABEL]
       bent scene cast add <scene> <rig file> [--name N] [--at X,Y] [--scale S] [--z Z]
       bent scene cast move <scene> <name> <X,Y> [--scale S] [--z Z]
       bent scene cast turn <scene> <name> <degrees>
       bent scene cast remove <scene> <name>
       bent scene cast depth <scene> <name> <depth>
       bent scene cast run <scene> <name> <speed>|none
       bent scene do <scene> <who> <move> <time> [--by X,Y] [--length S] [--strength F]
       bent scene cast on <scene> <who> <figure>/<part> [--time T]
       bent scene cast off <scene> <who> [--time T]
       bent scene cast inside <scene> <who> <X,Y> <X,Y> ... [--of FIGURE] [--shape oval] [--time T]
       bent scene cast inside <scene> <who> none
       bent scene change <scene> <who>[/<part>] <who> <time>
       bent scene effect add <scene> <effect> <time> [--until T] [--amount A] [--size S] [--at X,Y] [--seed N]
       bent scene effect remove <scene> <name>
       bent scene doctor <scene>
       bent scene beat check <scene>
       bent scene beat snap <scene>
       bent scene camera add <scene> <time> [--at X,Y] [--zoom Z] [--ease E]
       bent scene camera move <scene> <time> <new time>
       bent scene camera delete <scene> <time>

  <who>/<part>  a part of a cast member, as kurd-man/larm; <who> alone is
                the whole member (show: only the keys of that member or part)
  <channel>     turn (degrees), move (X,Y), scale (S or X,Y), show (true or false),
                fade (0 to 1, only the whole member)
  <time>        seconds (1.933), a drawing (d58), a beat of the music (b5,
                b5.5, from b1), or a bar and its beat (2:1, 3:2.5)
  --at X,Y      camera: the stage point in the middle of the frame
  --zoom Z      camera: 1 shows the whole stage, 2 is twice as close
  inside        two points are a box (or an oval), more are a shape, as the frame shows
                them at --time (default 0); --of: the opening moves with that figure
  <effect>      rain, snow, leaves, feathers, smoke, dust, splash (--at: smoke, dust, splash)
  <move>        hop, land, ready, twice, shake, sway, drift, fall, slide, breathe
  --by X,Y      hop, drift: how far it goes, in stage pixels (400,0 is to the right)
  --length S    do: how long the move is; --strength F: 1 is normal
  <speed>       the background goes on and on and runs past, in stage pixels a second:
                900 to the right, -900 to the left; none: it stands still
  <depth>       1 moves with the camera, 0.35 is far away, 0 is fixed
  --ease E      step, linear or inout (default inout, as a pose key of the app)
  --take LABEL  the label of the key (default <part>-pose, as the app)
  --channel C   key pose: the channel of every part (default turn)
  --out FILE    each command that changes the scene: write FILE, not <scene>
                (FILE must be in the folder of <scene>, so the rig paths stay right)
The guide is plan/claude-tools.md.";

/// Runs `bent scene ...`. An empty error means: show the usage.
pub fn main(args: Vec<String>) -> Result<(), String> {
    let a = Args::parse(args)?;
    let pos: Vec<&str> = a.pos.iter().map(String::as_str).collect();
    match pos.as_slice() {
        ["list", words @ ..] => {
            print!("{}", camera::list(Path::new("scenes"), words)?);
            Ok(())
        }
        ["show", scene] => {
            print!("{}", show(Path::new(scene))?);
            Ok(())
        }
        ["show", scene, target] => {
            print!("{}", show_only(Path::new(scene), Some(target))?);
            Ok(())
        }
        ["check", scene] => {
            let problems = check(Path::new(scene))?;
            // What looks wrong is a question for the eye, not an error.
            for l in crate::library::looks(Path::new(scene))? {
                println!("look: {} at {:.2} s: {}", l.who, l.t, l.text);
            }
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
        ["key", "pose", scene, who, t, sets @ ..] if !sets.is_empty() => {
            edit(scene, &a, |s| s.key_pose(who, t, sets, &a))
        }
        ["cast", "add", scene, rig] => edit(scene, &a, |s| s.cast_add(Path::new(rig), &a)),
        ["cast", "move", scene, name, at] => edit(scene, &a, |s| s.cast_move(name, at, &a)),
        ["cast", "turn", scene, name, turn] => edit(scene, &a, |s| s.cast_turn(name, turn)),
        ["cast", "remove", scene, name] => edit(scene, &a, |s| s.cast_remove(name)),
        ["cast", "run", scene, who, v] => edit(scene, &a, |s| {
            let v = match *v {
                "none" => None,
                v => Some(num(v, "speed")? as f32),
            };
            s.together(&a, |st, c, k, _| crate::run::set(st, c, k, who, v))
        }),
        ["cast", "depth", scene, name, d] => edit(scene, &a, |s| s.cast_depth(name, d)),
        ["doctor", scene] => {
            let path = Path::new(scene);
            let mut stage = bentfables::stage::Stage::load(path)?;
            let faults = crate::doctor::faults(&mut stage, &format::load_scene(path)?, path)?;
            for f in &faults {
                println!("{:>6.1} s  {}", f.t, f.text);
            }
            println!("doctor: {} faults", faults.len());
            Ok(())
        }
        ["effect", "add", scene, word, t] => edit(scene, &a, |s| s.effect_add(word, t, &a)),
        ["effect", "remove", scene, label] => edit(scene, &a, |s| s.effect_remove(label)),
        ["beat", "check", scene] => {
            print!("{}", beat_check(Path::new(scene))?);
            Ok(())
        }
        ["beat", "snap", scene] => edit(scene, &a, Edit::beat_snap),
        ["do", scene, who, word, t] => edit(scene, &a, |s| s.ready_move(who, word, t, &a)),
        ["cast", "on", scene, who, host] => edit(scene, &a, |s| {
            s.together(&a, |st, c, k, t| {
                together::put_on(st, c, k, who, Some(host), t)?;
                Ok(format!("cast: {who} sits on {host}"))
            })
        }),
        ["cast", "off", scene, who] => edit(scene, &a, |s| {
            s.together(&a, |st, c, k, t| {
                together::put_on(st, c, k, who, None, t)?;
                Ok(format!("cast: {who} is on its own"))
            })
        }),
        ["cast", "inside", scene, who, "none"] => edit(scene, &a, |s| {
            s.together(&a, |st, c, _, t| {
                together::inside(st, c, who, None, t)?;
                Ok(format!("cast: {who} shows everywhere"))
            })
        }),
        ["cast", "inside", scene, who, points @ ..] => {
            let points = opening(points, &a)?;
            edit(scene, &a, |s| {
                s.together(&a, |st, c, _, t| {
                    together::inside(st, c, who, Some((&points, a.opt("of"))), t)?;
                    Ok(format!("cast: {who} shows only in the opening"))
                })
            })
        }
        ["change", scene, from, into, t] => edit(scene, &a, |s| s.change(from, into, t)),
        ["camera", "add", scene, t] => edit(scene, &a, |s| s.camera_add(t, &a)),
        ["camera", "move", scene, t, to] => edit(scene, &a, |s| s.camera_move(t, to)),
        ["camera", "delete", scene, t] => edit(scene, &a, |s| s.camera_delete(t)),
        [] => Err(String::new()),
        _ => Err(format!("unknown command: bent scene {}", pos.join(" "))),
    }
}

/// The words and the `--` options of a command.
struct Args {
    pos: Vec<String>,
    opts: HashMap<String, String>,
}

use crate::together;
use beats::beat_check;
use cast::opening;

impl Args {
    fn parse(args: Vec<String>) -> Result<Args, String> {
        const OPTS: [&str; 19] = [
            "ease", "take", "out", "name", "at", "scale", "z", "channel", "zoom", "by", "length",
            "strength", "until", "amount", "size", "seed", "of", "time", "shape",
        ];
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
const CHANNELS: [&str; 5] = ["turn", "scale", "move", "show", "fade"];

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
        "fade" => {
            let f = num(v, "fade")?;
            if !(0.0..=1.0).contains(&f) {
                return Err(format!("fade: give 0 (nothing) to 1 (all), not {v}"));
            }
            Ok(json!(round_to(f, 1000.0)))
        }
        _ => Err(format!(
            "unknown channel {ch:?}: give turn, move, scale, show or fade"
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

    /// The beats and bars of the music of the scene.
    fn grid(&self) -> Result<crate::music::Grid, String> {
        let m = self.root.get("music").filter(|m| !m.is_null());
        let m = m.ok_or("a beat or a bar needs music in the scene")?;
        let m: crate::music::Music =
            serde_json::from_value(m.clone()).map_err(|e| format!("music: {e}"))?;
        crate::music::grid(&m)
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

    /// A time in seconds (`1.933`), a drawing (`d58`), a beat of the
    /// music (`b5`, `b5.5`) or a bar and a beat (`2:3`), to 0.001 s. It
    /// must be inside the length of the scene.
    fn time(&self, v: &str) -> Result<f64, String> {
        let t = if let Some(d) = v.strip_prefix('d') {
            num(d, "drawing")? / self.drawn_fps()
        } else if let Some(b) = v.strip_prefix('b') {
            self.grid()?.beat(num(b, "beat")?)
        } else if let Some((bar, beat)) = v.split_once(':') {
            self.grid()?.bar(num(bar, "bar")?, num(beat, "beat")?)
        } else {
            num(v, "time")?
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
