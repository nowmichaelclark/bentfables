//! The Together window's work on the scene (B-048): put a figure on a part
//! of another, draw an opening with the mouse, and change a figure into
//! another one. `crate::together` does it, as `bent scene` does.

use super::*;
use crate::together;

/// An opening that a person draws: a drag from one corner to the other.
pub struct Drawing {
    oval: bool,
    /// The figure that the opening belongs to. None: the stage.
    of: Option<String>,
    from: Option<(f32, f32)>,
    to: (f32, f32),
}

/// What a figure sits on, and whether it shows through an opening.
#[derive(Default)]
pub struct Ties {
    pub on: Option<String>,
    pub inside: bool,
}

impl Session {
    /// The ties of the picked figure.
    pub fn ties(&self) -> Ties {
        let m = self.move_figure().and_then(|w| self.stage.member(&w));
        m.map_or(Ties::default(), |i| {
            let m = &self.stage.cast[i];
            Ties {
                on: m.on.as_ref().map(|(w, p)| format!("{w}/{p}")),
                inside: m.inside.is_some(),
            }
        })
    }

    /// The parts of a figure, by name.
    pub fn parts_of(&self, who: &str) -> Vec<String> {
        let m = self.stage.member(who).map(|i| &self.stage.cast[i]);
        m.map_or(Vec::new(), |m| {
            m.parts.iter().map(|p| p.name.clone()).collect()
        })
    }

    /// Changes the cast and the keys with `f`, as one change for Z.
    fn tie(
        &mut self,
        note: &str,
        f: impl FnOnce(&Stage, &Path, &mut Vec<Value>, &mut Vec<Value>, f32) -> Result<(), String>,
    ) {
        if self.take.is_some() {
            return;
        }
        self.keep_pose_or_say();
        self.drop_pose();
        let (mut cast, mut keys) = (self.doc.cast_json(), self.doc.keys_json());
        if let Err(e) = f(&self.stage, &self.scene, &mut cast, &mut keys, self.t) {
            self.note = e;
            return;
        }
        let snap = self.snap();
        self.doc.set_cast_json(cast);
        self.doc.set_keys_json(keys);
        if let Err(e) = self.sync_cast() {
            // Back, so that an error changes nothing.
            self.doc.set_cast_json(snap.cast);
            self.doc.set_keys_json(snap.keys);
            let _ = self.sync_cast();
            self.note = e;
            return;
        }
        self.undo.push(snap);
        self.unsaved += 1;
        self.quit_warned = false;
        self.scaling = None;
        self.note = format!("{note} (Z undoes it)");
    }

    /// How fast a member runs past. None: it stands still (B-051).
    pub fn run_of(&self, who: &str) -> Option<f32> {
        self.stage.cast[self.stage.member(who)?].run
    }

    /// Lets member `who` run past, or stops it. A `drag` of the speed is
    /// one change for Z.
    pub fn set_run(&mut self, who: &str, speed: Option<f32>, drag: bool) {
        let group = drag.then(|| format!("{who} runs"));
        let same = drag && self.scaling == group;
        let had = self.undo.len();
        self.tie(&crate::run::text(who, speed), |stage, _, cast, keys, _| {
            crate::run::set(stage, cast, keys, who, speed).map(|_| ())
        });
        if self.undo.len() > had {
            if same {
                self.undo.pop();
                self.unsaved -= 1;
            }
            self.scaling = group;
        }
    }

    /// Puts the picked figure on a part (`man/head`), or takes it off.
    pub fn put_on(&mut self, host: Option<&str>) {
        let Some(who) = self.move_figure() else {
            return;
        };
        let note = match host {
            Some(h) => format!("{who} sits on {h}"),
            None => format!("{who} is on its own"),
        };
        self.tie(&note, |stage, _, cast, keys, t| {
            together::put_on(stage, cast, keys, &who, host, t)
        });
    }

    /// The picked figure shows everywhere again.
    pub fn close_opening(&mut self) {
        let Some(who) = self.move_figure() else {
            return;
        };
        self.tie(
            &format!("{who} shows everywhere"),
            |stage, _, cast, _, t| together::inside(stage, cast, &who, None, t),
        );
    }

