//! The parts of a cut-out (B-021): the second step of Cut out. Mikey draws
//! the outline of each part on the cut figure and places the pin of its
//! joint. The parts are the `parts` list of `cut.json` (`plan/format.md`,
//! "A figure from a photo"), in picture pixels. `bent cut parts` cuts them.
//!
//! A new figure starts with one part, `body`, that is "the rest": all of
//! the figure that no outline has. So Mikey draws only the parts that
//! move. Fields that the app does not edit (`pad_px`, a paper `shape`)
//! stay as they are in `cut.json`.

use eframe::egui;
use serde_json::{Map, Value, json};

/// The colours of the outlines, one for each part in turn.
const COLOURS: [(u8, u8, u8); 8] = [
    (80, 200, 255),
    (255, 200, 60),
    (120, 230, 110),
    (255, 110, 200),
    (190, 140, 255),
    (255, 150, 80),
    (90, 230, 210),
    (240, 240, 120),
];
/// A press this near a point (screen px) picks the point.
const NEAR: f32 = 8.0;

#[derive(Clone, Debug, PartialEq)]
pub enum Outline {
    Points(Vec<(f64, f64)>),
    /// All of the figure that no other outline has.
    Rest,
    /// A plain paper shape: edit it in cut.json.
    Shape,
}

/// What fills the hole that a part leaves in the part below it (B-026,
/// D18). cut.json: no `patch`, a grey, or `false`.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub enum Patch {
    /// A paper patch, its grey picked from around the hole.
    #[default]
    Picked,
    /// A paper patch of this grey (0 black, 1 white).
    Grey(f64),
    /// No patch: the hole stays open.
    Open,
}

impl Patch {
    fn from_json(v: &Value) -> Patch {
        match v {
            Value::Bool(false) => Patch::Open,
            v => v.as_f64().map_or(Patch::Picked, Patch::Grey),
        }
    }

    fn to_json(self) -> Option<Value> {
        match self {
            Patch::Picked => None,
            Patch::Grey(g) => Some(json!((g.clamp(0.0, 1.0) * 100.0).round() / 100.0)),
            Patch::Open => Some(json!(false)),
        }
    }
}

#[derive(Clone, Debug, PartialEq)]
pub struct Part {
    pub name: String,
    pub parent: Option<String>,
    pub pin: Option<(f64, f64)>,
    pub outline: Outline,
    /// The draw order: a higher `z` draws on top.
    pub z: f64,
    /// The patch under the part, if it was cut out of the part below.
    pub patch: Patch,
    /// The part as cut.json has it, for the fields the app does not edit.
    pub kept: Map<String, Value>,
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Tool {
    Outline,
    Pin,
}

pub struct Parts {
    pub list: Vec<Part>,
    pub sel: usize,
    pub tool: Tool,
    undo: Vec<Vec<Part>>,
    /// The list as it was at the last save.
    saved: Vec<Part>,
    /// The point that the mouse drags (part, point), or the pin (None).
    drag: Option<Option<usize>>,
    /// The limits that the rig has, by part name, to show them.
    pub limits: Vec<(String, String)>,
    /// The patches of the last cut: the part above the hole, and the grey.
    pub patches: Vec<(String, f64)>,
}

fn num_pair(v: &Value) -> Option<(f64, f64)> {
    Some((v.get(0)?.as_f64()?, v.get(1)?.as_f64()?))
}

/// A whole number as a JSON integer, so that cut.json stays readable.
fn int(v: f64) -> Value {
    json!(v.round() as i64)
}

/// A good part name: a to z, 0 to 9, `_` and `-`.
pub fn good_part_name(n: &str) -> bool {
    !n.is_empty()
        && n.chars()
            .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '_' || c == '-')
}

