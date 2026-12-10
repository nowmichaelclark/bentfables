//! The view of the cut-out editor: the texture, the cut look, the brush.

use super::*;

impl Editor {
    /// The texture of the view.
    pub(super) fn image(&self) -> egui::ColorImage {
        let size = [self.small.w, self.small.h];
        let rgb = &self.small.data;
        let Some(mask) = &self.mask else {
            let px = rgb.chunks_exact(3);
            let pixels = px
                .map(|p| egui::Color32::from_rgb(p[0], p[1], p[2]))
                .collect();
            return egui::ColorImage::new(size, pixels);
        };
        match self.show {
            Show::Mask => {
                // The background goes towards red, by how sure the mask is.
                let pixels = rgb
                    .chunks_exact(3)
                    .zip(&mask.data)
                    .map(|(p, &m)| {
                        let t = (255 - m) as u32 * 150 / 255;
                        let mix = |v: u8, to: u32| ((v as u32 * (255 - t) + to * t) / 255) as u8;
                        egui::Color32::from_rgb(mix(p[0], 230), mix(p[1], 30), mix(p[2], 30))
                    })
                    .collect();
                egui::ColorImage::new(size, pixels)
            }
            Show::Cut => {
                let (img, alpha) = self.cut_look(mask);
                let ground = 34u32;
                let pixels = img
                    .data
                    .chunks_exact(3)
                    .zip(&alpha.data)
                    .map(|(p, &a)| {
                        let a = a as u32;
                        let mix = |v: u8| ((v as u32 * a + ground * (255 - a)) / 255) as u8;
                        egui::Color32::from_rgb(mix(p[0]), mix(p[1]), mix(p[2]))
                    })
                    .collect();
                egui::ColorImage::new(size, pixels)
            }
        }
    }

    /// The small copy as `bent cut parts` cuts it: the smoothed hard edge
    /// (`smooth` 2 px, scaled) and the fringe step, at the view's scale.
    pub(super) fn cut_look(&self, mask: &Img) -> (Img, Img) {
        let mut rgb = self.small.clone();
        let mut hard = mask.clone();
        let smooth = (2.0 * self.k) as f32;
        if smooth > 0.2 {
            pil::gaussian_blur(&mut hard, smooth);
        }
        hard.threshold(128);
        let mut alpha = hard.clone();
        if let Some(f) = &self.fringe {
            let small = Fringe {
                band: (f.band as f64 * self.k).max(1.0) as f32,
                chroma: f.chroma,
            };
            let edge = fringe::apply(&mut rgb, mask, &hard, &small);
            for (a, e) in alpha.data.iter_mut().zip(&edge.data) {
                *a = ((*a as u32 * *e as u32) / 255) as u8;
            }
        }
        (rgb, alpha)
    }

