//! `cargo run --release --example scene_diff OLD NEW`: how far apart two
//! scenes with the same cast are. For each drawn time and each member
//! that shows, it moves the corners of each part through both scenes and
//! gives the biggest distance, in pixels of the 2880-wide frame.

use bentfables::stage::Stage;
use std::path::Path;

fn main() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let [old, new] = a.as_slice() else {
        return Err("give OLD and NEW".into());
    };
    let (old, new) = (Stage::load(Path::new(old))?, Stage::load(Path::new(new))?);
    if old.cast.len() != new.cast.len() || old.frames() != new.frames() {
        return Err("the cast or the length is not the same".into());
    }
    let (mut worst, mut hidden) = ((0.0, String::new()), 0);
    let mut all: Vec<f32> = Vec::new();
    for f in 0..old.frames() {
        let t = f as f32 / 30.0;
        for (a, b) in old.cast.iter().zip(&new.cast) {
            if a.name != b.name {
                return Err(format!("{} is not {}", a.name, b.name));
            }
            for (x, y, name) in a
                .corners(t)
                .iter()
                .zip(b.corners(t))
                .map(|(x, y)| (x.1, y.1, &x.0))
            {
                let (x, y) = match (x, y) {
                    (None, None) => continue,
                    (Some(x), Some(y)) => (x, y),
                    _ => {
                        hidden += 1;
                        continue;
                    }
                };
                // Only what the frame can show.
                let seen = |c: &[[f32; 2]; 4]| {
                    let (lo, hi) = c.iter().fold(([f32::MAX; 2], [f32::MIN; 2]), |(l, h), p| {
                        (
                            [l[0].min(p[0]), l[1].min(p[1])],
                            [h[0].max(p[0]), h[1].max(p[1])],
                        )
                    });
                    hi[0] > 0.0 && lo[0] < 2880.0 && hi[1] > 0.0 && lo[1] < 2160.0
                };
                if !seen(&x) && !seen(&y) {
                    continue;
                }
                let d = x
                    .iter()
                    .zip(&y)
                    .map(|(p, q)| (p[0] - q[0]).hypot(p[1] - q[1]))
                    .fold(0.0, f32::max);
                all.push(d);
                if d > worst.0 {
                    worst = (d, format!("{}/{name} at {t:.2} s", a.name));
                }
            }
        }
    }
    all.sort_by(f32::total_cmp);
    let p99 = all.get(all.len() * 99 / 100).copied().unwrap_or(0.0);
    println!(
        "p99 {p99:.1} px, worst {:.1} px ({}), shown in one only: {hidden}",
        worst.0, worst.1
    );
    Ok(())
}
