//! Draws the frames of a video on several cores and gives them back in
//! their order. The threads share the loaded pictures. Each has only its
//! own frames, so one more thread costs little RAM.

use std::sync::mpsc::sync_channel;
use tiny_skia::Pixmap;

/// The frames that one thread can hold at a time: two pictures (one waits
/// for ffmpeg while it draws the other), the sheet of a fade, and its masks.
const FRAMES_EACH: u64 = 4;

/// How many threads to draw on: one for each core, but only as many as fit
/// in half of the RAM that is free after `ffmpeg` bytes for ffmpeg.
pub fn threads_for(cores: usize, free: Option<u64>, ffmpeg: u64, w: u32, h: u32) -> usize {
    let each = FRAMES_EACH * 4 * u64::from(w) * u64::from(h);
    // Not known (not Linux): two threads are safe.
    let fit = free.map_or(2, |f| f.saturating_sub(ffmpeg) / 2 / each);
    cores.min(fit as usize).max(1)
}

/// The free RAM in bytes, from `/proc/meminfo`.
pub fn free_ram() -> Option<u64> {
    let text = std::fs::read_to_string("/proc/meminfo").ok()?;
    let line = text.lines().find(|l| l.starts_with("MemAvailable:"))?;
    let kb: u64 = line.split_whitespace().nth(1)?.parse().ok()?;
    Some(kb * 1024)
}

/// Draws pictures 0 to `count` on `threads` threads and gives each one to
/// `send` in order, on this thread. Thread k draws the pictures k,
/// k + threads, and so on. An error of `send` stops the threads.
pub fn in_order(
    count: usize,
    threads: usize,
    (w, h): (u32, u32),
    draw: impl Fn(usize, &mut Pixmap) + Sync,
    mut send: impl FnMut(usize, &Pixmap) -> Result<(), String>,
) -> Result<(), String> {
    let threads = threads.clamp(1, count.max(1));
    let draw = &draw;
    std::thread::scope(|s| {
        let mut lanes = Vec::new();
        for k in 0..threads {
            let (done, ready) = sync_channel::<Pixmap>(2);
            let (back, empty) = sync_channel::<Pixmap>(2);
            for _ in 0..2 {
                let pix = Pixmap::new(w, h).ok_or("a video needs a size")?;
                back.send(pix).map_err(|e| e.to_string())?;
            }
            s.spawn(move || {
                for i in (k..count).step_by(threads) {
                    // No lane any more: `send` gave an error.
                    let Ok(mut pix) = empty.recv() else { return };
                    draw(i, &mut pix);
                    if done.send(pix).is_err() {
                        return;
                    }
                }
            });
            lanes.push((ready, back));
        }
        for i in 0..count {
            let (ready, back) = &lanes[i % threads];
            let pix = ready
                .recv()
                .map_err(|_| format!("the thread of picture {i} stopped"))?;
            send(i, &pix)?;
            // The thread is gone after its last picture.
            let _ = back.send(pix);
        }
        Ok(())
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Each picture comes one time and in order, with what was drawn for
    /// it, for more and for fewer threads than pictures. The first
    /// pictures take the longest, so the threads finish out of order.
    #[test]
    fn the_pictures_come_in_order() {
        for (count, threads) in [(0, 4), (1, 4), (3, 4), (23, 1), (23, 4)] {
            let mut got = Vec::new();
            in_order(
                count,
                threads,
                (2, 1),
                |i, pix| {
                    std::thread::sleep(std::time::Duration::from_millis(5 - i as u64 % 5));
                    pix.data_mut().fill(i as u8);
                },
                |i, pix| {
                    got.push((i, pix.data()[7]));
                    Ok(())
                },
            )
            .unwrap();
            let want: Vec<_> = (0..count).map(|i| (i, i as u8)).collect();
            assert_eq!(got, want, "{count} pictures, {threads} threads");
        }
    }

    /// An error of ffmpeg comes back, and no thread waits for ever.
    #[test]
    fn an_error_stops_the_threads() {
        let r = in_order(
            100,
            4,
            (2, 1),
            |_, _| {},
            |i, _| {
                if i == 9 { Err("full".into()) } else { Ok(()) }
            },
        );
        assert_eq!(r, Err("full".to_string()));
    }

    /// The cores set the number of threads, and little free RAM lowers it.
    #[test]
    fn little_ram_means_few_threads() {
        const MB: u64 = 1 << 20;
        let draft = |cores, free| threads_for(cores, free, 300 * MB, 960, 720);
        assert_eq!(draft(8, Some(8000 * MB)), 8);
        assert_eq!(draft(8, Some(1500 * MB)), 8);
        assert_eq!(draft(8, Some(350 * MB)), 2);
        assert_eq!(draft(8, Some(100 * MB)), 1);
        assert_eq!(draft(8, None), 2);
        assert_eq!(threads_for(8, Some(1500 * MB), 1200 * MB, 2880, 2160), 1);
    }
}
