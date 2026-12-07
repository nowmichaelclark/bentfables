# Rows

The full text of each row in `QUEUE.md`.

## B-001 The renderer

Make a Rust command-line tool (a Cargo project at the repo root) that reads
a rig file and a scene file and writes an MP4.

- **Rig file:** the parts of one figure: the PNG file, the parent part, the
  pin (the point that the part turns on) and the draw order. Swap groups,
  for example `jaw_open` and `jaw_closed`.
- **Scene file:** the length, the drawn frame rate (12), the figures and
  props on the stage, and keys for each part: turn, move, scale, show and
  hide. Hold each key until the next one (stepped, no smooth curves),
  unless a key asks for a slow move.
- **Render:** draw each frame on the processor, add paper grain from a
  seed, and send the frames to `ffmpeg` as raw pictures through a pipe.
  Keep RAM low: do not keep all frames in memory.
- **Check:** a `--sheet` option writes one small contact sheet (for example
  12 frames, 1280 px wide) for Claude to look at.
- **Test scene:** a figure made of plain grey shapes (no pictures yet) that
  waves an arm and opens a jaw, 5 seconds.
- Write both formats in `plan/format.md` first, and push it early in its
  own commit: B-003 writes rig files in this format. Keep them simple, so
  that the Broken Friends player can read them later.
- Put the code in `Cargo.toml` and `src/`, and the test scene in `scenes/`.
- Done when: the test scene renders to an MP4 twice with the same bytes for
  the frames, and the sheet shows the wave.

## B-002 The music

Not before the first videos (D7). Link the Ballad Falls core
(`../balladfalls/core`) as a path dependency.
Its `examples/dlrender` shows how to host it, with `--seed`, `--request`
and `--vibes`. A scene names its music as a seed and a request. The tool
renders the audio, gets the tempo, and lets keys use beats and bars as
well as seconds. Add the audio to the MP4. Do not change the Ballad Falls
repo: if the core needs a change, write it in Ballad Falls' inbox and say
so. Done when: the test scene has music, and the arm waves on the beat.

## B-003 The cutting tool

Make `tools/cut.py`. It takes one picture and removes the background with
BiRefNet-lite (D1). Try rembg with its BiRefNet-lite model first, because it
uses onnxruntime and not PyTorch [unverified]. Put the virtual environment in
`~/.cache/bentfables/venv`, outside the repo, so that each worktree uses
the same one. Say the size of each download before it starts.
Then Claude looks at a small preview and writes the cut lines and the pins
in a rig file. The tool cuts the parts, adds a pad of about 10 px at each
joint, makes them black and white and saves them. Measure the RAM that the
tool uses (it must stay under about 1.5 GB). Test it on one public-domain
engraving from Wikimedia Commons (D5, D6), and write its source in
`THIRD-PARTY-NOTICES.md`. Save the parts in `assets/<figure>/`. Write
the rig file in the format of `plan/format.md` (B-001 pushes it early).
If it is not on `main` yet, write a simple JSON file (part, file, parent,
pin) and add a note for B-006. Done when: one figure has its parts, its
pins and a rig file.

## B-004 Mikey: the first video

Ask Mikey what the first video is about. Its pictures come from the
sources of D5, with no AI pictures (D6). Ask him if he has pictures of his
own, or wants the game's 3D models drawn in black and white.

## B-005 Mikey: the feel

Gilliam's pieces are frantic and loud. Ballad Falls makes gentle, nostalgic
loops. Ask Mikey which feel he wants, or a mix.

## B-006 The first test video

A video of 20 to 30 seconds with no music (D7): one cutout figure and one
prop, from Mikey's answers to B-004 and B-005. Find the pictures (D5, D6)
and cut them with B-003. Mikey watches it and says how it feels.
