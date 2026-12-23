# The rig and scene formats

Version 1. The renderer (`src/`) reads these files. The cutting tool
(`bent cut`) writes rig files. Later, the Broken Friends player reads
both. So keep them small and plain. The game links the scene player
as a library (`src/lib.rs`, with `default-features = false`).

Both files are JSON and start with a `format` field. A reader refuses an
unknown format and an unknown field, so that a typing mistake shows.

## Units

- **Picture pixels.** A part's own picture uses its own pixels. (0, 0) is
  the top left corner. x goes right and y goes down.
- **Stage pixels.** The stage is the 4K master frame: 2880 × 2160, 4:3.
  (0, 0) is the top left corner. The draft (960 × 720) and the contact sheet
  scale the whole stage down. So a scene looks the same at each size.
- **Angles** are in degrees. A positive angle turns clockwise on the screen
  (because y goes down).
- **Times** are in seconds from the start of the scene.

## The rig file (`<figure>.rig.json`)

One figure: a tree of parts that turn on pins.

```json
{
  "format": "bentfables-rig 1",
  "name": "skunk",
  "parts": [
    { "name": "body", "file": "body.png", "pin": [820, 400], "z": 0 },
    { "name": "head", "file": "head.png", "parent": "body",
      "pin": [600, 300], "at": [1500, 250], "z": 2 },
    { "name": "jaw_closed", "file": "jaw_closed.png", "parent": "head",
      "pin": [80, 40], "at": [420, 380], "z": 1, "swap": "jaw" },
    { "name": "jaw_open", "file": "jaw_open.png", "parent": "head",
      "pin": [80, 40], "at": [420, 380], "z": 1, "swap": "jaw" },
    { "name": "mouth", "shape": { "kind": "ellipse", "size": [200, 90] },
      "grey": 0.0, "parent": "head", "pin": [100, 45], "at": [460, 400],
      "z": 0 }
  ]
}
```

The fields of a part:

