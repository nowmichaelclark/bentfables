# Tech

The technical setup. Claude chose these. They are not Mikey's decisions, so a
session can change one with a good reason. Write the reason here.

The idea came from Mikey's Google Doc "Conversation with Gemini about
Cutscenes" (2026-12-07). Claude changed Gemini's plan for this laptop and
for YouTube first.

## The pipeline

| Step | Tool | Where it runs |
|---|---|---|
| Cut | Rust: `bent cut` (B-012, D10) runs BiRefNet-lite (D1) on onnxruntime through the `ort` crate. | Processor, once for each picture |
| Parts and pins | Claude looks at one small preview and writes the cut lines and the pins. Add SAM 2.1 Tiny (click prompts) only if this is too weak. | Processor |
| Write | A scene file (text), written by Claude | – |
| Render | Rust: `bent` draws with `tiny-skia` 0.11 on the processor, then `ffmpeg` makes the MP4 (B-001) | Processor, no window |
| Music | The Ballad Falls core (D2), see "Music" | Processor |
| Check | A contact sheet of frames for Claude; the MP4 for Mikey | – |

## The cut (B-003)

- **onnxruntime, not rembg.** rembg adds SciPy, scikit-image and OpenCV.
  The tool needs only onnxruntime, NumPy and Pillow (148 MB venv).
- **512 px model.** The published BiRefNet-lite ONNX file has a fixed
  1024 px input. onnxruntime needed 3.3 to 3.5 GB of RAM for it on the
  processor (measured 2026-12-07). Other session settings and the fp16
  file did not help (4.2 to 4.7 GB). On the GPU (4 GB), fp32 ran out of
  memory and fp16 gave NaN. So `tools/export_birefnet.py` exports the
  model again at 512 px (the default). The mask step then needs 1.21 GB
  and 8.5 s. `--size 1024` still uses the big file.
- **The export** runs once, in its own venv with PyTorch (1.1 GB). Its
  peak RAM was 1.56 GB. torchvision's `deform_conv2d` has no ONNX rule, so
  the script uses the same maths in plain PyTorch (`grid_sample` and
  `einsum`). It matches torchvision to 4e-05.
- **512 or 1024.** On the skunk, the two masks agree (IoU 0.93). The
  512 px mask keeps the pale tail tip that the 1024 px mask lost. The
  1024 px mask keeps a few more thin fur strands.
- **The figure's space is the source picture.** The root's `at` is its
  pin in picture pixels. A scene scales the figure to the stage.

## The cut in Rust (B-012)

`bent cut mask|parts|sheet <figure>` has the same steps and wrote the
same files as the Python tool `tools/cut.py`, now deleted (D14).
`tools/cut-compare.py` compares two cuts of a figure pixel by pixel.

- **Same pixels.** `src/cut/pil.rs` copies the C code of Pillow 13.0: the
  resize (fixed-point weights and the order of the two passes), the box
  and Gaussian blurs, the max filter and the polygon fill. `to_grey` uses
  NumPy's float types and its linear percentile. On 2026-12-08 the Rust
  `parts` step gave the same rig files (byte for byte) and the same part
  pixels as `cut.py` for the skunk and the maple, birch, scarlet oak,
  sweetgum and tulip poplar leaves.
- **Props.** `bent cut props <figure> --part leaf` writes one prop rig
  for each picture part, in `<figure>/props/`. It makes the same files as
  the B-006 script for all five leaf figures (checked 2026-12-15).
- **Grey 0 under alpha 0** (2026-12-13). `parts` writes grey 0 where
  the alpha is 0, so no hidden photo shows in a viewer that ignores alpha.
  So a new part file differs from `cut.py`'s there, and only there.
- **JPEG.** Pillow decodes JPEG with libjpeg-turbo. `zune-jpeg` (pure
  Rust) differed by up to 3 grey levels on 22% of the maple's pixels. The
  `mozjpeg` crate builds the libjpeg-turbo decoder from C (no SIMD, no
  cmake) and gives the same pixels as Pillow.
