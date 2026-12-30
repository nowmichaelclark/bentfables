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

Done, and ready to watch: the newest are the skunk film (`quiet-mephitis`) and
the first rain. Also the snail, the ratsnake in the leaves and the millipede on the moss.

Open: Mikey's word on `quiet-mephitis`, made again after his notes. Until then
its look does not change. Then new subjects, one at a time.

## B-054 Quiet scenes: water and birds

Scenes at a marsh, a pond, a creek or the sea, with wading birds,
frogs, fish or turtles. Do not copy the heron sample. The same thread as
B-053 does it, and changes between the two.

Done, and ready to watch: the newest are the busy wren (`quiet-wren-busy`) and the
thrush that drinks (`quiet-thrush-drinks`).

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

**Draft, not seen by Mikey:** `quiet-roof-horse` (94 s, PR #231). It renders
whole, and it was checked in stills only. Open notes:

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

Why: Broken Friends links the player from this repo, so a game build
fetches the whole repo with its pictures [unverified, the main chat's
health check of 2026-12-27: 76 MB at the version the game uses now, 1.86 GB
at the newest; the repo was 1.74 GB that day].

What the player is now: the library of this repo, `src/lib.rs` with the
default features off (`anim`, `camera`, `format`, `grain`, `music`,
`stage`). It uses `dlcore` from Ballad Falls. CI here builds it alone
(`cargo clippy --lib --no-default-features`).

What uses it: Broken Friends links it in `rust/Cargo.toml` at rev 20dd5d7,
and `rust/game/src/cutscene_frame.rs` uses `grain`, `music` and `stage`.
Its `tools/core-bump.sh` names `nowmichaelclark/bentfables` and needs the
new address after the move.

The work: a new small repo with the library and its tests, keeping the
file format of `format.md`. The `bent` app here then depends on the new
repo. Broken Friends moves to it in a pull request of its own. Ask Mikey
before making the repo.

Done when: the new repo builds and tests alone, the `bent` app here uses it
with the same videos (same input, same video), and Broken Friends builds
from it without the pictures.
