//! `bent app` (or `bent` alone): the Bent Fables app (B-016, D15). One
//! window with a menu: open a scene, play it, pause it, puppet it and
//! save it. Each thing the app does is also a file change (the scene and
//! rig files) or a `bent` command, so Claude can do the same work.
//!
//! The app grows one file for each mode or panel: `view.rs` draws the
//! scene and reads the keys and the mouse, `scenes.rs` finds the scenes, `new_scene.rs` makes a new one (B-027),
//! `timeline.rs` shows every key under the stage (B-034), `claude.rs`
//! offers Claude's copy of the scene and switches to it (B-039),
//! `window_tests.rs` drives the whole window in tests (B-033),
//! `video.rs` makes a draft video, `backdrop.rs` makes a background from a
//! picture (B-018), `cutout.rs` cuts out a new puppet from a photo
//! (B-020) and `parts.rs` draws its parts and pins (B-021).
//! `camera_panel.rs` is the panel of Camera mode (B-042). The Cast menu adds a puppet and Cast mode moves,
//! scales and removes the puppets (B-019, `puppet::cast`). Puppet work itself is
//! `puppet::Session`, which `bent puppet` drives too.

mod backdrop;
mod board_page;
mod camera_panel;
mod check_window;
mod claude;
mod commons;
mod cutout;
mod effects_window;
mod joint;
mod key_edit;
mod library_panel;
mod moves_window;
mod new_scene;
mod parts;
mod run_window;
mod scenes;
mod thumbs;
mod tidy_window;
mod timeline;
mod together_window;
mod video;
mod view;
#[cfg(test)]
mod window_tests;

use crate::puppet::{self, Act, Session};
use eframe::egui;
pub use scenes::{root, root_of};
use std::path::{Path, PathBuf};
use std::time::Instant;

/// What the app does with the scene.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Mode {
    /// Watch the scene. The mouse does nothing.
    Play,
    /// Move the joints (`bent puppet`).
    Puppet,
    /// Add, move and scale the cast members (B-019).
    Cast,
    /// Move the camera (B-042).
    Camera,
}

/// An action that waits for an answer, because changes are not saved.
enum Pending {
    Open(PathBuf),
    Quit,
}

struct App {
    /// The folder of the repo, which holds `scenes/` and `out/`.
    root: PathBuf,
    session: Option<Session>,
    mode: Mode,
    view: view::View,
    /// The joint view beside the stage in Puppet mode (B-024).
    joint: joint::JointView,
    /// The timeline under the stage (B-034, D20).
    timeline: timeline::Timeline,
    /// Acts from the menu, for the next step of the session.
    acts: Vec<Act>,
    pending: Option<Pending>,
    /// The answer to a quit is given: close for real.
    closing: bool,
    error: Option<String>,
    show_keys: bool,
    /// The Moves window is open (B-043).
    show_moves: bool,
    /// The Effects window is open (B-047).
    show_effects: bool,
    /// The Run past window is open (B-051).
    show_run: bool,
    /// The Together window (B-048).
    together: together_window::Together,
    /// The Check window (B-045).
    check: check_window::Check,
    /// The Tidy window, when it is open (B-050).
    tidy: Option<tidy_window::Tidy>,
    video: video::Video,
    /// The file dialog for a background picture, and the crop editor.
    picker: backdrop::Picker,
    backdrop: Option<backdrop::Editor>,
    /// The file dialog for a photo to cut out, and the cut-out editor.
    cut_picker: backdrop::Picker,
    cutout: Option<cutout::Editor>,
    /// The form of Scene > New (B-027).
    new_scene: Option<new_scene::Form>,
    /// Scene > Open: the box for a path outside `scenes/` (D33).
    path_box: scenes::PathBox,
    /// The Board page, and whether it shows (B-046).
    board: Option<board_page::Page>,
    show_board: bool,
    /// The Library panel, when it is open (B-041).
    library: Option<library_panel::Panel>,
    /// Claude's copy of the open scene (B-039, D21).
    claude: claude::Claude,
    last: Instant,
}

