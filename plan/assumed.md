# Assumed

Design questions that the plans did not answer. The session built the
simplest version and asks Mikey. When Mikey answers, move the answer to
`decisions.md` and delete the line here.

## The skunk video (B-006), 2026-12-07

- **The picture.** No resting skunk photo with a safe licence was found.
  Wikimedia Commons and Pexels had only standing or walking skunks (or
  CC BY-SA). So the video uses the Prang skunk (1874, public domain),
  sunk into a deep bed of leaves. Its legs are hidden, so it reads as
  lying down. Ask Mikey: does it feel like a skunk at rest?
- **The moves.** It breathes (one breath each 4 s), yawns once (8 to 14 s),
  and its tail sways very slowly. One leaf in front stirs twice, and one
  leaf behind slides a little. There is no paw move: the legs are under
  the leaves. Ask Mikey: too still, or right?
- **The leaves.** About 40 leaves from two photos (birch and maple), in a
  thick pile. Ask Mikey: too many or too busy?
- **The length** is 24 s.
- **The framing.** The skunk fills the lower half. The top half is empty
  paper. Ask Mikey: closer, or is the space good?

## The skunk tune (B-007), 2026-12-08

- **The lip and the chin.** The front of the jaw is cut round (a 20 px
  radius in picture pixels), and the chin is a long smooth curve (400 px).
  The black inside of the mouth now opens with the jaw and has a round
  front. Ask Mikey: round enough, or too soft?
- **The leaves.** The leaves sit about 40% closer, in 11 rows instead of 7
  (197 leaves, before 78). Ask Mikey: a pile now, or too busy?
- **The tail curl.** The upper tail is three parts. A slow wave (6 s) runs
  from the base to the tip. The tip turns 4 degrees and the others less.
  Ask Mikey: too small, right, or too much?

## Puppet mode, second pass (B-013), 2026-12-08

- **The light.** The picked part gets a soft red tint (22%) and a thin
  1 px red-orange line on its edge, in the window only. H turns it off.
  Ask Mikey: clear enough, or too strong?
- **Pose keys.** Pause with Space. A drag or Up and Down turns the part.
  K sets a key, X deletes it, `[` and `]` jump to the last or next key.
  A pose that is not keyed goes away when the drawing changes. Ask
  Mikey: do the keys feel right?
- **The ease of a pose key** is `inout` (smooth). Ask Mikey: smooth, or
  should the part move at an even speed?
- **The strip.** A dark strip above the time bar. Pose keys are tall
  marks, take keys are short. The key at the drawing on the screen is
  white. Ask Mikey: can he read it?

## Joint limits (B-014), 2026-12-08

- **The first limits** of the skunk are in `plan/limits-log.md`, each with
  its reason. Ask Mikey: do the jaw, head, tail and legs stop at the right
  places?
- **N moves the nearer edge** of the limit to the part's turn. Ask Mikey:
  is one key easy, or does he want one key for each edge?
- **No undo for limits.** Z undoes key changes only. N again fixes a
  limit.
- **The log is the learning.** No model is trained. A later session reads
  `plan/limits-log.md` before it sets limits for a new puppet. Ask Mikey:
  is that enough for now?

## The paper patch (B-026), 2026-12-09

- **A grey slider, not a colour wheel.** The work is black and white, so
  the "colour picker" of D18 is a grey slider with a swatch. Ask Mikey:
  is that enough?
- **The first grey is the median around the hole.** For the kurd-man it
  is 0.14 (dark, like the coat). Ask Mikey: does the patch look right when
  the arm turns, or should it be lighter?
- **A new grey shows after "Cut the parts".** The cut takes less than a
  second for the kurd-man. Ask Mikey: should the stage show the grey at
  once, while he drags the slider?
- **Only the rest part gets a patch.** Other parts are whole polygons and
  have no holes.

## The parts in the app (B-021), 2026-12-09

- **Claude's first limits are rules, not a live Claude.** The app cannot
  ask Claude. `bent cut limits` uses rules by the joint's name, made from
  Claude's skunk limits. A name with no rule gets -20 to 20. Ask Mikey:
  is that enough, or should a Claude session look at each new puppet?
- **The body is the rest.** A new figure starts with `body` as "the rest
  of the figure". Ask Mikey: is it easy to draw only the moving parts?
- **The outline is points, not a free line.** Each click adds a point.
  Ask Mikey: are points easy, or does he want to draw a free line?
- **The pin is one click** with the pin tool (P). Ask Mikey: should the
  app place a first pin by itself, where the part meets its parent?

## A pose keys itself (B-030), 2026-12-10

- **A pose that waits for K keys itself** when Mikey picks another part
  (Tab), ticks or unticks "The whole puppet", changes the channel, goes
  to cast mode or saves. Z undoes it. Before B-030 the pose went away,
  and the kurd-man snapped back.
- **Answered by D22 (B-036).** With auto-key on, a pose now keys itself
  when the scene plays or the drawing changes too, so K is not needed.

