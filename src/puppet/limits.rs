//! Limits, the range of motion of a joint (B-014, D13): the rig file,
//! the limits log, the edges in the window, and the Session's limit work.

use super::*;

/// The range of motion of one joint in the window (B-014, D13).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Limit {
    pub lo: f32,
    pub hi: f32,
    /// Locked: a take and a pose stop at the limit. Unlocked: the part
    /// can move past it. A save writes the lock into the rig (B-017).
    pub locked: bool,
}

/// `v` plus or minus whole turns, so that it is at most half a turn from
/// `near`. A turn of -381.8 near 0 is -21.8: the part looks the same, but
/// it does not spin a whole turn on the way from the rest turn (B-024).
pub fn wrap_near(v: f32, near: f32) -> f32 {
    v - ((v - near) / 360.0).round() * 360.0
}

impl Limit {
    /// The middle of the limit.
    pub fn mid(&self) -> f32 {
        (self.lo + self.hi) / 2.0
    }

    /// The same limit moved by whole turns, so that its middle is at most
    /// half a turn from the rest turn (0).
    pub fn normal(self) -> Limit {
        let shift = wrap_near(self.mid(), 0.0) - self.mid();
        Limit {
            lo: self.lo + shift,
            hi: self.hi + shift,
            ..self
        }
    }

    /// The turn that a pose near `v` is held to: `v` moved by whole turns
    /// to near the middle of the limit.
    pub fn near_turn(l: Option<Limit>, v: f32) -> f32 {
        wrap_near(v, l.map_or(0.0, |l| l.mid()))
    }

    /// The edge that `v` is past, if it is outside the limit.
    pub fn past(&self, v: f32) -> Option<Edge> {
        if v < self.lo {
            Some(Edge::Lo)
        } else if v > self.hi {
            Some(Edge::Hi)
        } else {
            None
        }
    }

    pub fn clamp(&self, v: f32) -> f32 {
        if self.locked {
            v.clamp(self.lo, self.hi)
        } else {
            v
        }
    }

    /// The limit after N: the edge nearer to `v` moves to `v`, and the
    /// limit locks. Without a limit, the new limit goes from the rest
    /// turn (0) to `v`. Values are rounded to 0.1 degree.
    pub fn set_near(old: Option<Limit>, v: f32) -> Limit {
        let v = (v * 10.0).round() / 10.0;
        let (lo, hi) = match old {
            None => (v.min(0.0), v.max(0.0)),
            Some(l) if v <= l.lo => (v, l.hi),
            Some(l) if v >= l.hi => (l.lo, v),
            Some(l) if v - l.lo < l.hi - v => (v, l.hi),
            Some(l) => (l.lo, v),
        };
        Limit {
            lo,
            hi,
            locked: true,
        }
    }
}

/// A number for a JSON file: a whole number has no ".0".
pub(super) fn num(v: f32) -> Value {
    let v = (v as f64 * 10.0).round() / 10.0;
    if v.fract() == 0.0 {
        json!(v as i64)
    } else {
        json!(v)
    }
}

/// Sets the `limit` and the lock of named parts in a rig file's JSON.
/// `limit_unlocked` is written only when the limit is unlocked. Other
/// fields stay.
pub fn set_rig_limits(rig: &mut Value, changes: &[(String, Option<Limit>)]) {
    let Some(parts) = rig.get_mut("parts").and_then(Value::as_array_mut) else {
        return;
    };
    for part in parts.iter_mut().filter_map(Value::as_object_mut) {
        let name = part.get("name").and_then(Value::as_str).unwrap_or("");
        match changes.iter().find(|c| c.0 == name) {
            Some((_, Some(l))) => {
                part.insert("limit".into(), json!([num(l.lo), num(l.hi)]));
                if l.locked {
                    part.remove("limit_unlocked");
                } else {
                    part.insert("limit_unlocked".into(), json!(true));
                }
            }
            // No limit (D34): the joint turns freely.
            Some((_, None)) => {
                part.remove("limit");
                part.remove("limit_unlocked");
            }
            None => {}
        }
    }
}

/// Writes the new limits into a rig file, in the layout of `bent cut`.
pub(super) fn save_rig_limits(
    path: &Path,
    changes: &[(String, Option<Limit>)],
) -> Result<(), String> {
    let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
    let mut rig: Value =
        serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
    set_rig_limits(&mut rig, changes);
    let out = serde_json::to_string_pretty(&rig).map_err(|e| e.to_string())? + "\n";
    let tmp = path.with_extension("json.tmp");
    std::fs::write(&tmp, out).map_err(|e| format!("{}: {e}", tmp.display()))?;
    std::fs::rename(&tmp, path).map_err(|e| format!("{}: {e}", path.display()))
}

