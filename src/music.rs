//! The music of a scene (B-002, `tech.md`, "Music"): Ballad Falls' audio core makes it
//! from a seed and a request, the same way Ballad Falls' own `dlrender`
//! does. The scene keeps only the seed and the request; the sound is
//! made again at each render and never kept as a file (CLAUDE.md).
//!
//! The beat grid: the loop's first step falls `START` (0.05 s) after the
//! start, a beat is four steps, and a bar is `steps_per_bar` steps. A
//! person hears it 0.035 s later (`HEARD`). So beat 1 is at 0.085 s and
//! beat `n` at 0.085 + (n - 1) × 60 / bpm.

use dlcore::Core;
use dlcore::player::{CROSSFADE, Handover, Moment, Player, Request};
use std::io::Write;
use std::path::Path;

/// The rate and the channels of the sound in the MP4 (tech.md, "Output").
pub const RATE: u32 = 48_000;
pub const CHANNELS: u16 = 2;
/// The last part of the scene fades out over this many seconds, so the
/// music does not stop with a click.
pub const FADE: f64 = 0.5;

/// The `music` of a scene file: a seed and a request in Ballad Falls'
/// words (`""` asks for nothing, `bpm=90`, `bpm=80-100, bars=8`, a vibe).
#[derive(serde::Deserialize, Debug, Clone, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Music {
    pub seed: u32,
    #[serde(default)]
    pub request: String,
    /// Changes of the music partway through, in time order. The
    /// beats and bars of the keys follow the first music.
    #[serde(default)]
    pub changes: Vec<Change>,
}

/// A change of the music partway through the scene: at `at` seconds it
/// asks Ballad Falls for the loop of `seed` and `request`, which starts
/// at the next `moment` (`now`, `beat`, `bar`, `phrase` or `pass`,
/// default `bar`) that Ballad Falls can still reach (it makes the loop
/// first, about 0.7 s), and takes over in a crossfade of `fade` seconds
/// (default Ballad Falls' 1 s), as the game music will.
#[derive(serde::Deserialize, Debug, Clone, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Change {
    pub at: f64,
    pub seed: u32,
    #[serde(default)]
    pub request: String,
    #[serde(default = "default_moment")]
    pub moment: String,
    pub fade: Option<f64>,
}

fn default_moment() -> String {
    "bar".into()
}

impl Change {
    fn moment(&self) -> Result<Moment, String> {
        Ok(match self.moment.as_str() {
            "now" => Moment::Now,
            "beat" => Moment::Beat,
            "bar" => Moment::Bar,
            "phrase" => Moment::Phrase,
            "pass" => Moment::Pass,
            m => {
                return Err(format!(
                    "music change at {} s: moment {m:?} is not now, beat, bar, phrase or pass",
                    self.at
                ));
            }
        })
    }
}

/// What the keys need to know of the music: its tempo and its bars.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Grid {
    pub bpm: f64,
    pub beats_per_bar: f64,
}

/// A beat is heard this long after its step: the drum needs a moment to
/// get loud (measured on the shots, B-044).
const HEARD: f64 = 0.035;
/// The time at which the first beat is heard.
const FIRST: f64 = dlcore::player::START + HEARD;

impl Grid {
    /// The time of beat `beat` (from 1, may have a fraction), in seconds,
    /// as a person hears it.
    pub fn beat(&self, beat: f64) -> f64 {
        FIRST + (beat - 1.0) * 60.0 / self.bpm
    }

    /// The half beat that is nearest to time `t`, in seconds. The first
    /// is beat 1.
    pub fn nearest_half(&self, t: f64) -> f64 {
        let half = 30.0 / self.bpm;
        FIRST + ((t - FIRST) / half).round().max(0.0) * half
    }

    /// The time of beat `beat` of bar `bar` (both from 1), in seconds.
    pub fn bar(&self, bar: f64, beat: f64) -> f64 {
        self.beat((bar - 1.0) * self.beats_per_bar + beat)
    }
}

fn request(m: &Music) -> Result<Request, String> {
    Request::parse(&m.request).map_err(|e| format!("music request {:?}: {e}", m.request))
}

/// Runs `f` on a thread with room on its stack for a core and a player,
/// which are built on the stack before they are boxed (as Ballad Falls'
/// own `dlrender` does).
fn on_big_stack<T: Send>(f: impl FnOnce() -> Result<T, String> + Send) -> Result<T, String> {
    let stack = (std::mem::size_of::<Core>() + std::mem::size_of::<Player>()) * 4 + (16 << 20);
    std::thread::scope(|scope| {
        std::thread::Builder::new()
            .stack_size(stack)
            .spawn_scoped(scope, f)
            .map_err(|e| e.to_string())?
            .join()
            .map_err(|_| "the music's thread failed".to_string())?
    })
}