pub fn run(scene: Option<PathBuf>) -> Result<(), String> {
    let root = scenes::root();
    let options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default()
            .with_title("Bent Fables")
            .with_app_id("bentfables")
            .with_inner_size([1320.0, 820.0])
            .with_min_inner_size([520.0, 460.0]),
        ..Default::default()
    };
    eframe::run_native(
        "Bent Fables",
        options,
        Box::new(move |_cc| {
            let mut app = App::new(root);
            if let Some(s) = scene {
                app.open(&s);
            }
            Ok(Box::new(app))
        }),
    )
    .map_err(|e| format!("cannot open the app window: {e}"))
}

impl App {
    /// The app with no scene open, in Puppet mode.
    fn new(root: PathBuf) -> Self {
        App {
            root,
            session: None,
            mode: Mode::Puppet,
            view: view::View::default(),
            joint: joint::JointView::default(),
            timeline: timeline::Timeline::default(),
            acts: Vec::new(),
            pending: None,
            closing: false,
            error: None,
            show_keys: false,
            show_moves: false,
            show_effects: false,
            show_run: false,
            together: together_window::Together::default(),
            check: check_window::Check::default(),
            tidy: None,
            video: video::Video::default(),
            picker: backdrop::Picker::default(),
            backdrop: None,
            cut_picker: backdrop::Picker::default(),
            cutout: None,
            new_scene: None,
            path_box: scenes::PathBox::default(),
            board: None,
            show_board: false,
            library: None,
            claude: claude::Claude::default(),
            last: Instant::now(),
        }
    }

    /// Opens a scene now. Unsaved changes of the old scene are lost, so
    /// call `ask_open` from the menu.
    fn open(&mut self, path: &Path) {
        let width = self.view.picture_width();
        match Session::open(path, width) {
            Ok(mut s) => {
                if !s.has_joints() && self.mode == Mode::Puppet {
                    self.mode = Mode::Play;
                }
                apply_mode(&mut s, self.mode);
                // The timeline shows the keys, so the picture has no strip.
                s.set_strip(false);
                eprintln!("bent: opened {}", path.display());
                self.session = Some(s);
                self.claude = claude::Claude::default();
                self.view.forget();
                self.joint.forget();
                self.timeline.forget();
                self.error = None;
            }
            Err(e) => self.error = Some(e),
        }
    }

    /// The changes that are not saved: the scene's, and 1 for the brush
    /// strokes of the cut-out editor.
    fn unsaved(&self) -> usize {
        self.session.as_ref().map_or(0, Session::unsaved)
            + self.claude.other_unsaved()
            + self.cutout.as_ref().map_or(0, |c| c.unsaved() as usize)
    }

    fn ask_open(&mut self, path: PathBuf) {
        if self.unsaved() > 0 {
            self.pending = Some(Pending::Open(path));
        } else {
            self.open(&path);
        }
    }

    fn set_mode(&mut self, mode: Mode) {
        self.mode = mode;
        if mode == Mode::Camera {
            // The camera's frame needs the picture without a zoom.
            self.view.reset_zoom();
        }
        if let Some(s) = &mut self.session {
            apply_mode(s, mode);
        }
    }

    fn save(&mut self) {
        if let Some(c) = &mut self.cutout
            && c.unsaved()
        {
            c.save(&self.root);
        }
        if let Some(s) = &mut self.session
            && let Err(e) = s.save()
        {
            self.error = Some(format!("not saved: {e}"));
        }
        if let Some(s) = self.claude.other_mut()
            && s.unsaved() > 0
            && let Err(e) = s.save()
        {
            self.error = Some(format!("not saved: {e}"));
        }
    }

