//! A draft video from the menu. It runs the same command that Claude runs:
//! `bent <scene> --out out/<name>-draft.mp4` (960 × 720, about 0.2 GB of
//! RAM). It renders the saved scene file.

use eframe::egui;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::time::Duration;

#[derive(Default)]
pub struct Video {
    job: Option<(Child, PathBuf)>,
    line: Option<String>,
    done: Option<PathBuf>,
}

impl Video {
    pub fn busy(&self) -> bool {
        self.job.is_some()
    }

    pub fn start(&mut self, root: &Path, scene: &Path) {
        let out = root
            .join("out")
            .join(format!("{}-draft.mp4", super::scenes::name(scene)));
        let _ = std::fs::create_dir_all(root.join("out"));
        let args = [scene.as_os_str(), "--out".as_ref(), out.as_os_str()];
        self.run(&args, out.clone());
    }

    /// Makes a reel of scenes with their names (B-046): `bent reel`.
    pub fn start_reel(&mut self, root: &Path, scenes: &[PathBuf]) {
        let out = root.join("out/reel.mp4");
        let _ = std::fs::create_dir_all(root.join("out"));
        let mut args = vec!["reel".as_ref(), out.as_os_str()];
        args.extend(scenes.iter().map(|s| s.as_os_str()));
        self.run(&args, out.clone());
    }

    /// Runs `bent` with `args`, which makes the video `out`.
    fn run(&mut self, args: &[&std::ffi::OsStr], out: PathBuf) {
        let exe = std::env::current_exe().unwrap_or_else(|_| PathBuf::from("bent"));
        let words: Vec<_> = args.iter().map(|a| a.to_string_lossy()).collect();
        let mut cmd = format!("bent {}", words.join(" "));
        if words.len() > 5 {
            cmd = format!(
                "bent {} {} and {} scenes",
                words[0],
                words[1],
                words.len() - 2
            );
        }
        match Command::new(exe)
            .args(args)
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .spawn()
        {
            Ok(child) => {
                eprintln!("bent: {cmd}");
                self.line = Some(format!("making the video: {cmd}"));
                self.job = Some((child, out));
                self.done = None;
            }
            Err(e) => self.line = Some(format!("cannot start {cmd}: {e}")),
        }
    }

    /// Checks the job. While it runs, the app looks again each half second.
    pub fn poll(&mut self, ctx: &egui::Context) {
        let Some((child, out)) = &mut self.job else {
            return;
        };
        match child.try_wait() {
            Ok(None) => ctx.request_repaint_after(Duration::from_millis(500)),
            Ok(Some(status)) => {
                if status.success() {
                    self.line = Some(format!("made {}", out.display()));
                    self.done = Some(out.clone());
                } else {
                    self.line = Some(format!("the video failed: {status}"));
                }
                self.job = None;
            }
            Err(e) => {
                self.line = Some(format!("the video failed: {e}"));
                self.job = None;
            }
        }
    }

    pub fn line(&self) -> Option<&str> {
        self.line.as_deref()
    }

    pub fn done_file(&self) -> Option<PathBuf> {
        self.done.clone()
    }
}

/// Opens the video in the desktop's video player.
pub fn watch(path: &Path) {
    let _ = Command::new("xdg-open")
        .arg(path)
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn();
}
