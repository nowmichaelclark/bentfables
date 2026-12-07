# Start mode: keep up to two sessions running

Mikey starts it with `/cycle start`, or `/cycle start <rows>` (for example
`/cycle start B-001 B-003`). He can also say "continue the queue" or "keep
going". This is a smaller copy of Broken Friends' `cycle/start.md`.

**This session is the conductor.** It starts the other sessions as fresh
sessions, sends each one "go" when its turn comes, watches them, checks
their results and reports. It does no row itself. It works only in the
Claude desktop app, which can start sessions. If you cannot start a
session, say so, and give Mikey the commands to type.

**Start sessions only on Mikey's own turn.** The app refuses to start a
session on a turn that a background command or a session's note began.
So start every session of the run on Mikey's turn. The later ones wait for
your "go" (step 4).

## The rules

- **Two sessions at once, at most.** The laptop has 7.6 GB of RAM, and
  each session, build and model uses some of it.
- **No shared files.** Before you start two sessions, write down the files
  that each one will change. If they share one, start only the first.
  `plan/QUEUE.md` and `plan/rows.md` are shared: each session changes only
  its own rows.
- **Keep going until Mikey stops it.** When a session ends, send "go" to the
  next safe one yourself.

## Steps

1. Run `git fetch origin`. If this branch is behind `origin/main`, run
   `git pull --rebase origin main`. Read "Next session" and the tables in
   `plan/QUEUE.md`.
2. Pick the run. If Mikey named rows, use them, if the rules allow it. If
   not, take the rows that "Next session" names, then the next ready rows
   in order: they wait.
3. Show Mikey a short table: each session, its rows, its model and effort,
   "now" or the session that it waits for, and the files of each. Say that
   each session uses usage. Then start them. Do not wait for an answer,
   because Mikey asked for the start.
4. Start every session of the run now, each as a fresh session in its own
   worktree, with the model and the effort of the row. Give it this brief,
   filled in:
   "You are the build session for <rows>. Read
   `.claude/skills/build/SKILL.md` and follow it. Other sessions run at the
   same time: <rows and their files>. Do not change their files. Change
   only your own rows in `plan/QUEUE.md` and `plan/rows.md`. If you need
   Mikey, ask him in your own session."
   A session that waits gets the same brief, after this first line:
   "WAIT FIRST: reply 'Waiting for the conductor's go.' and end your turn.
   On 'go', run `git fetch origin && git rebase origin/main`, then begin."
   **If a start fails with "Workspace requires trust approval"**, do not
   try again. Tell Mikey at once: in that session, press "Try again", then
   "Trust workspace". Only he can do it. Start the other sessions.
5. Wait, and make sure that you wake again. A note from a session means
   only that its turn ended, not that the session is done.
   - While any session runs, keep `sleep 900` running as a background
     command. Then you wake at least every 15 minutes.
   - On each wake, look for activity in each session's worktree: a new
     commit (`git -C <worktree> log -1 --format=%cr`) or a changed file
     (`find <worktree> -mmin -15 -not -path '*/.git/*' -not -path '*/target/*' | head -1`).
     If a session shows none for about 15 minutes, tell Mikey at once that
     it probably waits on a permission prompt, and link the session. A
     session that waits for your "go" is not quiet.
   - When a session ends, check its result yourself: its commit on `main`
     (`git log origin/main -3`) and the files that the row promised. A
     session's own summary is not proof. Tell Mikey in one or two lines. If
     a video is ready, send it to him (`SendUserFile`).
6. Keep going. When a session ends and its result is good, send "go" to the
   next waiting session. Tell Mikey in one line. When no session waits and
   the queue has ready rows, you cannot start one from this turn. Tell
   Mikey in one line to say "keep going". On his turn, do steps 2 to 4
   again. Stop when a result does not check out (tell Mikey), or when no
   row is ready.
7. When all the sessions end, give the summary: each session, its commit,
   what is left, and **Weak spots**. Remove the worktrees that are clean
   and merged into `main` (`git worktree remove`, never with force). Offer
   to archive the finished sessions.
