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

## B-009 The lookbook: Georgia fall woods

Mikey, 2026-12-08: the skunk scene "takes place in the state of Georgia in
the fall, in the woods likely near some water falls". He wants a lookbook,
a reference for a place, because later videos may look like other places.
He said not to be too exact: "just something to pay a bit of attention
to".

- Research which trees grow in north Georgia woods near waterfalls, and
  what their fall leaves look like. Put the research in the wiki
  (`nowmichaelclark/hub`, `wiki/Bent Fables/`), as the hub's `CLAUDE.md`
  says.
- Make `lookbook/`: a `README.md` that says how a scene names its place,
  and `lookbook/georgia-fall-woods.md` with the trees, leaf shapes,
  ground, light, and the chosen pictures with their sources.
- Find a wooded fall background (a waterfall far back is a plus) and leaf
  photos of two to four of those trees (D5, D6, licences in
  `THIRD-PARTY-NOTICES.md`). Cut the leaves with `tools/cut.py`.
- Say whether the leaves of B-006 (birch, maple) fit Georgia.
- Do not change the skunk scene: B-010 does that.
- Done when: the lookbook page, the background and the leaf parts are on
  `main`.

## B-010 The skunk in the Georgia woods

Put the B-009 background and leaves into the skunk scene, after the tune
of B-007. Keep the leaves in a pile that overlaps (Mikey's note). Keep the
background quiet, so that the skunk stays the subject. Render both frame
rates again, or only the one Mikey chose. Send the video to Mikey and
mark B-007 **ready** again. Done when: the new video is sent.

## B-011 Puppet mode

Mikey, 2026-12-08: "controls to be able to [...] control these characters
like they are puppets [...] while the clip was playing I could control the
movement of the mouth or the tail then and that could be saved as part of
the animation."

- `bent puppet <scene>` opens a native window (no web browser, D10: Rust).
  It plays the scene in a loop at draft size, in real time.
- Mikey picks a joint (for example the jaw or the tail) and moves it with
  the mouse or keys while the scene plays. A take records his moves.
- A take is saved as keys in the scene file, thinned to few keys. So the
  render stays "same input, same video", and the game can read it.
  Write the format in `plan/format.md`.
- He can undo a take, and try a joint again over the old take.
- Start with the mouse and the keyboard. Ask Mikey which controls feel
  right (mouse, keys, a game pad) as a taste question.
- Light on the laptop: under about 1.5 GB of RAM. Use small mip levels of
  the parts for the window. Measure the frame rate in the window.
- Done when: Mikey can open the skunk scene, move the jaw and the tail
  while it plays, save, and the render shows his moves.

## B-012 The cutting tool in Rust

D10. Write `tools/cut.py` again in Rust (for example as `bent cut`), with
the same steps and the same output files. Run the 512 px BiRefNet-lite
ONNX file with a Rust onnxruntime crate (`ort`) [unverified]. Say the
size of each download first. The Python export
(`tools/export_birefnet.py`) stays: it runs once. Check that the Rust
tool makes the same parts as `cut.py` for the skunk. Ask Mikey before you
delete `cut.py`. Done when: the Rust tool cuts the skunk and a leaf photo,
and the checks pass.
