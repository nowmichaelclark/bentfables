---
name: fix
description: Use when Mikey starts a Fix session. Finds a bug, shows it, fixes the cause, and adds the check that finds the next one. Can run at any time, with a row number or with a bug in Mikey's words.
disable-model-invocation: true
model: claude-opus-5-5
effort: medium
argument-hint: "[B-NNN or a bug in one line]"
---

# Fix: find a bug, show it, fix it, keep it fixed

Read `.claude/skills/cycle/SKILL.md` first (the rules of every session).
The Fix session does the rows of the "Fix" table in `plan/QUEUE.md`, or the
bug that Mikey names in the arguments. If the queue has no Fix table yet,
add one under "Build" for the first Fix row. This is the Bent Fables copy
of the `fix` skill of Broken Friends and Ballad Falls.

A bug is a thing that is wrong, not a thing that feels wrong. For example,
the app crashes, a key does not save, or a part jumps off its pin. A joint
goes past its limit, or the same files make a different video. Feel and
taste go to `/tune`.

## Where bugs come from

- **Mikey.** He says what he saw in the app or a video, in one line. Do not
  ask him technical questions. Ask only which scene and about where.
- **The checks.** A red `tools/check.sh` or a red CI run on `main`.
- **Weak spots** in the commit messages, and the lines in `plan/inbox.md`
  that describe a fault.

## The tools

- **Numbers and text:** `cargo test`, the window tests (`plan/tech.md`,
  "Window tests (B-033)"), and `bent scene show` (`plan/claude-tools.md`).
- **Pictures:** a render with `--sheet` gives one small contact sheet.
  `tools/cut-compare.py` compares two cuts of one figure.
- **Mikey:** his words, and the scene that he saved.

**Each bug teaches a tool.** It is OK if Mikey finds a bug first. Fix the
bug, and also add the test or the check that finds this kind of bug the
next time. If a tool was wrong or weak, make it better and write it in
`tools/README.md`.

## Steps for each bug

1. **Find it.** Get the scene, the time and the part. Do not open Mikey's
   scene to change it. Copy it into a test scene.
2. **Show it.** Write a test that fails. Use a window test for a bug that
   Mikey sees in the app. Use a unit test for logic. For a visual bug, make a "before" contact sheet. If you cannot
   make the bug happen, do not change code on a guess. Keep the row, and
   say what is missing.
3. **Find the cause.** Fix the cause, not the place where it shows. Look
   for the same fault in the other scenes in `scenes/`.
4. **Keep it fixed.** Ask why no tool found it, and add that check. The
   test of step 2 now passes. Check that it fails without the fix, and say
   so in the commit.
5. **Show the fix.** For a visual bug, make an "after" contact sheet of
   the same frames. Send both to Mikey with `SendUserFile`.
6. Follow `/finish`. Make one commit for each bug: `Fix: <what was
   wrong>`.

## Order

1. Crashes, freezes, and a lost or broken scene file.
2. The same input makes a different video (CLAUDE.md, "Same input, same
   video").
3. Faults that Mikey named.
4. Other faults.

## Do not

- Do not skip, disable or loosen a test to get green.
- Do not tune values that Mikey did not name.
- If a fix changes `plan/format.md`, the game reads it later. Write the
  change there, and say so in the commit.
- If a bug needs a new design, add a row to the Build table.

## End

Follow "End" in `/cycle`. In the commit message, write the bugs fixed, the
bugs that you could not make happen, and the checks that you added. Add
one line "Bug check": the bugs that the tools found, the bugs that Mikey
found first, and the checks that you added.
