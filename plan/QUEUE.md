# The queue

Updated: 2026-12-07 (the repo is new). Write this file again each time. One
line for each row. The full text of each row is in `rows.md`.

## Phase

**Setup.** The first goal is one test video of 20 to 30 seconds: one cutout
figure, one prop and one Ballad Falls loop, rendered to an MP4.

## Next session

- **Next session: Build B-001** (the renderer). B-003 (the cutting tool) can
  run at the same time, because it touches other files.

## Waits on Mikey

| # | Row | Status |
|---|---|---|
| B-004 | The first video: what it is about, and where the pictures come from (old public-domain engravings, Mikey's own pictures, or the game's 3D models in black and white) | **ready** |
| B-005 | The feel: frantic, like Gilliam, or slower and wistful, like a paper dream? | **ready** |

## Build

| # | Row | Status |
|---|---|---|
| B-001 | The renderer: rig and scene files to frames to an MP4, with a test scene of plain shapes | **ready** |
| B-002 | The music: link the Ballad Falls core; a scene names a seed and a request; keyframes in beats | waiting on B-001 |
| B-003 | The cutting tool: a picture to parts and a rig file, with BiRefNet-lite on the processor | **ready** |
| B-006 | The first test video | waiting on B-002, B-003, B-004, B-005 |
