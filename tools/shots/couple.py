"""An old couple by a window, with the sun and without it, for scenes/quiet-couple (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/couple.py

It reads `couple.jpg` in ~/.cache/bentfables/sources ("When the Day's Work is
Done", 1877, by Henry Peach Robinson, Art Institute of Chicago 50721, CC0,
3000 x 2174 px). It writes, all with the pin of [0, 0] of the room:

- `couple-room`: the photo, 2880 x 2160.
- `couple-cloud-1` to `-4`: the same photo as it looks when a cloud hides the
  sun: the lit places lose most of their light, the dark places stay. Four
  soft pieces, from the window to the far side of the room. All together they
  cover the whole view.
- `couple-sun`: the lit places alone, as a white sheet, strongest on the way
  from the window to the table.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
W, H = 2880, 2160
X0, Y0, U = 98, 50, 2880 / 1233  # the places below are in a view of the photo, 1400 wide
WINDOW = [(206, 196), (262, 200), (262, 408), (226, 414)]
LIGHT = [(250, 200), (330, 220), (660, 330), (840, 520), (840, 680), (470, 700), (380, 520), (250, 400)]


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([((x - X0) * U, (y - Y0) * U) for x, y in points], fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def layer(name, picture, alpha, step):
    la = Image.merge("LA", (grey(picture // step * step), grey(alpha * 255)))
    seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
    box = seen.getbbox()
    write(name, Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box), [-box[0], -box[1]])


def main():
    img = Image.open(SRC / "couple.jpg").convert("L")
    k = img.width / 1400
    img = img.resize((W, H), Image.Resampling.LANCZOS, box=(X0 * k, Y0 * k, (X0 + 1233) * k, (Y0 + 924.75) * k))
    raw = np.asarray(img, float)
    lo, hi = np.percentile(raw, (0.5, 99.7))
    raw = np.clip((raw - lo) / (hi - lo), 0, 1.04)
    # The grain of the print is strong. In the dark, only the soft tone.
    fine = raw * 0.35 + blur(raw, 1) * 0.65
    dark = 1 - ramp((blur(raw, 6) - 0.06) / 0.16)
    fine = fine * (1 - dark) + blur(raw, 4) * dark
    # Its light places are hard: they come down a little and keep their threads.
    fine = np.clip(fine, 0, 1.04) ** 0.8
    fine = fine - 0.16 * ramp((fine - 0.55) / 0.45) * blur(fine, 10) + 0.25 * (fine - blur(fine, 5))
    room = np.clip(fine, 0, 1) * 216 + 11
    write("couple-room", grey(room // 4 * 4), [0, 0])

    # Without the sun: the light places come down much more than the dark ones, and all is softer.
    t = (room - 11) / 216
    wide = blur(t, 60)
    dull = 11 + 216 * (0.50 * t - 0.17 * t * wide)
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    glass = shape(WINDOW, 8)
    far = np.hypot(x - (300 - X0) * U, (y - (330 - Y0) * U) * 1.15) / U  # how far from the window
    dull = dull * (1 - glass) + (room * 0.74) * glass
    steps = [np.ones((H, W))] + [ramp((far - e) / 150 + 0.5) for e in (190, 400, 640)] + [np.zeros((H, W))]
    for i in range(4):
        # One over the other gives the whole: 1 - (1 - a)(1 - b) = 1 only where one is 1, so they overlap wide.
        alpha = np.clip(1.6 * np.minimum(steps[i], 1 - steps[i + 1]), 0, 1)
        layer(f"couple-cloud-{i + 1}", dull, alpha, 4)

    lit = ramp((blur(room, 2) - 70) / 120) * (0.25 + 0.75 * shape(LIGHT, 130))
    half = grey(lit * 0.3 * 255).resize((W // 2, H // 2)).point(lambda v: v // 4 * 4)
    box = half.getbbox()
    write("couple-sun", Image.merge("LA", (Image.new("L", half.size, 255), half)).crop(box), [-box[0], -box[1]])
    print("wrote couple-room, the cloud in four pieces, and the sun")


if __name__ == "__main__":
    main()
