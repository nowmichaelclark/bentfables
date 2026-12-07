# Bent Fables

Bent Fables makes short cutout animations for YouTube. The pictures are black
and white paper cutouts that turn on pins at the joints, in the spirit of
Terry Gilliam's animations for *Monty Python's Flying Circus*. The music comes
from the [Ballad Falls](https://github.com/nowmichaelclark/balladfalls) core,
so every sound is made by Mikey's own code.

Later, [Broken Friends](https://github.com/nowmichaelclark/brokenfriends) uses
the same files for its cutscenes.

## How a video is made (planned)

1. **Cut.** The pictures are real photos and engravings from Pexels,
   Unsplash, Wikimedia Commons and Openverse. No AI-generated pictures.
   A Python tool removes the background of each picture with
   BiRefNet and saves the parts as PNG files. It runs once for each picture,
   on the laptop's processor.
2. **Write.** Claude writes a short scene file: which parts move, on which
   beats, what swaps in, and the mood of the music.
3. **Render.** A Rust tool draws the frames (usually 15 drawings a second),
   adds paper grain and writes a 4:3 4K MP4 at 30 fps with ffmpeg. Later, it also makes the
   music with the Ballad Falls core. Until then, Mikey adds music when he
   uploads a video.
4. **Check.** Claude looks at a strip of still frames. Mikey watches the MP4
   and says how it feels.

The plan is in `plan/QUEUE.md`. The decisions are in `plan/decisions.md`.

## Licence

The code is under the MIT licence (`LICENSE`). Each picture, model and sound
from outside is listed in `THIRD-PARTY-NOTICES.md` with its licence.
