---
name: finish
description: Use at the end of every agenda row, before the final summary. Runs the checks, updates QUEUE.md and rows.md, makes the commit and pushes to main. Ends with Weak spots.
---

# Finish: the end of every agenda row

1. Run the checks. If `tools/check.sh` exists, run it. If not, run the
   checks that apply: `cargo fmt --check`, `cargo clippy -- -D warnings`
   and `cargo test` when `Cargo.toml` exists, and
   `python3 -m py_compile tools/*.py` when `tools/` has Python files. Fix
   the problems that they show. The first row that runs these checks by
   hand a second time makes `tools/check.sh`.
2. Update `plan/QUEUE.md` and `plan/rows.md`. Delete your row in both.
   Change the rows that your row unblocks to **ready**. Add new rows for
   follow-up work, each with a model and an effort.
3. Make one commit for each row: `Build: <what changed>`. The message has
   what the row did, **Weak spots** and the "Model check" line.
4. Push to `main`: `git pull --rebase origin main`, then `git push origin
   HEAD:main`. If a different session changed the same file, keep the rows
   of both sessions.
5. This repo has no CI yet. Say so in the summary, with the checks that you
   ran.
6. At the end of your summary, write **Weak spots**: the real problems that
   you found, or "none". Do not write a fixed number.

If a session does more than one row, do all of these steps at the end of
each row, before you start the next row.

Write the summary in plain words, about 80% of the way to Simplified
Technical English: short sentences, the active voice and simple words.
