# Rows

The full text of each row in `QUEUE.md`.

## B-015 The white edge on fine hairs

Mikey, 2026-12-08: "the skunk's fine hairs especially at the edges bleed
white onto the background ... we don't want to see that white while also
being able to preserve things like hairs."

The cut keeps the photo's own colours in the half-clear edge pixels, and
the photo's light background shows in them [unverified: measure it
first]. Find the cause on a close-up contact sheet of the tail and the
back. Then fix it in `bent cut`, for example: estimate the colour of the
figure itself in the edge pixels from the solid pixels near them (a
foreground colour estimate, not AI fill, D6), or darken the edge. Keep
the fine hairs. Compare before and after on dark and light backgrounds.

Done when: no white fringe shows on the Georgia woods background, the
hairs stay, the skunk video is rendered again, and the checks pass.

## B-016 The app window

D15. Mikey, 2026-12-08: "I want this as an actual app on my computer that
I can play with and create new scenes with ... and claude should be able
to easily play with it too." Puppet mode (`bent puppet`) is the start.

Make one app (for example `bent app`, or `bent` with no arguments) that
opens a window with a menu: open a scene, play, pause, save, and puppet
mode inside. Mikey must not need the terminal for these. Pick the Rust
GUI crate with the laptop in mind (7.6 GB RAM, X11 or XWayland, no web
browser) and write the choice in `plan/tech.md`. Claude uses the same
scene and rig files and the `bent` commands, so each thing the app does
is also a file change or a command. Ask Mikey about feel only.

Done when: Mikey can start the app from the desktop menu or one command,
open the skunk scene, play it, puppet it and save, and the checks pass.

## B-017 Joint limits by hand

D16. Claude sets the first limits, and Mikey changes them easily. In the
app, he drags each edge of a limit with the mouse. The lock is saved in
the rig. Each change still goes into `plan/limits-log.md`.

## B-018 Background from a picture

In the app: pick a picture file, crop it to 4:3 with the mouse, and the
app makes it grey and softer (as B-009 and B-010 did by hand). The
picture rules of `CLAUDE.md` still hold: the app asks for the source and
the licence and writes them to `THIRD-PARTY-NOTICES.md`.

## B-019 Several puppets in a scene

In the app: add a puppet (a rig) to a scene, move it, scale it, and put
it in front of or behind another. The scene format already lists a cast;
check `plan/format.md` and keep it simple for the game.

## B-020 Cut out a puppet in the app, part 1

In the app: load a photo, run `bent cut mask` to find the figure, and
show the mask over the photo. Mikey fixes the edge with a brush (add and
remove). Uses the B-015 edge fix. No AI fill (D6).

## B-021 Cut out a puppet in the app, part 2

In the app: draw the parts on the cut figure, place the pin of each
joint, and let Claude set first limits (D16). The app writes `cut.json`
and runs `bent cut parts`.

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
