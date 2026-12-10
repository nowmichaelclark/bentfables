//! The timeline under the stage (B-034, D20): every key of the scene.
//! One row for each puppet. A puppet opens to one row for each part, and
//! a part opens to one lane for each channel: turn, squash and stretch,
//! move (and show, if a key shows or hides the part). Pose keys are
//! diamonds, keys of takes are dots, other keys (from a script or by
//! hand) are squares. A click on a key goes to its drawing and picks its
//! part and its channel.

use crate::puppet::{Channel, Session};
use eframe::egui;
use serde_json::Value;
use std::collections::HashSet;

/// The height of one row.
const ROW_H: f32 = 18.0;
/// The width of the names at the left of the lanes.
const NAME_W: f32 = 190.0;
/// The space at each end of a lane, so that a key at 0 s or at the end
/// can be clicked.
const PAD: f32 = 6.0;

/// A lane of one part: a channel, or show.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Lane {
    Turn,
    Scale,
    Move,
    Show,
}

impl Lane {
    const ALL: [Lane; 4] = [Lane::Turn, Lane::Scale, Lane::Move, Lane::Show];

    /// The name of the channel in a key.
    fn key(self) -> &'static str {
        match self {
            Lane::Turn => "turn",
            Lane::Scale => "scale",
            Lane::Move => "move",
            Lane::Show => "show",
        }
    }
    fn name(self) -> &'static str {
        match self {
            Lane::Turn => "turn",
            Lane::Scale => "squash and stretch",
            Lane::Move => "move",
            Lane::Show => "show",
        }
    }
    fn channel(self) -> Option<Channel> {
        match self {
            Lane::Turn => Some(Channel::Turn),
            Lane::Scale => Some(Channel::Scale),
            Lane::Move => Some(Channel::Move),
            Lane::Show => None,
        }
    }
}

/// How a key was made.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Kind {
    /// K set it on a pose (its take label ends in `-pose`).
    Pose,
    /// A take recorded it while the scene played.
    Take,
    /// No take label: a script or a hand wrote it.
    Plain,
}

impl Kind {
    fn of(take: Option<&str>) -> Kind {
        match take {
            Some(t) if t.ends_with("-pose") => Kind::Pose,
            Some(_) => Kind::Take,
            None => Kind::Plain,
        }
    }
    fn name(self) -> &'static str {
        match self {
            Kind::Pose => "pose",
            Kind::Take => "take",
            Kind::Plain => "key",
        }
    }
}

/// One key in one lane.
#[derive(Debug, Clone)]
pub struct Mark {
    pub t: f32,
    pub lane: Lane,
    pub kind: Kind,
    /// The value and the take label, for the tip.
    tip: String,
}

/// The keys of one part, or of a whole puppet (`part` none).
#[derive(Debug, Clone)]
pub struct Track {
    pub part: Option<String>,
    pub marks: Vec<Mark>,
}

/// One puppet and the tracks of its keys.
#[derive(Debug, Clone)]
pub struct Puppet {
    pub who: String,
    /// The whole puppet first (if it has keys), then the parts in pick
    /// order, then keyed parts that cannot be picked.
    pub tracks: Vec<Track>,
}