- **onnxruntime.** The `ort` crate (2.0.0-rc.15, `load-dynamic`) loads
  `libonnxruntime.so` at run time: by default the one in the Python venv
  (1.32.0), or the file in `ORT_DYLIB_PATH`. So nothing is downloaded,
  and both tools run the same model code with the same settings (4 threads,
  no memory arena, all graph optimisations).
- **Speed and RAM** (measured, skunk, 5792 × 4576 px): `parts` takes
  13.5 s with a peak of 206 MB. `mask` (512 px
  model) takes 9.6 s with a peak of 1.15 GB, and its mask.png is the same
  as `cut.py`'s. On the maple (2800 × 1869 px), `mask` took 11.0 s and
  1.08 GB, and the whole cut (mask, parts) gave the same files as `cut.py`.
- **preview.png and sheet.png** are only for Claude's eyes. Their labels
  use a small 5 × 7 pixel font, not DejaVu Sans, so these two files differ
  from `cut.py`'s.

## The app (B-016, D15)

`bent` alone, or `bent app [scene]`, opens the app window. The desktop
menu entry "Bent Fables" runs `tools/bent-app.sh`, which builds `bent`
when the sources changed and then opens the app.
`tools/install-desktop-entry.sh` writes the entry (no sudo).

- **egui with eframe 0.38**, glow (OpenGL) and X11 only. egui gives
  menus, buttons, dialogs and mouse input with little code. So the next
  app rows (limits, crop, brush, cast) stay small. It draws with the graphics card
  and needs no web browser. On Wayland it runs in XWayland, as the
  puppet window does. Not wgpu: more crates and a longer build for no
  gain here.
- **One puppet engine.** `puppet::Session` holds the scene, the keys,
  the limits and the picture. It takes plain input (`Act`, the held keys,
  the mouse height). `bent puppet` (minifb) and the app both drive it,
  so the keys and the files are the same in both.
- **The picture** is drawn by `tiny-skia` on the processor, as in the
  renderer, and shown as one texture. Its width follows the window, in
  steps of 160 px, from 480 to 960 px. At 960 × 720 the skunk scene draws
  31.8 pictures each second (`bent puppet --bench --width 960`). At
  640 × 480 it draws 73.6. The scenes play at 15.
- **One file for each part of the app** in `src/app/`. `mod.rs` has the
  window, the menu and the modes. `view.rs` shows the picture and reads
  the keys and the mouse. `scenes.rs` finds the scenes. `video.rs` makes a
  draft video with the same `bent` command that Claude runs. A new mode
  or panel is a new file and one `Mode` value.
- **The timeline** (B-034, D20) is `timeline.rs`, a bottom panel the full
  width of the window. It reads the keys of the session again only when
  `Session::keys_version` changes. A click on a key calls
  `Session::go_to_key`: it pauses at the key's drawing and picks its part
  and its channel. In the app, the picture has no key strip
  (`Session::set_strip(false)`). `bent puppet` keeps the strip. Each key
  in a lane has an AccessKit name, such as "larm of kurd-man, turn key
  at 7.43 s (pose)", so a window test can find it and click it.
- **Timeline edits** (B-035, D20) are in `key_edit.rs`. A mark of the
  timeline is one channel of one key (`KeyId`: who, part, channel, time
  in ms). An edit takes the picked channels out of their keys, as keys
  of one channel each, changes them, and puts them back. A channel that
  goes back joins a key with the same time, part, ease and label. A
  channel put at a time where the same channel already has a value
  replaces it. `Session::edit_keys` makes each edit one change for Z.
  Copy writes the keys as text on the clipboard, in the format
  `bentfables-keys 1` (`{"format": ..., "keys": [...]}`, the first key
  at 0 s). Paste reads that text, or else the keys of the last copy.
  The keys and the lanes of the timeline take no focus, so Space and
  Enter do not click them.