impl Parts {
    /// The parts of cut.json. With none, one `body` part that is the rest.
    pub fn from_cut(cut: &Value) -> Parts {
        let mut list = Vec::new();
        for (i, p) in cut["parts"].as_array().into_iter().flatten().enumerate() {
            let Some(obj) = p.as_object() else { continue };
            let outline = if p.get("shape").is_some() {
                Outline::Shape
            } else if p["polygon"].as_str() == Some("rest") {
                Outline::Rest
            } else {
                Outline::Points(
                    p["polygon"]
                        .as_array()
                        .into_iter()
                        .flatten()
                        .filter_map(num_pair)
                        .collect(),
                )
            };
            list.push(Part {
                name: p["name"].as_str().unwrap_or("").to_string(),
                parent: p["parent"].as_str().map(String::from),
                pin: num_pair(&p["pin"]),
                outline,
                z: p["z"].as_f64().unwrap_or(i as f64),
                patch: Patch::from_json(&p["patch"]),
                kept: obj.clone(),
            });
        }
        if list.is_empty() {
            list.push(Part {
                name: "body".into(),
                parent: None,
                pin: None,
                outline: Outline::Rest,
                z: 0.0,
                patch: Patch::Picked,
                kept: Map::new(),
            });
        }
        Parts {
            saved: list.clone(),
            list,
            sel: 0,
            tool: Tool::Outline,
            undo: Vec::new(),
            drag: None,
            limits: Vec::new(),
            patches: Vec::new(),
        }
    }

    pub fn unsaved(&self) -> bool {
        self.list != self.saved
    }

    pub fn mark_saved(&mut self) {
        self.saved = self.list.clone();
    }

    /// Keeps the list as it is now, for Z.
    fn keep(&mut self) {
        self.undo.push(self.list.clone());
        if self.undo.len() > 200 {
            self.undo.remove(0);
        }
    }

    pub fn undo(&mut self) {
        if let Some(l) = self.undo.pop() {
            self.list = l;
            self.sel = self.sel.min(self.list.len().saturating_sub(1));
        }
    }

    pub fn can_undo(&self) -> bool {
        !self.undo.is_empty()
    }

    /// The parts list for cut.json. A pin and a point are whole picture px.
    pub fn to_json(&self) -> Value {
        let mut out = Vec::new();
        for p in &self.list {
            let mut o = p.kept.clone();
            let mut set = |k: &str, v: Option<Value>| match v {
                Some(v) => {
                    o.insert(k.into(), v);
                }
                // A null in cut.json stays null.
                None => {
                    if !o.get(k).is_some_and(Value::is_null) {
                        o.shift_remove(k);
                    }
                }
            };
            set("name", Some(json!(p.name)));
            set("parent", p.parent.as_ref().map(|s| json!(s)));
            // A pin that did not move keeps its value as it was.
            let old_pin = p.kept.get("pin").and_then(num_pair);
            set(
                "pin",
                match p.pin {
                    Some(q) if old_pin == Some(q) => p.kept.get("pin").cloned(),
                    Some((x, y)) => Some(json!([int(x), int(y)])),
                    None => None,
                },
            );
            match &p.outline {
                Outline::Points(pts) => set(
                    "polygon",
                    Some(Value::Array(
                        pts.iter().map(|&(x, y)| json!([int(x), int(y)])).collect(),
                    )),
                ),
                Outline::Rest => set("polygon", Some(json!("rest"))),
                Outline::Shape => {}
            }
            let z = if p.z.fract() == 0.0 {
                int(p.z)
            } else {
                json!(p.z)
            };
            if p.kept.get("z").and_then(Value::as_f64) != Some(p.z) {
                set("z", Some(z));
            }
            if matches!(p.outline, Outline::Points(_)) {
                set("patch", p.patch.to_json());
            }
            out.push(Value::Object(o));
        }
        Value::Array(out)
    }