/// A core and a player with the loop of `m` made and started.
fn start(m: &Music) -> Result<(Box<Core>, Box<Player>), String> {
    let req = request(m)?;
    let rate = f64::from(RATE);
    let mut core = Box::new(Core::new());
    let mut player = Box::new(Player::new());
    core.init(rate);
    core.quality(true);
    core.set_layout(u32::from(CHANNELS));
    player.attach(&mut *core, rate, true);
    player.set_trim(false);
    player.load(m.seed, &req);
    player.ready(&mut *core);
    Ok((core, player))
}

/// The tempo and the bars of the music of `m`.
pub fn grid(m: &Music) -> Result<Grid, String> {
    on_big_stack(|| grid_here(m))
}

fn grid_here(m: &Music) -> Result<Grid, String> {
    let (_, player) = start(m)?;
    let spec = player.generator().spec();
    if !spec.bpm.is_finite() || spec.bpm <= 0.0 {
        return Err(format!("music seed {}: no tempo", m.seed));
    }
    let steps = if spec.steps_per_bar > 0.0 {
        spec.steps_per_bar
    } else {
        16.0
    };
    Ok(Grid {
        bpm: spec.bpm,
        beats_per_bar: steps / 4.0,
    })
}

/// The sound of the first `seconds` of the music, left and right samples
/// in turn, with the fade at the end.
#[cfg(test)]
pub fn render(m: &Music, seconds: f64) -> Result<Vec<f32>, String> {
    Ok(render_with_changes(m, seconds)?.0)
}

/// `render`, and the time at which each change of the music begins to
/// play (its moment), for the changes that begin before the end.
pub fn render_with_changes(m: &Music, seconds: f64) -> Result<(Vec<f32>, Vec<f64>), String> {
    on_big_stack(|| render_here(m, seconds))
}

fn render_here(m: &Music, seconds: f64) -> Result<(Vec<f32>, Vec<f64>), String> {
    let mut asks = Vec::new();
    for (i, c) in m.changes.iter().enumerate() {
        if i > 0 && c.at < m.changes[i - 1].at {
            return Err("the music changes must be in time order".into());
        }
        let req = Request::parse(&c.request)
            .map_err(|e| format!("music change at {} s, request {:?}: {e}", c.at, c.request))?;
        let fade = Handover::Crossfade(c.fade.unwrap_or(CROSSFADE));
        asks.push((c.at, c.seed, req, c.moment()?, fade));
    }
    let (mut core, mut player) = start(m)?;
    let frames = (seconds * f64::from(RATE)).round() as usize;
    let mut left = vec![0.0f32; frames];
    let mut right = vec![0.0f32; frames];
    let mut next = 0;
    let mut waiting = false;
    let mut begun = Vec::new();
    {
        let rate = f64::from(RATE);
        let mut out: Vec<&mut [f32]> = vec![&mut left, &mut right];
        core.render_with(&mut out, |core| {
            let now = core.next_frame() as f64 / rate;
            if waiting && let Some(t) = player.next_change() {
                begun.push(t);
                waiting = false;
            }
            if let Some((at, seed, req, moment, fade)) = asks.get(next)
                && now >= *at
            {
                player.change(*seed, req, *moment, *fade);
                next += 1;
                waiting = true;
            }
            player.decide(core);
        })
        .map_err(|e| e.message().to_string())?;
    }
    begun.retain(|&t| t < seconds);
    let fade = ((FADE * f64::from(RATE)) as usize).min(frames);
    for i in 0..fade {
        let g = i as f32 / fade as f32;
        left[frames - 1 - i] *= g;
        right[frames - 1 - i] *= g;
    }
    Ok((
        left.iter()
            .zip(&right)
            .flat_map(|(&l, &r)| [l, r])
            .collect(),
        begun,
    ))
}

