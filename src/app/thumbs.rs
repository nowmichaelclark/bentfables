//! Small pictures of files, drawn by threads (B-041, B-046). A page asks
//! for the pictures that show now. A file that goes out of view before its
//! turn is not drawn, so a scroll never waits for a file.

use eframe::egui;
use std::collections::{HashMap, HashSet, VecDeque};
use std::path::{Path, PathBuf};
use std::sync::{Arc, Condvar, Mutex};

/// Draws the small picture of a file. None: it does not draw.
pub type Draw = fn(&Path) -> Option<egui::ColorImage>;

/// What the threads and the page share.
#[derive(Default)]
struct Desk {
    /// The files that show now and have no picture yet.
    wanted: VecDeque<PathBuf>,
    busy: HashSet<PathBuf>,
    done: Vec<(PathBuf, Option<egui::ColorImage>)>,
    closed: bool,
}

type Shared = Arc<(Mutex<Desk>, Condvar)>;

pub struct Thumbs {
    /// The pictures, with the last frame that showed them.
    pictures: HashMap<PathBuf, (u64, Option<egui::TextureHandle>)>,
    /// At most this many pictures stay in memory.
    keep: usize,
    frame: u64,
    missing: VecDeque<PathBuf>,
    desk: Shared,
}

impl Drop for Thumbs {
    fn drop(&mut self) {
        if let Ok(mut d) = self.desk.0.lock() {
            d.closed = true;
        }
        self.desk.1.notify_all();
    }
}

fn work(desk: &Shared, ctx: &egui::Context, draw: Draw) {
    loop {
        let file = {
            let Ok(mut d) = desk.0.lock() else { return };
            loop {
                if d.closed {
                    return;
                }
                if let Some(f) = d.wanted.pop_front() {
                    d.busy.insert(f.clone());
                    break f;
                }
                match desk.1.wait(d) {
                    Ok(g) => d = g,
                    Err(_) => return,
                }
            }
        };
        let picture = draw(&file);
        if let Ok(mut d) = desk.0.lock() {
            d.busy.remove(&file);
            d.done.push((file, picture));
        }
        ctx.request_repaint();
    }
}

impl Thumbs {
    pub fn new(ctx: &egui::Context, threads: usize, keep: usize, draw: Draw) -> Thumbs {
        let desk = Shared::default();
        for _ in 0..threads {
            let (desk, ctx) = (desk.clone(), ctx.clone());
            std::thread::spawn(move || work(&desk, &ctx, draw));
        }
        Thumbs {
            pictures: HashMap::new(),
            keep,
            frame: 0,
            missing: VecDeque::new(),
            desk,
        }
    }

    /// The start of a frame: takes the pictures that are ready, and drops
    /// the ones that did not show for the longest time.
    pub fn begin(&mut self, ctx: &egui::Context) {
        self.frame += 1;
        self.missing.clear();
        let done = match self.desk.0.lock() {
            Ok(mut d) => std::mem::take(&mut d.done),
            Err(_) => return,
        };
        for (file, image) in done {
            let name = file.to_string_lossy().into_owned();
            let t = image.map(|i| ctx.load_texture(name, i, egui::TextureOptions::LINEAR));
            self.pictures.insert(file, (self.frame, t));
        }
        if self.pictures.len() > self.keep {
            let mut at: Vec<u64> = self.pictures.values().map(|p| p.0).collect();
            at.sort_unstable();
            let old = at[self.pictures.len() - self.keep * 3 / 4];
            self.pictures.retain(|_, p| p.0 >= old);
        }
    }

    /// The picture of `file`, if it is ready. If not, it is asked for.
    pub fn get(&mut self, file: &Path) -> Option<egui::TextureHandle> {
        match self.pictures.get_mut(file) {
            Some((at, p)) => {
                *at = self.frame;
                p.clone()
            }
            None => {
                self.missing.push_back(file.to_path_buf());
                None
            }
        }
    }

    /// Forgets the picture of a file that changed.
    pub fn forget(&mut self, file: &Path) {
        self.pictures.remove(file);
    }

    /// The end of a frame: the threads draw what `get` asked for.
    pub fn end(&mut self) {
        if let Ok(mut d) = self.desk.0.lock() {
            let mut missing = std::mem::take(&mut self.missing);
            missing.retain(|f| !d.busy.contains(f) && !d.done.iter().any(|(p, _)| p == f));
            d.wanted = missing;
        }
        self.desk.1.notify_all();
    }
}