    /// `from` (a figure, or `man/head`) changes into `into` at the time
    /// on the screen.
    pub fn change_into(&mut self, from: &str, into: &str) {
        let note = format!("{from} changes into {into}");
        self.tie(&note, |stage, scene, cast, keys, t| {
            let target = together::Target {
                stage,
                scene,
                cast,
                keys,
            };
            together::change(target, from, into, t)
        });
    }

    /// The next drag on the picture draws an opening for the picked
    /// figure.
    pub fn draw_an_opening(&mut self, oval: bool, of: Option<String>) {
        self.playing = false;
        self.keep_pose_or_say();
        self.drop_pose();
        self.drawing = Some(Drawing {
            oval,
            of,
            from: None,
            to: (0.0, 0.0),
        });
        self.drawn = None;
        self.note = "drag on the picture, from one corner of the opening to the other".into();
    }

    pub fn is_drawing(&self) -> bool {
        self.drawing.is_some()
    }

    pub fn stop_drawing(&mut self) {
        self.drawing = None;
        self.drawn = None;
        self.note.clear();
    }

    /// The points of the drawing, in picture pixels.
    fn drawn_points(&self) -> Option<Vec<[f32; 2]>> {
        let d = self.drawing.as_ref()?;
        let a = d.from?;
        Some(together::shape([a.0, a.1], [d.to.0, d.to.1], d.oval))
    }

    /// One step while a person draws an opening. The play acts are done.
    pub(super) fn step_drawing(&mut self, input: &Input) -> Result<Step, String> {
        let mut out = Step::default();
        let press = input.mouse_down && !self.was_down;
        self.was_down = input.mouse_down;
        self.playing = false;
        let at = (input.mouse_x, input.mouse_y);
        let last = (self.stage.length * self.fps) as u32;
        let d = ((self.playhead * self.fps + 1e-3).floor() as u32).min(last.saturating_sub(1));
        self.t = d as f32 / self.fps;
        if let Some(dr) = &mut self.drawing {
            if press {
                dr.from = Some(at);
            }
            if input.mouse_down && dr.to != at {
                dr.to = at;
                self.drawn = None;
            }
        }
        let big = |d: &Drawing| {
            d.from
                .is_some_and(|a| (a.0 - d.to.0).abs() > 4.0 && (a.1 - d.to.1).abs() > 4.0)
        };
        if !input.mouse_down && self.drawing.as_ref().is_some_and(|d| d.from.is_some()) {
            let points = self
                .drawn_points()
                .filter(|_| self.drawing.as_ref().is_some_and(big));
            let of = self.drawing.take().and_then(|d| d.of);
            self.drawn = None;
            if let (Some(p), Some(who)) = (points, self.move_figure()) {
                // From the picture to the frame of the camera.
                let back = self.stage.view_of(self.w).invert().ok_or("no view")?;
                let p: Vec<[f32; 2]> = p
                    .iter()
                    .map(|p| [back.sx * p[0] + back.tx, back.sy * p[1] + back.ty])
                    .collect();
                self.tie(
                    &format!("{who} shows only in the opening"),
                    |stage, _, cast, _, t| {
                        together::inside(stage, cast, &who, Some((&p, of.as_deref())), t)
                    },
                );
            }
        }
        out.redrawn = self.draw(d);
        self.count_rate(out.redrawn);
        Ok(out)
    }

    /// The outline of the opening while it is drawn.
    pub(super) fn draw_opening(&mut self) {
        let Some(p) = self.drawn_points() else { return };
        for (i, a) in p.iter().enumerate() {
            let b = p[(i + 1) % p.len()];
            let n = (b[0] - a[0]).abs().max((b[1] - a[1]).abs()).ceil().max(1.0);
            for k in 0..=n as i32 {
                let f = k as f32 / n;
                let (x, y) = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f);
                for (ox, oy) in [(0, 0), (1, 0), (0, 1), (1, 1)] {
                    let (x, y) = (x as i32 + ox, y as i32 + oy);
                    if x >= 0 && y >= 0 && x < self.w as i32 && y < self.h as i32 {
                        self.buf[(y as u32 * self.w + x as u32) as usize] = LIMIT;
                    }
                }
            }
        }
    }
}
