# Bent Fables

Bent Fables makes short cutout animations for YouTube. The pictures are black
and white paper cutouts that turn on pins at the joints, in the spirit of
Terry Gilliam's animations for *Monty Python's Flying Circus*. The music comes
from the [Ballad Falls](https://github.com/nowmichaelclark/balladfalls) core,
so every sound is made by Mikey's own code.

Later, [Broken Friends](https://github.com/nowmichaelclark/brokenfriends) uses
the same files for its cutscenes.

## How a video is made

1. **Cut.** The pictures are real photos and engravings from Pexels,
   Unsplash, Wikimedia Commons and Openverse. No AI-generated pictures.
   `bent cut` (Rust) removes the background of each picture with
   BiRefNet-lite and saves the parts as PNG files. It runs once for each
   picture, on the laptop's processor.
2. **Write.** Mikey poses the puppets in the app. Claude edits the scene
   file with `bent scene`. The scene says which parts move and when.
3. **Render.** `bent` draws the frames, adds paper grain and writes a 4:3
   4K MP4 at 30 fps with ffmpeg. The default is 15 drawings a second. The
   skunk video uses 30. Later, it also makes the music with the Ballad
   Falls core. Until then, Mikey adds music when he uploads a video.
4. **Check.** Claude looks at a strip of still frames. Mikey watches the MP4
   and says how it feels.

The plan is in `plan/QUEUE.md`. The decisions are in `plan/decisions.md`.

## Render a scene

The renderer is a Rust tool, `bent`. It needs `ffmpeg`. The rig and scene
formats are in `plan/format.md`.

```bash
cargo build --release
./target/release/bent scenes/shapes.scene.json --out out/shapes.mp4 --sheet out/sheet.png
```

Without `--master`, it writes the draft (960 × 720). With `--master`, it
writes the 4:3 4K master (2880 × 2160, 30 fps). `--upload` writes the 4K
file with Mikey's export settings. A scene with `music` gets its sound in
the MP4. `--sheet` writes 12 frames in one small picture.

## The app

`bent` alone (or `bent app scenes/skunk.scene.json`) opens the app: open
a scene, play it, move its joints like a puppet, and save. The Help menu
lists the keys. To put "Bent Fables" in the desktop menu, run this one
time:

```bash
bash tools/install-desktop-entry.sh
```

## Licence

The code is under the MIT licence (`LICENSE`). Each picture, model and sound
from outside is listed in `THIRD-PARTY-NOTICES.md` with its licence.
