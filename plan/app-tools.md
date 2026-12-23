# The tools that go into the app (D41)

Mikey asked for this on 2026-12-23. The tools that Claude uses go into the
app, for "humans using the app" and for Claude, "without needing to
rebuild any tools". This file says what exists as a script now, and
which row puts it into the app.

## The rule for each row

1. **One function in the library** (`src/`), in Rust (D10), with tests.
2. **One `bent` command** that calls it, for Claude. It is in
   `bent --help` and in `plan/claude-tools.md`.
3. **One control in the app** that calls the same function, for people.
   It has a plain name and a hover text, and Undo takes it back.
4. The result is **plain keys and files** (`plan/format.md`), so a
   person can change it and the game can play it.
5. The Python script that it replaces goes away in the same row. Ask Mikey
   first if a file of his would go too.

## From script to app

| Technique | Now | Row |
|---|---|---|
| Find a figure by kind, side and subject; know which background fits it | Library in the app, `bent library find`, the `look:` lines of `bent scene check` | done (B-041) |
| Camera moves: push in, pull back, track, cut, depth of layers | Camera mode of the app, `bent scene camera`, `cast depth` | done (B-042) |
| Endless background for a chase | Background > Let it run past in the app, `bent scene cast run` | done (B-051) |
| Hop, squash, get ready, overshoot, shake, sway | Moves in the app, `bent scene do` | done (B-043) |
| Fewer keys with the same motion | `Shot.thin`; takes are thinned already, and ready moves write few keys | done (B-043) |
| Hits on the beat of the music | The beat lines and buttons of the timeline, `bent scene beat` | done (B-044) |
| Longest still time, contact sheet, close film strip | Check in the app, `bent scene doctor`, `--sheet`, `bent strip` | done (B-045) |
| Marks, weak spots, reels with names | Board in the app, `bent board`, `bent reel` | done (B-046) |
| Rain, snow, leaves, smoke, splashes in number | Effects in the app, `bent scene effect` | done (B-047) |
| A thing that comes out of a hole, a frame or a page; a head change | Together in the app, `bent scene cast on`, `cast inside`, `change` | done (B-048) |
| Cut an ink drawing without a model, joint it, test the limits | Cut out in the app, `bent cut ink`, `bent cut poses` | done (B-049) |
| Many puppets from a text file (`assets/puppets.spec.txt`), and the repair of joints | Repair the joints in Cut out, `bent cut joint` | done (B-052) |
| Unused cut pictures, figures without a notice | Scene > Tidy in the app, `bent tidy` | done (B-050) |

## What we learned (keep this in the app's defaults)

- The first beat sounds at about 0.085 s, not at 0. Hits at
  `60 / bpm * k` come too early.
- A shot that starts in the first second and has one more turn in the last
  second gets the best marks.
- A landing needs a squash and a small dust picture. A turn needs a
  moment of getting ready.
- More than about 1 s with no change looks like a fault.
- Close-ups, overhead views and light places vary a reel. Dark grey rooms
  with the subject in the middle look alike.
- A layer number (`z`) must be a whole number.
- The marks from still frames were up to half a point too kind.
