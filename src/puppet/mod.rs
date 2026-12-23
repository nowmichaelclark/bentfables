//! `bent puppet`: plays a scene in a window, in a loop, in real time.
//! Mikey moves one joint like a puppet while it plays. A take is saved as
//! plain `turn` keys in the scene file (`plan/format.md`, "Puppet takes").
//! When paused, a pose key sets the turn, the scale or the move of a part
//! or of the whole puppet (B-025).
//! A joint can have a limit, a range of motion (B-014, D13).

mod camera;
mod cast;
mod doc;
mod draw;
mod keys;
mod limits;
mod openings;
mod ready;
mod session;
mod step;
#[cfg(test)]
mod tests;
#[cfg(test)]
mod tests_limits;
#[cfg(test)]
mod tests_props;
#[cfg(test)]
mod tests_zoom;
mod window;

pub use camera::{CAMERA_HELP, CAMERA_WHO, Grab};
use cast::Snap;
pub use cast::{CAST_HELP, relative, remove_member_json, rig_files};

pub use crate::anim::Channel;
use crate::format::{self, Key, STAGE_W};
use crate::grain::Grain;
use crate::music::Grid;
use crate::stage::{Live, Stage};
use minifb::{Key as K, KeyRepeat, MouseButton, MouseMode, Window, WindowOptions};
use serde_json::{Map, Value, json};
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};
use tiny_skia::Pixmap;

use doc::*;
pub use doc::{SceneDoc, scene_text};
use draw::*;
pub use keys::next_label;
use keys::*;
pub(crate) use limits::today;
use limits::*;
pub use limits::{Edge, Limit};
pub use window::run;

/// Degrees of turn for each window pixel that the mouse moves up or down.
const MOUSE_GAIN: f32 = 0.5;
/// Degrees of turn each second while an arrow key is held.
const KEY_SPEED: f32 = 90.0;
/// Scale for each window pixel of a drag (B-025): right is wider, up is
/// taller.
const SCALE_GAIN: f32 = 0.002;
/// Scale each second while Up or Down is held.
const SCALE_KEY_SPEED: f32 = 0.1;
/// A move each second while Up or Down is held, in the pixels of its
/// frame.
const MOVE_KEY_SPEED: f32 = 40.0;
/// A thinned take stays within this many degrees of what Mikey did.
const THIN_TOLERANCE: f32 = 0.5;

pub const HELP: &str = "\
Space  play or pause         Tab, Shift+Tab  the next or the last joint of a puppet
P, Shift+P  the next or the last prop (a one-part figure, such as a leaf)
Drag up or down with the left mouse button, or hold Up or Down:
  while the scene plays, a take records while the button or key is held;
  while it is paused, the part turns to a pose, and K sets a key there.
K  set a key of the pose     X  delete the key at this drawing (paused)
[ ]  the last or the next key of the joint (paused)    H  light on or off
Left, Right  one drawing back or on (when paused)      Home  the start
C  the channel that a pose sets: turn, squash and stretch, move
   (squash and stretch: drag right for wider, up for taller;
    move: the part follows the drag; Up and Down work too)
W  the whole puppet of the joint, or the joint alone
A  auto-key on or off. On: a pose keys itself when you pick another part,
   play or change the drawing. Off: move the parts freely, also while the
   scene plays; nothing is keyed or saved, K keys the pose of the joint.
L  lock or unlock the limit of the joint    Shift+L  take the limit away (Z puts it back)
N  move the near edge of the limit to this turn, and lock it
Drag a yellow limit line, or the dot at its end, to move that edge.
Z  undo the last key change  S  save the keys into the scene, the limits into the rig
Esc  quit (press it two times if a change is not saved)
The strip at the bottom shows the keys of the joint: tall marks are pose
keys, short marks are keys of takes. The two yellow lines at the pin show the
limit: solid when it is locked, broken when it is unlocked. S saves the
edges and the lock into the rig.";

/// The `ease` of a pose key: smooth from the key before it.
const POSE_EASE: &str = "inout";

/// The width of picture whose picture levels a session keeps: the
/// stage's own width, so that a zoom stays sharp down to the pixels of
/// the pictures (D30).
pub(super) fn sharp_width(w: u32) -> u32 {
    (STAGE_W as u32).max(w)
}
/// The tint of the picked part, as a part of 1, and its colour.
const TINT: f32 = 0.22;
const TINT_RGB: [f32; 3] = [255.0, 90.0, 60.0];

pub struct Opts {
    pub scene: PathBuf,
    pub width: u32,
    /// Draw 3 seconds without a window and print the speed.
    pub bench: bool,
}

