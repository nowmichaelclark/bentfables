# How to make and judge the short scenes

The goal (D40): hundreds of short scenes that Mikey can publish with no
change. `plan/app-tools.md` says which of these steps move into the app.

## Files

- `shot.py` is the kit. `a.py` to `e.py` and `s1.py` to `s10.py` hold the
  shots. Files with `b`, `c` or `lib` in the name are loaded by them.
- One shot is one function. `python3 s8.py leaf-drop` writes a new scene.
  It stops if the scene is there, because the scene file is the original
  (`plan/scenes.md`). `AGAIN=1` writes it again and loses each edit.
- The marks are in `scenes/board.json` (`bent board`, B-046).

## Steps

1. Write the function. Check that no other script uses the name.
2. `python3 kit.py render NAME`, then `kit.py sheet OUT.png NAME`. Look.
3. `kit.py strip OUT.png NAME START` at the moment that matters.
4. `kit.py still NAME` (at most 1 s) and `python3 beat.py NAME`.
5. Fix and look again, at most 3 rounds. Then write the mark with `bent board mark`.
6. `bent tidy` lists cut pictures that no scene uses (B-050).

## Quiet scenes (D44)

Mikey likes many of the shots, but they have "too much cartoon logic". The
next scenes feel natural. Look at `scenes/quiet-*` first.

- **With the grain:** a figure does what its picture already does. A deer
  that grazes keeps grazing. A cat with a tail that hangs down sits on a rail.
- **The side that we would see:** the back of a hand that slaps, not its palm.
- **One place, one figure, small movements:** breath, a look, a step, the wind.
  Long pauses are right, also when `bent scene doctor` says "almost nothing moves".
- **A story in small beats** (D47, below). No joke, no giant hand, no change into another thing.
- **Look through something:** leaves or reeds in front, close to the camera.
- **The quiet copy** of a background (`bg-quiet`) is like mist, and an ink
  figure stands out on it. Hide cut feet in leaves or reeds.

## A small comic strip (D47)

Mikey, 2026-12-30: "I like seeing more of a story, these are like short cartoons,
or comic strips. That doesn't mean they need to be funny, they can keep the general
mood, but there still needs to be things that happen. It's also nice when we can feel a
bit of a character in whatever it is we are watching whether that be an animal, a
person or even something simple like a leaf."

Mikey rated 65 quiet scenes. The best mark was 7. Nearly all the sevens are
living animals that do something. "Nothing happens" is the main fault of the rest.

- **5 to 8 clear pictures.** Each one is a new beat: a wish, a try, something
  in the way, a turn, an end. The end is different from the start.
- **One sentence can tell it,** with "and then" or "but". Each beat is clear with the sound off.
- **One character.** Give it a nature in one or two words, such as "careful, but
  greedy". Each movement comes from that nature. It shows in timing, looks,
  hesitation and choice, never in a human face that we make. A leaf can have one too.
- **Action and reaction.** Something answers each thing that happens. If leaves
  shake, show what is under them.
- **Shot list first.** For each beat: what the character wants, what happens,
  what we see, and which picture carries the pose. Say if a pose is missing.
- **Not enough alone:** still photos of people, light, weather, cloth, an animal that only blinks or chews.

## The bar: the skunk (D45)

Mikey: none of the four quiet samples was "as good as the original skunk
one". The skunk "at its best was still 6/10 or so". The goal is 9.
Look at `scenes/skunk.scene.json` (without the man) before you mark. A
scene that is not clearly better than the skunk is a 6 or less.