/// Reads the keys into puppets and tracks. `members` gives the order of
/// the puppets and `parts` the parts that can be picked, as
/// (member, part). Every part that can be picked gets a track, also with
/// no keys.
pub fn model(keys: &[Value], members: &[String], parts: &[(String, String)]) -> Vec<Puppet> {
    let mut out: Vec<Puppet> = Vec::new();
    let puppet = |out: &mut Vec<Puppet>, who: &str| -> usize {
        match out.iter().position(|p| p.who == who) {
            Some(i) => i,
            None => {
                out.push(Puppet {
                    who: who.to_string(),
                    tracks: vec![Track {
                        part: None,
                        marks: Vec::new(),
                    }],
                });
                out.len() - 1
            }
        }
    };
    for m in members {
        if parts.iter().any(|(w, _)| w == m) {
            puppet(&mut out, m);
        }
    }
    for (who, part) in parts {
        let i = puppet(&mut out, who);
        out[i].tracks.push(Track {
            part: Some(part.clone()),
            marks: Vec::new(),
        });
    }
    for k in keys.iter().filter_map(Value::as_object) {
        let (Some(who), Some(t)) = (
            k.get("who").and_then(Value::as_str),
            k.get("t").and_then(Value::as_f64),
        ) else {
            continue;
        };
        let part = k.get("part").and_then(Value::as_str).map(str::to_string);
        let take = k.get("take").and_then(Value::as_str);
        let i = puppet(&mut out, who);
        let tracks = &mut out[i].tracks;
        let ti = match tracks.iter().position(|tr| tr.part == part) {
            Some(ti) => ti,
            None => {
                tracks.push(Track {
                    part: part.clone(),
                    marks: Vec::new(),
                });
                tracks.len() - 1
            }
        };
        for lane in Lane::ALL {
            let Some(v) = k.get(lane.key()) else { continue };
            let mut tip = format!("{} {}", lane.name(), short(v));
            if let Some(take) = take {
                tip += &format!(", {take}");
            }
            tracks[ti].marks.push(Mark {
                t: t as f32,
                lane,
                kind: Kind::of(take),
                tip,
            });
        }
    }
    for p in &mut out {
        // The whole puppet keeps its track only with keys.
        p.tracks
            .retain(|tr| tr.part.is_some() || !tr.marks.is_empty());
        for tr in &mut p.tracks {
            tr.marks.sort_by(|a, b| a.t.total_cmp(&b.t));
        }
    }
    out
}

/// A value of a key as short text.
fn short(v: &Value) -> String {
    match v {
        Value::Array(a) => {
            let n: Vec<String> = a.iter().map(short).collect();
            format!("[{}]", n.join(", "))
        }
        Value::Number(n) => n.to_string(),
        other => other.to_string(),
    }
}

/// The name of a track: the part, or "all of" the puppet.
fn track_name(who: &str, part: Option<&str>) -> String {
    match part {
        Some(p) => p.to_string(),
        None => format!("all of {who}"),
    }
}

/// The name of a key for the window tests and for screen readers, such
/// as "larm of kurd-man, turn key at 1.93 s (pose)".
pub fn key_label(who: &str, part: Option<&str>, m: &Mark) -> String {
    let target = match part {
        Some(p) => format!("{p} of {who}"),
        None => format!("all of {who}"),
    };
    format!(
        "{target}, {} key at {:.2} s ({})",
        m.lane.key(),
        m.t,
        m.kind.name()
    )
}

/// A click on a key: go to its drawing, and pick its part and channel.
pub struct GoTo {
    pub t: f32,
    pub who: String,
    pub part: Option<String>,
    pub ch: Option<Channel>,
}

impl GoTo {
    pub fn apply(&self, s: &mut Session) {
        s.go_to_key(self.t, &self.who, self.part.as_deref(), self.ch);
    }
}

/// The state of the timeline panel.
#[derive(Default)]
pub struct Timeline {
    /// The model, and the keys version and scene that it was made from.
    cache: Option<(usize, std::path::PathBuf, Vec<Puppet>)>,
    /// The rows that are open, as "who" and "who/part".
    open: HashSet<String>,
    /// The rows that were closed by hand (puppets are open at first).
    closed: HashSet<String>,
    /// Show only the picked part.
    alone: bool,
    /// Show every part, also parts with no keys.
    every: bool,
    /// Show one lane only.
    only: Option<Lane>,
}

/// What a row shows.
enum Row<'a> {
    Puppet(&'a Puppet),
    Track(&'a Puppet, &'a Track),
    Lane(&'a Puppet, &'a Track, Lane),
}

impl Timeline {
    /// Forgets the scene, for a new one.
    pub fn forget(&mut self) {
        self.cache = None;
    }

    fn is_open(&self, id: &str, puppet: bool) -> bool {
        if puppet {
            !self.closed.contains(id)
        } else {
            self.open.contains(id)
        }
    }

    fn toggle(&mut self, id: &str, puppet: bool) {
        let set = if puppet {
            &mut self.closed
        } else {
            &mut self.open
        };
        if !set.remove(id) {
            set.insert(id.to_string());
        }
    }