/// A take while Mikey records it: one channel of a part or of the whole
/// puppet, while the scene plays (B-031).
struct Take {
    /// The part (None: the whole cast member) and its name.
    part: Option<usize>,
    part_name: Option<String>,
    channel: Channel,
    /// The value of the channel when the take started.
    base: [f32; 2],
    /// The mouse point when the take started.
    press: (f32, f32),
    /// The change from the arrow keys.
    keyed: f32,
    samples: Vec<(f32, [f32; 2])>,
}

/// One thing that Mikey asks for, by a key or a menu. The window or the
/// app turns its keys into these (`bent puppet`: `keys_of_window`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Act {
    PlayPause,
    Start,
    /// One drawing back or on, when paused.
    Back,
    On,
    /// The next or the last part of a puppet: Tab skips the props (D26).
    NextJoint,
    LastJoint,
    /// The next or the last prop, a one-part figure such as a leaf (D26).
    NextProp,
    LastProp,
    Light,
    /// The last or the next key of the joint, when paused.
    LastKey,
    NextKey,
    Undo,
    Save,
    Quit,
    SetKey,
    DeleteKey,
    Lock,
    /// Shift+L: takes the limit of the picked joint away (D34).
    NoLimit,
    Near,
    /// The next channel that a pose sets: turn, scale, move (B-025).
    NextChannel,
    /// The whole puppet, or the picked part alone (B-025).
    Whole,
    /// Auto-key on or off (B-036, D22).
    AutoKey,
    /// Cast work (B-019): one step to the front or to the back, a bit
    /// bigger or smaller.
    Front,
    Behind,
    Bigger,
    Smaller,
    /// Cast work: take the picked puppet out, with its keys.
    Remove,
    /// Cast work: turn the picked member a step, or flip it (D31).
    TurnRight,
    TurnLeft,
    Flip,
    /// Cast work: let the background move with a drag, or hold it still.
    FreeBackground,
}

/// The input of one step: the acts, and what is held down now.
#[derive(Debug, Default, Clone)]
pub struct Input {
    pub acts: Vec<Act>,
    pub up: bool,
    pub down: bool,
    pub mouse_down: bool,
    /// The mouse position in picture pixels.
    pub mouse_x: f32,
    pub mouse_y: f32,
    /// The drag is in the joint view (B-037): its press does not grab a
    /// limit line of the stage.
    pub in_joint_view: bool,
}

impl Input {
    fn has(&self, a: Act) -> bool {
        self.acts.contains(&a)
    }
}

/// What a step did.
#[derive(Debug, Default, Clone, Copy)]
pub struct Step {
    /// Quit was asked for, and nothing is unsaved (or Quit came twice).
    pub quit: bool,
    /// The picture in `buf` changed.
    pub redrawn: bool,
}

/// What the picture shows: (drawing, live value, joint, keys version,
/// light, tools, channel, whole).
type Shown = (u32, Option<Live>, usize, usize, bool, bool, Channel, bool);

/// A value of a channel as text.
pub fn value_text(ch: Channel, v: [f32; 2]) -> String {
    match ch {
        Channel::Turn => format!("{:.1}°", v[0]),
        Channel::Scale => format!("x {:.3}, y {:.3}", v[0], v[1]),
        Channel::Move => format!("x {:.1}, y {:.1}", v[0], v[1]),
    }
}