## Auto-key (B-036), 2026-12-10

- **Auto-key is on when the app opens.** It is not saved. A or the box
  "Auto-key" in the joint panel turns it off. Off, a red "AUTO-KEY OFF"
  shows on the status line. Ask Mikey: should the app remember it?
- **Each part keeps its free pose.** With auto-key off, Mikey can turn
  the whole puppet, then pick a part and turn it, and both stay. The
  panel counts the free poses. Ask Mikey: is that how play feels right?
- **K keys only the picked channel.** K keys the free pose of the picked
  part and channel at the drawing, and that one free pose goes. The
  others stay until auto-key is on again. Ask Mikey: should K key all
  the free poses at once?
- **K works while the scene plays** with auto-key off. It keys at the
  drawing on the stage.
- **A pose made with auto-key on** becomes a key when Mikey turns
  auto-key off. A free pose made with auto-key off never becomes a key
  by itself.
- **With auto-key on, a move or a squash while playing** records a take
  (B-031), as a turn does.

## Takes while playing (B-031), 2026-12-10

- **A Cast-mode drag while playing** records move keys only with
  auto-key on (D27, Mikey 2026-12-16). Otherwise it places the puppet.
- **The thin tolerance of a move is 1 px, of a squash 0.005.** A turn
  keeps 0.5°. These are guesses: Mikey can say if a take has too many
  keys or loses a wiggle.
- **A take of the whole puppet has no limit.** Limits are of the turn of
  a part (B-025).

## The timeline (B-034), 2026-12-10

- **Marks.** A pose key is a diamond, a key of a take is a dot, and a key
  with no take label (from a script or by hand) is a square. The key at
  the drawing on the stage is red. Ask Mikey: can he tell them apart?
- **What shows.** A puppet row is open at first. A part row is closed:
  it shows all its keys on one line, and opens to its lanes. Only parts
  with keys show, and the picked part. "Every part" shows all of them.
  Ask Mikey: is that the right amount at first?
- **A puppet with no parts to pick and no keys has no row** (a
  background). Ask Mikey: should a background have a row too?
- **A click on a key pauses the scene.** It goes to the drawing and picks
  the part and the channel. Ask Mikey: should it go on playing instead?

## Inbox work, 2026-12-19

Mikey said "keep going on everything as needed". These are Claude's
picks for inbox lines; ask him when he tries the app.

- **Taking a limit away.** Shift+L takes the limit of the picked joint
  away, in the app and in `bent puppet`, and a save takes it out of the
  rig. Z undoes L, N, Shift+L and a drag of a limit edge. A new
  `bent cut` of the figure may set a first limit again. Ask Mikey: is
  Shift+L a good key?
- **The background in Cast mode.** A click on an empty part of the
  stage picks the background, and it is held still, so a stray drag
  does not move it. B (or Cast > "Let the background move, or hold
  it") lets a drag move it, and B again holds it. The hold is not
  saved: each session starts held. Ask Mikey: should it start free?
- **The version key.** While the bar of Claude's version shows, V
  switches between Mikey's version and Claude's copy, as the two buttons
  do (not while a text box has the keys). Ask Mikey: is V a good key?
- **Music that changes.** `music.changes` asks Ballad Falls for a new
  loop at a time, and it starts at the next bar (or beat, phrase, pass)
  that Ballad Falls can reach, with a crossfade (default 1 s). The keys'
  beats and bars follow the first music only. Ask Mikey: should beats
  after a change follow the new tempo?

## The camera in the app (B-042), 2026-12-23

- **The frame shows while the scene is paused.** While it plays, the
  picture is what the viewer sees. Ask Mikey: does he want to see the
  frame move over the stage too?
- **A drag of the frame always sets a mark**, also with auto-key off (D22
  is about poses). Ask Mikey: is that right?
- **A new mark is smooth.** The camera starts slowly and stops slowly.
- **The words** are "smooth", "even" and "cut", and "on the screen",
  "far", "middle" and "near". Ask Mikey: are they clear?

## The library (B-041), 2026-12-23

- **The groups** are Stands, Drives, Cut at the waist, Perches, Flies, On
  water, Hangs, Plants, Things, Places and Backgrounds. Ask Mikey: are
  these the words that he looks for?
- **A click adds the figure** in the middle of the picture, at half the
  height of the stage at most.

## Ready moves (B-043), 2026-12-23

- **The feel of each move is a first guess**, from the scripts of the old
  shots. Ask Mikey: which move is too much, and which is too little?
- **A click plays the move** and then goes back to its start.
- **"Look twice" turns the head.** A figure with no `head` leans as a whole.

## The beat (B-044), 2026-12-23

- **Half beats.** Keys go to half beats, not only to whole ones.
- **The switch is off at first.** Ask Mikey: should it start on?

## The board (B-046), 2026-12-23

- **A mark is a whole number** from 0 to 10. Ask Mikey: is that enough?
