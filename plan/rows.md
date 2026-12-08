# Rows

The full text of each row in `QUEUE.md`.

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

## B-010 The skunk in the Georgia woods

Put the Georgia background and leaves (`lookbook/georgia-fall-woods.md`,
from B-009) into the skunk scene, after the tune of B-007. Keep the
leaves in a pile that overlaps (Mikey's note). Keep the background
quiet, so that the skunk stays the subject. Render both frame rates again, or only the one Mikey chose. Send the video to Mikey and
mark B-007 **ready** again. Done when: the new video is sent.

## B-013 Puppet mode, second pass

Mikey tried `bent puppet` on 2026-12-08: "it works pretty well mostly".
His notes, in his words:

- "I can't see where a piece starts or ends without it being lightly
  highlighted in some way." Light the picked part in the window only, for
  example a soft tint or a thin outline. The video does not change.
- "the biggest thing missing is keyframes". Mikey chose pose by pose
  (D12): when the scene is paused, Up and Down (or a drag) turn the picked
  part, and a key (for example K) sets a `turn` key at that time. A strip
  at the bottom of the window shows the keys of the picked part as marks.
  The key and the strip are a first guess: ask Mikey how they feel.

Done when: the picked part shows clearly, Mikey can see and set keys, a
save still writes plain keys (`plan/format.md`, "Puppet takes"), and the
checks pass.

## B-014 Joint limits

D13. Mikey's words: "a part of the tail only has a 60 degree range of
motion and doesn't go outside of that range unless the limiter is
unlocked."

- The rig gets an optional limit for each joint: the lowest and the
  highest `turn`, in degrees. Write it in `plan/format.md`. The renderer
  and the game may ignore it: it is a help for the puppet, not a rule of
  the video.
- Claude sets a first limit for each joint of the skunk (jaw, tail
  segments). Record each first value and why, so a later change by
  Mikey can be compared with it.
- In puppet mode, a take and a pose stop at the limit. Mikey can unlock
  a limit, move the part past it, and set a new limit or lock it again.
  A save writes his limits into the rig.
- Learning his taste: keep a small log of each change Mikey makes to a
  limit (joint, Claude's value, his value, date), for example
  `plan/limits-log.md`. Later sessions read it before they set limits
  for a new puppet. No model is trained [assumed]: ask Mikey if that is
  enough for now.

Done when: the skunk has limits, Mikey can change, unlock and lock them
in the window, a save keeps them, and the checks pass.

## B-012 The cutting tool in Rust

D10. Write `tools/cut.py` again in Rust (for example as `bent cut`), with
the same steps and the same output files. Run the 512 px BiRefNet-lite
ONNX file with a Rust onnxruntime crate (`ort`) [unverified]. Say the
size of each download first. The Python export
(`tools/export_birefnet.py`) stays: it runs once. Check that the Rust
tool makes the same parts as `cut.py` for the skunk. Ask Mikey before you
delete `cut.py`. Done when: the Rust tool cuts the skunk and a leaf photo,
and the checks pass.