/// A scene open for play and puppet work: the scene, the keys, the limits
/// and the picture. `bent puppet` and `bent app` both drive it.
pub struct Session {
    pub scene: PathBuf,
    doc: SceneDoc,
    stage: Stage,
    grain: Grain,
    pix: Pixmap,
    mask: Pixmap,
    layers: Vec<Layer>,
    joints: Vec<Joint>,
    ji: usize,
    /// The rig file and the saved limit of each joint.
    saved: Vec<RigLimit>,
    /// The limit of each joint in the window, at first as the rig saves it.
    limits: Vec<Option<Limit>>,
    /// Unsaved limit changes of joints that left the cast (Delete): the
    /// rig file, the joint and the limit. Z brings the puppet back with them.
    parked_limits: Vec<(PathBuf, String, Option<Limit>)>,
    /// Where the limit lines are on the picture, from the last drawing.
    edges: Option<Edges>,
    /// A drag of a limit edge: the edge, and the limit when it started.
    edge_drag: Option<(Edge, Limit)>,
    /// The mouse button was down in the last step.
    was_down: bool,
    pub w: u32,
    pub h: u32,
    /// The picture as 0RGB pixels.
    pub buf: Vec<u32>,
    fps: f32,
    /// The beats of the music, if the scene has music (B-044).
    grid: Option<Grid>,
    playing: bool,
    playhead: f32,
    take: Option<Take>,
    /// The keys and the cast before each change, for Z.
    undo: Vec<Snap>,
    unsaved: usize,
    /// A pose while paused, before K sets it as a key: the value of the
    /// channel (a turn is `[turn, 0]`), and the part and the drawing that
    /// it belongs to.
    pose: Option<[f32; 2]>,
    pose_at: (usize, u32),
    /// A drag while paused: the mouse (x, y) and the value when it started.
    pose_drag: Option<(f32, f32, [f32; 2])>,
    /// The channel that a pose sets (B-025): turn, scale or move.
    channel: Channel,
    /// On: a pose moves the whole puppet of the picked part (B-025).
    whole: bool,
    /// Auto-key (B-036, D22). On: a pose keys itself when the pick, the
    /// drawing or the play changes. Off: a pose is free (`Stage::free`)
    /// and is never keyed, unless K keys it.
    auto_key: bool,
    /// A value typed in the app, for the next step.
    typed: Option<[f32; 2]>,
    light: bool,
    /// Show the puppet tools on the picture: the ring on the pin, the
    /// limit lines and the key strip. Off, the picture is the scene.
    tools: bool,
    /// Draw the key strip on the picture. The app turns it off: its
    /// timeline shows the keys (B-034).
    strip: bool,
    /// Goes up each time the keys change, so that the picture draws again.
    keys_version: usize,
    quit_warned: bool,
    note: String,
    /// Cast work (B-019): on, the mouse picks, moves and scales the cast
    /// members, and the picture lights the picked one.
    place: bool,
    /// The picked cast member, by name.
    picked: Option<String>,
    place_drag: Option<cast::Drag>,
    /// The member that the last change scaled, so that many small steps
    /// of one scale are one change for Z.
    scaling: Option<String>,
    /// Cast mode: false holds the background still, so a click on an
    /// empty part of the stage picks it but a drag does not move it.
    bg_free: bool,
    /// Camera work (B-042): on, the mouse moves the camera's frame.
    camera_on: bool,
    cam_drag: Option<camera::CamDrag>,
    /// What the overview of Camera mode shows: its width and its top left
    /// corner, in stage pixels.
    cam_region: f32,
    cam_region_at: [f32; 2],
    /// Light the picked member in Camera mode.
    cam_light: bool,
    /// A person draws an opening on the picture (B-048).
    drawing: Option<openings::Drawing>,
    /// The ready move that a person tries now (B-043).
    trying: Option<ready::Try>,
    /// A play of a ready move stops here, and goes back to its start.
    stop_at: Option<(f32, f32)>,
    drawn: Option<Shown>,
    redraws: u32,
    rate: f32,
    rate_since: Instant,
    /// The turn of the joint on the picture now.
    cur: f32,
    t: f32,
    /// The edge of the limit that stopped the pose or the take, while it
    /// holds the part there (B-024).
    stopped: Option<Edge>,
    /// The joint view (B-024): the picture of the picked part up close,
    /// and what it showed.
    closeup: Option<(Shown, Closeup)>,
}

/// The picked part and its children alone and large, at the pose on the
/// stage (B-024, D19). The joint view of the app shows it.
pub struct Closeup {
    pub w: u32,
    pub h: u32,
    /// The picture as 0RGB pixels.
    pub buf: Vec<u32>,
    /// The pin on the picture.
    pub pin: (f32, f32),
    /// The radius of a circle around the pin that the parts fit in.
    pub radius: f32,
    /// The screen angle (radians, clockwise from the right) in which the
    /// part points at the turn `Dial::cur`.
    pub now: f32,
    /// -1 for a mirrored part: a larger turn goes counterclockwise.
    pub sign: f32,
    /// Goes up by one for each new picture.
    pub serial: u64,
    /// The pin on the stage, in stage pixels (B-037).
    pub stage_pin: [f32; 2],
    /// Stage pixels for each pixel of this picture.
    pub stage_per_px: f32,
    /// Pixels of the stage picture for each pixel of this picture: a drag
    /// in the joint view moves the mouse by that much on the stage.
    pub picture_per_px: f32,
}

/// What the limit dial of the joint view shows.
pub struct Dial {
    pub cur: f32,
    pub limit: Option<Limit>,
    pub stopped: Option<Edge>,
}

impl Closeup {
    /// The screen angle of the part at the turn `v`.
    pub fn angle(&self, v: f32, cur: f32) -> f32 {
        self.now + self.sign * (v - cur).to_radians()
    }
}
