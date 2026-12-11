---
name: cycle
description: Use at the start of a session, or when Mikey asks what is next. Picks the next session from plan/QUEUE.md and holds the rules of every session and the model table. With start, or when Mikey says "continue the queue" or "keep going", keeps up to two safe sessions running as fresh sessions until Mikey stops it.
argument-hint: "[start [rows]]"
---

# The cycle and the rules of every session

A session is one Claude Code session on Mikey's laptop (`~/dev/bentfables`).
One session runs at a time, or two when `/cycle start` starts them. This
skill is a smaller copy of the `cycle` skill of Broken Friends. Keep the
same names and shape when it grows.

## Pick the next session

1. Run `git fetch origin`. If this branch is behind `origin/main`, run
   `git pull --rebase origin main`. Read "Next session" in `plan/QUEUE.md`.
2. Tell Mikey in a few lines what is done and which session is next.
3. Tell Mikey what to type, for example `/build B-001`. You cannot start
   it yourself.

## Start mode

If Mikey types `/cycle start` (or `/cycle start <rows>`), or says "continue
the queue" or "keep going", follow `.claude/skills/cycle/start.md`.

## The types

| Type | Job | Model, effort | QUEUE.md table |
|---|---|---|---|
| `/build` | Builds rows of the Build table | Opus 5.5, medium, or the model of the row | Build |
| `/tune` | Turns Mikey's notes on a video into new values | Sonnet 5.5, medium | Waits on Mikey (watch rows) |
| `/fix` | Finds, shows and fixes bugs | Opus 5.5, medium | Fix |
| `/hygiene` | Docs, tests, licences, weak spots, a clean repo | Sonnet 5.5, medium | Hygiene |
| `/research` | Wiki articles, research before a row, lab and scout | Sonnet 5.5, medium | Research |
| `/birdseye` | Sorts, checks the direction, red-teams, plans | Opus 5.5, high | Bird's-eye |

A table that has no rows is not in `QUEUE.md`. The first row of a type
adds its table. `/verify` checks `[unverified]` claims, and it needs web
access. `/plain-style` has the writing rules and a scanner. The types keep
the names of the Broken Friends and Ballad Falls skills. This repo has no
`/speed` (it renders offline, with no frame budget) and no `/paint` (the
app has no design docs).

## Watch rows

Each video for Mikey has a watch row in "Waits on Mikey". When the video is
sent, the row is **ready**. Mikey watches the ready videos and says how each
one feels. Then a `/tune` session runs. A watch row is like a play row in
Broken Friends, but this repo has no play gate.

## Rules of every session

**Start.**

1. Read `CLAUDE.md`, `plan/QUEUE.md`, `plan/decisions.md`, `plan/tech.md`
   and the skill of your type.
2. Read the newest commits (`git log -10`). Each session puts its summary
   and its weak spots in the commit message.

**The agenda.**

- `QUEUE.md` has one short line for each row. `plan/rows.md` has the full
  text. Keep `QUEUE.md` below 60 lines. Delete a row from both files when
  it is done.
- A session does its own rows. If it finds other work, it adds a row (the
  next free number) to the right table, with a model and an effort.
- A design question with no answer: build the simplest version, write it
  in `plan/assumed.md`, and ask Mikey as a taste question.

**Pictures and videos.**

- Do not load full pictures or a video into your context. Make one small
  contact sheet (at most about 1280 px wide) and look at that.
- When a video is ready for Mikey, send it to him with `SendUserFile` and
  give its path. He watches it and says how it feels.
- Follow the picture rules of `CLAUDE.md` (D5, D6) for each new picture.

**The laptop.** It has 7.6 GB of RAM. Run long builds and renders as
background commands. Say the size of a download before it starts. Put big
shared things outside the repo, so that each worktree does not download
them again: the Python environment in `~/.cache/bentfables/venv`, and the
models in their tool's own cache.

**Docs stay small.** `tools/check-docs.py` gives each doc a size limit. If a
doc is over its limit, take out the finished parts. Do not raise the limit.

**Tools and skills.** `tools/README.md` lists the tools. Look there first. Make a tool when you do a
check the second time, and a skill when you follow a procedure the second
time. A skill that the other projects need too is a `/workflow` session in
`~/dev`.

**Ask Mikey** only about feel and taste. Ask him before you delete or move a
file.

**Permissions.** Do not change the permission settings. If many prompts
slow the work, tell Mikey which commands repeat.

**Wait in a safe way.** Start a long run as a background command. You wake
when it ends. Never wait in a loop on `pgrep -f <pattern>`: the loop's own
command line holds the pattern, so the wait never ends. Give every wait
loop a time limit.

**End.** Write "Next session" in `QUEUE.md` again: the next session and its
rows, in a line or two. Put the rest in the commit message: what the
session did, **Weak spots**, and one line "Model check" (was the model and
effort enough, too weak, or more than the work needed). Then follow
`/finish`.
