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
  from one short text file (`joint`: now `bent cut joint`, B-052), draws
  the grid to read the points from (`look`), and poses each puppet at its
  limits to find loose parts (`check`). Its doc comment has the format.
- `shots/`: the scripts that write and judge the `scenes/shot-*` scenes. Read
  its `README.md`. Do not edit those scene files by hand.
  `shots/quiet.py` is the kit of the quiet scenes: fade, openings, light and
  fog. Its doc comment has the use and an example.
- `motion.py`: says for each second how much of the picture changes, for a scene
  or a video. Use it when something small must be found by the eye.
- `window-drive.py`: opens the real app window in the cloud (Xvfb), sends
  clicks, drags and keys, and takes pictures of it. Its doc comment has
  the setup.
- `eyelid.py`: gives a figure eyelids from its own fur, so that it can blink.
  It reads `assets/puppets.lids.txt`. Run it again after `bent cut parts`.
- `soft.py`: makes a soft strip of fog from a photo. Run it again after `bent cut parts`.
- `own_place.py`: hides a figure in its own photo, so that the photo can be its background.
- `under.py`: fills the place under a moving arm with the pixels beside it (`:near` for a wing). Run it again after `bent cut parts`.
- `credits.py`: prints the names that must stand under a video, for each CC BY picture in a scene (`python3 tools/credits.py quiet-deer`).
- `web_key.py`: keeps only the bright threads of the spider's web photo.