What the skunk has and the samples do not (Claude's reading):

- **One big animal** that fills half of the frame, dark on pale mist.
- **A picture with very fine detail.** Each hair shows. Do not enlarge a
  small picture.
- **A built place.** It lies IN about 200 leaves, some behind it and some
  in front.
- **Movement that runs through a body:** a slow wave in a tail of three
  parts, breath, and one leaf that stirs. Not one part that turns.

Its fault is "a strange mouth opening". Do not open a mouth, unless the
picture itself shows it open.

A scene can take 10 seconds or 3 minutes, as it needs. Fewer and better:
work on one scene until it is there, or drop it.

## What the first night taught (B-053, B-054)

These are Claude's marks, from sheets and strips. Mikey's word wins. Look
at `quiet-bear-in-fog`, `quiet-owl-moon` and `quiet-rabbit-dawn` first.

What worked:

- **One light event and one camera move**, then long quiet. The moon comes
  out, or one beam finds the rabbit. The rest stays dark.
- **Hide and reveal.** Something is there, it looks at us, it is gone.
- **An animal that looks back.** A slow blink can carry the end of a scene.
- **Depth in layers:** pale sheets and `fog-ground` between the trees, each
  with its own `fade`.
- **Plants of the photo move:** a second copy of the background, `inside`
  the outline of one plant, turns about 1 degree on its foot.
- **A sunbeam or a moon glow** is 8 to 24 thin sheets of white paper, one
  in the other, each with a low `fade`. One sheet has a hard edge.
- **Feet:** put them under a water line, or in grass, sticks or fog.
- Look first for what is already hidden in one good photo. One real place and
  one small true event beat many layers.

What failed:

- A figure that lies on top of its ground like a sticker (the seal).
- Snow as an even white line along a body. Use broken patches on flat places.
- One photo repeated or mirrored side by side: the eye finds the seam.
- Too many leaf beds, and "close, wide, close" each time.
- A pose in mid-step that stands still (the first fox).
- A key for each flake in each second. Keep a scene file near 1 MB.

## What the later nights taught (B-053, B-054, B-057)

- **Look for a photo set:** one animal, one place, one hour, several poses. iNaturalist has many, with a licence for each photo. A plain cut between two real poses beats a joint.
- **Stretch between two photos** (`stretch.py`) only when the pose is nearly the same. Else use a cut.
- **A long body goes on one path.** Each part follows the part before it (`ratsnake.py`, `millipede.py`). So nothing slides.
- **Ground in rows of leaves** (`rows.py`), small at the back and large in front. Mikey saw the photo floor behind the skunk. Do not use one.
- **Bare soil stands up too** (`soilbank.py`): low rims, each one before a row of leaves. A photo of the ground from above, pressed flat, looks like a carpet.
- **Water is real water.** `rain.py` takes from a photo only what a bead does to the light. Put dark behind a drop that hangs.
- **One event, once,** after a long wait. Waterfalls and most plants stay still.
- **Measure the whole video,** frame by frame. It finds the ghost frame that stills do not show. At a cut, use a step and no short fade.
- **An eye that walks glides.** No sway, no steps, no pulse: even speed, a soft start and a long soft stop. Mikey sees each shake in the leaves.
- **A strip that repeats (`run`) goes on as its own mirror.** Near the eye that makes masks in the leaves. Lay plain copies side by side there.
- **Nothing may vanish in view.** Run `python3 tools/shots/gone.py SCENE CUT ...` with the time of each cut. Look at each thing that it lists.
- **Off is exactly 0.** The renderer skips a member only when its fade is 0. The kit once left 0.0005 on layers that were off, and 33 layers were drawn in place of 2. With a clean 0, and with the water-line cut (`inside`) only where the ice tips, `quiet-last-ice` went from 328 to 150 seconds in the cloud (2026-12-30). The clean 0 gave the most.
- **A photo story can be made again** with `story_kit.py` in `tools/shots/scenes/`. `story_sources.json` there names the photos.
- **What failed:** an opened mouth, a leaf that is half clear, a pale thing behind the subject, and half a photo made whole with a mirror. Many small pieces draw slowly. Bake what stands still into one picture.

## What the scenes with people taught (B-055)

- **One adult, large, and one small thing beside them.** A phone must show both.
- **The cause is in the photo.** A pony puts a hoof down, and the scale on the cart swings. Look at full size first: at the grindstone, a hand turns the crank.
- **Plain cuts, and a camera that stands still.** A camera that wanders hides the event.
- **Real people stay as they are in their photo.** Nothing of them moves, and nothing added touches them. A real child is never moved.
- **Bend small pieces of the photo in steps** for a breath, an ear or a lid. The rest does not flicker.
- **Do not use the ground of a background photo as a floor.** Build the ground in rows.
- **Water that we make** is as soft and as grainy as the print, with an uneven edge. The drop comes from a photo.
- **What failed:** a slow start without a face, and an event of a few pixels. A pale outline round a cut piece, and an even bright line round a drop.

## The scale (D40)

A mark is the sum of five marks from 0 to 2:

- **Pictures:** 2 is all cut from real pictures, in layers. 0 is mostly drawn.
- **Frame:** 2 is a frame to hang on a wall: a clear subject, depth, light
  against dark.
- **Motion:** 2 is weight, timing and small second movements.
- **Idea:** 2 is a turn or a joke that a viewer tells a friend about.
- **Finish:** 2 is no fault that a viewer can see.

9 or 10 is ready to publish. 6 is a good test. Under 6: make it again.
The first marks run up to half a point kind. Mikey's word wins.

## Rules

- **Real pictures** (D39). No drawn shapes when a picture can do it.
- **Layers:** a background, something behind the subject, the subject, and
  something in front. Dark on light or light on dark where it matters.
- **One clear subject**, big in the frame.
- **The story** takes 5 to 10 s: set it up, turn it, one last joke. Start in
  the first second.
- **Weight:** get ready, act, follow through. Nothing slides or floats.
- **Use** follows `assets/uses.txt` (D36), and few walk cycles (D37).
- **Vary** the view, the place and the light. Used too often: black cat,
  moon face, sun face, scissors, smiling engraved head, top hat, giant eye
  and giant hand. Also the dark stage, the kitchen and the parlor.
- **Mark hard.** 9 means ready to publish. Judge the movement from strips,
  not only from still frames.
- **The camera stands still while something small happens.** It moves in the
  waits. Check it with `python3 tools/motion.py <scene>`.
- **Several threads:** each one owns its own script files. One thread saves.

## New pictures

- `CLAUDE.md` has the licence rules. Read the licence on the item's own page.
- Refused automated reading: Pexels, Unsplash, BHL, FreeSVG. Do not work
  around that. These worked: Openclipart, publicdomainvectors, archive.org,
  the Library of Congress, NASA, the Smithsonian, Pixnio, Cleveland, the Met.
- **The Getty** (B-055, 2026-12-27) is a good source of old photos: no account
  and no key. The search is `https://data.getty.edu/museum/collection/sparql`.
  An object's own data names its IIIF record. In that record, `rights` must say
  `creativecommons.org/publicdomain/zero`, and the text below it says "CC0
  through Getty's Open Content Program". Another photo there can be in copyright
  (`rightsstatements.org`). The CC0 in the object's data is for the text about the
  object, not for the picture.
- **The Smithsonian** has open data files with one record for each object. The
  picture itself must have the usage `CC0`. The page of the museum for African
  American history refused us (403).
- Do not put Mikey's name or the project's name in a request.
- `tools/puppets.py` cuts and joints drawings. `bent backdrop` adds a
  background. Then add a line to `assets/uses.txt`.
- `ear.py` turns an ear of an animal round its own long axis (`hearth.py` shows
  how). A flat turn of the whole ear looks like paper.
- `stretch.py` makes real poses between two photos of one animal in one pose
  (the throat of the frog in quiet-frog-calls). Its first lines say how many
  points and steps to use, and when it fails.
- `last_leaf.py` bends a photo of a leaf as a thin sheet in space. Young beeches
  and oaks can keep dead leaves until the buds of spring push them off (Clemson
  HGIC "Marcescence", University of Maryland Extension). The seven-spot ladybird
  can winter in curled dead leaves (Natural History Museum). That such a leaf
  still hangs on the tree is `[unverified]`.
- `hermit.py` cuts one photo of an animal into parts that turn, and joins them
  with the dark under its body, so that they do not look like loose plates. Its
  `sand()` fills a hole in a photo with pieces of the same photo.