    /// Looks at Claude's copy, and shows the bar of Claude's version
    /// when there is one (B-039, D21).
    fn claude_bar(&mut self, ui: &mut egui::Ui) {
        let width = self.view.picture_width();
        let mut fresh = self.claude.poll(&mut self.session, width);
        if self.claude.offer() {
            let ask = egui::Panel::top("claude")
                .show(ui, |ui| self.claude.bar(ui))
                .inner;
            fresh |= match ask {
                Some(claude::Ask::Switch) => self.claude.switch(&mut self.session),
                Some(claude::Ask::Keep) => self.claude.keep(&mut self.session),
                Some(claude::Ask::Take) => {
                    match self.claude.take(&mut self.session, &self.root, width) {
                        Ok(done) => done,
                        Err(e) => {
                            self.error = Some(format!("not taken: {e}"));
                            false
                        }
                    }
                }
                None => false,
            };
        }
        if fresh && let Some(s) = &mut self.session {
            apply_mode(s, self.mode);
            s.set_strip(false);
            self.joint.forget();
            self.timeline.forget();
        }
        if self.session.is_some() {
            // Look at the copy again soon, also when the window is idle.
            ui.ctx()
                .request_repaint_after(std::time::Duration::from_millis(500));
        }
    }

    /// Adds the rig at `rig` to the scene, and goes to Cast mode.
    fn add_puppet(&mut self, rig: &Path) {
        let Some(s) = &mut self.session else { return };
        match s.add_member(rig) {
            Ok(_) => {
                self.error = None;
                self.set_mode(Mode::Cast);
            }
            Err(e) => self.error = Some(format!("not added: {e}")),
        }
    }

    /// Adds a figure of the library, or takes a background of it.
    fn add_entry(&mut self, e: &crate::library::Entry) {
        if !e.is_background() {
            return self.add_puppet(&e.rig);
        }
        let Some(s) = &mut self.session else { return };
        self.error = s.set_background(&e.rig).err();
    }