    /// Shows the panel. Returns a key that was clicked.
    pub fn show(&mut self, ui: &mut egui::Ui, s: &Session) -> Option<GoTo> {
        let fresh =
            matches!(&self.cache, Some((v, p, _)) if *v == s.keys_version() && *p == s.scene);
        if !fresh {
            let m = model(&s.keys_json(), &s.members(), &s.parts());
            self.cache = Some((s.keys_version(), s.scene.clone(), m));
        }
        let puppets = self.cache.as_ref().map(|c| c.2.clone()).unwrap_or_default();
        let picked = s.picked_target();
        self.bar(ui, &puppets);

        // The rows that show now.
        let mut rows: Vec<Row> = Vec::new();
        for p in &puppets {
            let tracks: Vec<&Track> = p
                .tracks
                .iter()
                .filter(|tr| {
                    let is_picked = picked
                        .as_ref()
                        .is_some_and(|(w, part)| *w == p.who && *part == tr.part);
                    if self.alone {
                        return is_picked;
                    }
                    self.every || is_picked || tr.marks.iter().any(|m| self.lane_shows(m.lane))
                })
                .collect();
            if tracks.is_empty() {
                continue;
            }
            rows.push(Row::Puppet(p));
            if !self.is_open(&p.who, true) {
                continue;
            }
            for tr in tracks {
                rows.push(Row::Track(p, tr));
                let id = format!("{}/{}", p.who, tr.part.as_deref().unwrap_or(""));
                if self.is_open(&id, false) {
                    for lane in Lane::ALL {
                        let has = tr.marks.iter().any(|m| m.lane == lane);
                        let main = lane != Lane::Show;
                        if self.lane_shows(lane)
                            && (has || (main && self.only.is_some()) || (main && self.every))
                        {
                            rows.push(Row::Lane(p, tr, lane));
                        }
                    }
                }
            }
        }

        let (t_now, length) = s.time();
        let length = length.max(1e-3);
        let fps = s.fps();
        let mut go = None;
        let mut toggles: Vec<(String, bool)> = Vec::new();
        egui::ScrollArea::vertical()
            .auto_shrink([false, false])
            .show(ui, |ui| {
                ui.spacing_mut().item_spacing.y = 1.0;
                let ruler = self.ruler(ui, length);
                let lanes_x = (ruler.left(), ruler.right());
                let x_of =
                    |t: f32| lanes_x.0 + (t / length).clamp(0.0, 1.0) * (lanes_x.1 - lanes_x.0);
                let top = ruler.top();
                let mut bottom = ruler.bottom();
                for (ri, row) in rows.iter().enumerate() {
                    let (rect, _) = ui.allocate_exact_size(
                        egui::vec2(ui.available_width(), ROW_H),
                        egui::Sense::hover(),
                    );
                    bottom = rect.bottom();
                    let name = egui::Rect::from_min_size(rect.min, egui::vec2(NAME_W, ROW_H));
                    let lane_rect = egui::Rect::from_min_max(
                        egui::pos2(lanes_x.0 - PAD, rect.top()),
                        egui::pos2(lanes_x.1 + PAD, rect.bottom()),
                    );
                    let (p, track, lane) = match row {
                        Row::Puppet(p) => (*p, None, None),
                        Row::Track(p, tr) => (*p, Some(*tr), None),
                        Row::Lane(p, tr, l) => (*p, Some(*tr), Some(*l)),
                    };
                    let is_picked = track.is_some()
                        && picked.as_ref().is_some_and(|(w, part)| {
                            *w == p.who && Some(part) == track.map(|t| &t.part)
                        });
                    let bg = if is_picked {
                        ui.visuals().selection.bg_fill.gamma_multiply(0.35)
                    } else if ri % 2 == 0 {
                        ui.visuals().faint_bg_color
                    } else {
                        egui::Color32::TRANSPARENT
                    };
                    ui.painter().rect_filled(lane_rect, 0.0, bg);
                    // The name, with a button to open the row.
                    match row {
                        Row::Puppet(p) => {
                            let open = self.is_open(&p.who, true);
                            let text = format!("{} {}", if open { "-" } else { "+" }, p.who);
                            let b =
                                egui::Button::new(egui::RichText::new(text).strong()).frame(false);
                            if ui.put(name.shrink2(egui::vec2(2.0, 0.0)), b).clicked() {
                                toggles.push((p.who.clone(), true));
                            }
                        }
                        Row::Track(p, tr) => {
                            let id = format!("{}/{}", p.who, tr.part.as_deref().unwrap_or(""));
                            let open = self.is_open(&id, false);
                            let text = format!(
                                "{} {}",
                                if open { "-" } else { "+" },
                                track_name(&p.who, tr.part.as_deref())
                            );
                            let at = name.with_min_x(name.left() + 14.0);
                            if ui.put(at, egui::Button::new(text).frame(false)).clicked() {
                                toggles.push((id, false));
                            }
                        }
                        Row::Lane(_, _, l) => {
                            let at = name.with_min_x(name.left() + 40.0);
                            ui.put(at, egui::Label::new(egui::RichText::new(l.name()).weak()));
                        }
                    }
                    // The keys of the row: all the keys of the puppet or the
                    // part, or the keys of one lane.
                    let marks: Vec<(Option<&str>, &Mark)> = match row {
                        Row::Puppet(p) => p
                            .tracks
                            .iter()
                            .flat_map(|tr| tr.marks.iter().map(|m| (tr.part.as_deref(), m)))
                            .filter(|(_, m)| self.lane_shows(m.lane))
                            .collect(),
                        Row::Track(_, tr) => tr
                            .marks
                            .iter()
                            .filter(|m| self.lane_shows(m.lane))
                            .map(|m| (tr.part.as_deref(), m))
                            .collect(),
                        Row::Lane(_, tr, l) => tr
                            .marks
                            .iter()
                            .filter(|m| m.lane == *l)
                            .map(|m| (tr.part.as_deref(), m))
                            .collect(),
                    };
                    let in_lane = lane.is_some();
                    for (mi, (part, m)) in marks.into_iter().enumerate() {
                        let x = x_of(m.t);
                        let c = egui::pos2(x, rect.center().y);
                        let hit = egui::Rect::from_center_size(c, egui::vec2(10.0, ROW_H));
                        let id = ui.scope_id().with(("key", ri, mi));
                        let r = ui.interact(hit, id, egui::Sense::click());
                        if in_lane {
                            let label = key_label(&p.who, part, m);
                            r.widget_info(|| {
                                egui::WidgetInfo::labeled(egui::Role::Button, true, &label)
                            });
                        }
                        let now = (m.t * fps).round() == (t_now * fps).round();
                        let colour = if now {
                            egui::Color32::from_rgb(230, 60, 40)
                        } else if r.hovered() {
                            ui.visuals().strong_text_color()
                        } else if in_lane || matches!(row, Row::Track(..)) {
                            ui.visuals().text_color()
                        } else {
                            ui.visuals().weak_text_color()
                        };
                        paint_mark(ui.painter(), c, m.kind, colour);
                        let tip =
                            format!("{} at {:.2} s: {}", track_name(&p.who, part), m.t, m.tip);
                        if r.on_hover_text(tip).clicked() {
                            go = Some(GoTo {
                                t: m.t,
                                who: p.who.clone(),
                                part: part.map(str::to_string),
                                ch: m.lane.channel(),
                            });
                        }
                    }
                }
                // The playhead: the drawing on the stage now.
                let x = x_of(t_now);
                ui.painter().line_segment(
                    [egui::pos2(x, top), egui::pos2(x, bottom)],
                    egui::Stroke::new(1.5, egui::Color32::from_rgb(230, 60, 40)),
                );
            });
        for (id, puppet) in toggles {
            self.toggle(&id, puppet);
        }
        go
    }

