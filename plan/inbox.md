# Inbox

Ideas for later, one line each.

- Splashes of colour on one part (a mask), after the black and white look works.
- The Broken Friends cutscene player: a small Rust node that reads the same rig and scene files.
- Music that changes in the middle of a scene, the way the game music will change in a cave (Ballad Falls roadmap item 18; `dlrender --changes --moment beat|bar|phrase`).
- Vertical 9:16 renders for YouTube Shorts.
- Cutouts made from the game's own 3D models, drawn in black and white, so the cutscene characters match the game.
- A thin dark paper edge or a soft drop shadow under each cutout, if the parts look flat on the paper.
- A scene option for grain that "boils" (changes with each drawing), like old film.
- Compare the BiRefNet-lite masks at 512 px and 1024 px (`bent cut mask --size`) for look, peak RAM and workflow, on two or three pictures (Mikey's idea, 2026-12-07).
- A `props` step in `bent cut` that writes one rig for each part (B-006 wrote the leaf prop rigs with a short inline script).
- A lying skunk: cut a resting photo if one with a safe licence appears, or redraw the Prang skunk's legs folded by hand from its own pixels (no AI), so that the paws can move.
- A sourwood leaf for the Georgia lookbook: the Commons photos found in B-009 are CC BY-SA (ask Mikey), and Pexels had none.
- Make 30 drawn fps the default of `drawn_fps` in `plan/format.md` and `src/` if Mikey wants it for every video (D11 names only the skunk video).
- `bent`: load each picture once and share it between cast members with the same file. B-010 measured 2.9 GB for the skunk sheet with full-size Georgia leaves (one copy per member), so the pile uses small copies (`assets/leaves-*/pile/`).
- `bent cut`: write grey 0 under alpha 0, so that no hidden photo shows in a viewer that ignores alpha. B-010 cleared it by hand in the tulip leaf `t1.png` (the word "Tulpenbaum").
- Let `bent cut` find onnxruntime without the Python venv (the `ort` crate's own download, or a system package), so the venv can go one day.
- `bent puppet`: a key to remove the limit of a joint, and Z for limit changes (B-014 has neither).
- The app: a file dialog to open a scene outside `scenes/` (B-016 lists only `scenes/*.scene.json`).
- The app: a test that drives the real window (egui_kittest, a new crate set), so the mouse and key path is checked without Mikey.
- `bent cut parts`: keep `limit_unlocked` with the `limit` in `keep_limits` (B-017 saves the lock; `src/cut/` was B-015's during B-017).
- The app: put a new background into the open scene from the Background panel (B-018 only makes `assets/bg-<name>/`; B-019 adds cast members).
- The app: a way to use a CC BY-SA picture for a background after Mikey says yes (B-018 refuses it).
- The app: remove a puppet from the cast, with its keys (B-019 adds, moves, scales and stacks, but Z is the only way to take one out).
- The app: a click on an empty part of the stage picks the background in Cast mode, so a drag can move it. Maybe lock the background member.
- `bent cut`: make the fringe step better, because some white still shows on the skunk's fine hairs in v4 (D17). Measure it on a close-up first.
- The app's source form: fill in the author, the licence and the title from the page link (for example with the Wikimedia Commons API). Also find and download the largest version of the picture. Mikey asked for both on 2026-12-09.
- The app: draw the stage again at the zoom, so that a zoom past 2x is sharp. Now the zoom enlarges the picture of at most 960 pixels (B-024).
- The app: Puppet mode picks only figures with more than one part, so a one-part prop (a leaf) cannot get a move key in the app yet. Let W (the whole puppet) pick a prop too (B-025).
- `bent scene`: add `cast remove` and `cast turn`, and `key add` for several parts at one time (a whole pose in one command). Not needed by B-038 (D24).
- `bent scene show`: an option to show only one member or one part, for a scene with many keys.
- A key for the switch between Mikey's version and Claude's copy (B-039 has buttons only).
- The window test `move_to_a_bigger_copy_waits_for_a_saved_scene` (B-029) needs the kurd-man source picture in `~/.cache/bentfables/sources/`, so it fails on a computer without that cache, such as a cloud session or a CI runner (seen 2026-12-11).
