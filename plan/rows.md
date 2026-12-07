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

## B-003 The cutting tool

Make `tools/cut.py`. It takes one picture and removes the background with
BiRefNet-lite (D1). Try rembg with its BiRefNet-lite model first, because it
uses onnxruntime and not PyTorch [unverified]. Put the virtual environment in
`~/.cache/bentfables/venv`, outside the repo, so that each worktree uses
the same one. Say the size of each download before it starts.
Then Claude looks at a small preview and writes the cut lines and the pins
in a rig file. The tool cuts the parts at the photo's full size, with a crisp
paper edge. It adds a pad at each joint (about 1% of the part's length
[guess]), makes them black and white and saves them. Measure the RAM that the
tool uses (it must stay under about 1.5 GB). Test it on one public-domain
engraving from Wikimedia Commons (D5, D6), and write its source in
`THIRD-PARTY-NOTICES.md`. Save the parts in `assets/<figure>/`. Write
the rig file in the format of `plan/format.md` (B-001 pushes it early).
If it is not on `main` yet, write a simple JSON file (part, file, parent,
pin) and add a note for B-006. Done when: one figure has its parts, its
pins and a rig file.

## B-006 The skunk video

The first video (D8), 20 to 30 seconds, with no music (D7). A striped skunk
lies among fallen leaves. It moves in a gentle, somewhat natural way: it
breathes (the belly part stretches a little), it opens its mouth (maybe a
yawn), and it moves a paw or a leg a little. Choose the moves that look
best, and keep them few.

- **The skunk picture.** Mikey found
  <https://www.welcomewildlife.com/wp-content/uploads/2015/08/Striped-skunk-resting.jpg>.
  Use it only if its page gives a licence that allows changes and
  commercial use (CLAUDE.md). It is probably the site's own photo with no
  such licence [unverified]. If so, find a resting skunk on Wikimedia
  Commons, Pexels, Unsplash or Openverse (D5). Pick a side view with the
  legs and the head clear, so that they cut well. The skunk must be at
  least about 2000 px across, for 4K (D9). No AI pictures (D6).
- **The leaves.** Cut single fallen leaves from one or two photos of the
  same sources. Put some in front of the skunk and some behind it. One or
  two can move a little.
- **The mouth.** The inside of the open mouth is a plain black paper shape
  behind the jaw. Do not make the inside with AI (D6).
- **Gaps.** Keep the moves small, so that the pads hide the joints. If a
  gap shows, fill it by hand from the same photo (no AI), or with a plain
  paper shape.
- **Two versions for Mikey.** Render the 4K master twice: with 15 drawn
  frames per second (on twos) and with 30 (on ones). Mikey says which one
  feels right (B-007).
- Done when: both MP4 files are sent to Mikey, and B-007 is **ready**.

## B-007 Mikey: watch the skunk video

Mikey watches both versions of the skunk video. He says how it feels, and
which frame rate he likes. A `/tune` session turns his words into changes.

## B-008 The checks

Make `tools/check.sh`. It runs the checks of `/finish` (cargo fmt, clippy,
test, and the Python compile). Add `tools/check-plan.py`, a small copy of
the Broken Friends tool: each row is in both `QUEUE.md` and `rows.md`, and
no row waits on a row that is gone. Add a `tools/README.md` with both.
