---
name: birdseye
description: Use when Mikey starts a Bird's-eye session, every week or after Mikey has watched or tried something that changes the plan. Looks at the whole project with Mikey, red-teams the plan, sorts the inbox, asks the taste questions and writes the agenda again.
disable-model-invocation: true
model: claude-opus-5-5
effort: high
---

# Birdseye: look at the whole project

Read `.claude/skills/cycle/SKILL.md` first (the rules of every session).
The Birdseye session plans with Mikey. It reads the plan files, the commits
and the wiki, not the code. It runs every week, or after Mikey has watched
a video or tried the app and his notes change the plan. This is the Bent
Fables copy of the `birdseye` skill of Broken Friends and Ballad Falls.

If it runs in a chat that cannot write to the repo, it gives each file
change as a full block. The next session in Claude Code applies the
blocks.

## Read first

`README.md`, `plan/decisions.md`, `plan/QUEUE.md`, `plan/rows.md`,
`plan/inbox.md`, `plan/assumed.md`, "Mikey's changes" in
`plan/limits-log.md`, and the commits since the last Birdseye session
(`git log --grep "Birdseye"`).

## Steps

1. Say where the project is. Name what Mikey has watched or tried. Name
   what is built but not yet tried, and the watch rows that wait on him.
2. Check the direction. Does the next run bring Bent Fables nearer to its
   decisions? These are the videos for YouTube (D3, D4, D8, D9) and an app
   for Mikey and Claude (D15). Do the files stay simple enough for the
   Broken Friends cutscenes (`plan/format.md`)? Name the work that Claude
   still does by hand where a tool would help.
3. **Red-team the plan.** Look for three things in the plan files and the
   lookbook.
   - Contradictions: two docs that say different things.
   - Gaps: a row that waits on work that no row does, or a decision with
     no row.
   - Shaky facts: a claim with no source, or an `[unverified]` mark that a
     row depends on. A licence claim with no source is always shaky.

   Write each one as a line in **Weak spots**, with the files and the
   lines. Do not edit the plan to hide a finding. Mikey decides what to do
   with it.
4. Sort `plan/inbox.md`. List what is built, what becomes a row, and what
   stays. Ask Mikey before you delete a line. If Mikey says no to a line,
   move it to `plan/decisions.md`, "Decided against", with his reason.
   - **Research ideas** are the lines that start with "Scout" or "Lab".
     You judge them, not Mikey. Pick the best one to three. For each, ask
     Mikey one plain question: what it makes better in the videos or the
     app, what it costs, and your recommendation. Mikey never designs the
     test. On yes, add a Research row "Lab: <idea>" with the test from the
     line (`QUEUE.md` and `rows.md`). A lab that won becomes a Build row
     the same way. On no, delete the line.
   - If there are no research ideas and the last scout is more than four
     weeks old, add a Research row "Scout: <the hardest area>".
5. Give Mikey the open taste questions (`plan/assumed.md`), with options
   and a recommendation. If his limit changes in `plan/limits-log.md` show
   a pattern (D13), propose the new first-limit rule as a taste question.
   Write decisions only after he agrees, with his name and the date.
6. Check the way of working. Read the "Model check" lines of the commits
   (`git log --grep "Model check"`). Change the model table in `/cycle`
   and the matching skill lines from them. Propose a change if a step does
   not work. Run `tools/workflow-cost.py`. If a number climbs two weeks in
   a row, add a Hygiene row for it.
7. Write `QUEUE.md` again: the phase, the next session, and the tables.
   Each session type with rows has a table. Each row has a model and an
   effort.
   Give the full text of each new row in `rows.md`. Run
   `python3 tools/check-plan.py`.

## How to talk with Mikey

- Give two or three options with their trade-offs, and say which one you
  recommend. On structural calls he often asks Claude to decide as an
  experienced animator and tool maker would.
- Do not ask Mikey technical questions. Ask about feel and taste. If data
  is missing, add a test or a tool as a new row.

## Rules

- Do not plan more than one run of rows in detail. Later work is one line.
- Keep the context small. After one big step, write the handoff and start
  a new session.

## End

Follow "End" in `/cycle`, then `/finish`. Make the commit message start
with `Birdseye:`, so the next Birdseye session finds it. End your reply
with **Weak spots**. The red-team findings of step 3 are the first lines
of it.
