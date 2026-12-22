# Tools

- `check.sh`: the checks of `/finish`. It runs `cargo fmt --check`,
  `cargo clippy -D warnings` and `cargo test`, compiles each `tools/*.py`,
  and runs `check-plan.py` and `check-docs.py`. Run it with `bash tools/check.sh`.
- `check-plan.py`: checks that each row is in both `plan/QUEUE.md` and
  `plan/rows.md`, that no row waits on a row that is gone, and that
  `QUEUE.md` has at most 60 lines and the shared headings (Phase, Next
  session, Waits on Mikey).
- `check-docs.py`: gives each doc and skill a size limit, and checks the
  skills' frontmatter and the paths that they name. A copy of the Broken
  Friends tool. `--list` shows every size.
- `workflow-cost.py`: one line for each week: the commits, the docs-only
  share, the words a session reads before it works and the queue size.
  A copy of the Broken Friends tool. `/workflow` in `~/dev` runs it.
- `cut-compare.py`: compares two cuts of one figure (the rig files byte for
  byte, mask.png and the parts pixel by pixel). Run it with the shared
  venv: `~/.cache/bentfables/venv/bin/python -I tools/cut-compare.py A B`.
- `bent-app.sh`: opens the app (B-016). It builds `bent` first if the
  sources changed (2 jobs). The desktop menu entry runs it.
- `install-desktop-entry.sh`: writes the desktop menu entry "Bent Fables"
  in `~/.local/share/applications/` (no sudo). It changes a file outside
  the repo. Run it from the main checkout.
- `wait-ci.sh`: waits for the CI runs of a pushed commit and says green or
  red. Run it in the background after a push (`/finish`). A copy of the
  Broken Friends tool.
- `puppets.py`: cuts ink drawings with no model (`add`), joints many puppets
  from one short text file (`joint`, `assets/puppets.spec.txt`), draws
  the grid to read the points from (`look`), and poses each puppet at its
  limits to find loose parts (`check`). Its doc comment has the format.
- `shots/`: the scripts that write the `scenes/shot-*` scenes. `shot.py` has a
  camera (pan, zoom, cut) and writes it into plain scene keys. To change a
  shot, edit its function and run `python3 a.py NAME` in that folder (or `b`,
  `c`, `d`). It needs Pillow. Do not edit these scene files by hand.
- `uses.py`: checks that each figure and background has a line in
  `assets/uses.txt`, which says how it can be used (for example `cut`,
  `perch`, or a road that goes `away`). Give it scene files, and it lists
  the places where a scene breaks those lines. `uses.py cut` lists one kind.