- **Auto-key** (B-036, D22) is `Session::auto_key`, on at first. On,
  `keep_pose` keys a waiting pose when the pick, the channel, the
  drawing or the play changes, and at a save. Off, `keep_pose` moves the
  pose into `Stage::free` instead. `Stage::free` holds one value for
  each (member, part, channel). The stage draws it under `Stage::live`,
  also while the scene plays. It is never in the keys. K keys the picked
  one and takes it out. `set_auto_key(true)` clears them all.
- **Takes of every channel** (B-031). With auto-key on, a drag while
  the scene plays records a take. Up and Down do too. The take is of the
  picked channel (turn, move or squash) of the picked part or of the
  whole puppet. The drag works as a pose drag does (`Session::dragged`).
  At the release, `apply_channel_take` puts the take in the keys. It
  replaces the keys of that channel in the time of the take. It thins
  the samples to keys with linear ease, within 0.5°, 1 px or 0.005 of a
  scale. The keys of a take of the whole puppet have no `part`, and
  their label is `<who>-1`. Cast mode records no keys.
- **Poses in the joint view** (B-037, D23). A left drag on the picture
  of the joint view gives the stage a mouse of its own
  (`JointView::steer`). That mouse moves as the drag does, scaled from
  the joint view to the stage picture (`Closeup::picture_per_px`). So
  the step treats it as a drag on the stage: the same limits, auto-key,
  takes and undo. A part that moves follows the mouse in the joint view.
  A turn needs more mouse there than on the stage, because the part is
  bigger. `Input::in_joint_view` keeps the press from grabbing a limit
  line of the stage. A click calls `Session::pick_in_closeup`: it finds
  the top part of the branch under the point
  (`Stage::branch_part_at`, where the picture is not clear) and picks
  it, as Tab does. The picture has the AccessKit name of
  `joint::JOINT_VIEW_LABEL`, so a window test can find it.
- **Claude's copy** (B-039, D21) is `claude.rs`. How Claude uses it is in
  `claude-tools.md`. Each frame, the app reads the time and the size of
  `<name>.claude.scene.json` (one `stat`, no watch crate). A change
  opens the copy as a second `Session`. The switch swaps the two
  sessions. `Session::carry_from` takes the time, the play, the pick and
  auto-key across. `Session::same_as_file` tells the app's own save from
  a change by Claude. An idle window looks again each 0.5 s
  (`request_repaint_after`). The tests are in `window_tests/claude.rs`.
- **Camera mode** (B-042) is `puppet/camera.rs`, `camera_panel.rs` and the
  frame in `view.rs`. The stage's view takes the camera back out, so the
  stage stands still and the frame moves. The timeline gets the camera
  keys as keys of "the camera" (`Session::timeline_keys`), so its edits
  work on them.

## Window tests (B-033)

A window test drives the real app, as Mikey does with the mouse and the
keys. It clicks menus and boxes, drags on the stage, presses keys, and
then reads the text that the window shows. Use one for each app row:
its "Done when" can then be tested without Mikey.

- **The tool: egui_kittest 0.38** (MIT OR Apache-2.0), a dev-dependency
  only, so it is not in `bent`. It has no default features: no GPU, no
  real window and no pictures of the window. egui runs the frames in
  memory. It gives the AccessKit tree, and the test finds each widget in
  it by its text. The
  `eframe` feature is not used: it pulls in about 70 more crates (D-Bus,
  Windows) for no gain.
- **Cost.** The B-030 test takes 2.2 s and at most 40 MB of RAM
  (debug build). `cargo test` runs it, so `tools/check.sh` does too.
- **How it reaches the app.** `App::new(root)` makes the app.
  `App::show(ui)` draws one frame of the whole window. eframe calls
  `show`. The test calls it too, at the same window size (1320 × 820).

How a later row adds a test:

