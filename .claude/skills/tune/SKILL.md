---
name: tune
description: Use when Mikey starts a Tune session after he has watched a video. Turns his notes on feel into changes of the scene files and defaults, renders again, and sends him the new video.
disable-model-invocation: true
model: claude-sonnet-5-5
effort: medium
---

# Tune: from Mikey's eyes to scene values

Read `.claude/skills/cycle/SKILL.md` first (the rules of every session).
Mikey does not tune numbers himself. He watches a video and says what he
feels, for example "the breathing is too fast" or "the paw moves like a
robot". This session turns his words into values. It is the Bent Fables
copy of the `tune` skill of Broken Friends and Ballad Falls.

## Read first

Read Mikey's notes: his message, or the watch row in `plan/QUEUE.md` and
`plan/rows.md`. Read the scene file of the video, and `plan/format.md`.

## Steps

1. Write each note as one change. Name the video, the time in it, the part,
   what Mikey felt, and the value that causes it.
2. Change the value in the smallest step that answers the note. If a note
   is about every video (for example the grain or the frame rate), change
   the default, and say so.
3. Render again. Look at a small contact sheet of the changed part.
4. Send Mikey the new video (`SendUserFile`). Say what moved and by how
   much, and what to watch again.
5. If a note is a bug, add a row to the Build table.
6. If a note asks for a new thing, write it in `plan/inbox.md`.

## Do not

- Do not change what Mikey did not name.
- If a note can be read two ways, ask him a taste question.

## End

Follow "End" in `/cycle`, then `/finish`. Mark the watch row **ready**
again with the new video, or delete it when Mikey is happy.
