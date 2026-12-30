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
joints are in `assets/puppets.spec.txt`, and `bent cut joint` cuts them
again. Mikey adds a few to a scene with Cast > Add a puppet and moves
them. He says which ones feel right and which ones look too crisp on a
soft photo. The people also need his eye: a fiddler, a banjo player, a
guitar player, a preacher, a logger and a spinner.

## The quiet scenes: rules for B-053 to B-056

- The feel is D44, with a story and a character (D47). The how is "Quiet scenes" in `tools/shots/README.md`.
  Look at the samples `scenes/quiet-*` first.
- A photo figure on a photo feels the most natural (the deer). Fine
  engraved ink works (the heron). A clean line drawing of a person on a
  photo looks pasted on (the porch, the potter).
- Ask of each figure: is this the side that we would really see? Does it do
  only what its picture already does? Look at frames and at a strip.
- The bar is the skunk, a 6. The goal is 9 (D45, `tools/shots/README.md`).
- Do not wait for notes. Work on one scene at a time until it is there,
  then take the next one, until Mikey says stop. Any length is right.
- The conductor marks each scene with fresh eyes and sends Mikey the good
  ones. New figures and props are welcome at any time.
- One branch and one draft pull request for each set. Claude merges it when
  the checks are green (D43).

## B-053 Quiet scenes: forest and weather

Woods, animals at rest, wind, leaves, light rain, snow
or fog. Each one has another place, light, distance and animal. Do not
copy the deer sample. This thread also makes the pictures for its own
scenes, with their notices.

Done, and ready to watch: the skunk film (`quiet-mephitis`), and three stories
after D47: `quiet-rabbit-clover`, `quiet-wren-fox` and `quiet-the-stone`.

Open: Mikey's next notes on `quiet-mephitis`. Until they come it does not
change. No new stories (Mikey, 2026-12-30). Ideas wait in `inbox.md`: the
raccoon at the hole and the dung beetle.

## B-054 Quiet scenes: water and birds

Scenes at a marsh, a pond, a creek or the sea, with wading birds,
frogs, fish or turtles. Do not copy the heron sample. The same thread as
B-053 does it, and changes between the two.

Done, and ready to watch: the newest are the busy wren (`quiet-wren-busy`) and the
thrush that drinks (`quiet-thrush-drinks`).

Draft: `quiet-last-ice`, two seals and one piece of ice, 94 s. Sent to Mikey on
2026-12-30, no answer yet. A full render took 150 s in the cloud. Open in it:

- We do not see the pale seal climb onto the ice (70.5 to 71 s).
- The pale seal in the water and the one on the ice are different animals.
- In the near views of the dark seal the ice has no end.
- The mountains are equally sharp in all wide views.

Ideas wait in `inbox.md`: the frog and the two reeds, the young grebe.

## B-055 Quiet scenes: everyday people

Simple vignettes of people at work, at rest and at home. No jokes. The
lessons are in `tools/shots/README.md`. This thread also makes the pictures
for its own scenes, with their notices.

Done, and ready to watch: the newest are the violin, the reed-cutter, the donkey,
the chewing sheep, the sleepy horse and the window sill. The basket-maker and the petal have a
new cut. In the flowers and the quay the people now stay still.

Open: Mikey's answer about real people whose hands move (`QUEUE.md`). Until
then `quiet-whittler`, `quiet-peas`, `quiet-washday`, `quiet-grindstone` and
`quiet-knitting` do not change. After it: `quiet-peas` (the idea is in
`inbox.md`), and new scenes only from a photo that has its own cause.

2026-12-30: the animation work is wrapped up. The conductor thread passed on
this wish of Mikey. The stories of this thread are on `main`: the last leaf,
the hermit crab, the hedgehog, and the horse on the roof. No new story starts
before Mikey asks. Two ideas wait in `inbox.md`: the dung beetle and the pod
in `quiet-peas`.

**Sent to Mikey, no answer yet:** `quiet-roof-horse` (94 s, PR #231, the video
of commit 2d7cd7f1). This thread checked it in stills only. Open notes:

- At 84 to 87 s a large tuft hides the rod, and it also covers the legs.
- At 41 s the first lightning falls on the near view of the collar. Only the
  second one, at 43 s, shows the horse against the sky.
- At 55 to 60 s the legs of the small herd do not step.
- At 65 to 68 s the spot of breath is hard to see, and a thin pale line is
  left at the muzzle of the wild horse.
- Its pictures are 26 MB. The target is 25 MB.
- A free second vane: Art Institute of Chicago 188559. Mikey looked at the
  page and says that it shows "CC0 Public Domain Designation".
  https://www.artic.edu/artworks/188559

## B-056 New material for the quiet scenes

The figures are in: people, plants for the front, resting animals, hands. New
ones now come with the scene that needs them (B-055).

Open: Mikey says if he wants quiet nature sounds. The sources with a safe
licence are in `inbox.md`. A scene would need a `sounds` list in
`format.md`. Do not build sound before he answers.

## B-058 The scene player in a repo of its own

Mikey, 2026-12-27: "Put it in the queue for bent fables to have the player
be it's own repo". The pictures and the scenes stay here (D46).

Why: Broken Friends linked the player from this repo, so a game build
fetched the whole repo with its pictures (about 2 GB on 2026-12-30).

Done (2026-12-30, Mikey: "You should probably do that as well"):
`nowmichaelclark/bentplayer` has the library (`anim`, `camera`, `format`,
`grain`, `music`, `stage`), its 25 tests and one test scene of plain shapes.
It is 192 KB. The `bent` app links it at one commit. Six contact sheets and
two videos with sound are the same, byte for byte, as with the app before.

To change the player: change it in its repo, then move the `rev` in
`Cargo.toml` here. `format.md` stays here and is the description of the
files. Broken Friends moves by itself (`tools/core-bump.sh` there).

Mikey made the repo public on 2026-12-30. Both pull requests are merged (#222
here, #99 in Broken Friends), and the game build is green.