1. Put it in `src/app/window_tests.rs`, or in a new file
   `src/app/window_tests/<topic>.rs` when that file passes about 800
   lines.
2. Make a scene with `TestScene::new("<name>", &scene_json)`. It writes
   `scenes/window-<name>-<pid>.scene.json` and deletes it when the test
   ends, also when it fails. Do not use Mikey's scenes: copy one into the
   JSON if the row needs it.
3. `window()` opens the app. `open(&mut h, &scene)` opens the scene with
   Scene > Open. The scene plays at first: press Space to pause it.
4. Do Mikey's steps with the helpers: `press(&mut h, egui::Key::Tab)`,
   `drag(&mut h, from, to)`, `stage_point(&h)` (a point on the stage),
   and `h.get_by_label("The whole puppet").click()` then `frames(&mut h)`.
   Use `frames`, not `h.run()`: a playing scene never stops repainting,
   so `run` fails.
5. Check what the window shows with `shown(&h, "text")`. It gives the
   first label that contains the text. If no label does, it fails and
   lists every label of the window. Check the saved file with
   `scene.saved()`.
6. Name the test after what Mikey sees, as
   `a_whole_turn_stays_when_tab_picks_a_part` does. Check that it fails
   when the fix is taken out, and say so in the commit.

A new panel needs text that the test can find: a label, a button or a
checkbox with a clear name. A painted picture (the stage, the joint
view) has no text, so a test drags on it at a point and reads the
status line.

## The file map of the puppet engine (B-032)

B-032 split `src/puppet.rs` (2,836 lines) by job. Keep each file below
about 800 lines. When a file gets bigger, split it in the same way.

| File in `src/puppet/` | Its job |
|---|---|
| `mod.rs` | The shared parts: the constants, `HELP`, `Opts`, `Act`, `Input`, `Step`, the `Session` struct with its fields, `Closeup` and `Dial`. It also has the imports that every file uses. |
| `session.rs` | `impl Session`: open a scene, the state for the app (time, channel, value, note), the pose and its undo, the close-up, and save. |
| `step.rs` | `Session::step`: move the scene on by one frame and act on the input (play, takes, keys, drags, undo). |
| `keys.rs` | Keys and takes: thin a take, write and remove the keys of one channel, and find the keys of a part. |
| `limits.rs` | `Limit`, the rig limits and `plan/limits-log.md`, `Edges` (the limit lines in the picture), and `impl Session` for the limit work. |
| `draw.rs` | The picture: the still layers, the highlight, the limit lines, the key strip, the time bar, and `Session::draw`. |
| `doc.rs` | `SceneDoc` (load and save the scene file) and the joints that can move. |
| `window.rs` | `bent puppet`: the minifb window, its keys, and `--bench`. |
| `camera.rs` | Camera mode (B-042): the frame, the marks, the depth. |
| `cast/mod.rs` | Cast work (B-019): add, move, scale, reorder and remove the puppets. `remove_member_json` is the one rule for a removal, for the app and `bent scene`. |
| `cast/tests.rs` | The tests of cast work. |
| `tests.rs` | The tests of the puppet engine. |

`src/app/cutout.rs` had 1,182 lines. It is now `src/app/cutout/`:

| File in `src/app/cutout/` | Its job |
|---|---|
| `mod.rs` | `Editor`: open a photo, the mask, the jobs (`bent cut` commands), save and poll. |
| `form.rs` | The side panel: the source, the brush and the parts. |
| `view.rs` | The view: the texture, the cut look, and the brush strokes. |
| `tests.rs` | The tests of the cut-out editor. |

`src/scene_cmd.rs` (`bent scene`, B-038) had 1,006 lines. It is now
`src/scene_cmd/`. `mod.rs` reads the command and holds the scene while
it changes (`Edit`). `keys.rs` and `cast.rs` have the commands that
change it. `show.rs` has `show` and `check`.

