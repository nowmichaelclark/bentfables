# Claude's tools

Commands to read and edit the files without hand-written JSON (D24). The file formats are in `format.md`.

## `bent scene`: read and edit a scene (B-038)

```
bent scene list [<word> ...]
bent scene show <scene> [<who>[/<part>]]
bent scene check <scene>
bent scene key add <scene> <who>[/<part>] <channel> <time> <value> [--ease E] [--take LABEL]
bent scene key move <scene> <who>[/<part>] <channel> <time> <new time>
bent scene key delete <scene> <who>[/<part>] <channel> <time>
bent scene key pose <scene> <who> <time> <part>=<value> ... [--channel C] [--ease E] [--take LABEL]
bent scene cast add <scene> <rig file> [--name N] [--at X,Y] [--scale S] [--z Z]
bent scene cast move <scene> <name> <X,Y> [--scale S] [--z Z]
bent scene cast turn <scene> <name> <degrees>
bent scene cast remove <scene> <name>
bent scene cast depth <scene> <name> <depth>
bent scene camera add <scene> <time> [--at X,Y] [--zoom Z] [--ease E]
bent scene camera move <scene> <time> <new time>
bent scene camera delete <scene> <time>
```

The words:

- `<who>/<part>` is a part of a cast member, for example `kurd-man/larm`.
  `<who>` alone is the whole member.
- `<channel>` is `turn` (degrees), `move` (`X,Y`), `scale` (`S` or
  `X,Y`) or `show` (`true` or `false`). The units are in `format.md`,
  "Keys".
- `<time>` is seconds (`1.933`), a drawing (`d58`), a beat of the
  music (`b5`, `b5.5`, from `b1`) or a bar and its beat (`2:1`). A beat needs `music` in the scene; the file
  keeps seconds (`tech.md`, "Music").
- `--out FILE` writes the result to `FILE` and keeps `<scene>` as it
  was. `FILE` must be in the folder of `<scene>`, so that the rig paths
  stay right. B-039 uses it for Claude's copy of a scene.

### Read

`show` prints a plain list:

- The length, the drawings each second and the seed.
- The cast from the back to the front, with `at`, `turn`, `scale` and
  `z`. Under each member are the parts of its rig, with the limit of each
  joint (`larm [-32, 56]`, or `unlocked`).
- The keys by member, then part (the whole member first, then the rig
  order), then channel (`turn`, `scale`, `move`, `show`), in time order.
  Each line has the time, the drawing, the value, the ease and the label.
  `d~58` means that the time is between two drawings.
- `show <scene> kurd-man` shows only that member and its keys.
  `show <scene> kurd-man/larm` shows only the keys of that part.

`check` lists each problem and exits with 1, or prints `check: no
problems`:

- A cast member that is in the cast two times, or whose rig does not
  load.
- A key that names a member that is not in the cast, or a part that is
  not in its rig.
- A key before 0 or after the length.
- A `turn` outside a locked limit. A turn is first moved by whole turns
  near the middle of the limit, as the app does (B-024).
- Two keys that set the same channel of the same part at the same time.
- A key that sets no channel, or that the renderer cannot read.

### Edit

Each command that edits writes the file with the app's own writer
(`SceneDoc::save`): one space of indent, the fields in their order. Then
it runs `check` on the result and prints each problem. A command that
fails writes nothing.

- `key add` sets one channel at one time, as a pose key of the app: ease
  `inout` and label `<part>-pose` (`<who>-pose` for the whole member).
  `--ease` and `--take` change them. A `show` key gets no ease unless you
  give one. A value of the same channel at the same time is replaced. A
  `turn` outside a locked limit is refused.
- `key move` moves one channel from one time to another. The value, the
  ease and the label go with it. A key that sets other channels keeps
  them.
- `key delete` takes one channel away at one time. A key that still sets
  another channel stays, as `X` in the app.
- `key pose` sets a whole pose in one command: one key for each
  `<part>=<value>` of member `<who>`, all at `<time>`. Each key is as
  `key add` makes it. The channel is `turn`, or the one of `--channel`.
  If one part, value or limit is wrong, nothing is written.