/// The date (year, month, day) of a day count from 1970-01-01, in the
/// proleptic Gregorian calendar (Howard Hinnant's `civil_from_days`).
pub fn civil(days: i64) -> (i64, u32, u32) {
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z.rem_euclid(146_097);
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = (doy - (153 * mp + 2) / 5 + 1) as u32;
    let m = if mp < 10 { mp + 3 } else { mp - 9 } as u32;
    (yoe + era * 400 + i64::from(m <= 2), m, d)
}

/// Today's date (UTC), as 2026-12-08.
pub(crate) fn today() -> String {
    let secs = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_secs());
    let (y, m, d) = civil((secs / 86_400) as i64);
    format!("{y}-{m:02}-{d:02}")
}

pub(super) fn range(l: Option<Limit>) -> String {
    match l {
        Some(l) if l.locked => format!("{} to {}", num(l.lo), num(l.hi)),
        Some(l) => format!("{} to {}, unlocked", num(l.lo), num(l.hi)),
        None => "none".into(),
    }
}

/// One row of the table "Mikey's changes" in `plan/limits-log.md`.
pub fn log_row(
    date: &str,
    rig: &str,
    joint: &str,
    before: Option<Limit>,
    after: Option<Limit>,
) -> String {
    format!(
        "| {date} | {rig} | {joint} | {} | {} |\n",
        range(before),
        range(after)
    )
}

/// `plan/limits-log.md` in the folder of the scene or a folder above it.
pub(super) fn find_log(scene: &Path) -> Option<PathBuf> {
    let dir = std::fs::canonicalize(scene).ok()?;
    dir.ancestors()
        .map(|a| a.join("plan/limits-log.md"))
        .find(|p| p.is_file())
}

/// The rig file of a joint and its limit in that file.
pub(super) type RigLimit = (PathBuf, Option<Limit>);
/// The new limits of the parts of one rig file.
pub(super) type RigChanges = (PathBuf, Vec<(String, Option<Limit>)>);

/// The limits of the joints, as the rig files give them.
pub(super) fn rig_limits(
    scene: &Path,
    cast: &[format::Member],
    stage: &Stage,
    joints: &[Joint],
) -> Result<Vec<RigLimit>, String> {
    let mut out = Vec::new();
    for j in joints {
        let m = cast
            .iter()
            .find(|m| m.name == stage.cast[j.member].name)
            .ok_or(format!("no cast member {:?}", j.who))?;
        let path = format::beside(scene, &m.rig);
        let rig = format::load_rig(&path)?;
        let limit = rig.parts.iter().find(|p| p.name == j.name).and_then(|p| {
            p.limit.map(|[lo, hi]| {
                Limit {
                    lo,
                    hi,
                    locked: !p.limit_unlocked,
                }
                .normal()
            })
        });
        out.push((path, limit));
    }
    Ok(out)
}

/// Writes each limit that changed into its rig file and adds a row to
/// `plan/limits-log.md` for it. Returns the number of changed limits.
pub(super) fn save_limits(
    scene: &Path,
    joints: &[Joint],
    saved: &mut [RigLimit],
    limits: &[Option<Limit>],
) -> Result<usize, String> {
    let mut by_rig: Vec<RigChanges> = Vec::new();
    let mut rows = String::new();
    let date = today();
    for (k, j) in joints.iter().enumerate() {
        let now = limits[k];
        let (path, before) = &saved[k];
        if *before == now
            || by_rig
                .iter()
                .any(|(p, c)| p == path && c.iter().any(|c| c.0 == j.name))
        {
            continue;
        }
        let rig = path.file_name().map_or(String::new(), |f| {
            f.to_string_lossy()
                .trim_end_matches(".rig.json")
                .to_string()
        });
        rows += &log_row(&date, &rig, &j.name, *before, now);
        match by_rig.iter_mut().find(|(p, _)| p == path) {
            Some((_, c)) => c.push((j.name.clone(), now)),
            None => by_rig.push((path.clone(), vec![(j.name.clone(), now)])),
        }
    }
    let n = by_rig.iter().map(|(_, c)| c.len()).sum();
    for (path, changes) in &by_rig {
        save_rig_limits(path, changes)?;
        for (k, j) in joints.iter().enumerate() {
            if &saved[k].0 == path
                && let Some((_, now)) = changes.iter().find(|c| c.0 == j.name)
            {
                saved[k].1 = *now;
            }
        }
    }
    if !rows.is_empty() {
        match find_log(scene) {
            Some(log) => {
                use std::io::Write;
                let mut f = std::fs::OpenOptions::new()
                    .append(true)
                    .open(&log)
                    .map_err(|e| format!("{}: {e}", log.display()))?;
                f.write_all(rows.as_bytes())
                    .map_err(|e| format!("{}: {e}", log.display()))?;
            }
            None => eprint!("bent: no plan/limits-log.md; the changes:\n{rows}"),
        }
    }
    Ok(n)
}

/// One edge of a limit: the lowest or the highest turn.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Edge {
    Lo,
    Hi,
}