    fn menu(&mut self, ui: &mut egui::Ui) {
        let has_scene = self.session.is_some();
        let puppet = self.mode == Mode::Puppet && has_scene;
        let cast = self.mode == Mode::Cast && has_scene;
        egui::MenuBar::new().ui(ui, |ui| {
            ui.menu_button("Scene", |ui| {
                if ui.button("New ...").clicked() {
                    self.new_scene = Some(new_scene::Form::new(&self.root));
                }
                ui.menu_button("Open", |ui| {
                    let list = scenes::list(&self.root);
                    if list.is_empty() {
                        ui.label(format!(
                            "no scenes in {}",
                            self.root.join("scenes").display()
                        ));
                    }
                    for path in list {
                        let name = scenes::name(&path);
                        if ui.button(name).clicked() {
                            self.ask_open(path);
                        }
                    }
                    ui.separator();
                    if let Some(path) = self.path_box.show(ui) {
                        ui.close();
                        self.ask_open(path);
                    }
                });
                let save = egui::Button::new("Save").shortcut_text("S");
                if ui.add_enabled(has_scene, save).clicked() {
                    self.acts.push(Act::Save);
                }
                ui.separator();
                let busy = self.video.busy();
                let make = egui::Button::new("Make a draft video (the saved scene)");
                if ui.add_enabled(has_scene && !busy, make).clicked()
                    && let Some(s) = &self.session
                {
                    self.video.start(&self.root, &s.scene);
                }
                if ui
                    .button("Tidy ...")
                    .on_hover_text("Cut pictures that no scene uses, and figures without a source")
                    .clicked()
                {
                    let rigs = self.session.as_ref().map_or(Vec::new(), Session::rigs);
                    self.tidy = Some(tidy_window::Tidy::open(&self.root, &rigs, ui.ctx()));
                }
                ui.separator();
                if ui.button("Quit").clicked() {
                    ui.send_viewport_cmd(egui::ViewportCommand::Close);
                }
            });
            ui.menu_button("Cast", |ui| {
                ui.add_enabled_ui(has_scene, |ui| {
                    ui.menu_button("Add a puppet", |ui| {
                        let groups = puppet::rig_files(&self.root);
                        if groups.is_empty() {
                            ui.label("no rig files in assets/ or scenes/");
                        }
                        let mut add = None;
                        for (group, files) in groups {
                            ui.menu_button(group, |ui| {
                                for f in files {
                                    let name = f.file_name().map_or(String::new(), |n| {
                                        n.to_string_lossy()
                                            .trim_end_matches(".rig.json")
                                            .to_string()
                                    });
                                    if ui.button(name).clicked() {
                                        add = Some(f);
                                    }
                                }
                            });
                        }
                        if let Some(f) = add {
                            self.add_puppet(&f);
                        }
                    });
                });
                ui.separator();
                for (label, key, act) in [
                    ("Next puppet", "Tab", Act::NextJoint),
                    ("Last puppet", "Shift+Tab", Act::LastJoint),
                    ("Next prop", "P", Act::NextProp),
                    ("Last prop", "Shift+P", Act::LastProp),
                    ("One step to the front", "Page Up", Act::Front),
                    ("One step to the back", "Page Down", Act::Behind),
                    ("A bit bigger", "+", Act::Bigger),
                    ("A bit smaller", "-", Act::Smaller),
                    ("Turn 5 degrees", "R", Act::TurnRight),
                    ("Turn 5 degrees back", "Shift+R", Act::TurnLeft),
                    ("Flip left to right", "F", Act::Flip),
                    (
                        "Let the background move, or hold it",
                        "B",
                        Act::FreeBackground,
                    ),
                    ("Remove the puppet and its keys", "Delete", Act::Remove),
                    ("Undo", "Z", Act::Undo),
                ] {
                    let b = egui::Button::new(label).shortcut_text(key);
                    if ui.add_enabled(cast, b).clicked() {
                        self.acts.push(act);
                    }
                }
            });
            let board = ui.selectable_label(self.show_board, "Board");
            if board
                .on_hover_text("All the scenes as small moving pictures, with marks and notes")
                .clicked()
            {
                self.show_board = !self.show_board;
                match &mut self.board {
                    Some(b) => b.read(&self.root),
                    None => self.board = Some(board_page::Page::open(&self.root, ui.ctx())),
                }
            }
            let open = self.library.is_some();
            if ui
                .selectable_label(open, "Library")
                .on_hover_text("Find a figure or a background, and add it to the scene")
                .clicked()
            {
                self.library = None;
                if !open {
                    match library_panel::Panel::open(&self.root, ui.ctx()) {
                        Ok(p) => self.library = Some(p),
                        Err(e) => self.error = Some(e),
                    }
                }
            }
            if ui
                .selectable_label(self.show_moves, "Moves")
                .on_hover_text("Ready moves for the picked figure: hop, shake, look twice ...")
                .clicked()
            {
                self.show_moves = !self.show_moves;
            }
            if ui
                .selectable_label(self.together.open, "Together")
                .on_hover_text("A hat on a head, a face in a window, a new head")
                .clicked()
            {
                self.together.open = !self.together.open;
            }
            if ui
                .selectable_label(self.show_effects, "Effects")
                .on_hover_text("Rain, snow, leaves, smoke, dust and splashes")
                .clicked()
            {
                self.show_effects = !self.show_effects;
            }
            if ui
                .selectable_label(self.check.open, "Check")
                .on_hover_text("Find faults that a viewer sees, such as a time when nothing moves")
                .clicked()
            {
                self.check.open = !self.check.open;
            }
            ui.menu_button("Cut out", |ui| {
                let free = self.backdrop.is_none() && self.cutout.is_none();
                let b = egui::Button::new("New puppet from a photo ...");
                if ui.add_enabled(free && !self.cut_picker.busy(), b).clicked()
                    && let Err(e) = self.cut_picker.start("A photo to cut out")
                {
                    self.error = Some(e);
                }
                ui.add_enabled_ui(free, |ui| {
                    ui.menu_button("Fix the edge of a figure", |ui| {
                        let list = figures(&self.root);
                        if list.is_empty() {
                            ui.label("no cut.json in assets/");
                        }
                        for dir in list {
                            let name = dir
                                .file_name()
                                .map_or(String::new(), |n| n.to_string_lossy().into_owned());
                            if ui.button(name).clicked() {
                                match cutout::Editor::open(&self.root, &dir) {
                                    Ok(e) => self.cutout = Some(e),
                                    Err(e) => self.error = Some(e),
                                }
                            }
                        }
                    });
                });
            });
            ui.menu_button("Background", |ui| {
                let b = egui::Button::new("New from a picture ...");
                if ui
                    .add_enabled(
                        !self.picker.busy() && self.backdrop.is_none() && self.cutout.is_none(),
                        b,
                    )
                    .clicked()
                    && let Err(e) = self.picker.start("A picture for the background")
                {
                    self.error = Some(e);
                }
                let b = egui::Button::new("Let it run past ...");
                if ui
                    .add_enabled(has_scene, b)
                    .on_hover_text("For a chase: the background goes on and on behind the runner")
                    .clicked()
                {
                    self.show_run = true;
                }
            });
            ui.menu_button("Play", |ui| {
                for (label, key, act) in [
                    ("Play or pause", "Space", Act::PlayPause),
                    ("Back to the start", "Home", Act::Start),
                    ("One drawing back (paused)", "Left", Act::Back),
                    ("One drawing on (paused)", "Right", Act::On),
                ] {
                    let b = egui::Button::new(label).shortcut_text(key);
                    if ui.add_enabled(has_scene, b).clicked() {
                        self.acts.push(act);
                    }
                }
            });
            ui.menu_button("Mode", |ui| {
                let mut mode = self.mode;
                ui.radio_value(&mut mode, Mode::Play, "Play: watch the scene");
                let can = self.session.as_ref().is_none_or(Session::has_joints);
                ui.add_enabled_ui(can, |ui| {
                    ui.radio_value(&mut mode, Mode::Puppet, "Puppet: move the joints");
                });
                ui.radio_value(
                    &mut mode,
                    Mode::Cast,
                    "Cast: move, scale and stack the puppets",
                );
                ui.radio_value(
                    &mut mode,
                    Mode::Camera,
                    "Camera: choose what the viewer sees",
                );
                if mode != self.mode {
                    self.set_mode(mode);
                }
            });
            ui.menu_button("Puppet", |ui| {
                for (label, key, act) in [
                    ("Next joint of a puppet", "Tab", Act::NextJoint),
                    ("Last joint of a puppet", "Shift+Tab", Act::LastJoint),
                    ("Next prop", "P", Act::NextProp),
                    ("Last prop", "Shift+P", Act::LastProp),
                    ("Light on the joint, on or off", "H", Act::Light),
                    ("Set a key of the pose (paused)", "K", Act::SetKey),
                    ("Delete the key here (paused)", "X", Act::DeleteKey),
                    ("Last key of the joint (paused)", "[", Act::LastKey),
                    ("Next key of the joint (paused)", "]", Act::NextKey),
                    ("Undo the last key change", "Z", Act::Undo),
                    ("Lock or unlock the limit", "L", Act::Lock),
                    ("Take the limit away", "Shift+L", Act::NoLimit),
                    ("Move the near edge of the limit here", "N", Act::Near),
                    (
                        "Next channel: turn, squash and stretch, move",
                        "C",
                        Act::NextChannel,
                    ),
                    ("The whole puppet, or the joint alone", "W", Act::Whole),
                    ("Auto-key on or off", "A", Act::AutoKey),
                ] {
                    let b = egui::Button::new(label).shortcut_text(key);
                    if ui.add_enabled(puppet, b).clicked() {
                        self.acts.push(act);
                    }
                }
                ui.separator();
                let b = egui::Button::new("Show all the stage (no zoom)").shortcut_text("0");
                if ui.add_enabled(has_scene, b).clicked() {
                    self.view.reset_zoom();
                }
            });
            ui.menu_button("Help", |ui| {
                if ui.button("Keys and mouse").clicked() {
                    self.show_keys = true;
                }
            });
        });
    }