    fn lane_shows(&self, lane: Lane) -> bool {
        self.only.is_none_or(|o| o == lane)
    }

    /// The buttons above the rows.
    fn bar(&mut self, ui: &mut egui::Ui, puppets: &[Puppet]) {
        ui.horizontal(|ui| {
            ui.strong("Timeline");
            if ui.button("Open all").clicked() {
                self.closed.clear();
                for p in puppets {
                    for tr in &p.tracks {
                        self.open
                            .insert(format!("{}/{}", p.who, tr.part.as_deref().unwrap_or("")));
                    }
                }
            }
            if ui.button("Close all").clicked() {
                self.open.clear();
                self.closed = puppets.iter().map(|p| p.who.clone()).collect();
            }
            ui.separator();
            ui.checkbox(&mut self.alone, "The picked part alone");
            ui.checkbox(&mut self.every, "Every part");
            ui.separator();
            ui.selectable_value(&mut self.only, None, "All keys");
            ui.selectable_value(&mut self.only, Some(Lane::Turn), "Only turns");
            ui.selectable_value(&mut self.only, Some(Lane::Scale), "Only squash and stretch");
            ui.selectable_value(&mut self.only, Some(Lane::Move), "Only moves");
            ui.separator();
            // The legend, with the same marks as the lanes.
            for (kind, word) in [
                (Kind::Pose, "pose"),
                (Kind::Take, "take"),
                (Kind::Plain, "other key"),
            ] {
                let (r, _) = ui.allocate_exact_size(egui::vec2(12.0, ROW_H), egui::Sense::hover());
                paint_mark(ui.painter(), r.center(), kind, ui.visuals().text_color());
                ui.weak(word);
            }
        });
    }

