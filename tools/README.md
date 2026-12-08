# Tools

- `check.sh`: the checks of `/finish`. It runs `cargo fmt --check`,
  `cargo clippy -D warnings` and `cargo test`, compiles each `tools/*.py`,
  and runs `check-plan.py`. Run it with `bash tools/check.sh`.
- `check-plan.py`: checks that each row is in both `plan/QUEUE.md` and
  `plan/rows.md`, and that no row waits on a row that is gone.
- `cut-compare.py`: compares two cuts of one figure (the rig files byte for
  byte, mask.png and the parts pixel by pixel). Run it with the shared
  venv: `~/.cache/bentfables/venv/bin/python -I tools/cut-compare.py A B`.
- `bent-app.sh`: opens the app (B-016). It builds `bent` first if the
  sources changed (2 jobs). The desktop menu entry runs it.
- `install-desktop-entry.sh`: writes the desktop menu entry "Bent Fables"
  in `~/.local/share/applications/` (no sudo). It changes a file outside
  the repo. Run it from the main checkout.