    fn status(&mut self, ui: &mut egui::Ui) {
        ui.horizontal_wrapped(|ui| {
            let Some(s) = &self.session else {
                ui.label("Scene > New or Scene > Open to start.");
                return;
            };
            let (t, length) = s.time();
            let state = s.state_text();
            if s.recording() {
                ui.colored_label(egui::Color32::from_rgb(230, 40, 40), state);
            } else {
                ui.label(state);
            }
            ui.label(format!("{t:.2} / {length:.1} s"));
            if s.has_joints() && !s.auto_key() && self.mode != Mode::Camera {
                // A clear sign (B-036, D22): nothing is keyed now.
                ui.separator();
                ui.colored_label(egui::Color32::from_rgb(230, 40, 40), s.auto_key_text());
            }
            if self.mode == Mode::Cast {
                ui.separator();
                ui.label(s.picked_text());
            }
            if self.mode == Mode::Puppet {
                let (_, n, of) = s.joint();
                ui.separator();
                if s.channel() == (puppet::Channel::Turn, false) {
                    ui.label(format!(
                        "{} ({n}/{of}) {:.1}°, {}",
                        s.target_name(),
                        s.turn(),
                        s.limit_text()
                    ));
                } else {
                    ui.label(format!(
                        "{} ({n}/{of}) {}: {}",
                        s.target_name(),
                        s.channel_name(),
                        s.value_text()
                    ));
                }
            }
            let zoom = self.view.zoom_text();
            if !zoom.is_empty() {
                ui.separator();
                ui.label(zoom);
            }
            ui.separator();
            match s.unsaved() {
                0 => ui.label("saved"),
                n => ui.colored_label(
                    egui::Color32::from_rgb(230, 120, 40),
                    format!("{n} changes not saved"),
                ),
            };
            if !s.note().is_empty() {
                ui.separator();
                ui.label(s.note());
            }
            if !self.claude.offer() && !self.claude.note().is_empty() {
                ui.separator();
                ui.label(self.claude.note());
            }
        });
        if let Some(line) = self.video.line() {
            ui.horizontal(|ui| {
                ui.label(line);
                if let Some(out) = self.video.done_file()
                    && ui.button("Watch it").clicked()
                {
                    video::watch(&out);
                }
            });
        }
        if let Some(e) = &self.error {
            ui.colored_label(egui::Color32::from_rgb(230, 40, 40), e);
        }
    }