| Field | Need | Meaning |
|---|---|---|
| `name` | yes | A name that is unique in the rig. Scene keys use it. |
| `file` | `file` or `shape` | A PNG with alpha, relative to the rig file. The renderer makes it grey. |
| `shape` | `file` or `shape` | A plain paper shape instead of a picture. See below. |
| `grey` | no | The grey of a shape, 0 (black) to 1 (white). Default 0.5. |
| `parent` | no | The part that this part hangs on. No parent: the part is a root. |
| `pin` | yes | The point in this part's own picture that the part turns on. |
| `at` | no | Where the pin sits, in the parent's picture pixels. For a root, in the figure's own space (see the scene's `at`). Default `[0, 0]`. |
| `z` | no | The draw order in the whole figure. A higher `z` draws on top. Default 0. Same `z`: the order in the file. |
| `swap` | no | A swap group. Only one part of a group shows at a time. The first part of the group in the file shows at the start. |
| `hidden` | no | `true`: the part does not show at the start. Default `false`. |
| `limit` | no | The range of motion of a joint: `[lowest, highest]` `turn`, in degrees, with lowest ≤ highest. See below. |
| `limit_unlocked` | no | `true`: the limit is unlocked, so a take and a pose can pass it. Default `false` (locked). |

A child moves, turns and scales with its parent. A hidden part hides its
children too. `z` does not follow the tree: a child can draw behind its
parent.

### Shapes

| `kind` | Fields | Picture pixels |
|---|---|---|
| `rect` | `size: [w, h]` | (0, 0) to (w, h) |
| `ellipse` | `size: [w, h]` | the ellipse in the box (0, 0) to (w, h) |
| `polygon` | `points: [[x, y], ...]` | the points as given |

The pads at the joints are part of the PNG. The cutting tool adds them.

### Limits

A limit (D13, B-014) is a help for the puppet window, not a rule of the
video. The renderer and the game may ignore it. A key can still turn a
part past its limit.

```json
{ "name": "tail", "file": "parts/tail.png", "parent": "body",
  "pin": [506, 806], "at": [2669, 647], "z": 0, "limit": [-30, 30] }
```

Mikey locks and unlocks a limit in the app (D16, B-017). An unlocked
limit has `"limit_unlocked": true`. A locked limit has no such field.

`bent cut limits` (B-021) sets the first limit of each joint that has
none (see "A figure from a photo"). `bent cut parts` keeps the `limit` of each part when it writes the rig
again, with `limit_unlocked` when it is true. `plan/limits-log.md` has Claude's first limits and Mikey's changes.

## The scene file (`<scene>.scene.json`)

The app's Scene > New (B-027) writes a new scene in `scenes/`: the
length Mikey gives, 30 drawn fps (D11), seed 1, the default paper, no
keys, and in its cast only the background he picks (`z` -1), or none.

```json
{
  "format": "bentfables-scene 1",
  "length": 5.0,
  "drawn_fps": 15,
  "seed": 7,
  "paper": { "grey": 0.92, "grain": 0.05 },
  "cast": [
    { "name": "man", "rig": "man.rig.json", "at": [1440, 1500],
      "scale": 1.0, "z": 1 },
    { "name": "leaf1", "rig": "../assets/leaves/leaf1.rig.json",
      "at": [600, 1900], "turn": 20, "scale": 0.5, "z": 2 }
  ],
  "keys": [
    { "t": 0.0, "who": "man", "part": "arm_r", "turn": 0 },
    { "t": 1.0, "who": "man", "part": "arm_r", "turn": -60, "ease": "inout" },
    { "t": 2.0, "who": "man", "part": "jaw_open", "show": true },
    { "t": 2.0, "who": "leaf1", "move": [10, 0], "ease": "linear" }
  ]
}
```

The top fields:

| Field | Need | Meaning |
|---|---|---|
| `length` | yes | The length of the video, in seconds. |
| `drawn_fps` | no | The drawings for each second: 30, 15 or 10. The video is always 30 fps, so each drawing holds for 1, 2 or 3 frames. Default 15. |
| `seed` | no | The seed of the paper grain. Default 0. |
| `paper` | no | The paper behind the cast: `grey` (default 0.92) and `grain`, the strength of the grain (default 0.05). The grain covers the whole frame. |
| `camera` | no | The camera keys (B-042), see "The camera". |
| `cast` | yes | The figures and props on the stage. A prop is a rig with one part. |
| `keys` | no | The keys, in any order. |
| `music` | no | The music (B-002): `{ "seed": 1, "request": "bpm=100" }`, a Ballad Falls seed and a request in Ballad Falls' words (`""` asks for nothing). `changes` (optional) lists changes in time order: `{ "at": 4.0, "seed": 3, "request": "bpm=80", "moment": "bar", "fade": 1.5 }` asks at `at` s for a new loop, which starts at the next `moment` (now, beat, bar, phrase or pass; default bar) that Ballad Falls can still reach (about 0.7 s on), in a crossfade of `fade` s (default 1). Beats and bars of keys follow the first music. The sound is made again at each render, never kept as a file. See `tech.md`, "Music". |

The fields of a cast member:

| Field | Need | Meaning |
|---|---|---|
| `name` | yes | A unique name. Keys use it. |
| `rig` | yes | The rig file, relative to the scene file. |
| `at` | no | Where the figure starts, in stage pixels. Default `[0, 0]`. |
| `turn` | no | Degrees. Default 0. |
| `scale` | no | One number or `[x, y]`. Default 1. |
| `z` | no | A higher `z` draws on top of a lower one. Default 0. Same `z`: the order in the cast list. Inside a figure, the rig's `z` counts. |
| `pin` | no | The point of the figure that stands on `at`, in the figure's pixels (its feet, say). The member turns and scales around it. Default `[0, 0]`. |
| `depth` | no | How much the camera moves the member: 1 (default) is the stage, 0.35 is far away, 0 is fixed to the frame. |
| `on` | no | `man/head`: it sits on that part and moves with it (B-048). `at` and its moves are in the pixels of that part. It has no `depth`, and it hides with the part. |
| `inside` | no | `{"of": "door", "points": [[x, y], ...]}`: it shows only inside these points, in the pixels of the figure `of`. No `of`: stage pixels, with its own `depth`. |
| `run` | no | It repeats to both sides without end (each second copy mirrored) and moves by this many stage pixels a second (below 0: left) (B-051). |

### The camera

`{ "t": 1.0, "at": [900, 1200], "zoom": 1.8, "ease": "inout" }`: `at` is
the stage point in the middle of the frame, and `zoom` 2 is twice as close.
A key sets one or both. The start values are `[1440, 1080]` and 1. `ease`
works as in "Keys", so `step` is a cut. With `d` = `depth`, a member scales
by `z = zoom^d`, and stage point `p` shows at
`m + (p - m - (at - m) × d) × z`, where `m` is `[1440, 1080]`.

### Keys

A key sets one or more channels of one part at time `t`. Without `part`,
the key moves the whole cast member.

| Channel | Value | Meaning | Start value |
|---|---|---|---|
| `turn` | degrees | Turns the part on its pin. Added to the rig. | 0 |
| `move` | `[dx, dy]` | Moves the pin, in the parent's picture pixels (stage pixels for a whole member). | `[0, 0]` |
| `scale` | number or `[x, y]` | Scales the part around its pin. x and y apart, so that a belly can breathe. | `[1, 1]` |
| `show` | `true`/`false` | Shows or hides the part. If the part is in a swap group, `true` hides the other parts of the group. | from the rig |

`ease` says how a channel gets to this key from the key before it:

- `step` (default): the value holds until `t`, then jumps.
- `linear`: an even change from the key before.
- `inout`: a smooth change that starts slow and ends slow.

`show` is always a step. Before the first key of a channel, the channel
has its start value. The first key can use `ease` to move from the start
value at time 0. After the last key, the value holds.

A key can also have `take`, a label such as `"jaw-2"`. The puppet window
writes it (see below). A reader that only plays the scene ignores it.

### Puppet takes

`bent puppet <scene>` plays the scene in a window. Mikey moves one joint
while it plays. A joint is a part with a parent, in a figure with more
than one part. A take is the time from when he presses the mouse button
(or an arrow key) to when he lets go. A take also ends at the end of the
loop.

The window samples the joint's `turn` at each drawn time of the take. A
save writes the take into the scene file as plain keys:

- The `turn` channel of that part loses its keys from the first to the
  last sample of the take. A key with other channels keeps them.
- The samples are thinned to few keys (Ramer-Douglas-Peucker, 0.5°). Each
  key is a `turn` key with `"ease": "linear"` and the label of the take.
  The label is the part's name and a number: `jaw-1`, `jaw-2` and on.

```json
{ "t": 2.0, "who": "skunk", "part": "jaw", "turn": 0.0, "ease": "linear", "take": "jaw-1" }
```

**Pose keys** (D12). When the scene is paused, Mikey turns the part to a
pose (a drag, or Up and Down) and presses K. That sets one `turn` key at
the drawn time on the screen. It replaces a `turn` of the same part at
that time. Its ease is `inout` and its label is the part's name and
`-pose`. X deletes the `turn` key at that time.

```json
{ "t": 1.0, "who": "skunk", "part": "jaw", "turn": 20.0, "ease": "inout", "take": "jaw-pose" }
```

**Scale and move pose keys** (B-025). A pose key can also set `scale`
or `move`, with the same steps. C picks the channel (turn, squash and
stretch, move), and W picks the whole puppet of the part or the part
alone. A key of the whole puppet has no `part`, and its label is the
member's name and `-pose`. Each part of a figure with more than one part
can be picked, so a body without a parent can breathe. A pose key sets
only its own channel, and X deletes only that channel at that time. A
key that still sets another channel stays.

- **Squash and stretch**: a drag to the right makes the part wider (x),
  a drag up makes it taller (y), 0.002 for each window pixel. Up and Down
  change y by 0.1 each second. The value is to 0.001.
- **Move**: the part follows the drag on the picture. The key holds the
  move in its frame: the parent's picture pixels, or stage pixels for a
  whole member. Up and Down move it by 40 of those pixels each second.
  The value is to 0.01.
- The app's joint view has fields for the value, so Mikey can type it.

A take (while the scene plays) and a limit are only for the `turn` of a
part.

```json
{ "t": 1.8, "who": "skunk", "part": "body", "scale": [1.0, 1.02], "ease": "inout", "take": "body-pose" },
{ "t": 2.0, "who": "skunk", "move": [-18.0, 4.0], "ease": "inout", "take": "skunk-pose" }
```

**Limits** (B-014, B-017). When a joint has a limit, a take and a pose
stop at it, unless the limit is unlocked. Each limit opens locked or
unlocked, as the rig saves it. L unlocks the limit of
the joint, so the part can move past it, and L locks it again. N moves
the edge of the limit that is nearer to the turn on the screen to that
turn, and locks the limit. Without a limit, N makes one from 0 to the
turn. Two yellow lines at the pin show the limit: solid when locked, broken
when unlocked, with a dot at the end of each line. Mikey drags a line or
its dot with the mouse to move that edge, to a whole degree. An edge
cannot pass the other edge. The drag does not turn the part. A save
writes each changed limit and its lock into its rig file, with the same
layout as `bent cut`. It also adds a row to `plan/limits-log.md` (found
in the folder of the scene or above it).

A script that writes a scene again must keep the keys that have a `take`.

A save changes only `keys` and `cast` of the scene. It writes one line for
each field, cast member and key, so that an edit is a small diff.

### Cast work in the app

Cast mode of the app (B-019) puts several puppets in a scene. Each change
is a change of the `cast` list. Only Remove changes the keys too.

- **Add a puppet** (Cast > Add a puppet) adds a member at the end of the
  list. Its `name` is the rig's `name`, with `-2`, `-3` and on if that
  name is in the cast. Its `rig` is relative to the scene file. Its `z` is
  one more than the highest `z`, so it draws on top. A rig that is in the
  cast already gets the same `scale`. Another rig gets a `scale` that fits
  it in half the stage, at most 1. Its `at` puts it in the middle of the
  stage.
- **Move** (a drag) changes `at`, in whole stage pixels.
- **Scale** (+ and -, or the mouse wheel) multiplies `scale` by 1.05 or
  divides it by 1.05, rounded to 0.001. A `[x, y]` scale keeps its sign,
  so a mirrored puppet stays mirrored.
- **One step to the front or to the back** (Page Up, Page Down) changes
  places with the next member in the draw order. The member takes the `z`
  of that member, and goes just after it (or just before it) in the list.
  No other member changes.
- **Remove** (Cast > Remove the puppet and its keys, or Delete) takes the
  picked member out of the list. Each key whose `who` is that member goes
  too. No other member or key changes. Z puts both back.
  `bent scene cast remove` does the same.

### Time and frames

The video has 30 frames each second. Frame `n` shows drawing
`d = floor(n × drawn_fps / 30)`, at time `d / drawn_fps`. So the keys are
sampled only at drawn times, and each drawing holds for its frames.

## A background (`assets/bg-<name>/`)

A background is a rig with one part, `bg`, pinned at `[0, 0]`, the size of
the stage (2880 × 2160). A scene puts it in its cast with `z` below the
other members. `bent backdrop` (B-018, and the app's Background menu)
writes the folder:

- `parts/bg.png`: the crop of the picture, scaled with Lanczos and grey.
- `parts/bg-quiet.png`: a lighter, softer copy:
  `round(255 - (255 - v) × lift)`, then a Gaussian blur of radius `soft`.
- `bg-<name>.rig.json` and `bg-quiet.rig.json`: one rig for each picture.
- `backdrop.json`: the source (path, page, author, licence, sha256), the
  crop box `[x0, y0, x1, y1]` in source pixels, `lift` and `soft`. The
  same source and numbers make the same pixels.

## A figure from a photo (`assets/<figure>/`)

`bent cut new` (B-020, and the app's Cut out menu) starts a figure folder
from a photo. It writes `cut.json` with the `source` (path, page, author,
licence, `not_ai`, sha256), empty `options` and no `parts`, and a row in
`THIRD-PARTY-NOTICES.md`. `bent cut mask` then writes `mask.png`, the
model's mask, at the photo's size.

`brush.json` holds Mikey's fixes to that mask, as brush strokes:

```json
{
 "how": "...",
 "strokes": [
  {"add":true,"r":24.0,"points":[[1210.0,880.0],[1230.0,884.0]]},
  {"add":false,"r":8.0,"points":[[2002.0,1500.0]]}
 ]
}
```

- `add`: true adds to the figure, false takes away.
- `r`: the radius of the round brush, in photo pixels.
- `points`: the centre line, in photo pixels. One point makes a dot.

Each pixel whose centre is within `r` of the line goes to 255 (add) or 0
(take away), with a one-pixel soft step at the edge. The strokes go on
`mask.png` in order. `bent cut parts`, `preview` and `mask` (for
`preview.png`) use the mask with the strokes. A new `mask` run does not
change `brush.json`. The game does not read these files.

The app's parts step (B-021) writes the `parts` of `cut.json`: `name`,
`parent`, `pin` and `polygon` (whole picture pixels, or `"rest"`), and
`z`. It keeps the other fields of a part (`pad_px`, `shape`, a `null`).
A part can have a `hole` (points like `polygon`): the area that it takes
from the `"rest"` part. The hole ends at the joint's cut line. The
`polygon` goes past the line with a round end, so no gap opens when the
part turns. A new outline from the app drops the `hole`.
Then it runs `bent cut parts` and `bent cut limits`.

**The paper patch** (B-026, D18). A part cut out of the middle of the
`"rest"` part (an arm over the chest) leaves a hole in it. `bent cut
parts` fills the hole with one flat grey in the rest part's PNG, so the
rig and the game need nothing new. A hole is where the upper part
was cut out and the rest part has no paper. The rest part must close it
in on all 8 sides. So an arm that hangs beside the body gets
no patch. A part can set `patch` in `cut.json`:

- no `patch`: the grey is the median of the rest part's own pixels in a
  3 px ring around the hole.
- a number from 0 (black) to 1 (white): that grey.
- `false`: the hole stays open.

`bent cut parts` prints one line for each patch. A patch has no detail and no AI
fill (D6).

`bent cut limits` (D16) gives each part with a parent and no `limit` a
first limit from its name, and writes the rig with the same layout. A
jaw gets -30 to 0 if it points left of its pin, 0 to 30 if it points
right. It adds the new limits, each with its reason, to "Claude's first
limits" in `plan/limits-log.md`. A second run changes nothing.

## Same input, same video

The renderer uses no clock and no random state other than `seed`. The
grain is the same in each drawing, so the paper does not "boil" (D35).