    /// What stops a cut, in plain words. Empty: the parts can be cut.
    pub fn problems(&self) -> Vec<String> {
        let mut v = Vec::new();
        let names: Vec<&str> = self.list.iter().map(|p| p.name.as_str()).collect();
        let rests = self
            .list
            .iter()
            .filter(|p| p.outline == Outline::Rest)
            .count();
        if rests > 1 {
            v.push("only one part can be the rest of the figure".into());
        }
        if !self.list.iter().any(|p| p.parent.is_none()) {
            v.push("one part needs no parent: the root (often the body)".into());
        }
        for (i, p) in self.list.iter().enumerate() {
            let n = &p.name;
            if !good_part_name(n) {
                v.push(format!(
                    "the name \"{n}\": use only a to z, 0 to 9, _ and -"
                ));
            }
            if names[..i].contains(&n.as_str()) {
                v.push(format!("two parts have the name {n}"));
            }
            if let Outline::Points(pts) = &p.outline
                && pts.len() < 3
            {
                v.push(format!("{n}: draw at least 3 points of its outline"));
            }
            if let Some(par) = &p.parent {
                if !names.contains(&par.as_str()) {
                    v.push(format!("{n}: no part {par} for its parent"));
                } else if p.pin.is_none() && p.outline != Outline::Shape {
                    v.push(format!("{n}: place the pin of its joint"));
                }
            }
            // A parent chain must end at a root.
            let mut at = p.parent.clone();
            let mut steps = 0;
            while let Some(a) = at {
                steps += 1;
                if a == *n || steps > self.list.len() {
                    v.push(format!("{n}: its parents go round in a circle"));
                    break;
                }
                at = self
                    .list
                    .iter()
                    .find(|q| q.name == a)
                    .and_then(|q| q.parent.clone());
            }
        }
        v
    }

    fn colour(i: usize) -> egui::Color32 {
        let (r, g, b) = COLOURS[i % COLOURS.len()];
        egui::Color32::from_rgb(r, g, b)
    }

    /// A free name: `part`, `part-2`, ...
    fn free_name(&self, stem: &str) -> String {
        let taken = |n: &str| self.list.iter().any(|p| p.name == n);
        if !taken(stem) {
            return stem.into();
        }
        (2..)
            .map(|k| format!("{stem}-{k}"))
            .find(|n| !taken(n))
            .unwrap()
    }

    fn add_part(&mut self) {
        self.keep();
        let parent = self
            .list
            .iter()
            .find(|p| p.parent.is_none())
            .map(|p| p.name.clone());
        let z = self
            .list
            .iter()
            .map(|p| p.z)
            .fold(f64::MIN, f64::max)
            .max(-1.0)
            + 1.0;
        self.list.push(Part {
            name: self.free_name("part"),
            parent,
            pin: None,
            outline: Outline::Points(Vec::new()),
            z: z.floor(),
            patch: Patch::Picked,
            kept: Map::new(),
        });
        self.sel = self.list.len() - 1;
        self.tool = Tool::Outline;
    }

    fn delete_part(&mut self) {
        if self.list.len() <= 1 {
            return;
        }
        self.keep();
        let gone = self.list.remove(self.sel);
        // Its children go to its parent.
        for p in &mut self.list {
            if p.parent.as_deref() == Some(gone.name.as_str()) {
                p.parent = gone.parent.clone();
            }
        }
        self.sel = self.sel.min(self.list.len() - 1);
    }

    /// One step to the front (+1) or to the back (-1) in the draw order:
    /// the part changes `z` with the next part in that direction.
    fn step_z(&mut self, dir: f64) {
        let me = self.list[self.sel].z;
        let next = (0..self.list.len())
            .filter(|&j| j != self.sel && (self.list[j].z - me) * dir >= 0.0)
            .min_by(|&a, &b| {
                ((self.list[a].z - me) * dir).total_cmp(&((self.list[b].z - me) * dir))
            });
        let Some(j) = next else { return };
        self.keep();
        let other = self.list[j].z;
        if other == me {
            self.list[self.sel].z = me + dir;
        } else {
            self.list[j].z = me;
            self.list[self.sel].z = other;
        }
    }

    // --------------------------------------------------------- form

