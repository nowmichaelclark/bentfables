//! The Session: open a scene, read and set its state, poses and undo,
//! the close-up, and save.

use super::*;

impl Session {
    /// Opens `scene` with a picture `width` pixels wide (4:3).
    pub fn open(scene: &Path, width: u32) -> Result<Session, String> {
        let w = width.clamp(160, 2880);
        let h = w * 3 / 4;
        let doc = SceneDoc::load(scene)?;
        let mut stage = Stage::load(scene)?;
        stage.keep_small_levels(sharp_width(w));
        stage.quality = tiny_skia::FilterQuality::Bilinear;
        let grain = Grain::new(stage.seed, stage.grain, w, h);
        let joints = movable(&stage);
        let layers = layers(&stage, w, h);
        let ji = joints.iter().position(|j| j.name == "jaw").unwrap_or(0);
        let saved = rig_limits(scene, &doc.cast()?, &stage, &joints)?;
        let limits = saved.iter().map(|(_, l)| *l).collect();
        let fps = stage.drawn_fps as f32;
        // Music that cannot be read has no beats: the scene still opens.
        let beats = stage
            .music
            .as_ref()
            .and_then(|m| crate::music::grid(m).ok());
        Ok(Session {
            scene: scene.to_path_buf(),
            doc,
            stage,
            grain,
            pix: Pixmap::new(w, h).expect("non-zero size"),
            mask: Pixmap::new(w, h).expect("non-zero size"),
            layers,
            joints,
            ji,
            saved,
            limits,
            parked_limits: Vec::new(),
            edges: None,
            edge_drag: None,
            was_down: false,
            w,
            h,
            buf: vec![0u32; (w * h) as usize],
            fps,
            grid: beats,
            playing: true,
            playhead: 0.0,
            take: None,
            undo: Vec::new(),
            unsaved: 0,
            pose: None,
            pose_at: (usize::MAX, u32::MAX),
            pose_drag: None,
            channel: Channel::Turn,
            whole: false,
            auto_key: true,
            typed: None,
            light: true,
            tools: true,
            strip: true,
            keys_version: 0,
            quit_warned: false,
            note: String::new(),
            place: false,
            picked: None,
            place_drag: None,
            scaling: None,
            bg_free: false,
            camera_on: false,
            cam_drag: None,
            cam_region: STAGE_W,
            cam_region_at: [0.0, 0.0],
            cam_light: false,
            drawing: None,
            trying: None,
            stop_at: None,
            drawn: None,
            redraws: 0,
            rate: 0.0,
            rate_since: Instant::now(),
            cur: 0.0,
            t: 0.0,
            stopped: None,
            closeup: None,
        })
    }

