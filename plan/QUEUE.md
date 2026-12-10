# The queue

Updated: 2026-12-10 (B-030 done: a whole-puppet pose no longer snaps
back when a part is picked). Write this file again each time. One line for each
row. The full text of each row is in `rows.md`.

## Phase

**The app.** Bent Fables is a Rust app for cut-out animation, used by
Mikey and by Claude (D15). B-015 to B-021 are done. Mikey cut out the
kurd-man and tried it. His notes became B-024 to B-027, now done.

## Next session

- **Next: Mikey tries the app (B-028).** B-024 to B-027 and the fix B-030 are done. Tonight: `/cycle start` with B-032 first, then the timeline and Claude's tools (D24). B-002 waits on B-007.

## Waits on Mikey

Mikey watches each ready video and says how it feels. Then `/tune` runs.

| # | Row | Status |
|---|---|---|
| B-028 | Try the app: Scene > New, add the kurd-man, puppet him, save (B-024 to B-027) | **ready** |
| B-007 | Watch the skunk in the Georgia woods (v4, 30 fps, no white hair edge, B-015) and say how it feels | **ready** |

## Build

Run order (D24): B-032 first. Then the app chain one at a time: B-033,
B-034, B-035, B-036, B-031, B-037, B-039, B-029. B-038 runs beside the
app chain (its own files).

| # | Row | Model, effort | Status |
|---|---|---|---|
| B-032 | Split `src/puppet.rs` into smaller files | Opus 5.5, medium | **ready** |
| B-033 | A test that drives the real app window | Opus 5.5, medium | waiting on B-032 |
| B-038 | `bent scene`: commands for Claude to read and edit a scene | Opus 5.5, medium | waiting on B-032 |
| B-034 | The timeline: see every key (D20) | Opus 5.5, medium | waiting on B-033 |
| B-035 | The timeline: edit keys | Opus 5.5, medium | waiting on B-034 |
| B-036 | Auto-key on and off (D22) | Opus 5.5, medium | waiting on B-035 |
| B-031 | Whole-puppet and move keys while playing | Opus 5.5, medium | waiting on B-036 |
| B-037 | Pose the joints in the joint viewport (D23) | Opus 5.5, medium | waiting on B-031 |
| B-039 | Claude's copy and live reload (D21) | Opus 5.5, medium | waiting on B-037 and B-038 |
| B-029 | Move a cut-out to a bigger copy of the same picture | Opus 5.5, medium | waiting on B-039 |
| B-002 | The music from the Ballad Falls core (later, D7) | Opus 5.5, medium | waiting on B-007 |