    /// The side panel of the parts step. `idle`: no job runs.
    pub fn form(&mut self, ui: &mut egui::Ui, idle: bool) {
        ui.horizontal(|ui| {
            ui.radio_value(&mut self.tool, Tool::Outline, "Outline (O)");
            ui.radio_value(&mut self.tool, Tool::Pin, "Pin (P)");
        });
        ui.small(match self.tool {
            Tool::Outline => {
                "Left button: add a point, or drag a point. A press on a line \
                 puts a new point in it. Right button: delete a point."
            }
            Tool::Pin => "Left button: put the pin of the joint here. A part turns on its pin.",
        });
        ui.small("Tab: the next part. Z: undo. Wheel: zoom. Middle button: move the view.");
        ui.separator();
        // The list, front to back.
        let mut order: Vec<usize> = (0..self.list.len()).collect();
        order.sort_by(|&a, &b| self.list[b].z.total_cmp(&self.list[a].z));
        ui.label("The parts, front to back:");
        for i in order {
            let p = &self.list[i];
            let what = match &p.outline {
                Outline::Rest => " (the rest)".to_string(),
                Outline::Shape => " (paper shape)".to_string(),
                Outline::Points(v) => format!(" ({} points)", v.len()),
            };
            let limit = self
                .limits
                .iter()
                .find(|l| l.0 == p.name)
                .map_or(String::new(), |l| format!(", limit {}", l.1));
            let text =
                egui::RichText::new(format!("■ {}{what}{limit}", p.name)).color(Self::colour(i));
            if ui.selectable_label(self.sel == i, text).clicked() {
                self.sel = i;
            }
        }
        ui.horizontal(|ui| {
            if ui
                .add_enabled(idle, egui::Button::new("New part"))
                .clicked()
            {
                self.add_part();
            }
            let del = egui::Button::new("Delete part");
            if ui.add_enabled(idle && self.list.len() > 1, del).clicked() {
                self.delete_part();
            }
            let undo = egui::Button::new("Undo").shortcut_text("Z");
            if ui.add_enabled(idle && self.can_undo(), undo).clicked() {
                self.undo();
            }
        });
        ui.separator();
        if self.list.is_empty() {
            return;
        }
        let i = self.sel;
        ui.add_enabled_ui(idle, |ui| {
            egui::Grid::new("part").num_columns(2).show(ui, |ui| {
                ui.label("Name");
                let mut name = self.list[i].name.clone();
                if ui.text_edit_singleline(&mut name).changed() {
                    let old = std::mem::replace(&mut self.list[i].name, name.clone());
                    // The children follow the new name.
                    for p in &mut self.list {
                        if p.parent.as_deref() == Some(old.as_str()) {
                            p.parent = Some(name.clone());
                        }
                    }
                }
                ui.end_row();
                ui.label("Parent");
                let mut parent = self.list[i].parent.clone();
                let me = self.list[i].name.clone();
                egui::ComboBox::from_id_salt("part-parent")
                    .selected_text(parent.clone().unwrap_or("none (the root)".into()))
                    .show_ui(ui, |ui| {
                        ui.selectable_value(&mut parent, None, "none (the root)");
                        for p in &self.list {
                            if p.name != me {
                                ui.selectable_value(&mut parent, Some(p.name.clone()), &p.name);
                            }
                        }
                    });
                if parent != self.list[i].parent {
                    self.keep();
                    self.list[i].parent = parent;
                }
                ui.end_row();
                ui.label("Outline");
                let shape = self.list[i].outline == Outline::Shape;
                let mut rest = self.list[i].outline == Outline::Rest;
                if shape {
                    ui.label("a paper shape: edit it in cut.json");
                } else if ui
                    .checkbox(&mut rest, "the rest of the figure")
                    .on_hover_text("all of the figure that no other outline has (often the body)")
                    .changed()
                {
                    self.keep();
                    self.list[i].outline = if rest {
                        Outline::Rest
                    } else {
                        Outline::Points(Vec::new())
                    };
                }
                ui.end_row();
                ui.label("Pin");
                match self.list[i].pin {
                    Some((x, y)) => ui.label(format!("{x:.0}, {y:.0}")),
                    None => ui.label("none"),
                };
                ui.end_row();
                if matches!(self.list[i].outline, Outline::Points(_)) {
                    self.patch_rows(ui, i);
                }
            });
            ui.horizontal(|ui| {
                if ui.button("To the front").clicked() {
                    self.step_z(1.0);
                }
                if ui.button("To the back").clicked() {
                    self.step_z(-1.0);
                }
            });
        });
        let problems = self.problems();
        if !problems.is_empty() {
            ui.separator();
            for p in problems.iter().take(6) {
                ui.colored_label(egui::Color32::from_rgb(230, 120, 40), p);
            }
        }
    }