impl Limit {
    /// The limit with `edge` moved to the turn `v`, rounded to a whole
    /// degree. An edge cannot pass the other edge. The lock stays.
    pub fn with_edge(self, edge: Edge, v: f32) -> Limit {
        let v = v.round();
        match edge {
            Edge::Lo => Limit {
                lo: v.min(self.hi),
                ..self
            },
            Edge::Hi => Limit {
                hi: v.max(self.lo),
                ..self
            },
        }
    }
}

/// The places of the two limit lines on the picture. The part points
/// from its pin to its centre at the turn `cur`, at the angle `now`.
#[derive(Debug, Clone, Copy)]
pub struct Edges {
    pub(super) pin: (f32, f32),
    pub(super) now: f32,
    pub(super) cur: f32,
    /// -1 for a mirrored part.
    pub(super) sign: f32,
    pub(super) len: f32,
    pub(super) lo: f32,
    pub(super) hi: f32,
}

/// A press this near a limit line (in picture pixels) takes the line.
pub(super) const EDGE_REACH: f32 = 8.0;
/// The lines start this far from the pin, so the pin ring stays clear.
pub(super) const EDGE_GAP: f32 = 6.0;

impl Edges {
    pub(super) fn new(pin: (f32, f32), c: (f32, f32), cur: f32, l: Limit, sign: f32) -> Edges {
        let (dx, dy) = (c.0 - pin.0, c.1 - pin.1);
        Edges {
            pin,
            now: dy.atan2(dx),
            cur,
            sign,
            len: (dx * dx + dy * dy).sqrt().max(60.0) * 1.2,
            lo: l.lo,
            hi: l.hi,
        }
    }

    /// The screen angle of the line at the turn `v`. y goes down, so a
    /// larger angle turns clockwise on the screen.
    pub(super) fn angle(&self, v: f32) -> f32 {
        self.now + self.sign * (v - self.cur).to_radians()
    }

    /// The turn at which the part points at (x, y), or None at the pin.
    pub(super) fn turn_at(&self, x: f32, y: f32) -> Option<f32> {
        let (dx, dy) = (x - self.pin.0, y - self.pin.1);
        if dx * dx + dy * dy < EDGE_GAP * EDGE_GAP {
            return None;
        }
        let mut d = dy.atan2(dx) - self.now;
        d = (d + std::f32::consts::PI).rem_euclid(std::f32::consts::TAU) - std::f32::consts::PI;
        Some(self.cur + self.sign * d.to_degrees())
    }

    /// The edge whose line (or the dot at its end) is near (x, y).
    pub(super) fn hit(&self, x: f32, y: f32) -> Option<Edge> {
        let dist = |v: f32| {
            let a = self.angle(v);
            let (ux, uy) = (a.cos(), a.sin());
            let (dx, dy) = (x - self.pin.0, y - self.pin.1);
            let along = (dx * ux + dy * uy).clamp(EDGE_GAP, self.len);
            let (ex, ey) = (dx - along * ux, dy - along * uy);
            (ex * ex + ey * ey).sqrt()
        };
        let (dlo, dhi) = (dist(self.lo), dist(self.hi));
        let (e, d) = if dlo <= dhi {
            (Edge::Lo, dlo)
        } else {
            (Edge::Hi, dhi)
        };
        (d <= EDGE_REACH).then_some(e)
    }
}

impl Session {
    /// Sets the limit of joint `ji` in the window. The same part of the
    /// same rig in another cast member gets the same limit.
    pub(super) fn set_limit(&mut self, ji: usize, l: Limit) {
        let name = self.joints[ji].name.clone();
        for (k, other) in self.joints.iter().enumerate() {
            if other.name == name && self.saved[k].0 == self.saved[ji].0 {
                self.limits[k] = Some(l);
            }
        }
        let state = if l.locked { "locked" } else { "unlocked" };
        self.note = format!(
            "limit of {name}: {} to {} degrees, {state}",
            num(l.lo),
            num(l.hi)
        );
        self.keys_version += 1;
    }

    /// Takes the limit of joint `ji` away (D34), also in the other cast
    /// members with the same rig. A save takes it out of the rig file.
    pub(super) fn clear_limit(&mut self, ji: usize) {
        let name = self.joints[ji].name.clone();
        for (k, other) in self.joints.iter().enumerate() {
            if other.name == name && self.saved[k].0 == self.saved[ji].0 {
                self.limits[k] = None;
            }
        }
        self.note = format!("{name} has no limit now: it turns freely (Z puts it back)");
        self.keys_version += 1;
    }

    /// The edge of the limit of the picked joint near the picture point
    /// (x, y), if the limit lines show and the point is on one of them.
    /// The app uses it to show a hand over a line.
    pub fn edge_at(&self, x: f32, y: f32) -> Option<Edge> {
        if !self.tools || self.limits.get(self.ji).copied().flatten().is_none() {
            return None;
        }
        self.edges?.hit(x, y)
    }

    /// True while Mikey drags an edge of a limit.
    pub fn dragging_edge(&self) -> bool {
        self.edge_drag.is_some()
    }
}
