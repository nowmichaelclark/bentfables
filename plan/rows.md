# Rows

The full text of each row in `QUEUE.md`.

## B-028 Mikey: try the app with the kurd-man

Mikey opens the app (the desktop menu, or `bash tools/bent-app.sh`).
He makes a scene with Scene > New, adds the kurd-man with Cast > Add a
puppet, and saves it. Then he puppets him in the joint view (B-024),
with squash, stretch and move keys (B-025), and looks at the paper
patches under the cut parts (B-026). He says how it feels. A `/tune`
or a `/build` session turns his words into rows.

## B-040 Mikey: look at the 1295 Georgia puppets and fall props

Mikey asked for about 100 puppets that feel at home in Georgia. There are
1295 in `assets/`, from public domain drawings on Wikimedia Commons. Their
joints are in `assets/puppets.spec.txt`, and `tools/puppets.py` makes them
again. Mikey adds a few to a scene with Cast > Add a puppet and moves
them. He says which ones feel right and which ones look too crisp on a
soft photo. The people also need his eye: a fiddler, a banjo player, a
guitar player, a preacher, a logger and a spinner.

The next rows put Claude's tools into the app (D41). Follow "The rule for
each row" in `plan/app-tools.md`: one function, one `bent` command, one
control in the app, tests, and the old script goes away.

## B-041 The library

`bent library find [words] [--kind K] [--faces left|right] [--for BACKGROUND]`
prints the names and the kinds of the figures that fit. The app gets a
Library panel with small pictures, a search box and "fits this
background". It has a button for each kind: stands, cut at the waist,
perches, flies, on water, background. A click adds the figure to the scene. `bent scene
check` also gives the warnings of `tools/uses.py`. Done when 1295 figures
scroll with no stutter on the laptop and both sides give the same list.

## B-042 The camera

An optional `camera` in the scene file: keys for the middle, the zoom and
a cut, and a `depth` for each cast member. The renderer, the app and the
puppet window use it. The app shows a frame that a person drags and
scales, and a camera lane on the timeline. `bent scene camera add|move|
delete`. A background can repeat for a chase. An old scene draws the same
pixels as before. Write the format down first, because the game reads it.

## B-043 Ready moves

A list of moves that write plain keys: hop, land, get ready, look twice,
shake, sway, drift, fall over, slide in and stop, breathe. Each has a
strength and a length. `bent scene do <who> hop --at b3 --to X,Y`. In the
app: a Moves menu on the picked figure, with a preview and one Undo.
The keys stay few and can be changed by hand.

## B-044 The beat

The timeline shows the beats and the bars of the scene's music. Keys snap
to them (a switch). "Put on the beat" moves the picked hits to the
nearest half beat. `bent scene beat check|snap`. Use the real start of the
first beat (about 0.085 s).

## B-045 The scene doctor

`bent scene doctor` and a Check panel list faults that a viewer sees.
These are: still for more than 1 s, an empty frame, a cut edge that shows,
a slow start. Also a figure that leaves the frame, and a weak end. A click goes to
that time. `bent strip <scene> --from T --step S` makes a small film strip.

## B-046 The shot board

A page of the app with every scene as a small moving picture. Mikey plays
one, gives a mark and writes a note. Claude reads the notes with
`bent board notes`. Pick scenes and make a reel with names (`bent
reel`). The marks of `tools/shots/scores.txt` move into it. Mikey's mark
wins over Claude's.

## B-047 Effects

Rain, snow, falling leaves, dust, smoke, sparks and splashes from the
real cut pictures (D39). A person picks the effect, the place, the amount
and the time. `bent scene effect add`. The same seed gives the same frames.

## B-048 Holes, frames and head changes

A figure can have an opening that hides what is outside of it (a door, a
hole, a page, a picture frame). A figure can change its head or its
picture at a key, hidden by a squash. Both need a small addition to the
format. Write it down first.

## B-049 A new puppet from a drawing

The steps of `tools/puppets.py` in the app and in `bent cut`. The clear
paper of an ink drawing goes away without a model. A person clicks the
joints on the picture. A sheet of poses tests the limits. It
reads and writes `assets/puppets.spec.txt`, so the 1295 figures stay
repeatable.

## B-050 Tidy

`bent tidy` and an app page list the pictures that no scene uses and the
figures without a line in `THIRD-PARTY-NOTICES.md`. It deletes only after
a yes.