    /// The hole under part `i` (B-026, D18): a paper patch with a picked
    /// grey, a patch with Mikey's grey, or no patch.
    fn patch_rows(&mut self, ui: &mut egui::Ui, i: usize) {
        let picked = self
            .patches
            .iter()
            .find(|p| p.0 == self.list[i].name)
            .map(|p| p.1);
        let mut patch = self.list[i].patch;
        ui.label("Hole under it")
            .on_hover_text("a part cut out of the middle of the rest leaves a hole there");
        let is_grey = matches!(patch, Patch::Grey(_));
        egui::ComboBox::from_id_salt("part-patch")
            .selected_text(match patch {
                Patch::Picked => "paper patch, grey from around it",
                Patch::Grey(_) => "paper patch, my grey",
                Patch::Open => "stays open",
            })
            .show_ui(ui, |ui| {
                ui.selectable_value(
                    &mut patch,
                    Patch::Picked,
                    "paper patch, grey from around it",
                );
                let mine = if is_grey {
                    patch
                } else {
                    Patch::Grey(picked.unwrap_or(0.5))
                };
                ui.selectable_value(&mut patch, mine, "paper patch, my grey");
                ui.selectable_value(&mut patch, Patch::Open, "stays open");
            });
        ui.end_row();
        if patch != self.list[i].patch {
            self.keep();
            self.list[i].patch = patch;
        }
        let shown = match patch {
            Patch::Grey(g) => Some(g),
            Patch::Picked => picked,
            Patch::Open => None,
        };
        ui.label("Patch grey");
        ui.horizontal(|ui| {
            if let Some(g) = shown {
                let b = (g.clamp(0.0, 1.0) * 255.0).round() as u8;
                let (r, _) = ui.allocate_exact_size(egui::vec2(28.0, 18.0), egui::Sense::hover());
                ui.painter()
                    .rect_filled(r, 2.0, egui::Color32::from_gray(b));
                ui.painter().rect_stroke(
                    r,
                    2.0,
                    egui::Stroke::new(1.0, egui::Color32::GRAY),
                    egui::StrokeKind::Inside,
                );
            }
            match patch {
                Patch::Grey(mut g) => {
                    let r = ui.add(egui::Slider::new(&mut g, 0.0..=1.0).step_by(0.01));
                    if r.drag_started() || (r.changed() && !r.dragged()) {
                        self.keep();
                    }
                    self.list[i].patch = Patch::Grey(g);
                }
                Patch::Picked => {
                    ui.label(match picked {
                        Some(g) => format!("{g:.2}, picked at the last cut"),
                        None => "picked when you cut the parts".into(),
                    });
                }
                Patch::Open => {
                    ui.label("none: the part below shows its hole");
                }
            }
        });
        ui.end_row();
    }

    // --------------------------------------------------------- view

    /// Keys of the parts step.
    pub fn keys(&mut self, ui: &egui::Ui) {
        let (o, p, tab, z) = ui.input(|i| {
            (
                i.key_pressed(egui::Key::O),
                i.key_pressed(egui::Key::P),
                i.key_pressed(egui::Key::Tab),
                i.key_pressed(egui::Key::Z),
            )
        });
        if o {
            self.tool = Tool::Outline;
        }
        if p {
            self.tool = Tool::Pin;
        }
        if tab && !self.list.is_empty() {
            self.sel = (self.sel + 1) % self.list.len();
        }
        if z && self.drag.is_none() {
            self.undo();
        }
    }