- `cast add` adds a rig as Cast > Add a puppet does (`format.md`, "Cast
  work in the app"). The new member gets a free name. It goes on top of
  the others, in the middle of the stage. A rig in the cast already gets its scale. Another rig
  gets a scale that fits it in half the stage, at most 1. The options
  change the name, the place, the scale and the `z`.
- `cast move` sets `at`, in whole stage pixels, and also `scale` and `z`
  if you give them.
- `cast turn` sets the `turn` of a member, in degrees (to 0.01). The
  whole member turns on its `at`. A turn of 0 takes the field away.
- `cast remove` takes a member out, with all of its keys.

### Example

```
bent scene cast add scenes/s.scene.json assets/kurd-man/kurd-man.rig.json
bent scene key add scenes/s.scene.json kurd-man/larm turn d30 -30
bent scene key pose scenes/s.scene.json kurd-man d45 larm=-20 rarm=15 head=5
bent scene check scenes/s.scene.json
```

## `bent library`: find a figure (B-041)

`bent library find owl --kind perches --faces left --for bg-ga-oaks` prints
the name, what it can do and the rig file of each figure that fits. `bent library --help` has the kinds. The
Library panel of the app gives the same list. `bent library check` finds
puppets with no line in `assets/uses.txt`.

`bent scene check` also prints `look:` lines. Look at these places,
such as a cut edge that shows. They are not errors.

## `bent scene do`: ready moves (B-043)

`bent scene do <scene> <who> hop b3 --by 400,0 --strength 1.5` writes a
move as plain keys (label `hop-1`), from that time on. The moves are hop,
land, ready, twice, shake, sway, drift, fall, slide and breathe. The figure
moves on its feet. A move replaces the keys of its own time only. The
Moves window of the app does the same.

## `bent scene doctor`: faults (B-045)

`bent scene doctor <scene>` lists what a viewer sees: a time when nothing
moves, an empty picture, a cut edge, a figure that goes away for good.
`bent strip <scene> --from 3 --step 0.1` makes 12 frames close together in
`out/strip.png`.

## `bent scene beat`: the music (B-044)

`beat check <scene>` lists the hits (landings, cuts, jumps) and how far
each one is from a half beat. `beat snap <scene>` bends the time of the
scene a little, so that the hits are on half beats. The length stays.

## Claude's copy of a scene (B-039, D21)

When Mikey has a scene open, Claude does not change his file. Claude
writes a copy beside it, `<name>.claude.scene.json`, and the app offers
it. Git does not keep these copies.

1. Make the copy with the first change: `bent scene ... scenes/s.scene.json
   ... --out scenes/s.claude.scene.json`. This writes Mikey's saved scene
   with the change into the copy. It replaces an older copy.
2. Make each next change on the copy itself:
   `bent scene key add scenes/s.claude.scene.json ...`.
3. Tell Mikey.

In the app, a bar under the menu says "Claude has a version of this
scene". "My version" and "Claude's version" switch between the two, also
while the scene plays. The time, the play and the pick stay. Each change
that Claude makes to the copy shows at once. If Mikey has unsaved changes in Claude's version,
the app waits until he saves or undoes them. Save in Claude's version
writes the copy, not Mikey's file.

- **Take Claude's version** writes the copy (with Mikey's saved changes
  in it) into Mikey's file. His old file goes to
  `out/<name>.before-claude.scene.json`.
- **Keep mine** shows his version and hides the bar, until Claude changes
  the copy again.

Mikey's file changes only when he takes Claude's version or saves his own.

## `bent commons`: the source of a picture

```
bent commons <link> [--no-download]
```

It reads a Wikimedia Commons file page and prints one JSON object. The
object has the page, the author, `what` (the title) and `licence` (an
allowed license, or empty). It also has `on_commons`, a `note`, the size
and `picture`. Then
it downloads the original file to `~/.cache/bentfables/sources/`. Use
`picture` with `bent cut new --picture` or `bent backdrop`. Read `note`
first: it says why `licence` is empty (CC BY-SA asks Mikey first).
