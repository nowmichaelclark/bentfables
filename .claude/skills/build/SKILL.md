---
name: build
description: Use when Mikey starts a Build session. With row numbers (/build B-001) it builds those rows. With none it builds the next ready row of the Build table.
disable-model-invocation: true
model: claude-opus-5-5
effort: medium
argument-hint: "[B-NNN ...]"
---

# Build: one row at a time

Read `.claude/skills/cycle/SKILL.md` first (the rules of every session). The
arguments of this command are the row numbers, if Mikey gave any. With no
arguments, take the first **ready** row of the Build table in
`plan/QUEUE.md`.

## For each row

1. Read the full text of the row in `plan/rows.md`, and the decisions that
   it names.
2. Write down the files that the row will change. If another session runs
   (the conductor's brief names it), do not touch its files.
3. Build the row. Keep it as small as the row allows. Follow the rules of
   `CLAUDE.md`, above all the licences, the pictures (D5, D6) and the RAM
   limit.
4. Test the "Done when" of the row yourself. Run a render or a model as a
   background command. Check the result with one small contact sheet.
5. If the row makes a video for Mikey, send it with `SendUserFile`.
6. Follow `/finish` for this row before you start the next one.

## End

Follow "End" in `/cycle`. Tell Mikey what he can see now, and the next
session.
