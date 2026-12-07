# The queue

Updated: 2026-12-07 (4:3 4K at 30 fps, D9; the first video is the skunk,
D8). Write this file again each time. One line
for each row. The full text of each row is in `rows.md`.

## Phase

**Setup.** The first goal is the skunk video (B-006): 20 to 30 seconds, no
music (D7), gentle and somewhat natural (D8).

## Next session

- **Next session: `/build B-008`** (the checks), when B-003 is on `main`.
  B-006 (the skunk) starts when B-003 is done. The renderer (B-001) is
  done.

## Waits on Mikey

Mikey watches each ready video and says how it feels. Then `/tune` runs.

| # | Row | Status |
|---|---|---|
| B-007 | Watch the skunk video (15 and 30 drawn fps, 4:3 4K) and say how it feels | waiting on B-006 |

## Build

| # | Row | Model, effort | Status |
|---|---|---|---|
| B-003 | The cutting tool: a picture to parts and a rig file, with BiRefNet-lite on the processor | Sonnet 5.5, medium | **ready** |
| B-006 | The skunk video: find the pictures, cut, animate, render two versions | Opus 5.5, medium | waiting on B-003 |
| B-008 | The checks: `tools/check.sh` and `tools/check-plan.py` | Sonnet 5.5, low | **ready** |
| B-002 | The music from the Ballad Falls core (later, D7) | Opus 5.5, medium | waiting on B-006 |