/// Writes interleaved stereo samples as a 32-bit float WAV file.
pub fn write_wav(path: &Path, samples: &[f32]) -> Result<(), String> {
    let data = (samples.len() * 4) as u32;
    let block = CHANNELS * 4;
    let mut b = Vec::with_capacity(44 + data as usize);
    b.extend_from_slice(b"RIFF");
    b.extend_from_slice(&(36 + data).to_le_bytes());
    b.extend_from_slice(b"WAVEfmt ");
    b.extend_from_slice(&16u32.to_le_bytes());
    b.extend_from_slice(&3u16.to_le_bytes()); // IEEE float
    b.extend_from_slice(&CHANNELS.to_le_bytes());
    b.extend_from_slice(&RATE.to_le_bytes());
    b.extend_from_slice(&(RATE * u32::from(block)).to_le_bytes());
    b.extend_from_slice(&block.to_le_bytes());
    b.extend_from_slice(&32u16.to_le_bytes());
    b.extend_from_slice(b"data");
    b.extend_from_slice(&data.to_le_bytes());
    for s in samples {
        b.extend_from_slice(&s.to_le_bytes());
    }
    let mut f = std::fs::File::create(path).map_err(|e| format!("{}: {e}", path.display()))?;
    f.write_all(&b)
        .map_err(|e| format!("{}: {e}", path.display()))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn m(seed: u32, request: &str) -> Music {
        Music {
            seed,
            request: request.into(),
            changes: Vec::new(),
        }
    }

    #[test]
    fn the_tempo_comes_from_the_seed_and_the_request() {
        let g = grid(&m(1, "")).unwrap();
        assert!(g.bpm > 30.0 && g.bpm < 300.0, "{g:?}");
        assert_eq!(g, grid(&m(1, "")).unwrap());
        let asked = grid(&m(1, "bpm=90")).unwrap();
        assert!((asked.bpm - 90.0).abs() < 1e-9, "{asked:?}");
        assert!(grid(&m(1, "nonsense=,")).is_err());
    }

    #[test]
    fn beats_and_bars_are_times() {
        let g = Grid {
            bpm: 120.0,
            beats_per_bar: 4.0,
        };
        assert!((g.beat(1.0) - 0.085).abs() < 1e-12);
        assert!((g.beat(3.0) - 1.085).abs() < 1e-12);
        assert!((g.bar(2.0, 1.0) - g.beat(5.0)).abs() < 1e-12);
    }

    #[test]
    fn the_sound_is_the_same_each_time_and_not_silent() {
        let a = render(&m(3, "bpm=100"), 2.0).unwrap();
        assert_eq!(a.len(), 2 * 2 * RATE as usize);
        assert_eq!(a, render(&m(3, "bpm=100"), 2.0).unwrap());
        let loud = a.iter().fold(0.0f32, |x, s| x.max(s.abs()));
        assert!(loud > 0.01 && loud <= 1.0, "peak {loud}");
        assert_eq!(*a.last().unwrap(), 0.0, "the fade ends at silence");
    }

    #[test]
    fn the_music_changes_at_the_next_bar_after_its_time() {
        let plain = m(1, "bpm=100");
        let mut changing = plain.clone();
        changing.changes.push(Change {
            at: 2.0,
            seed: 7,
            request: "bpm=140".into(),
            moment: "bar".into(),
            fade: Some(0.5),
        });
        let (a, begun) = render_with_changes(&changing, 8.0).unwrap();
        assert_eq!(begun.len(), 1, "{begun:?}");
        let g = grid(&plain).unwrap();
        // The first bar line of the first music that Ballad Falls can
        // still reach after 2 s: it makes the new loop first (its lead,
        // 0.68 s at 48 kHz), so the 2.45 s line is too near.
        let bar = 60.0 / g.bpm * g.beats_per_bar;
        assert!(
            begun[0] >= 2.0 + 0.6 && begun[0] <= 2.0 + 0.7 + bar,
            "{begun:?}"
        );
        let steps = (begun[0] - dlcore::player::START) / (bar / 4.0);
        assert!(
            (steps - steps.round()).abs() < 1e-6,
            "not on a beat: {begun:?}"
        );
        let b = render(&plain, 8.0).unwrap();
        let at = |t: f64| 2 * (t * f64::from(RATE)) as usize;
        // Before the ask the sound is the same, after the crossfade not.
        assert_eq!(a[..at(1.9)], b[..at(1.9)]);
        assert_ne!(
            a[at(begun[0] + 0.6)..at(7.0)],
            b[at(begun[0] + 0.6)..at(7.0)]
        );
        // The same scene, the same sound.
        assert_eq!(a, render(&changing, 8.0).unwrap());
        // A moment that Ballad Falls has no name for is an error.
        changing.changes[0].moment = "soon".into();
        assert!(
            render(&changing, 1.0)
                .unwrap_err()
                .contains("not now, beat")
        );
    }
}