How the files see each other: each file starts with `use super::*;`. So
it sees the items and the imports of `mod.rs`. An item that another file
of the module uses is `pub(super)`. An item that the rest of the crate
uses is `pub`, and `mod.rs` names it in a `pub use` line. Because the
methods of `Session` are in several files, a new method goes in the file
of its job.

## Why this setup

- **No browser.** Remotion runs a browser to render. That is too heavy for
  8 GB of RAM next to Claude and other work.
- **No Godot for videos now.** Godot's Movie Maker needs a window and the
  graphics card. A processor renderer runs in the background, and Claude can
  check frames without Mikey's screen. Broken Friends gets a small player
  later that reads the same files.
- **No big pose models.** Gemini suggested Sapiens2 (5B) and SAM 3. They do
  not fit in this RAM. Also, pose models learn from photos and may fail on
  old engravings [unverified]. Cutout figures have only 3 to 6 parts.
- **Rust for the renderer**, like the other two projects, so it links
  the Ballad Falls core directly (B-002).
- **Rust for the cut too** (D10, B-012). The model runs in onnxruntime,
  which is C++. Only the one-time export of the model needs Python and
  PyTorch.

## Output (D9)

Mikey's export settings (2026-12-07), from an MLT editor [checked:
mltframework.github.io/mlt_web/plugins/ConsumerAvformat/, 2026-12-16]:

```text
ab=384k acodec=aac ar=48000 bf=2 channels=2 color_primaries=bt709
color_range=tv color_trc=bt709 colorspace=bt709 crf=15
display_aspect_den=3 display_aspect_num=4 f=mp4 frame_rate_den=1
frame_rate_num=30 g=15 movflags=+faststart pix_fmt=yuv420p preset=slow
progressive=1 real_time=-1 sample_aspect_den=1 sample_aspect_num=1
scale=2 threads=0 vcodec=libx264
```

What the renderer makes from them:

- **Size and rate.** 2880 × 2160 (4:3 with square pixels, 2160 lines),
  30 fps, progressive. YouTube shows 2160 lines as 4K [unverified for 4:3:
  YouTube's "Recommended upload encoding settings" (support.google.com/youtube/answer/1722171,
  read 2026-12-13) lists "2160p (4K)", but it names only 16:9, vertical and
  square. Next step: check the quality menu after the first 4:3 upload].
- **Upload (B-002).** `--upload`: H.264, `yuv420p`, BT.709 tags, TV
  range, `preset slow`, GOP 15, 2 B-frames, `+faststart`, CRF 15, AAC
  384 kb/s, 48 kHz, stereo. `--master`: CRF 10, for a file Mikey edits.
- **Draft.** 960 × 720, a fast preset, for checks and `/tune` rounds. The
  grain and the pads scale with the frame, so a draft looks like the
  master.
- **Colour.** Convert RGB to YUV with the BT.709 matrix, and tag it. For
  grey pixels the matrix makes no difference, but colour splashes later
  need it. ffmpeg uses BT.601 for RGB input unless told [checked:
  ffmpeg 6.1.1, 2026-12-16: red gave Y 81, or Y 62 with bt709].
- **RAM.** Measured on the 5 second test scene (B-001, ffmpeg 9.0.2):
  with all threads, x264 at 4K with `preset slow` peaked at 1.79 GB. With
  `-threads 4` it peaks at 1.38 GB and takes the same time (28 s). So
  `bent` uses 4 threads. The draft peaks at 0.22 GB. Run a 4K render
  alone, not beside a second session's build or model.
- **Tags.** In ffmpeg 9.0.2 the output options `-color_trc` and
  `-color_primaries` did not reach the file (ffprobe showed "unknown").
  The `setparams` filter writes them. `bent` uses it.
- **Same bytes.** `bent` gives ffmpeg `+bitexact`. Two renders of the test
  scene gave the same MP4 bytes, for the draft and for the master.
