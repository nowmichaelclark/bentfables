---
name: hygiene
description: Use when Mikey starts a Hygiene session. Cleans after a run of rows. Turns weak spots into rows, keeps docs, tests, tools, licenses and the plan files true and small, and fixes what the checks report. Adds no features.
disable-model-invocation: true
model: claude-sonnet-5-5
effort: medium
---

# Hygiene: tech debt and a clean repo

Read `.claude/skills/cycle/SKILL.md` first (the rules of every session).
The Hygiene session cleans after a run of rows. It does the rows of the
"Hygiene" table in `plan/QUEUE.md`, if there is one. It does not add
features and does not change how the app works or what a scene renders. It
keeps the files lean and never changes what a doc means. This is the Bent
Fables copy of the `hygiene` skill of Broken Friends and Ballad Falls.

## Start

Run `python3 tools/check-plan.py` and `python3 tools/check-docs.py`. Fix
what they report. A doc over its limit needs its finished parts taken out.
Do not raise the limit.

## What to look at

- **Weak spots.** Read the weak spots of the commits since the last
  Hygiene session (`git log --grep "Weak spots"`). Each one gets a row, a
  line in `plan/inbox.md`, or a fix.
- **Docs.** `README.md`, `plan/tech.md`, `plan/format.md` and
  `plan/claude-tools.md` tell what the app and `bent` do now. They agree
  with `plan/decisions.md`. `plan/format.md` stays simple, because Broken
  Friends reads the same files later.
- **`QUEUE.md` and `rows.md`.** `tools/check-plan.py` checks that they
  agree. Read the rows too. Is each row still true and in the correct
  table?
- **Open lists.** Remove the lines of `plan/inbox.md` and
  `plan/assumed.md` that a decision or a doc now answers. Say in the
  commit where each answer lives. An assumption that Mikey never answered
  stays, and goes to `/birdseye` as a taste question.
- **Licenses.** Each picture, model and font in the repo has its entry in
  `THIRD-PARTY-NOTICES.md` (D1, D5, D6). A missing entry is a Fix row.
  Never remove a picture yourself.
- **Unverified claims.** Count the `[unverified]` marks
  (`grep -rn "\[unverified" plan src tools`). If there are many, add a
  row for `/verify`.
- **Tests and CI.** Flaky tests, slow tests, and tests that skip
  themselves in CI because a source picture is only in
  `~/.cache/bentfables/`. A red CI run on `main` becomes a Fix row.
- **Code.** Dead code, copies of the same logic, and files over about 800
  lines (`plan/tech.md`, "The file map of the puppet engine").
- **Tools.** `tools/README.md` is true: each tool runs, and each limit is
  still real.
- **Skills.** Each skill in `.claude/skills/` is still true.
- **Permission prompts.** If a safe local command stopped a session,
  write it in the commit message for the next `/workflow` session. Do not
  change `.claude/settings.json` yourself (`CLAUDE.md`).
- **Disk.** Old `target/` folders and old worktrees (`git worktree list`,
  also the app's worktree folder in `.claude/`). Remove a worktree only if `git status` in it
  is clean and its commits are on `main` (`git merge-base --is-ancestor
  <commit> origin/main`). Then run `git worktree remove <path>` and `git
  branch -d <branch>`. Never force. Do not touch `~/.cache/bentfables/`.

## Rules

- A change must keep the same video for the same files and seeds. Run the
  tests, and compare a contact sheet before and after if a change touches
  the renderer.
- If a fix takes more than about one hour, make it a row with a model and
  an effort. Do not start it in the same session.
- Never delete or move a file until Mikey says yes. List the files and
  ask. Do not delete Mikey's files or his scenes at all.
- If something in a doc looks wrong in meaning, write it in **Weak
  spots**. Do not edit it.

## End

Follow "End" in `/cycle`, then `/finish`. Say in the commit message how
many weak spots became rows. The next step is usually a watch row for
Mikey, then `/tune`.