    /// The question when changes are not saved.
    fn ask(&mut self, ctx: &egui::Context) {
        let Some(pending) = &self.pending else { return };
        let what = match pending {
            Pending::Open(p) => format!("open {}", scenes::name(p)),
            Pending::Quit => "quit".into(),
        };
        let n = self.unsaved();
        let mut answer = None;
        egui::Modal::new(egui::Id::unique("unsaved")).show(ctx, |ui| {
            ui.label(format!(
                "{n} changes are not saved. Save them before you {what}?"
            ));
            ui.horizontal(|ui| {
                if ui.button("Save").clicked() {
                    answer = Some(true);
                }
                if ui.button("Do not save").clicked() {
                    answer = Some(false);
                }
                if ui.button("Cancel").clicked() {
                    self.pending = None;
                }
            });
        });
        let Some(save) = answer else { return };
        if save {
            self.save();
            if self.unsaved() > 0 {
                // The save failed: keep the changes and the question.
                return;
            }
        }
        match self.pending.take() {
            Some(Pending::Open(p)) => self.open(&p),
            Some(Pending::Quit) => {
                self.closing = true;
                ctx.send_viewport_cmd(egui::ViewportCommand::Close);
            }
            None => {}
        }
    }
}

/// The figure folders of `assets/` that have a cut.json, by name.
fn figures(root: &Path) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = std::fs::read_dir(root.join("assets"))
        .into_iter()
        .flatten()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.join("cut.json").exists())
        .collect();
    v.sort();
    v
}

fn apply_mode(s: &mut Session, mode: Mode) {
    s.set_tools(mode == Mode::Puppet);
    s.set_place(mode == Mode::Cast);
    s.set_camera_mode(mode == Mode::Camera);
}

impl eframe::App for App {
    fn ui(&mut self, ui: &mut egui::Ui, _frame: &mut eframe::Frame) {
        self.show(ui);
    }
}

