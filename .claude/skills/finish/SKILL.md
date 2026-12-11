---
name: finish
description: Use at the end of every agenda row, before the final summary. Runs the checks, updates QUEUE.md and rows.md, makes the commit and pushes to main. Ends with Weak spots.
---

# Finish: the end of every agenda row

1. Run `tools/check.sh`. It runs `cargo fmt --check`, `cargo clippy` and
   `cargo test` (the window tests too), compiles `tools/*.py`, and runs
   the plan check (`tools/check-plan.py`) and the doc sizes
   (`tools/check-docs.py`). Fix the problems that it shows. If a doc is
   over its limit, take the finished parts out. Do not raise the limit.
2. Update `plan/QUEUE.md` and `plan/rows.md`. Delete your row in both.
   Change the rows that your row unblocks to **ready**. Add new rows for
   follow-up work, each with a model and an effort.
3. Make one commit for each row: `Build: <what changed>`. The message has
   what the row did, **Weak spots** and the "Model check" line.
4. Push to `main`: `git pull --rebase origin main`, then `git push origin
   HEAD:main`. If a different session changed the same file, keep the rows
   of both sessions.
5. This repo has no CI, so `tools/check.sh` is the only check of a push.
   Say in the summary that it passed.
6. At the end of your summary, write **Weak spots**: the real problems that
   you found, or "none". Do not write a fixed number.

If a session does more than one row, do all of these steps at the end of
each row, before you start the next row.

Write the summary in the plain style (`/plain-style`).