    /// The photo, the mask and the brush. The mouse paints here.
    pub fn view(&mut self, ui: &mut egui::Ui) {
        // While a stroke is drawn, the cut-out look waits for its end.
        let drawing = self.current.is_some() && self.show == Show::Cut;
        if (self.stale && !drawing) || self.texture.is_none() {
            let image = self.image();
            match &mut self.texture {
                Some(t) => t.set(image, egui::TextureOptions::LINEAR),
                None => {
                    self.texture = Some(ui.ctx().load_texture(
                        "cutout",
                        image,
                        egui::TextureOptions::LINEAR,
                    ))
                }
            }
            self.stale = false;
        }
        let room = ui.available_size();
        let (space, response) = ui.allocate_exact_size(room, egui::Sense::click_and_drag());
        let (sw, sh) = (self.small.w as f32, self.small.h as f32);
        let fit = (room.x / sw).min(room.y / sh).max(0.01);
        let scale = fit * self.zoom;
        // Small px to the screen and back.
        let origin = space.center() - self.centre.to_vec2() * scale;
        let to_screen = |p: egui::Pos2| origin + p.to_vec2() * scale;
        let to_small = |s: egui::Pos2| ((s - origin) / scale).to_pos2();
        let rect = egui::Rect::from_min_max(
            to_screen(egui::pos2(0.0, 0.0)),
            to_screen(egui::pos2(sw, sh)),
        );
        let p = ui.painter_at(space);
        p.rect_filled(space, 0.0, egui::Color32::from_gray(20));
        if let Some(t) = &self.texture {
            let uv = egui::Rect::from_min_max(egui::pos2(0.0, 0.0), egui::pos2(1.0, 1.0));
            p.image(t.id(), rect, uv, egui::Color32::WHITE);
        }

        let mouse = ui.input(|i| i.pointer.latest_pos());
        let keys = !ui.ctx().egui_wants_keyboard_input();
        // The wheel zooms around the mouse.
        if response.hovered()
            && let Some(m) = mouse
        {
            let wheel = ui.input(|i| i.smooth_scroll_delta.y);
            if wheel != 0.0 {
                let at = to_small(m);
                let z = self.zoom * (1.0 + wheel * 0.003).clamp(0.5, 2.0);
                self.zoom = z.min(ZOOM_MAX / fit).max(1.0);
                // Keep the point under the mouse in place.
                let s = fit * self.zoom;
                self.centre = at - (m - space.center()) / s;
            }
        }
        if keys {
            ui.input(|i| {
                if i.key_pressed(egui::Key::OpenBracket) {
                    self.r = (self.r / 1.25).round().max(1.0);
                }
                if i.key_pressed(egui::Key::CloseBracket) {
                    self.r = (self.r * 1.25).round().max(self.r + 1.0);
                }
                if i.key_pressed(egui::Key::Num0) {
                    self.zoom = 1.0;
                    self.centre = egui::pos2(sw / 2.0, sh / 2.0);
                }
            });
            if self.step == Step::Parts {
                if let Some(parts) = &mut self.parts {
                    parts.keys(ui);
                }
            } else if ui.input(|i| i.key_pressed(egui::Key::Z)) && self.current.is_none() {
                self.undo();
            }
        }
        // The middle button moves the view.
        let (primary, secondary, middle) = ui.input(|i| {
            (
                i.pointer.primary_down(),
                i.pointer.secondary_down(),
                i.pointer.middle_down(),
            )
        });
        let on = response.is_pointer_button_down_on();
        if middle && on {
            if let (Some(last), Some(m)) = (self.pan, mouse) {
                self.centre -= (m - last) / scale;
            }
            self.pan = mouse;
        } else {
            self.pan = None;
        }
        self.centre.x = self.centre.x.clamp(0.0, sw);
        self.centre.y = self.centre.y.clamp(0.0, sh);

        let k = self.k;
        let to_picture = |s: egui::Pos2| {
            let q = to_small(s);
            ((q.x as f64 / k).round(), (q.y as f64 / k).round())
        };
        if self.step == Step::Parts {
            let pic_to_screen =
                |q: (f64, f64)| to_screen(egui::pos2((q.0 * k) as f32, (q.1 * k) as f32));
            let idle = self.job.is_none();
            if let Some(parts) = &mut self.parts {
                if !middle {
                    parts.mouse(ui, on, idle, &pic_to_screen, &to_picture);
                }
                parts.paint(&p, &pic_to_screen);
            }
            if self.pan.is_some() {
                ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
            } else if response.hovered() {
                ui.ctx().set_cursor_icon(egui::CursorIcon::Crosshair);
            }
            return;
        }
        // The brush paints only on a mask, and not while a job runs.
        let can = self.mask.is_some() && self.job.is_none();
        if can && on && (primary || secondary) && !middle && self.current.is_none() {
            let start = ui.input(|i| i.pointer.press_origin()).or(mouse);
            if let Some(s) = start {
                let st = Stroke {
                    add: primary,
                    r: self.r,
                    points: vec![to_picture(s)],
                };
                self.paint(&st, 0);
                self.current = Some(st);
            }
        }
        if let (Some(st), Some(m)) = (&mut self.current, mouse)
            && (primary || secondary)
        {
            let pt = to_picture(m);
            let last = *st.points.last().unwrap_or(&pt);
            let step = (st.r * 0.25).max(1.0);
            if (pt.0 - last.0).hypot(pt.1 - last.1) >= step {
                st.points.push(pt);
                let st = st.clone();
                let n = st.points.len();
                self.paint(&st, n - 2);
            }
        }
        if !primary
            && !secondary
            && let Some(st) = self.current.take()
        {
            self.strokes.push(st);
            self.asked_close = false;
            if self.show == Show::Cut {
                self.stale = true;
            }
        }

        // The brush: a ring at the mouse.
        if let Some(m) = mouse
            && space.contains(m)
            && self.mask.is_some()
        {
            let r = (self.r * self.k) as f32 * scale;
            let add = !secondary;
            let c = if add {
                egui::Color32::from_rgb(60, 220, 90)
            } else {
                egui::Color32::from_rgb(240, 60, 60)
            };
            p.circle_stroke(m, r.max(1.5), egui::Stroke::new(1.5, c));
            p.circle_stroke(
                m,
                r.max(1.5) + 1.5,
                egui::Stroke::new(1.0, egui::Color32::BLACK),
            );
            ui.ctx().set_cursor_icon(egui::CursorIcon::Crosshair);
        }
        if self.pan.is_some() {
            ui.ctx().set_cursor_icon(egui::CursorIcon::Grabbing);
        }
    }

    /// Paints the part of the stroke from point `from` on the small mask.
    pub(super) fn paint(&mut self, st: &Stroke, from: usize) {
        let Some(mask) = &mut self.mask else { return };
        let part = Stroke {
            add: st.add,
            r: st.r,
            points: st.points[from..].to_vec(),
        };
        if brush::paint(mask, &part.scaled(self.k)).is_some() {
            self.stale = true;
        }
    }
}
