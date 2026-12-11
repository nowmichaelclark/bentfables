# The limits of the joints, and Mikey's changes

D13, B-014. A limit is the range of motion of a joint: the lowest and the
highest `turn`, in degrees (`plan/format.md`). Read this file before you
set the limits of a new puppet. Mikey's changes show his taste.

## Claude's first limits

For a new puppet, `bent cut limits` (B-021, the app's Cut the parts)
sets the first limits by these rules and adds a table here. Change the
rules in `src/cut/limits.rs` when Mikey's changes show a pattern.

The skunk (`assets/skunk/skunk.rig.json`), 2026-12-08. A positive turn
goes clockwise on the screen. The skunk faces left.

| Joint | Limit | Why |
|---|---|---|
| jaw | -30 to 0 | A negative turn opens the jaw (the yawn uses -22). 0 is closed: a positive turn pushes the jaw up into the head. |
| head | -20 to 20 | A nod down or up. A positive turn lifts the head (the yawn uses 7). Past 20 the neck cut shows [unverified]. |
| tail | -30 to 30 | Mikey's example: "a 60 degree range of motion" for a part of the tail. |
| tail_2 | -30 to 30 | The same as the tail base. |
| tail_3 | -30 to 30 | The same as the tail base. |
| tail_tip | -35 to 35 | A little more: the tip is light and flicks. |
| front_leg | -25 to 25 | A step or a paw. Past 25 the edge of the pad at the hip or the shoulder shows [unverified]. |
| hind_leg | -25 to 25 | The same as the front leg. |
| mouth | 0 to 0 | The dark inside of the mouth. It turns with the jaw and must not turn alone. |

The scene's keys stay inside these limits (the largest are jaw -22 and
head 7).

The kurd-man (`assets/kurd-man/kurd-man.rig.json`), 2026-12-09. `bent cut limits` set these from the joint names (B-021).

| Joint | Limit | Why |
|---|---|---|
| larm | -25 to 25 | A step or a reach. Past 25 the pad at the joint can show. |
| rfoot | -25 to 25 | A step or a reach. Past 25 the pad at the joint can show. |
| leyebrow | -20 to 20 | No rule for this name: a small range to start. |

## Mikey's changes

The app and `bent puppet` add one row each time a save writes a changed
limit: new edges (a drag of a yellow line, or N) or a new lock (L). An
unlocked limit shows ", unlocked". The "before" value is the limit in the
rig before the save. The first change of
a joint shows Claude's value. The date is UTC.

| Date | Rig | Joint | Before | After |
|---|---|---|---|---|
| 2026-12-09 | kurd-man | larm | -25 to 25 | -392 to -304 |
| 2026-12-09 | kurd-man | leyebrow | -20 to 20 | -20 to 13 |
| 2026-12-09 | kurd-man | larm | -392 to -304 | -32 to 56 (Claude, B-024: the same lines, one turn nearer the rest turn) |
| 2026-12-10 | kurd-man | rfoot | -25 to 25 | -33 to 25 |
| 2026-12-10 | kurd-man | leyebrow | -20 to 13 | -20 to 17 |
