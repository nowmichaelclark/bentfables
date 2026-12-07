# Tools

- `check.sh`: the checks of `/finish`. It runs `cargo fmt --check`,
  `cargo clippy -D warnings` and `cargo test`, compiles each `tools/*.py`,
  and runs `check-plan.py`. Run it with `bash tools/check.sh`.
- `check-plan.py`: checks that each row is in both `plan/QUEUE.md` and
  `plan/rows.md`, and that no row waits on a row that is gone.