    /// The mouse on the view. `to_screen` and `to_picture` change between
    /// picture px and the screen. `can`: no job runs.
    pub fn mouse(
        &mut self,
        ui: &egui::Ui,
        on: bool,
        can: bool,
        to_screen: &dyn Fn((f64, f64)) -> egui::Pos2,
        to_picture: &dyn Fn(egui::Pos2) -> (f64, f64),
    ) {
        let Some(part) = self.list.get(self.sel) else {
            return;
        };
        let (pressed_l, pressed_r, down, m) = ui.input(|i| {
            (
                i.pointer.button_pressed(egui::PointerButton::Primary),
                i.pointer.button_pressed(egui::PointerButton::Secondary),
                i.pointer.primary_down(),
                i.pointer.latest_pos(),
            )
        });
        let Some(m) = m else { return };
        // A drag moves the point or the pin.
        if let Some(what) = self.drag {
            if !down {
                self.drag = None;
                return;
            }
            let q = to_picture(m);
            let p = &mut self.list[self.sel];
            match what {
                None => p.pin = Some(q),
                Some(k) => {
                    if let Outline::Points(pts) = &mut p.outline
                        && k < pts.len()
                    {
                        pts[k] = q;
                    }
                }
            }
            return;
        }
        if !can || !on {
            return;
        }
        let pts = match &part.outline {
            Outline::Points(v) => v.clone(),
            _ => Vec::new(),
        };
        let near = pts
            .iter()
            .enumerate()
            .map(|(k, &p)| (k, to_screen(p).distance(m)))
            .filter(|&(_, d)| d <= NEAR)
            .min_by(|a, b| a.1.total_cmp(&b.1))
            .map(|(k, _)| k);
        match self.tool {
            Tool::Pin if pressed_l => {
                self.keep();
                self.list[self.sel].pin = Some(to_picture(m));
                self.drag = Some(None);
            }
            Tool::Outline if pressed_l => {
                if !matches!(part.outline, Outline::Points(_)) {
                    return;
                }
                self.keep();
                let k = match near {
                    Some(k) => k,
                    None => {
                        // A press on a line puts the new point in that line.
                        let n = pts.len();
                        let on_line = (0..n).find(|&k| {
                            n >= 2
                                && seg_dist(m, to_screen(pts[k]), to_screen(pts[(k + 1) % n]))
                                    <= NEAR * 0.75
                        });
                        let at = on_line.map_or(n, |k| k + 1);
                        if let Outline::Points(v) = &mut self.list[self.sel].outline {
                            v.insert(at, to_picture(m));
                        }
                        at
                    }
                };
                self.drag = Some(Some(k));
            }
            Tool::Outline if pressed_r => {
                if let Some(k) = near {
                    self.keep();
                    if let Outline::Points(v) = &mut self.list[self.sel].outline {
                        v.remove(k);
                    }
                }
            }
            _ => {}
        }
    }

    pub fn busy(&self) -> bool {
        self.drag.is_some()
    }

    /// Draws the outlines, the points and the pins.
    pub fn paint(&self, p: &egui::Painter, to_screen: &dyn Fn((f64, f64)) -> egui::Pos2) {
        let dark = egui::Stroke::new(3.5, egui::Color32::from_black_alpha(160));
        for (i, part) in self.list.iter().enumerate() {
            let c = Self::colour(i);
            let sel = i == self.sel;
            if let Outline::Points(pts) = &part.outline
                && !pts.is_empty()
            {
                let s: Vec<egui::Pos2> = pts.iter().map(|&q| to_screen(q)).collect();
                let width = if sel { 2.5 } else { 1.2 };
                if s.len() >= 2 {
                    p.add(egui::Shape::closed_line(s.clone(), dark));
                    p.add(egui::Shape::closed_line(
                        s.clone(),
                        egui::Stroke::new(width, c),
                    ));
                }
                if sel {
                    for q in &s {
                        p.rect_filled(
                            egui::Rect::from_center_size(*q, egui::vec2(6.0, 6.0)),
                            0.0,
                            c,
                        );
                    }
                }
                let n = s.len() as f32;
                let mid = s.iter().fold(egui::Vec2::ZERO, |a, q| a + q.to_vec2()) / n;
                p.text(
                    mid.to_pos2(),
                    egui::Align2::CENTER_CENTER,
                    &part.name,
                    egui::FontId::proportional(13.0),
                    c,
                );
            }
            if let Some(q) = part.pin {
                let s = to_screen(q);
                let r = if sel { 7.0 } else { 5.0 };
                p.circle_stroke(s, r + 1.5, egui::Stroke::new(1.0, egui::Color32::BLACK));
                p.circle_stroke(s, r, egui::Stroke::new(2.0, c));
                p.line_segment(
                    [s - egui::vec2(r, 0.0), s + egui::vec2(r, 0.0)],
                    egui::Stroke::new(1.0, c),
                );
                p.line_segment(
                    [s - egui::vec2(0.0, r), s + egui::vec2(0.0, r)],
                    egui::Stroke::new(1.0, c),
                );
            }
        }
    }
}

