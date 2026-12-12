//! "Fill in from Commons" in the source forms of Cut out and Background.
//! The app runs `bent commons <link>` (`src/commons.rs`): the same
//! command that Claude runs. It fills in the page, the author, the title
//! and the license, and it downloads the largest copy of the picture. The
//! form then opens that copy in place of the picked photo.

use crate::commons::{Found, file_title};
use eframe::egui;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::time::Duration;

/// One `bent commons` job.
#[derive(Default)]
pub struct Lookup {
    job: Option<Child>,
}

impl Lookup {
    pub fn busy(&self) -> bool {
        self.job.is_some()
    }

    pub fn start(&mut self, root: &Path, link: &str) -> Result<(), String> {
        let exe = std::env::current_exe().unwrap_or_else(|_| PathBuf::from("bent"));
        eprintln!("bent: bent commons {link}");
        let child = Command::new(exe)
            .arg("commons")
            .arg(link.trim())
            .current_dir(root)
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .map_err(|e| format!("cannot start bent commons: {e}"))?;
        self.job = Some(child);
        Ok(())
    }

    /// What the job found, once it ends.
    pub fn poll(&mut self, ctx: &egui::Context) -> Option<Result<Found, String>> {
        let child = self.job.as_mut()?;
        let status = match child.try_wait() {
            Ok(None) => {
                ctx.request_repaint_after(Duration::from_millis(300));
                return None;
            }
            Ok(Some(s)) => s,
            Err(e) => {
                self.job = None;
                return Some(Err(format!("bent commons: {e}")));
            }
        };
        let (mut out, mut err) = (String::new(), String::new());
        if let Some(mut s) = child.stdout.take() {
            let _ = s.read_to_string(&mut out);
        }
        if let Some(mut s) = child.stderr.take() {
            let _ = s.read_to_string(&mut err);
        }
        self.job = None;
        Some(read_result(status.success(), &out, &err))
    }
}

/// The result of `bent commons` from its exit, stdout and stderr.
pub fn read_result(ok: bool, out: &str, err: &str) -> Result<Found, String> {
    if !ok {
        let first = err
            .lines()
            .find(|l| l.starts_with("bent commons:"))
            .map(|l| l.trim_start_matches("bent commons:").trim())
            .or(err.lines().find(|l| !l.trim().is_empty()))
            .unwrap_or("it stopped");
        return Err(format!("not filled in: {first}"));
    }
    let line = out.lines().rev().find(|l| l.starts_with('{')).unwrap_or("");
    serde_json::from_str(line).map_err(|e| format!("bent commons: {e}"))
}

/// The button under the source form. True when Mikey presses it.
pub fn button(ui: &mut egui::Ui, lookup: &Lookup, page: &str, free: bool) -> bool {
    let label = if lookup.busy() {
        "Reading Commons ..."
    } else {
        "Fill in from Commons"
    };
    let ok = free && !lookup.busy() && file_title(page).is_some();
    ui.add_enabled(ok, egui::Button::new(label))
        .on_hover_text(
            "read the author, the license and the title from the Commons page, \
             and download the largest copy of the picture",
        )
        .on_disabled_hover_text("paste the link of a Wikimedia Commons file into Page")
        .clicked()
}

/// The downloaded copy as a path, if there is one.
pub fn picture(f: &Found) -> Option<PathBuf> {
    if f.picture.is_empty() {
        return None;
    }
    Some(match f.picture.strip_prefix("~/") {
        Some(rest) => PathBuf::from(std::env::var("HOME").unwrap_or_default()).join(rest),
        None => PathBuf::from(&f.picture),
    })
}

/// One line for the form: what was filled in, and what Mikey does next.
pub fn line(f: &Found) -> String {
    let mut s = String::from("Filled in from Commons.");
    if !f.picture.is_empty() {
        let mb = f.bytes as f64 / (1024.0 * 1024.0);
        s += &format!(
            " Opened the largest copy: {} x {} px ({mb:.1} MB), in {}.",
            f.width, f.height, f.picture
        );
    }
    if !f.note.is_empty() {
        s += " ";
        s += &f.note;
    }
    s + " Check that it is not AI-made, then tick the box."
}