    /// The row of seconds above the lanes. Returns the rect of the time
    /// axis: from 0 s at the left to the length at the right.
    fn ruler(&self, ui: &mut egui::Ui, length: f32) -> egui::Rect {
        let (rect, _) = ui.allocate_exact_size(
            egui::vec2(ui.available_width(), ROW_H),
            egui::Sense::hover(),
        );
        let axis = egui::Rect::from_min_max(
            egui::pos2(rect.left() + NAME_W + PAD, rect.top()),
            egui::pos2(rect.right() - PAD - 4.0, rect.bottom()),
        );
        let painter = ui.painter();
        let colour = ui.visuals().weak_text_color();
        // A tick each second, with a number every few seconds so that the
        // numbers do not touch.
        let per_s = axis.width() / length;
        let every = [1, 2, 5, 10, 30, 60]
            .into_iter()
            .find(|&n| per_s * n as f32 >= 36.0)
            .unwrap_or(120);
        let mut s = 0;
        while s as f32 <= length + 1e-3 {
            let x = axis.left() + s as f32 * per_s;
            let tall = s % every == 0;
            let y0 = if tall {
                axis.top() + 9.0
            } else {
                axis.bottom() - 4.0
            };
            painter.line_segment(
                [egui::pos2(x, y0), egui::pos2(x, axis.bottom())],
                egui::Stroke::new(1.0, colour),
            );
            if tall {
                painter.text(
                    egui::pos2(x + 2.0, axis.top()),
                    egui::Align2::LEFT_TOP,
                    format!("{s} s"),
                    egui::FontId::proportional(10.0),
                    colour,
                );
            }
            s += 1;
        }
        axis
    }
}

/// Paints a key: a diamond for a pose, a dot for a take, a square for
/// another key.
fn paint_mark(p: &egui::Painter, c: egui::Pos2, kind: Kind, colour: egui::Color32) {
    match kind {
        Kind::Pose => {
            let r = 5.0;
            let pts = vec![
                egui::pos2(c.x, c.y - r),
                egui::pos2(c.x + r, c.y),
                egui::pos2(c.x, c.y + r),
                egui::pos2(c.x - r, c.y),
            ];
            p.add(egui::Shape::convex_polygon(pts, colour, egui::Stroke::NONE));
        }
        Kind::Take => {
            p.circle_filled(c, 2.5, colour);
        }
        Kind::Plain => {
            let r = egui::Rect::from_center_size(c, egui::vec2(7.0, 7.0));
            p.rect_filled(r, 0.0, colour);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn keys_go_into_lanes_by_part_and_channel() {
        let keys = vec![
            json!({"t": 2.0, "who": "s", "part": "jaw", "turn": 5.0, "take": "jaw-pose"}),
            json!({"t": 1.0, "who": "s", "part": "jaw", "turn": 1.0, "take": "jaw-1"}),
            json!({"t": 1.0, "who": "s", "part": "jaw", "move": [1, 2], "scale": 1.1}),
            json!({"t": 3.0, "who": "s", "move": [4, 0], "take": "s-pose"}),
        ];
        let parts = vec![("s".into(), "body".into()), ("s".into(), "jaw".into())];
        let m = model(&keys, &["bg".into(), "s".into()], &parts);
        assert_eq!(m.len(), 1, "a member with no parts and no keys has no row");
        let names: Vec<_> = m[0].tracks.iter().map(|t| t.part.clone()).collect();
        assert_eq!(names, [None, Some("body".into()), Some("jaw".into())]);
        let jaw = &m[0].tracks[2];
        let got: Vec<_> = jaw.marks.iter().map(|k| (k.t, k.lane, k.kind)).collect();
        assert_eq!(
            got,
            [
                (1.0, Lane::Turn, Kind::Take),
                (1.0, Lane::Scale, Kind::Plain),
                (1.0, Lane::Move, Kind::Plain),
                (2.0, Lane::Turn, Kind::Pose),
            ]
        );
        assert_eq!(m[0].tracks[0].marks[0].lane, Lane::Move);
    }
}