    pub fn has_joints(&self) -> bool {
        !self.joints.is_empty()
    }
    pub fn playing(&self) -> bool {
        self.playing
    }
    pub fn recording(&self) -> bool {
        self.take.is_some()
    }
    /// The number of changes that are not saved.
    pub fn unsaved(&self) -> usize {
        self.unsaved
    }
    pub fn set_tools(&mut self, on: bool) {
        self.tools = on;
    }
    /// Draw the key strip on the picture, or not (B-034).
    pub fn set_strip(&mut self, on: bool) {
        self.strip = on;
        self.drawn = None;
    }
    /// Goes up each time the keys change.
    pub fn keys_version(&self) -> usize {
        self.keys_version
    }
    /// The names of the cast members, in the order of the scene.
    /// The rig files of the cast as it is now, saved or not.
    pub fn rigs(&self) -> Vec<PathBuf> {
        let cast = self.doc.cast_json();
        let rigs = cast.iter().filter_map(|m| m["rig"].as_str());
        rigs.map(|r| format::beside(&self.scene, r)).collect()
    }
    pub fn members(&self) -> Vec<String> {
        self.stage.cast.iter().map(|m| m.name.clone()).collect()
    }
    /// Each part of a puppet that can be picked, as (member, part), in
    /// pick order. The props are left out (D26), so that a scene with
    /// hundreds of leaves keeps a short timeline: a prop shows there once
    /// it has a key.
    pub fn parts(&self) -> Vec<(String, String)> {
        self.joints
            .iter()
            .filter(|j| !j.prop)
            .map(|j| (j.who.clone(), j.name.clone()))
            .collect()
    }
    /// What a pose sets now: the member, and the part (none: the whole
    /// puppet).
    pub fn picked_target(&self) -> Option<(String, Option<String>)> {
        let j = self.joints.get(self.ji)?;
        Some((j.who.clone(), (!self.whole).then(|| j.name.clone())))
    }
    /// The beats of the music of the scene, if it has music (B-044).
    pub fn grid(&self) -> Option<Grid> {
        self.grid
    }
    /// The hits of the scene as it is now (`beat::hits`).
    pub fn hits(&self) -> Vec<crate::beat::Hit> {
        serde_json::from_value(self.doc.root().clone())
            .map(|s| crate::beat::hits(&s))
            .unwrap_or_default()
    }
    /// The faults of the scene as it is now (`doctor::faults`, B-045).
    pub fn faults(&mut self) -> Result<Vec<crate::doctor::Fault>, String> {
        let scene: format::Scene =
            serde_json::from_value(self.doc.root().clone()).map_err(|e| e.to_string())?;
        crate::doctor::faults(&mut self.stage, &scene, &self.scene)
    }
    /// Drawings each second.
    pub fn fps(&self) -> f32 {
        self.fps
    }
    /// Goes to a key (B-034): pauses at the drawing of time `t` and picks
    /// the part of member `who` (none: the whole puppet) and the channel
    /// `ch`. A pose that waits for K becomes a key first, as Tab does.
    pub fn go_to_key(&mut self, t: f32, who: &str, part: Option<&str>, ch: Option<Channel>) {
        if self.take.is_some() {
            return;
        }
        self.keep_pose_or_say();
        let ji = self
            .joints
            .iter()
            .position(|j| j.who == who && part.is_none_or(|p| j.name == p));
        if let Some(ji) = ji {
            self.ji = ji;
            self.whole = part.is_none();
            if let Some(ch) = ch {
                self.channel = ch;
            }
        }
        self.drop_pose();
        self.playing = false;
        let last = (self.stage.length * self.fps - 1.0).max(0.0);
        self.playhead = (t * self.fps).round().clamp(0.0, last) / self.fps;
        let what = match ch {
            Some(ch) => ch.key(),
            None => "show",
        };
        self.note = match ji {
            Some(_) => format!(
                "the {what} key of {} at {:.2} s",
                self.target_name(),
                self.playhead
            ),
            None => format!(
                "{} cannot be picked: went to {:.2} s",
                part.unwrap_or(who),
                self.playhead
            ),
        };
    }
    /// Changes the keys with `edit`, as one change for Z (B-035: the
    /// timeline moves, deletes, pastes and eases keys). `edit` gets the
    /// camera keys too (`timeline_keys`), and returns the note. A pose that waits for K becomes a key first, as Tab
    /// does. Not while a take records.
    pub fn edit_keys(&mut self, edit: impl FnOnce(&mut Vec<Value>) -> String) {
        if self.take.is_some() {
            self.note = "let go of the take first".into();
            return;
        }
        self.keep_pose_or_say();
        self.drop_pose();
        let mut keys = self.timeline_keys();
        let before = keys.clone();
        let note = edit(&mut keys);
        if keys == before {
            self.note = note;
            return;
        }
        let snap = self.snap();
        let (camera, keys) = Self::split_keys(keys);
        self.note = match self.put_all(camera, keys) {
            Ok(()) => {
                self.undo.push(snap);
                self.keys_version += 1;
                self.unsaved += 1;
                self.quit_warned = false;
                self.scaling = None;
                format!("{note} (Z undoes it)")
            }
            Err(e) => format!("the keys did not change: {e}"),
        };
    }
    /// Puts the camera keys and the keys in the scene and on the stage.
    fn put_all(&mut self, camera: Vec<Value>, keys: Vec<Value>) -> Result<(), String> {
        if camera != self.doc.camera_json() {
            self.put_camera(camera)?;
        }
        self.doc.set_keys_json(keys);
        self.stage.set_keys(&self.doc.keys()?)
    }
    /// The time of the drawing on the picture, and the length of the scene.
    pub fn time(&self) -> (f32, f32) {
        (self.t, self.stage.length)
    }
    /// Pictures drawn each second.
    pub fn rate(&self) -> f32 {
        self.rate
    }
    pub fn note(&self) -> &str {
        &self.note
    }
    /// The name of the picked joint, its number and the number of joints.
    pub fn joint(&self) -> (String, usize, usize) {
        match self.joints.get(self.ji) {
            Some(j) => (j.name.clone(), self.ji + 1, self.joints.len()),
            None => (String::new(), 0, 0),
        }
    }
    /// The channel that a pose sets, and whether it moves the whole
    /// puppet (B-025).
    pub fn channel(&self) -> (Channel, bool) {
        (self.channel, self.whole)
    }
    pub fn set_channel(&mut self, ch: Channel, whole: bool) {
        if (ch, whole) != (self.channel, self.whole) && self.take.is_none() {
            self.keep_pose_or_say();
            self.channel = ch;
            self.whole = whole;
            self.drop_pose();
        }
    }
    /// The channel in words.
    pub fn channel_name(&self) -> &'static str {
        match self.channel {
            Channel::Turn => "turn",
            Channel::Scale => "squash and stretch",
            Channel::Move => "move",
        }
    }
    /// The part that a pose sets (none: the whole puppet), as an index
    /// and as a name.
    pub(super) fn target_part(&self) -> (Option<usize>, Option<String>) {
        match self.joints.get(self.ji) {
            Some(j) if !self.whole => (Some(j.part), Some(j.name.clone())),
            _ => (None, None),
        }
    }
    /// The name of what a pose sets: the part, or the whole puppet.
    pub fn target_name(&self) -> String {
        match self.joints.get(self.ji) {
            Some(j) if self.whole => format!("all of {}", j.who),
            Some(j) => j.name.clone(),
            None => String::new(),
        }
    }
    /// The value of the channel on the picture now: the pose, or the keys.
    pub fn value(&self) -> [f32; 2] {
        let ch = self.channel;
        if let Some(l) = self.stage.live
            && let Some(j) = self.joints.get(self.ji)
            && l.member == j.member
            && l.part == self.target_part().0
            && l.channel == ch
        {
            return l.v;
        }
        if let Some(v) = self.free_value() {
            return v;
        }
        match self.joints.get(self.ji) {
            Some(j) => self.stage.keyed(j.member, self.target_part().0, ch, self.t),
            None => ch.start(),
        }
    }
    /// The value of the channel as text.
    pub fn value_text(&self) -> String {
        value_text(self.channel, self.value())
    }
    /// Poses the channel to `v`, as a drag does, for the next step. Only
    /// when paused; K then sets the key.
    pub fn set_value(&mut self, v: [f32; 2]) {
        if (!self.playing || !self.auto_key) && self.take.is_none() {
            self.typed = Some(v);
        }
    }
    /// Forgets a pose that is not a key.
    pub(super) fn drop_pose(&mut self) {
        self.pose = None;
        self.pose_drag = None;
        self.typed = None;
        self.stopped = None;
        self.stage.live = None;
    }
    /// Sets the key of a pose that waits for K, at its drawing, before
    /// the pick changes or the scene saves (B-030). Mikey's bug: a turn or
    /// a move of the whole puppet snapped back when he picked a part.
    /// With auto-key on, also when the scene starts to play or the
    /// drawing changes (B-036). With auto-key off, the pose stays as a
    /// free pose and no key is set (D22).
    pub(super) fn keep_pose(&mut self) -> Result<(), String> {
        let Some(v) = self.pose else { return Ok(()) };
        let (ji, d) = self.pose_at;
        if self.take.is_some() || ji != self.ji {
            return Ok(());
        }
        if !self.auto_key {
            self.free_pose();
            return Ok(());
        }
        let j = self.joints[ji].clone();
        let (_, part) = self.target_part();
        let ch = self.channel;
        let t = d as f32 / self.fps;
        let mut keys = self.doc.keys_json();
        let before = keys.clone();
        set_channel_key(&mut keys, &j.who, part.as_deref(), ch, t, v);
        self.set_keys(before, keys)?;
        self.note = format!(
            "kept the {} pose of {} at {t:.2} s as a key: {} (Z undoes it)",
            self.channel_name(),
            self.target_name(),
            value_text(ch, v)
        );
        self.drop_pose();
        Ok(())
    }
    /// Puts the pose that waits in the free poses of the stage, in place
    /// of a free pose of the same part and channel (B-036).
    fn free_pose(&mut self) {
        if let Some(l) = self.stage.live.filter(|_| self.pose.is_some()) {
            self.stage
                .free
                .retain(|f| (f.member, f.part, f.channel) != (l.member, l.part, l.channel));
            self.stage.free.push(l);
        }
        self.drop_pose();
    }
    /// The free pose of the picked channel, if there is one (B-036).
    pub(super) fn free_value(&self) -> Option<[f32; 2]> {
        let j = self.joints.get(self.ji)?;
        let part = self.target_part().0;
        self.stage
            .free
            .iter()
            .find(|f| (f.member, f.part, f.channel) == (j.member, part, self.channel))
            .map(|f| f.v)
    }
    /// Forgets the free pose of the picked channel: K keyed it (B-036).
    pub(super) fn forget_free(&mut self) {
        if let Some(j) = self.joints.get(self.ji) {
            let key = (j.member, self.target_part().0, self.channel);
            self.stage
                .free
                .retain(|f| (f.member, f.part, f.channel) != key);
        }
    }
    pub fn auto_key(&self) -> bool {
        self.auto_key
    }
    /// The number of free poses on the stage (B-036).
    pub fn free_poses(&self) -> usize {
        self.stage.free.len() + usize::from(!self.auto_key && self.pose.is_some())
    }
    /// Auto-key on or off (B-036, D22). On: the free poses go, and the
    /// puppet shows its keys again. Off: a pose that waits for K becomes
    /// a key first, because it was made with auto-key on.
    pub fn set_auto_key(&mut self, on: bool) {
        if on == self.auto_key {
            return;
        }
        if self.take.is_some() {
            self.note = "let go of the take first".into();
            return;
        }
        if on {
            let n = self.free_poses();
            self.drop_pose();
            self.stage.free.clear();
            self.auto_key = true;
            self.note = match n {
                0 => "auto-key on: a pose keys itself".into(),
                n => format!("auto-key on: a pose keys itself ({n} free poses went away)"),
            };
        } else {
            self.keep_pose_or_say();
            self.auto_key = false;
            self.note = "auto-key off: move the puppet freely, no key is set (K still keys)".into();
        }
        self.drawn = None;
        self.keys_version += 1;
    }
    /// `keep_pose` for a caller that cannot return an error: the note
    /// says it.
    pub(super) fn keep_pose_or_say(&mut self) {
        if let Err(e) = self.keep_pose() {
            self.note = format!("the pose was not kept: {e}");
        }
    }
    /// Puts `keys` in the scene and on the stage, as one change for Z.
    pub(super) fn set_keys(&mut self, before: Vec<Value>, keys: Vec<Value>) -> Result<(), String> {
        self.undo.push(Snap {
            keys: before,
            camera: self.doc.camera_json(),
            cast: self.doc.cast_json(),
            limits: self.limits_now(),
        });
        self.doc.set_keys_json(keys);
        self.stage.set_keys(&self.doc.keys()?)?;
        self.keys_version += 1;
        self.unsaved += 1;
        self.quit_warned = false;
        Ok(())
    }
    /// The value after a drag of (dx, dy) picture pixels from `base`.
    pub(super) fn dragged(&self, base: [f32; 2], dx: f32, dy: f32, t: f32) -> [f32; 2] {
        match self.channel {
            // Up turns counterclockwise (a negative angle).
            Channel::Turn => [base[0] + dy * MOUSE_GAIN, 0.0],
            Channel::Scale => [base[0] + dx * SCALE_GAIN, base[1] - dy * SCALE_GAIN],
            Channel::Move => {
                // The drag in the frame of the move: the part follows the
                // mouse.
                let j = &self.joints[self.ji];
                let f = self
                    .stage
                    .move_frame(j.member, self.target_part().0, t, self.w);
                let det = f.sx * f.sy - f.kx * f.ky;
                if det.abs() < 1e-9 {
                    return base;
                }
                [
                    base[0] + (f.sy * dx - f.kx * dy) / det,
                    base[1] + (-f.ky * dx + f.sx * dy) / det,
                ]
            }
        }
    }

    /// The limit dial of the picked joint (B-024).
    pub fn dial(&self) -> Dial {
        Dial {
            cur: self.cur,
            limit: self.limits.get(self.ji).copied().flatten(),
            stopped: self.stopped,
        }
    }

    /// The picked part and its children up close, in a picture of at most
    /// `w` by `h` pixels (B-024). It draws again only when the picture
    /// of the stage changed, or the size.
    pub fn closeup(&mut self, w: u32, h: u32) -> Option<&Closeup> {
        let j = self.joints.get(self.ji)?;
        let state = self.drawn?;
        let (w, h) = (w.clamp(16, 1600), h.clamp(16, 1600));
        let fresh = matches!(&self.closeup, Some((s, c)) if *s == state && c.w == w && c.h == h);
        if !fresh {
            let t = self.t;
            let (pin, reach, centre) = self.stage.branch_reach(j.member, j.part, t);
            let mut pix = Pixmap::new(w, h)?;
            self.stage.fill_paper(&mut pix);
            let radius = w.min(h) as f32 / 2.0 * 0.92;
            let k = radius / reach;
            let (cx, cy) = (w as f32 / 2.0, h as f32 / 2.0);
            let view = tiny_skia::Transform::from_translate(cx, cy)
                .pre_scale(k, k)
                .pre_translate(-pin[0], -pin[1]);
            self.stage.draw_branch(j.member, j.part, t, view, &mut pix);
            let mut buf = vec![0u32; (w * h) as usize];
            to_buffer(&pix, &mut buf);
            let sign = if self.stage.is_mirrored(j.member, j.part, t) {
                -1.0
            } else {
                1.0
            };
            let now = (centre[1] - pin[1]).atan2(centre[0] - pin[0]);
            let serial = self.closeup.as_ref().map_or(0, |(_, c)| c.serial + 1);
            let c = Closeup {
                serial,
                w,
                h,
                buf,
                pin: (cx, cy),
                radius,
                now,
                sign,
                stage_pin: pin,
                stage_per_px: 1.0 / k,
                picture_per_px: self.stage.picture_per_stage(self.w) / k,
            };
            self.closeup = Some((state, c));
        }
        self.closeup.as_ref().map(|(_, c)| c)
    }

    /// The width of the joint view's last picture, in pixels.
    #[cfg(test)]
    pub fn closeup_size(&self) -> Option<u32> {
        self.closeup.as_ref().map(|(_, c)| c.w)
    }

    /// The part under the point (x, y) of the joint view's picture: the
    /// picked part or one of its children (B-037).
    pub fn part_in_closeup(&self, x: f32, y: f32) -> Option<String> {
        let j = self.joints.get(self.ji)?;
        let (_, c) = self.closeup.as_ref()?;
        let at = [
            c.stage_pin[0] + (x - c.pin.0) * c.stage_per_px,
            c.stage_pin[1] + (y - c.pin.1) * c.stage_per_px,
        ];
        let pi = self.stage.branch_part_at(j.member, j.part, self.t, at)?;
        Some(self.stage.cast[j.member].parts[pi].name.clone())
    }

    /// A click on the joint view (B-037): picks the part under the point
    /// (x, y) of its picture, as Tab does. True if it picked a new part.
    pub fn pick_in_closeup(&mut self, x: f32, y: f32) -> bool {
        if self.take.is_some() {
            return false;
        }
        let Some(name) = self.part_in_closeup(x, y) else {
            return false;
        };
        let j = &self.joints[self.ji];
        let member = j.member;
        let Some(ji) = self
            .joints
            .iter()
            .position(|j| j.member == member && j.name == name)
        else {
            return false;
        };
        if ji == self.ji {
            return false;
        }
        self.keep_pose_or_say();
        self.ji = ji;
        self.whole = false;
        self.drop_pose();
        self.note = format!("picked {name} in the joint view");
        true
    }

    /// The limit of the picked joint, as text.
    pub fn limit_text(&self) -> String {
        let text = match self.limits.get(self.ji).copied().flatten() {
            Some(l) if l.locked => format!("limit {} to {}", num(l.lo), num(l.hi)),
            Some(l) => format!("limit {} to {} UNLOCKED", num(l.lo), num(l.hi)),
            None => "no limit".into(),
        };
        if self.stopped.is_some() {
            text + ", STOPPED at the limit"
        } else {
            text
        }
    }
    /// The turn of the picked joint on the picture, in degrees.
    pub fn turn(&self) -> f32 {
        self.cur
    }
    pub fn state_text(&self) -> &'static str {
        match (&self.take, self.playing, self.pose, self.auto_key) {
            (Some(_), _, _, _) => "RECORDING",
            (None, true, _, _) => "playing",
            (None, false, None, _) => "paused",
            (None, false, Some(_), true) => "paused, pose not keyed",
            (None, false, Some(_), false) => "paused, free pose",
        }
    }
    /// The sign of auto-key, for the screen (B-036).
    pub fn auto_key_text(&self) -> &'static str {
        if self.auto_key {
            "auto-key on"
        } else {
            "AUTO-KEY OFF: nothing is keyed"
        }
    }

    /// One line of state, for the title of the `bent puppet` window.
    pub fn status(&self) -> String {
        let (name, n, of) = self.joint();
        let (t, length) = self.time();
        let unsaved = if self.unsaved > 0 { ", not saved" } else { "" };
        format!(
            "bent puppet: {name} ({n}/{of}) {:.1} deg, {} | {} {t:.2}/{length:.1} s | {} | {:.0} fps | {} changes{unsaved} | {}",
            self.cur,
            self.limit_text(),
            self.state_text(),
            self.auto_key_text(),
            self.rate,
            self.undo.len(),
            self.note,
        )
    }

    /// Takes the time, the play, the pick, the channel and auto-key of
    /// `from`, and draws the picture again. The switch between Mikey's
    /// version of a scene and Claude's copy uses it (B-039, D21).
    pub fn carry_from(&mut self, from: &Session) {
        let last = (self.stage.length * self.fps - 1.0).max(0.0) / self.fps;
        self.playhead = from.playhead.clamp(0.0, last);
        self.playing = from.playing && from.take.is_none();
        if let Some(j) = from.joints.get(from.ji)
            && let Some(ji) = self
                .joints
                .iter()
                .position(|k| k.who == j.who && k.name == j.name)
        {
            self.ji = ji;
            self.channel = from.channel;
            self.whole = from.whole;
        }
        self.auto_key = from.auto_key;
        self.drawn = None;
        self.closeup = None;
    }

    /// The file at `path` holds the scene that this session has now.
    pub fn same_as_file(&self, path: &Path) -> bool {
        std::fs::read_to_string(path)
            .ok()
            .and_then(|t| serde_json::from_str::<Value>(&t).ok())
            .is_some_and(|v| v == *self.doc.root())
    }

    /// Saves the keys into the scene and the changed limits into the
    /// rigs. Returns what it did, as a note.
    pub fn save(&mut self) -> Result<String, String> {
        self.keep_pose()?;
        self.doc.save(&self.scene)?;
        let n = save_limits(&self.scene, &self.joints, &mut self.saved, &self.limits)?;
        self.unsaved = 0;
        let mut note = format!("saved {}", self.scene.display());
        if n > 0 {
            note += &format!(" and {n} limits");
        }
        eprintln!("bent: {note}");
        self.note = note.clone();
        Ok(note)
    }

    pub(super) fn count_rate(&mut self, redrawn: bool) {
        if redrawn {
            self.redraws += 1;
        }
        let since = self.rate_since.elapsed().as_secs_f32();
        if since >= 1.0 {
            self.rate = self.redraws as f32 / since;
            self.redraws = 0;
            self.rate_since = Instant::now();
        }
    }
}

impl Session {
    /// Shows the part of the stage that `view` names (the app's zoom,
    /// D30): the picture is drawn again at that zoom, so it stays sharp.
    /// The mouse and the marks follow it, because they go through the
    /// stage's view too.
    pub fn set_view(&mut self, view: crate::stage::Zoom) {
        if self.stage.view == view {
            return;
        }
        self.stage.view = view;
        self.layers = layers(&self.stage, self.w, self.h);
        self.drawn = None;
        self.closeup = None;
    }
}
