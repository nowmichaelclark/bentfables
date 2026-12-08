# The queue

Updated: 2026-12-08 (Mikey's notes on the skunk video; the lookbook, the
puppet mode and Rust tools, D10). Write this file again each time. One
line for each row. The full text of each row is in `rows.md`.

## Phase

**The skunk video, second pass.** Mikey watched it: "a good base to start
from". A `/tune` session answers his notes (B-007). The Georgia woods
(B-010, with the B-009 lookbook) and puppet mode (B-011) come next.

## Next session

- **Next session: `/cycle start`**: `/tune` for B-007 now (the lookbook,
  B-009, is done). Then B-011, B-010 and B-012 as the rows below allow.

## Waits on Mikey

Mikey watches each ready video and says how it feels. Then `/tune` runs.

| # | Row | Status |
|---|---|---|
| B-007 | Watch the tuned skunk video (v2, 30 fps) and say how it feels | **ready** |

## Build

| # | Row | Model, effort | Status |
|---|---|---|---|
| B-010 | The skunk in the Georgia woods: the new background and leaves in the scene | Sonnet 5.5, medium | **running** |
| B-012 | The cutting tool in Rust (D10) | Opus 5.5, medium | **running** |
| B-013 | Puppet mode, second pass: light the picked part, and pose-by-pose keyframes (D12) | Opus 5.5, medium | waiting on B-012 (`src/`) |
| B-014 | Joint limits: a range of motion for each joint, set by Claude, changed or unlocked by Mikey (D13) | Opus 5.5, medium | waiting on B-013 (`src/puppet.rs`) |
| B-002 | The music from the Ballad Falls core (later, D7) | Opus 5.5, medium | waiting on B-007 |
