# Rows

The full text of each row in `QUEUE.md`.

## B-028 Mikey: try the app with the kurd-man

Mikey opens the app (the desktop menu, or `bash tools/bent-app.sh`).
He makes a scene with Scene > New, adds the kurd-man with Cast > Add a
puppet, and saves it. Then he puppets him in the joint view (B-024),
with squash, stretch and move keys (B-025), and looks at the paper
patches under the cut parts (B-026). He says how it feels. A `/tune`
or a `/build` session turns his words into rows.

## B-032 Split `src/puppet.rs` into smaller files

D24. `src/puppet.rs` has about 2,800 lines, and almost every app row
changes it, so only one session can work at a time. Split it into a
`src/puppet/` module of several files by job: the session state and its
undo, keys and takes, limits, the drawing of the stage overlay (limit
lines, key strip), and the file load and save. No change in behaviour.
Do the same for any other file above about 1,000 lines that the next
rows touch (`src/app/cutout.rs`). Write a short file map in
`plan/tech.md`: which file holds which job. Done when: `tools/check.sh`
passes with the same tests, the same scene renders the same frames, and
the file map is written.

## B-033 A test that drives the real app window

D24. Every app row so far ends with "not tried with the mouse". Add a
test that drives the real egui window without Mikey (for example
egui_kittest [unverified]): open a scene, click a part, drag it, press
keys, and read what the app shows. Say the download size of new crates
before the download, and check their licences (`THIRD-PARTY-NOTICES.md`
if they need it). Keep it light on RAM. Write how a later row adds a
test in `plan/tech.md`. Done when: one test drives Mikey's steps of
B-030 (whole turn, pick a part, the turn stays) in the window, and
`tools/check.sh` runs it.

## B-034 The timeline: see every key

D20. Put a timeline panel under the stage, the full width of the window,
in place of the thin key strip. One row for each puppet. A puppet opens
to one row for each joint, and a joint opens to one lane each for turn,
squash and stretch (scale) and move. Buttons show one joint alone, and
only turns, only scales or only moves. Takes and pose keys look
different. The playhead shows the drawing now. A click on a key goes to
its drawing and picks its part. Done when: Mikey's
`scenes/12-10-26-test.scene.json` (read only in the main checkout, or a
copy) shows all 14 keys in the right lanes, a window test (B-033) clicks
one, and `tools/check.sh` passes.

## B-035 The timeline: edit keys

D20. In the timeline (B-034): drag a key to another drawing (retime, for
every kind of key), select several keys with a box or Shift+click,
delete them, copy and paste them at the playhead, and change their ease.
Z undoes each edit. Done when: window tests retime, delete and paste
keys, and the saved scene has the right keys.

## B-036 Auto-key on and off

D22. A switch (and a key) turns auto-key on and off, with a clear sign
on the screen. On: a pose keys itself (as B-030 does on a part change),
also at play and at a drawing change, so K is not needed. Off: no pose
is ever keyed or saved. Mikey can move, turn and squash parts and the
whole puppet freely, also while the scene plays. The free pose goes away
when he turns auto-key on again or presses K (K still keys it). Answer
the B-030 question in `plan/assumed.md`. Done when: window tests show
both modes, also during play.

## B-031 Move and turn the whole puppet as keys while the scene plays

Mikey asked for it on 2026-12-10: "If I am moving and turning the puppet
while the scene is playing, I don't see those moves and turns, etc. as
keyframes". Now in Puppet mode with "The whole puppet", a drag while
playing does nothing ("pause first"), and only the turn of one part
records a take. Build: with auto-key on (B-036), a drag of the whole
puppet or a part's move or scale while playing records a take of keys,
as a part's turn does. The timeline (B-034) shows them, and B-035 edits
them. Cast mode says in its note that a move there places the puppet
for the whole scene. Ask Mikey: should a drag in Cast mode while playing
record keys too? Done when: a window test records a whole-puppet move
while playing, and the saved scene has the keys.

## B-037 Pose the joints in the joint viewport

D23. Mikey: "I can't play with joints within the joint viewport". A drag
in the joint panel (B-024) turns, squashes or moves the picked part, as
a drag on the stage does, with the same limits, the same auto-key
(B-036) and the same undo. A click there picks a child part. Done when:
a window test turns a part in the joint panel and the stage shows the
same pose.

## B-038 `bent scene`: commands for Claude to read and edit a scene

D24. So that Claude edits scenes without hand-written JSON. `bent scene
show <file>`: a plain text list of the cast and the keys, by puppet,
joint and channel, with times and drawings. `bent scene key add|move|
delete ...`, `bent scene cast add|move ...`, and `bent scene check`
(part names exist, keys inside the limits, times inside the length).
Each command writes the file in the same format as the app. Work in
`src/main.rs` and new files (for example `src/scene_cmd.rs`). Do not
change `src/app/` or `src/puppet/`: if the scene model needs a change,
add a row. Do not add crates. Document it in `plan/format.md` or a
`plan/claude-tools.md`. Done when: tests make a short scene with the
commands only, and `bent scene show` of Mikey's test scene is right.

## B-039 Claude's copy and live reload

D21. When Claude changes a scene, it writes a separate copy (for example
`<scene>.claude.scene.json`, through `bent scene`, B-038). The app sees
the copy appear or change (watch the file, no new heavy crate) and
offers it. One switch goes back and forth between Mikey's version and
Claude's, while the scene plays. Mikey can take Claude's version, or
keep his. His version never changes without his click. Done when: a
window test switches versions, and a test shows that a change by `bent
scene` on Claude's copy shows in the open app.

## B-029 Move a cut-out to a bigger copy of the same picture

Mikey asked for it on 2026-12-09. In the app, a cut-out can move to a
bigger copy of its source picture. The app scales the mask, the brush
strokes, the part outlines and the pins to the new size. Then it cuts
the parts again, with the same patches (B-026). The limits do not
change. First use: the kurd-man, from Mikey's 500 x 819 copy to the
538 x 881 Commons original (`File:Kurd_Man.png`, public domain). Say
the download size first. Update the picture's row in
`THIRD-PARTY-NOTICES.md` and the source in `cut.json`. Done when: the
kurd-man comes from the original, his pins sit at the same places on
his body, and his saved keys still pose him the same way. See also the
inbox idea to find the largest copy from the page link.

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