- **Pictures for 4K.** A part on the screen needs about as many pixels as
  it fills in the frame. Pick photos where the main subject is at least
  about 2000 px across. BiRefNet-lite works at about 1024 px [checked: the
  model card's own example resizes to 1024 × 1024, huggingface.co/ZhengPeng7/BiRefNet_lite,
  BiRefNet_lite (MIT), 2026-12-13]:
  scale its mask to the full photo, then cut a crisp paper edge.

## Music (B-002)

- **The core.** `dlcore` from git at one commit (CI has no
  `../balladfalls`), hosted as `dlrender` hosts it. The end fades 0.5 s.
- **The grid.** `b1` is 0.05 s (`player::START`), a beat is 4 steps, a
  bar `steps_per_bar` steps. Key times stay seconds in the file, so
  Broken Friends needs no beats. [checked: `12-10-26-test-music` at
  100 bpm, onsets 0.03 s after the grid, 2026-12-18.]

## The style in numbers (first guesses)

- 15 drawn frames per second by default: each drawing holds for two frames
  of the 30 fps video ("on twos", as Gilliam's 12 on twos at 24). Use only
  rates that divide 30: 30, 15 or 10. Other rates (12, 24) make uneven
  holds that judder. Each scene sets its own rate, because each video has
  its own feel (D8).
- Parts swap (an open jaw, a closed jaw) instead of morphing.
- Each part has a pad of about 10 px at each joint, so no gap shows when
  it turns.
- Paper grain on the whole frame.
- Turn a part only a little. A big turn shows the straight cut lines of
  the part below it. On the Prang skunk, a tail turn of 58° and leg turns
  of 30° to 40° showed hard edges and gaps (B-006, seen on a draft frame).
  Hide a joint behind a prop when a part must turn far.

## Cut out a puppet in the app (B-020)

Cut out > New puppet from a photo. Mikey picks a photo and fills in its
source and licence, with the same checks as a background. The app runs
`bent cut new` and `bent cut mask`, the commands that Claude runs.
Cut out > Fix the edge of a figure opens a figure that has a cut.json.

- **The view** shows a small copy of the photo (2048 px on the long
  side at most), with the background in red. The second view shows the
  cut-out on a dark ground, with the smoothed edge and the fringe step
  at the view's scale. So a white rim shows before the parts are cut.
- **The brush.** The left button adds, the right button takes away, the
  wheel zooms, the middle button moves the view, `[` and `]` size the
  brush, Z undoes a stroke. Save writes `brush.json` and runs
  `bent cut preview`.
- **Strokes, not pixels.** The strokes are kept apart from `mask.png`
  (`plan/format.md`). So a new model run keeps them, Claude can read
  them, and the same files make the same parts. The brush only says
  which pixels are figure (D6).
- **The fringe step** uses the mask with the strokes. A gap that the
  brush takes away counts as background, so the step finds the paper
  colour there too.

## Cut out a puppet in the app, part 2: the parts (B-021)

The cut-out editor has two steps: "1. The edge" (B-020) and "2. The
parts". The parts step edits the `parts` list of `cut.json`
(`src/app/parts.rs`).

- **A new figure** starts with one part, `body`, that is "the rest of
  the figure". So Mikey draws only the parts that move.
- **The outline tool (O).** The left button adds a point or drags a
  point. A press on a line puts a new point in that line. The right
  button deletes a point. Each part has its own colour.
- **The pin tool (P).** The left button puts the pin of the joint.
- **The panel** lists the parts front to back, with each limit. It sets
  the name, the parent and "the rest of the figure", and moves a part
  to the front or the back (it changes `z` with the next part). Tab
  picks the next part, Z undoes. A rename changes the children's
  parent too.
- **Cut the parts** saves the strokes and `cut.json`, then runs
  `bent cut parts` and `bent cut limits`. It waits until the list has
  no problem (a name, a parent, a pin, 3 points).
- **The first limits (D16)** come from `bent cut limits`: rules from
  Claude's skunk limits, by the joint's name (`src/cut/limits.rs`). A
  limit that is there stays, so Mikey's changes stay. On the skunk
  with no limits, the rules gave all ten limits back as they were.
- **Add the puppet to the scene** closes the editor and adds the rig to
  the open scene, as Cast > Add a puppet does.
- The app does not edit a paper `shape` or `trim`: they stay as they
  are in `cut.json`.

## Move a cut-out to a bigger copy (B-029)

The cut-out editor has "Move to a bigger copy ..." next to the size of
the photo. Mikey picks a bigger copy of the same photo. The app runs
`bent cut bigger <figure> --picture FILE` (`src/cut/bigger.rs`).

- **It checks the picture.** The new copy must be bigger, with the same
  shape (1% at most between the x and y steps). Made small, it must
  match the old copy (a mean difference of 12 of 255 at most). The
  kurd-man's Commons original gave 1.1.
- **It scales, it does not find again.** `mask.png` scales (bicubic),
  so the model does not run again and Mikey's strokes still fix the same
  mask. The strokes, the outlines, the pins, the paper shapes and the
  trims scale too, to whole pixels. Then `parts` cuts again. The limits
  stay. A picked patch grey is picked again from the new copy.
- **The scenes look the same.** Each scene in `scenes/` that uses the
  figure gets its scale divided by the step, and each part `move` key
  multiplied by it (moves are in the parent's picture pixels). Turns do
  not change. The button is off while a scene has changes that are not
  saved. After the move, the app opens the scene again.
- **A scene outside `scenes/`**, or one made later from an old copy:
  `bent cut fit <figure> <scene> --was 500x819`.
- It writes the new source in `cut.json` and the new size in the
  figure's row of `THIRD-PARTY-NOTICES.md`. The licence stays: it must be
  the same picture.

## Fill in from Commons (Mikey, 2026-12-09)

The source forms of Cut out and Background have "Fill in from Commons".
Mikey pastes the link of a Wikimedia Commons file into Page. The app runs
`bent commons <link>` (`src/commons.rs`, `claude-tools.md`).

- **One API call** (`action=query`, `prop=imageinfo|categories`) gives
  the page, the author (`Artist`), the title (`ObjectName`), the license
  (`License`, then `LicenseShortName`) and the original file. The
  original is the largest copy. The field names come from the API docs,
  not from a live call: the cloud session cannot reach Commons
  [unverified].
- **The license rules stay.** CC BY-SA and licenses not in the list fill
  in no license. NC and ND download nothing. A file in an AI-generated
  category is refused (D6). The "not AI-made" box stays Mikey's.
- **The download** goes to `~/.cache/bentfables/sources/` (JPEG and PNG
  only, 200 MB at most). The form opens it in place of the picked photo.
- **curl, not a Rust HTTP crate**: no TLS crate to build on the laptop.

## Cut-outs: the fringe step (B-015)

The lesson of the skunk's hair, for every cut-out:

- The model's mask is soft and blurred at fine hair and fur. The hard
  paper cut keeps the photo's background between the hairs. After the
  black and white stretch, a light background turns near white. It shows
  as a white rim on a dark scene.
- `bent cut parts` takes it out by itself, for every figure
  (`src/cut/fringe.rs`). In a band at the edge, it finds the background
  colour from the pixels just outside the mask. A pixel near that colour
  becomes clear, a dark hair stays, and a colour off the paper-to-ink
  line (tan fur) stays solid. The colour of a half-clear pixel is unmixed
  from the background. This is a foreground colour estimate, not AI fill
  (D6).
- The band is 0.52% of the picture's long side (30 px on the 5792 px
  skunk), and the colour distance is 15. They were tuned on the skunk
  only [unverified for other photos]. Change them in cut.json
  `options.fringe` (`{"band": PX, "chroma": N}`, or `false`).
- It works best on a plain, light background (an old print, a studio
  photo). On a busy photo background, check a close-up of the edge on a
  dark and a light ground.
