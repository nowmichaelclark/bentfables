//! `Session::step`: move the scene on and act on the input.

use super::*;

impl Session {
    /// Moves the scene on by `dt` seconds and acts on `input`. Draws the
    /// picture into `buf` again if it changed.
    pub fn step(&mut self, dt: f32, input: &Input) -> Result<Step, String> {
        let mut out = Step::default();
        let fps = self.fps;
        let length = self.stage.length;
        let mut wrapped = false;
        if self.playing {
            self.playhead += dt;
            if self.playhead >= length {
                self.playhead %= length;
                wrapped = true;
            }
        }

        if let Some((end, start)) = self.stop_at
            && (self.playhead >= end || wrapped || !self.playing)
        {
            // The play of a ready move is over (B-043).
            self.stop_at = None;
            self.playing = false;
            self.playhead = start;
        }

        // Acts that act once.
        if input.has(Act::PlayPause) {
            self.playing = !self.playing;
        }
        if input.has(Act::Start) {
            self.playhead = 0.0;
            wrapped = true;
        }
        if !self.playing {
            if input.has(Act::Back) {
                self.playhead = ((self.playhead * fps).round() - 1.0).max(0.0) / fps;
            }
            if input.has(Act::On) {
                self.playhead = ((self.playhead * fps).round() + 1.0).min(length * fps - 1.0) / fps;
            }
        }
        if input.has(Act::Light) {
            self.light = !self.light;
        }
        if input.has(Act::AutoKey) {
            self.set_auto_key(!self.auto_key);
        }
        if self.drawing.is_some() {
            return self.step_drawing(input);
        }
        if self.camera_on {
            return self.step_camera(input);
        }
        if self.place {
            return self.step_place(input);
        }
        if self.joints.is_empty() {
            // A scene without joints only plays.
            if input.has(Act::Quit) {
                out.quit = true;
            }
            let d = ((self.playhead * fps + 1e-3).floor() as u32).min((length * fps) as u32 - 1);
            self.t = d as f32 / fps;
            out.redrawn = self.draw(d);
            self.count_rate(out.redrawn);
            return Ok(out);
        }
        let n = self.joints.len();
        let repick = [
            Act::NextJoint,
            Act::LastJoint,
            Act::NextProp,
            Act::LastProp,
            Act::NextChannel,
            Act::Whole,
        ];
        if self.take.is_none() && repick.iter().any(|&a| input.has(a)) {
            self.keep_pose()?;
        }
        if self.take.is_none() {
            self.step_pick(input);
        }
        debug_assert!(self.ji < n);
        if self.take.is_none() && input.has(Act::NextChannel) {
            self.channel = self.channel.next();
            self.drop_pose();
            self.note = format!("a pose sets {}", self.channel_name());
        }
        if self.take.is_none() && input.has(Act::Whole) {
            self.whole = !self.whole;
            self.drop_pose();
            self.note = if self.whole {
                "a pose moves the whole puppet".into()
            } else {
                "a pose moves the picked part".into()
            };
        }
        let ji = self.ji;
        let j = self.joints[ji].clone();
        let (part_ix, part_name) = self.target_part();
        let ch = self.channel;
        // Takes and limits are of the turn of a part (B-025).
        let turning = ch == Channel::Turn && !self.whole;
        let back = input.has(Act::LastKey);
        let on = input.has(Act::NextKey);
        if !self.playing && (back || on) {
            let now_d = (self.playhead * fps + 1e-3).floor();
            let ds = channel_keys(&self.doc.keys_json(), &j.who, part_name.as_deref(), ch)
                .into_iter()
                .map(|k| (k.0 * fps).round());
            let to = if on {
                ds.into_iter().find(|&kd| kd > now_d)
            } else {
                ds.rev().find(|&kd| kd < now_d)
            };
            match to {
                Some(kd) => self.playhead = kd / fps,
                None => self.note = format!("no more {} keys of {}", ch.key(), self.target_name()),
            }
        }
        if self.take.is_none() && input.has(Act::Undo) {
            let n = self.stage.cast.len();
            self.undo_once()?;
            if self.stage.cast.len() != n {
                // Figures came or went, so the picked part (`j`) is of the
                // old cast. The next step goes on with the new one.
                let d = (self.playhead * fps + 1e-3).floor() as u32;
                let d = d.min((length * fps) as u32 - 1);
                self.t = d as f32 / fps;
                self.was_down = input.mouse_down;
                out.redrawn = self.draw(d);
                self.count_rate(out.redrawn);
                return Ok(out);
            }
        }
        if self.take.is_none() && input.has(Act::Save) {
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

        // The take.
        let d = ((self.playhead * fps + 1e-3).floor() as u32).min((length * fps) as u32 - 1);
        let t = d as f32 / fps;
        self.t = t;
        // A pose that is not a key keys itself when the scene plays, or
        // when the drawing changes (B-036). With auto-key off it stays
        // free, also while the scene plays (D22).
        if self.auto_key && self.pose.is_some() && (self.playing || self.pose_at != (ji, d)) {
            self.keep_pose()?;
        }
        if self.auto_key && self.pose.is_some() && (self.playing || self.pose_at != (ji, d)) {
            self.pose = None;
            self.pose_drag = None;
            self.stage.live = None;
            self.note = "the pose was not keyed (K sets a key)".into();
        }
        if self.stopped.is_some() && self.pose.is_none() && self.take.is_none() {
            self.stopped = None;
        }
        let mouse_y = input.mouse_y;
        // A press on a limit line drags that edge of the limit (B-017).
        // While it drags, the mouse does not turn the part.
        let press = input.mouse_down && !self.was_down;
        self.was_down = input.mouse_down;
        if press
            && !input.in_joint_view
            && self.take.is_none()
            && turning
            && let (Some(l), Some(e)) = (self.limits[ji], self.edge_at(input.mouse_x, mouse_y))
        {
            self.undo.push(self.snap());
            self.edge_drag = Some((e, l));
        }
        if let Some((edge, before)) = self.edge_drag {
            if input.mouse_down {
                let geo = self.edges.expect("a drag starts on the lines");
                if let Some(v) = geo.turn_at(input.mouse_x, mouse_y)
                    && let Some(l) = self.limits[ji]
                {
                    // The edge moves by the short way from where it is,
                    // not a whole turn away (B-024).
                    let old = match edge {
                        Edge::Lo => l.lo,
                        Edge::Hi => l.hi,
                    };
                    let l = l.with_edge(edge, wrap_near(v, old)).normal();
                    if Some(l) != self.limits[ji] {
                        self.set_limit(ji, l);
                    }
                }
            } else {
                self.edge_drag = None;
                if self.limits[ji] != Some(before) {
                    self.unsaved += 1;
                    self.quit_warned = false;
                } else {
                    // A press with no move changed nothing.
                    self.undo.pop();
                }
            }
        }
        let mouse_down = input.mouse_down && self.edge_drag.is_none();
        let (up, down) = (input.up, input.down);
        let held = mouse_down || up || down;
        // With auto-key on, a drag while the scene plays records a take
        // of the channel of the part or of the whole puppet (B-031).
        if let Some(tk) = &mut self.take
            && (wrapped || !held || !self.playing)
        {
            // The take ends at the end of the loop too, so that it does
            // not run on over the start.
            let samples = std::mem::take(&mut tk.samples);
            let (part, ch) = (tk.part_name.clone(), tk.channel);
            self.take = None;
            self.stage.live = None;
            if !samples.is_empty() {
                let mut keys = self.doc.keys_json();
                self.undo.push(self.snap());
                apply_channel_take(&mut keys, &j.who, part.as_deref(), ch, &samples);
                self.doc.set_keys_json(keys);
                self.stage.set_keys(&self.doc.keys()?)?;
                self.keys_version += 1;
                self.unsaved += 1;
                self.quit_warned = false;
                self.note = format!(
                    "take of {} ({}): {:.2} s to {:.2} s",
                    part.unwrap_or_else(|| format!("all of {}", j.who)),
                    ch.key(),
                    samples[0].0,
                    t
                );
            }
        } else if self.take.is_none() && held && self.playing && !wrapped && self.auto_key {
            let mut base = self.stage.keyed(j.member, part_ix, ch, t);
            if turning {
                base[0] = Limit::near_turn(self.limits[ji], base[0]);
            }
            self.take = Some(Take {
                part: part_ix,
                part_name: part_name.clone(),
                channel: ch,
                base,
                press: (input.mouse_x, mouse_y),
                keyed: 0.0,
                samples: Vec::new(),
            });
        }
        if let Some(tk) = &self.take {
            let (mut base, mut press, mut keyed) = (tk.base, tk.press, tk.keyed);
            // Up turns counterclockwise, stretches up and moves up.
            let speed = match ch {
                Channel::Turn => -KEY_SPEED,
                Channel::Scale => SCALE_KEY_SPEED,
                Channel::Move => -MOVE_KEY_SPEED,
            };
            if up {
                keyed += speed * dt;
            }
            if down {
                keyed -= speed * dt;
            }
            let i = if ch == Channel::Turn { 0 } else { 1 };
            let mut raw = self.dragged(base, input.mouse_x - press.0, mouse_y - press.1, t);
            raw[i] += keyed;
            let mut v = raw;
            if turning {
                let limit = self.limits[ji];
                v[0] = limit.map_or(raw[0], |l| l.clamp(raw[0]));
                self.stopped = limit
                    .filter(|_| v[0] != raw[0])
                    .and_then(|l| l.past(raw[0]));
                if v[0] != raw[0] {
                    // At the limit: the part stops, and a move back turns
                    // it back at once.
                    base = v;
                    press = (input.mouse_x, mouse_y);
                    keyed = 0.0;
                }
            }
            let tk = self.take.as_mut().expect("a take records");
            (tk.base, tk.press, tk.keyed) = (base, press, keyed);
            if tk.samples.last().is_none_or(|s| s.0 != t) {
                tk.samples.push((t, v));
            }
            self.stage.live = Some(Live {
                member: j.member,
                part: tk.part,
                channel: ch,
                v,
            });
        }

        // Pose by pose, while paused (D12). The pose sets one channel of
        // the part or of the whole puppet (B-025). With auto-key off, also
        // while the scene plays (B-036).
        if (!self.playing || !self.auto_key) && self.take.is_none() {
            let free = self.free_value();
            let now_value = self
                .pose
                .or(free)
                .unwrap_or_else(|| self.stage.keyed(j.member, part_ix, ch, t));
            // A turn starts within half a turn of the limit, so that a
            // turn a whole turn off (Mikey's larm, B-024) comes back.
            let limit = if turning { self.limits[ji] } else { None };
            let start = match ch {
                Channel::Turn => [Limit::near_turn(limit, now_value[0]), 0.0],
                _ => now_value,
            };
            let mut v = start;
            if mouse_down {
                let (px, py, base) = *self
                    .pose_drag
                    .get_or_insert((input.mouse_x, mouse_y, start));
                v = self.dragged(base, input.mouse_x - px, mouse_y - py, t);
            } else {
                self.pose_drag = None;
            }
            // Up turns counterclockwise, stretches up and moves up.
            let k = dt
                * match ch {
                    Channel::Turn => -KEY_SPEED,
                    Channel::Scale => SCALE_KEY_SPEED,
                    Channel::Move => -MOVE_KEY_SPEED,
                };
            let i = if ch == Channel::Turn { 0 } else { 1 };
            if up {
                v[i] += k;
            }
            if down {
                v[i] -= k;
            }
            if let Some(typed) = self.typed.take() {
                v = typed;
            }
            if v != start && ch == Channel::Turn {
                let c = limit.map_or(v[0], |l| l.clamp(v[0]));
                if c != v[0]
                    && let Some(d) = &mut self.pose_drag
                {
                    *d = (input.mouse_x, mouse_y, [c, 0.0]);
                }
                self.stopped = if c != v[0] {
                    limit.and_then(|l| l.past(v[0]))
                } else {
                    None
                };
                v[0] = c;
            }
            if v != start {
                self.pose = Some(v);
                self.pose_at = (ji, d);
            }
            let set = input.has(Act::SetKey);
            let del = input.has(Act::DeleteKey);
            if set || del {
                let mut keys = self.doc.keys_json();
                let before = keys.clone();
                let name = self.target_name();
                let what = self.channel_name();
                let changed = if set {
                    let fresh = self.pose.is_some() || free.is_some();
                    set_channel_key(&mut keys, &j.who, part_name.as_deref(), ch, t, v);
                    self.note = format!("{what} key of {name} at {t:.2} s: {}", value_text(ch, v));
                    if !fresh {
                        // Mikey's note (B-024): a key without a new pose
                        // keeps the value that was already here.
                        self.note += " (no new pose here: the key keeps the value that was here)";
                    }
                    true
                } else if remove_channel_at(&mut keys, &j.who, part_name.as_deref(), ch, t) {
                    self.note = format!("deleted the {what} key of {name} at {t:.2} s");
                    true
                } else {
                    self.note = format!("no {what} key of {name} at {t:.2} s");
                    false
                };
                if changed {
                    self.set_keys(before, keys)?;
                    self.pose = None;
                    self.pose_drag = None;
                    if set {
                        // K keys a free pose: it goes away (B-036).
                        self.forget_free();
                    }
                }
            }
            self.stage.live = self.pose.map(|v| Live {
                member: j.member,
                part: part_ix,
                channel: ch,
                v,
            });
        } else if self.playing && input.has(Act::SetKey) {
            self.note = "pause first (Space): K sets a key at a drawing".into();
        }

        // The limit of the joint (B-014).
        self.cur = match self.stage.live {
            Some(l) if (l.member, l.part, l.channel) == (j.member, Some(j.part), Channel::Turn) => {
                l.v[0]
            }
            _ => self
                .stage
                .free
                .iter()
                .find(|f| (f.member, f.part, f.channel) == (j.member, Some(j.part), Channel::Turn))
                .map_or_else(
                    || self.stage.keyed(j.member, Some(j.part), Channel::Turn, t)[0],
                    |f| f.v[0],
                ),
        };
        let cur = self.cur;
        let lock = turning && input.has(Act::Lock);
        let near = turning && self.take.is_none() && input.has(Act::Near);
        let remove = turning && self.take.is_none() && input.has(Act::NoLimit);
        if remove {
            if self.limits[ji].is_some() {
                self.undo.push(self.snap());
                self.clear_limit(ji);
                self.unsaved += 1;
                self.quit_warned = false;
            } else {
                self.note = format!("{} has no limit", j.name);
            }
        }
        if !turning && (input.has(Act::Lock) || input.has(Act::Near) || input.has(Act::NoLimit)) {
            self.note = "a limit is of the turn of a part (C picks turn, W the part)".into();
        }
        if lock || near {
            let new = match self.limits[ji] {
                Some(mut l) if lock => {
                    l.locked = !l.locked;
                    Some(l)
                }
                None if lock => {
                    self.note = format!("{} has no limit: N sets one", j.name);
                    None
                }
                old => Some(Limit::set_near(old, Limit::near_turn(old, cur)).normal()),
            };
            if let Some(l) = new {
                self.undo.push(self.snap());
                self.set_limit(ji, l);
                // A save writes the edges and the lock (B-017).
                self.unsaved += 1;
                self.quit_warned = false;
            }
        }

        out.redrawn = self.draw(d);
        self.count_rate(out.redrawn);
        Ok(out)
    }
}

impl Session {
    /// Tab picks among the parts of the puppets, P among the props (D26).
    /// A scene with no puppet lets Tab pick the props too.
    fn step_pick(&mut self, input: &Input) {
        let tab = [Act::NextJoint, Act::LastJoint].map(|a| input.has(a));
        let p = [Act::NextProp, Act::LastProp].map(|a| input.has(a));
        let of = |prop: bool| -> Vec<usize> {
            (0..self.joints.len())
                .filter(|&i| self.joints[i].prop == prop)
                .collect()
        };
        if tab[0] || tab[1] {
            let mut pick = of(false);
            if pick.is_empty() {
                pick = (0..self.joints.len()).collect();
            }
            if let Some(i) = cycle(&pick, Some(self.ji), tab[0]) {
                self.ji = i;
            }
        }
        if p[0] || p[1] {
            match cycle(&of(true), Some(self.ji), p[0]) {
                Some(i) => {
                    self.ji = i;
                    self.whole = false;
                    self.note = format!("picked the prop {}", self.joints[i].who);
                }
                None => self.note = "this scene has no props".into(),
            }
        }
    }
}