/// The distance from `m` to the line from `a` to `b`, on the screen.
fn seg_dist(m: egui::Pos2, a: egui::Pos2, b: egui::Pos2) -> f32 {
    let ab = b - a;
    let len2 = ab.length_sq();
    if len2 == 0.0 {
        return m.distance(a);
    }
    let t = ((m - a).dot(ab) / len2).clamp(0.0, 1.0);
    m.distance(a + ab * t)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_skunks_parts_come_back_the_same() {
        let path = concat!(env!("CARGO_MANIFEST_DIR"), "/assets/skunk/cut.json");
        let cut: Value = serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        let parts = Parts::from_cut(&cut);
        assert!(parts.list.len() > 5);
        assert!(parts.problems().is_empty(), "{:?}", parts.problems());
        assert_eq!(parts.to_json(), cut["parts"]);
    }

    #[test]
    fn a_patch_grey_and_an_open_hole_come_back_the_same() {
        let parts = json!([
            {"name": "body", "polygon": "rest", "z": 0},
            {"name": "larm", "parent": "body", "polygon": [[0, 0], [9, 0], [9, 9]], "z": 1, "patch": 0.3},
            {"name": "rfoot", "parent": "body", "polygon": [[0, 0], [9, 0], [9, 9]], "z": 2, "patch": false}
        ]);
        let mut p = Parts::from_cut(&json!({ "parts": parts }));
        assert_eq!(p.list[1].patch, Patch::Grey(0.3));
        assert_eq!(p.list[2].patch, Patch::Open);
        assert_eq!(p.to_json(), parts);
        p.list[1].patch = Patch::Picked;
        assert!(p.to_json()[1].get("patch").is_none(), "picked: no field");
    }

    #[test]
    fn a_new_figure_starts_with_the_body_as_the_rest() {
        let mut parts = Parts::from_cut(&json!({"parts": []}));
        assert_eq!(parts.list[0].outline, Outline::Rest);
        parts.add_part();
        assert_eq!(parts.list[1].parent.as_deref(), Some("body"));
        assert_eq!(parts.list[1].z, 1.0, "a new part draws on top");
        let p = parts.problems();
        assert!(p.iter().any(|s| s.contains("3 points")), "{p:?}");
        assert!(p.iter().any(|s| s.contains("pin")), "{p:?}");
        parts.list[1].name = "tail".into();
        parts.list[1].outline = Outline::Points(vec![(10.4, 10.0), (50.0, 10.0), (30.0, 40.6)]);
        parts.list[1].pin = Some((20.0, 12.0));
        assert!(parts.problems().is_empty());
        assert_eq!(
            parts.to_json(),
            json!([
                {"name": "body", "polygon": "rest", "z": 0},
                {"name": "tail", "parent": "body", "pin": [20, 12],
                 "polygon": [[10, 10], [50, 10], [30, 41]], "z": 1}
            ])
        );
        parts.undo();
        assert_eq!(parts.list.len(), 1, "undo takes the new part away");
    }

    #[test]
    fn a_rename_and_a_delete_keep_the_tree() {
        let mut parts = Parts::from_cut(&json!({"parts": [
            {"name": "body", "polygon": "rest", "z": 0},
            {"name": "leg", "parent": "body", "pin": [1, 1], "polygon": [[0,0],[5,0],[0,5]], "z": 1},
            {"name": "paw", "parent": "leg", "pin": [2, 2], "polygon": [[0,0],[3,0],[0,3]], "z": 2}
        ]}));
        parts.sel = 1;
        parts.delete_part();
        assert_eq!(
            parts.list[1].parent.as_deref(),
            Some("body"),
            "the paw goes to the body"
        );
        parts.list[1].parent = Some("paw".into());
        assert!(parts.problems().iter().any(|s| s.contains("circle")));
        // To the back: the paw changes z with the body.
        parts.list[1].parent = Some("body".into());
        parts.sel = 1;
        parts.step_z(-1.0);
        assert_eq!((parts.list[0].z, parts.list[1].z), (2.0, 0.0));
    }
}
