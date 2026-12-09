# Rows

The full text of each row in `QUEUE.md`.

## B-024 The joint viewport, zoom and a limit dial

D19. Mikey tried the kurd-man puppet on 2026-12-09: "I feel like I need a
viewport for each time I click on a joint so I can see it up close and
seperate from everything else in the scene." The stage is 4:3, so the
window has room beside it.

- A panel beside the stage shows the picked part (and its children)
  alone and large, at the current pose.
- Zoom and pan on the stage (mouse wheel and drag, and a key to reset).
- A limit dial at the joint: the allowed arc, the current angle, and
  which side of the two limit lines the pose is on. Mikey: "some sort of
  radial showing whether I am looking at the limit of motion from one
  side of the two lines or the other."
- Show it clearly when a pose stops at the limit.

Also check Mikey's note on keys: "I set two key frames with that joint
and it seems like it's treating them like they are on a loop so the
second key frame behaves as the first keyframe." The key code has no
loop (`src/anim.rs`). A likely cause: the larm limit is -25 to 25, so
two poses past it are clamped to the same angle [unverified]. Find the
real cause with his scene, and fix it if it is a bug.

Done when: Mikey can pick a joint, see it up close, zoom the stage, and
read the limit dial, and the checks pass.

## B-025 Squash, stretch and move keys in the app

Mikey, 2026-12-09: "I see I think some sort of squashing and stretching
with the skunk? ... why can't I do that? What all is the skunk doing
that I don't have control over yet?" Puppet mode sets only `turn` keys.
The skunk's script (`scenes/skunk_scene.py`) also sets `scale` keys (the
body breathes: y 1.0 to 1.02 each 4 s) and `move` keys (a leaf drifts).
`show` keys exist in the format too.

Add `scale` (squash and stretch, x and y) and `move` keys for a part and
for a whole puppet in the app, with the same pose-key steps as `turn`.

Done when: Mikey can make the skunk breathe in the app, and the checks
pass.

## B-026 A paper patch under a cut part

D18. When `bent cut parts` cuts a part out of the middle of the figure
(the kurd-man's larm over his chest), the body has a hole. Fill it with
a flat paper patch. Pick the first colour (grey) from the pixels around
the cut, and let Mikey change it with a colour picker in the app. A part
can say that its hole stays open. No AI fill (D6).

Done when: the kurd-man's body has no hole under the larm, Mikey can
change the patch colour, and the checks pass.

## B-027 A new scene in the app

Mikey, 2026-12-09: "it's strange that I couldn't make a new scene." Add
Scene > New: a name, a length, a background (from the B-018 list), and
no puppets yet. It writes `scenes/<name>.scene.json`.

Done when: Mikey makes a new scene, adds the kurd-man (Cast > Add a
puppet), and saves it, and the checks pass.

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
