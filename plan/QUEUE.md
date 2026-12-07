# The queue

Updated: 2026-12-07 (the first video is the skunk, D8; the skills tune,
verify and plain-style are in). Write this file again each time. One line
for each row. The full text of each row is in `rows.md`.

## Phase

**Setup.** The first goal is the skunk video (B-006): 20 to 30 seconds, no
music (D7), gentle and somewhat natural (D8).

## Next session

- **Next session: `/cycle start`**: Build B-001 (the renderer: `Cargo.toml`,
  `src/`, `scenes/`, `plan/format.md`) and Build B-003 (the cutting tool:
  `tools/cut.py`, `assets/`) at the same time. They share no files.

## Waits on Mikey

Mikey watches each ready video and says how it feels. Then `/tune` runs.

| # | Row | Status |
|---|---|---|
| B-007 | Watch the skunk video (12 and 24 drawn fps) and say how it feels | waiting on B-006 |

## Build

| # | Row | Model, effort | Status |
|---|---|---|---|
| B-001 | The renderer: rig and scene files to frames to an MP4, with a test scene of plain shapes | Opus 5.5, medium | **ready** |
| B-003 | The cutting tool: a picture to parts and a rig file, with BiRefNet-lite on the processor | Sonnet 5.5, medium | **ready** |
| B-006 | The skunk video: find the pictures, cut, animate, render two versions | Opus 5.5, medium | waiting on B-001, B-003 |
| B-008 | The checks: `tools/check.sh` and `tools/check-plan.py` | Sonnet 5.5, low | waiting on B-001 |
| B-002 | The music from the Ballad Falls core (later, D7) | Opus 5.5, medium | waiting on B-006 |