impl App {
    /// One frame of the whole window. The window tests (B-033) call it
    /// too, with no eframe `Frame`.
    fn show(&mut self, ui: &mut egui::Ui) {
        let ctx = ui.ctx().clone();
        // A quit with unsaved changes waits for an answer.
        if ctx.input(|i| i.viewport().close_requested()) && !self.closing && self.unsaved() > 0 {
            ctx.send_viewport_cmd(egui::ViewportCommand::CancelClose);
            self.pending = Some(Pending::Quit);
        }
        let now = Instant::now();
        // A long pause between pictures (the window was idle) must not
        // make the scene jump.
        let dt = (now - self.last).as_secs_f32().min(0.1);
        self.last = now;

        egui::Panel::top("menu").show(ui, |ui| self.menu(ui));
        egui::Panel::bottom("status").show(ui, |ui| self.status(ui));
        self.claude_bar(ui);
        if let Some(form) = &mut self.new_scene {
            match form.show(&ctx, &self.root) {
                new_scene::Done::Stay => {}
                new_scene::Done::Cancel => self.new_scene = None,
                new_scene::Done::Made(path) => {
                    self.new_scene = None;
                    self.ask_open(path);
                }
            }
        }
        if let Some(path) = self.picker.poll(&ctx) {
            match backdrop::Editor::open(&path) {
                Ok(e) => self.backdrop = Some(e),
                Err(e) => self.error = Some(e),
            }
        }
        if let Some(path) = self.cut_picker.poll(&ctx) {
            match cutout::Editor::new_from(&path) {
                Ok(e) => self.cutout = Some(e),
                Err(e) => self.error = Some(e),
            }
        }
        // The cut-out editor takes the place of the scene while it is open.
        let scene_unsaved =
            self.session.as_ref().map_or(0, Session::unsaved) + self.claude.other_unsaved();
        if let Some(ed) = &mut self.cutout {
            ed.no_bigger = (scene_unsaved > 0)
                .then(|| "save the scene first: the move fits the scenes that use it".into());
            ed.poll(&ctx, &self.root);
            let done = egui::Panel::right("cutout")
                .resizable(true)
                .default_size(340.0)
                .show(ui, |ui| {
                    egui::ScrollArea::vertical()
                        .show(ui, |ui| ed.form(ui, &self.root))
                        .inner
                })
                .inner;
            egui::CentralPanel::default().show(ui, |ui| ed.view(ui));
            if ed.busy() {
                ctx.request_repaint();
            }
            match done {
                cutout::Done::Stay => {}
                cutout::Done::Close => self.cutout = None,
                cutout::Done::Moved => {
                    // The scene file may be fitted on disk (B-029), and the
                    // rig's pictures changed: open the scene again.
                    if let Some(path) = self.session.as_ref().map(|s| s.scene.clone()) {
                        self.open(&path);
                    }
                }
                cutout::Done::AddPuppet(rig) => {
                    if self.session.is_some() {
                        self.cutout = None;
                        self.add_puppet(&rig);
                    } else {
                        self.error = Some("open a scene first (Scene > Open)".into());
                    }
                }
            }
            self.video.poll(&ctx);
            self.ask(&ctx);
            return;
        }
        // The crop editor takes the place of the scene while it is open.
        let open = self.session.is_some();
        if let Some(ed) = &mut self.backdrop {
            ed.poll(&ctx, &self.root);
            let done = egui::Panel::right("backdrop")
                .resizable(true)
                .default_size(330.0)
                .show(ui, |ui| {
                    egui::ScrollArea::vertical()
                        .show(ui, |ui| ed.form(ui, &self.root, open))
                        .inner
                })
                .inner;
            egui::CentralPanel::default().show(ui, |ui| ed.view(ui));
            if ed.busy() {
                ctx.request_repaint();
            }
            match done {
                backdrop::Done::Stay => {}
                backdrop::Done::Close => self.backdrop = None,
                backdrop::Done::Into(rig) => {
                    self.backdrop = None;
                    if let Some(s) = &mut self.session {
                        match s.set_background(&rig) {
                            Ok(_) => self.error = None,
                            Err(e) => self.error = Some(e),
                        }
                    }
                }
            }
            self.video.poll(&ctx);
            self.ask(&ctx);
            return;
        }
        // The board takes the place of the scene while it is open (B-046).
        if self.show_board
            && let Some(board) = &mut self.board
        {
            let ask = board.show(ui, &self.root, self.video.busy());
            match ask {
                Some(board_page::Ask::Open(path)) => {
                    self.show_board = false;
                    self.set_mode(Mode::Play);
                    self.ask_open(path);
                }
                Some(board_page::Ask::Reel(scenes)) => self.video.start_reel(&self.root, &scenes),
                None => {}
            }
            self.video.poll(&ctx);
            self.ask(&ctx);
            return;
        }
        // The timeline under the stage, the full width of the window
        // (B-034, D20).
        if let Some(s) = &mut self.session {
            let go = egui::Panel::bottom("timeline")
                .resizable(true)
                .default_size(230.0)
                .show(ui, |ui| self.timeline.show(ui, s))
                .inner;
            if let Some(go) = go
                && self.timeline.apply(go, s)
                && self.mode != Mode::Camera
            {
                self.set_mode(Mode::Camera);
            }
        }
        // The library at the left (B-041).
        if let Some(lib) = &mut self.library {
            let add = egui::Panel::left("library")
                .resizable(true)
                .default_size(300.0)
                .show(ui, |ui| lib.show(ui, self.session.as_ref()))
                .inner;
            if let Some(e) = add {
                self.add_entry(&e);
            }
        }
        // The joint view beside the stage (B-024, D19). It shows the
        // picture of the last step.
        if self.mode == Mode::Puppet
            && let Some(s) = &mut self.session
            && s.has_joints()
        {
            egui::Panel::right("joint")
                .resizable(true)
                .default_size(300.0)
                .show(ui, |ui| {
                    egui::ScrollArea::vertical().show(ui, |ui| self.joint.show(ui, s));
                });
        }
        if self.mode == Mode::Camera
            && let Some(s) = &mut self.session
        {
            egui::Panel::right("camera")
                .resizable(true)
                .default_size(300.0)
                .show(ui, |ui| {
                    egui::ScrollArea::vertical()
                        .show(ui, |ui| camera_panel::show(ui, s, &mut self.acts));
                });
        }
        egui::CentralPanel::default().show(ui, |ui| {
            let Some(s) = &mut self.session else {
                ui.centered_and_justified(|ui| {
                    ui.heading("Scene > New or Scene > Open");
                });
                return;
            };
            // A text box (the search of the library) keeps the keys.
            let typing = ctx.text_edit_focused();
            let mut input = self
                .view
                .show(ui, s, self.mode, self.pending.is_none() && !typing);
            if self.mode != Mode::Camera {
                s.set_view(self.view.zoom());
            }
            if self.mode == Mode::Puppet && self.pending.is_none() {
                self.joint.steer(&mut input);
            }
            input.acts.append(&mut self.acts);
            match s.step(dt, &input) {
                Ok(step) => {
                    if step.redrawn {
                        self.view.update(&ctx, s);
                    }
                }
                Err(e) => self.error = Some(e),
            }
            if s.playing() || s.recording() || self.view.busy(&ctx) {
                ctx.request_repaint();
            }
        });
        self.video.poll(&ctx);
        self.ask(&ctx);
        if let Some(t) = &mut self.tidy {
            let rigs = self.session.as_ref().map_or(Vec::new(), Session::rigs);
            if !t.show(&ctx, &self.root, &rigs) {
                self.tidy = None;
            }
        }
        if self.check.open
            && let Some(s) = &mut self.session
        {
            self.check.show(&ctx, s);
        }
        if self.together.open
            && let Some(s) = &mut self.session
        {
            self.together.show(&ctx, s);
        }
        if self.show_run
            && let Some(s) = &mut self.session
        {
            self.show_run = run_window::show(&ctx, s);
        }
        if self.show_effects
            && let Some(s) = &mut self.session
        {
            self.show_effects = effects_window::show(&ctx, s);
        }
        if self.show_moves
            && let Some(s) = &mut self.session
        {
            self.show_moves = moves_window::show(&ctx, s);
        }
        if self.show_keys {
            egui::Window::new("Keys and mouse")
                .open(&mut self.show_keys)
                .show(&ctx, |ui| {
                    ui.monospace(puppet::HELP);
                    ui.separator();
                    ui.monospace(puppet::CAST_HELP);
                    ui.separator();
                    ui.monospace(puppet::CAMERA_HELP);
                });
        }
    }
}
