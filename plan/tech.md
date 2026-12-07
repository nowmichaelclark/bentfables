# Tech

The technical setup. Claude chose these. They are not Mikey's decisions, so a
session can change one with a good reason. Write the reason here.

The idea came from Mikey's Google Doc "Conversation with Gemini about
Cutscenes" (2026-12-07). Claude changed Gemini's plan for this laptop and
for YouTube first.

## The pipeline

| Step | Tool | Where it runs |
|---|---|---|
| Cut | Python, BiRefNet-lite (D1) through rembg or onnxruntime [unverified] | Processor, once for each picture |
| Parts and pins | Claude looks at one small preview and writes the cut lines and the pins. Add SAM 2.1 Tiny (click prompts) only if this is too weak. | Processor |
| Write | A scene file (text), written by Claude | – |
| Render | Rust: a 2D drawing crate on the processor (for example `tiny-skia` [unverified]), then `ffmpeg` (installed) for the MP4 | Processor, no window |
| Music (later, D7) | The Ballad Falls core as a Rust crate (`../balladfalls/core`), from a seed and a request (D2). Its `dlrender` example shows how to host it. | Processor |
| Check | A contact sheet of frames for Claude; the MP4 for Mikey | – |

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
- **Rust for the renderer**, like the other two projects. The renderer can
  then link the Ballad Falls core directly, and keyframes can be in beats.
- **Python only for the cut**, because BiRefNet is a Python model.

## The style in numbers (first guesses)

- 12 drawn frames per second by default, held in a 24 or 30 fps video.
  Each scene can set its own rate, because each video has its own feel
  (D8). A gentle video may need more.
- Parts swap (an open jaw, a closed jaw) instead of morphing.
- Each part has a pad of about 10 px at each joint, so no gap shows when
  it turns.
- Paper grain on the whole frame.
