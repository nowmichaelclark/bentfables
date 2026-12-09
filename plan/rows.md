# Rows

The full text of each row in `QUEUE.md`.

## B-022 Mikey: try Cut out in the app

Mikey opens the app (`bent`, or "Bent Fables" in the menu) and picks
Cut out > New puppet from a photo, with a photo that he has the licence
for. Or he picks Cut out > Fix the edge of a figure > skunk. The app finds
the figure. He fixes the edge with the brush (left button adds, right
button takes away, the wheel zooms), and looks at "Cut-out on dark". He
says how the brush and the views feel. A `/tune` or `/build` session
changes them.

## B-023 Mikey: try the parts step in the app

Mikey opens a figure (Cut out > Fix the edge of a figure, then "2. The
parts"). He draws the outline of each part that moves (O), places each
pin (P), and presses Cut the parts. Then he presses Add the puppet to the
scene, and moves the joints in Puppet mode. He says how drawing the
parts feels, and if Claude's first limits stop at the right places
(`plan/assumed.md`, B-021). A `/tune` or `/build` session changes them.

## B-002 The music

Not before the first videos (D7). Link the Ballad Falls core
(`../balladfalls/core`) as a path dependency.
Its `examples/dlrender` shows how to host it, with `--seed`, `--request`
and `--vibes`. A scene names its music as a seed and a request. The tool
renders the audio, gets the tempo, and lets keys use beats and bars as
well as seconds. Add the audio to the MP4 (48 kHz, stereo),
and add the upload preset with Mikey's exact settings (`tech.md`,
"Output"). Do not change the Ballad Falls
repo: if the core needs a change, write it in Ballad Falls' inbox and say
so. Done when: the test scene has music, and the arm waves on the beat.

## B-007 Mikey: watch the skunk video

Mikey watches both versions of the skunk video. He says how it feels, and
which frame rate he likes. A `/tune` session turns his words into changes.

- The files: `~/Videos/bentfables/skunk-15fps-master.mp4` and
  `skunk-30fps-master.mp4` (4:3 4K, 24 s, no sound).
- The newest: `skunk-30fps-master-v4.mp4` and `skunk-30fps-draft-v4.mp4`
  (B-015: the white paper is out of the fine hairs at the edge).
- The scene: change `scenes/skunk_scene.py`, then run it. It writes
  `scenes/skunk.scene.json` and `skunk-30.scene.json`.
- The taste questions of B-006 are in `plan/assumed.md`.

**Mikey's notes, 2026-12-08** (his words in quotes). A `/tune` session
does the first four. B-009 to B-012 hold the rest.

- The mouth: "too sharp at the tip of the lip and the chin has a harsh
  corner as well". Round the lip and the chin (`assets/skunk/cut.json`).
- The leaves: they "can overlap one another more so it looks more like a
  pile of leaves".
- The tail: "a bit of a curling motion with its spiraling tail would be
  nice". If one tail part cannot curl, cut it into a chain of segments.
- He did not name a frame rate yet. Ask him again with the new video.
- "This is a good base to start from."

**Tune 1, 2026-12-08.** Mikey chose 30 drawn fps (D11). The new master is
`skunk-30fps-master-v2.mp4` (the first ones stay for comparison).
The lip and the chin are round (a `trim` in `cut.json`). The mouth opens
with the jaw. The leaf pile is denser, and a tail of four parts curls. The taste
questions are in `plan/assumed.md`. Mikey watches again and says how it
feels.

**Mikey's note on v4, 2026-12-09.** "I'm still seeing some white where
there shouldn't be with the hairs, but this is much better and we can say
good enough for the time being" (D17). The inbox holds the later fix. He
did not say yet how the rest of v4 feels.
