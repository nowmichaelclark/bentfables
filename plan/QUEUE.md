# The queue

Updated: 2026-12-07 (the cycle skills are in; D5 to D7). Write this file
again each time. One line for each row. The full text of each row is in
`rows.md`.

## Phase

**Setup.** The first goal is one test video of 20 to 30 seconds with no
music (D7): one cutout figure and one prop, rendered to an MP4.

## Next session

- **Next session: `/cycle start`**: Build B-001 (the renderer: `Cargo.toml`,
  `src/`, `scenes/`, `plan/format.md`) and Build B-003 (the cutting tool:
  `tools/cut.py`, `assets/`) at the same time. They share no files.

## Waits on Mikey

| # | Row | Status |
|---|---|---|
| B-004 | The first video: what it is about, and if he has pictures of his own | **ready** |
| B-005 | The feel: frantic, like Gilliam, or slower and wistful, like a paper dream? | **ready** |

## Build

| # | Row | Model, effort | Status |
|---|---|---|---|
| B-001 | The renderer: rig and scene files to frames to an MP4, with a test scene of plain shapes | Opus 5.5, medium | **ready** |
| B-003 | The cutting tool: a picture to parts and a rig file, with BiRefNet-lite on the processor | Sonnet 5.5, medium | **ready** |
| B-006 | The first test video, with no music | Opus 5.5, medium | waiting on B-001, B-003, B-004, B-005 |
| B-002 | The music from the Ballad Falls core (later, D7) | Opus 5.5, medium | waiting on B-006 |
