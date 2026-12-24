"""The photo of scenes/quiet-shepherds (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/shepherds.py

It reads ~/.cache/bentfables/sources/shepherdesses.png ("Two Shepherdesses
Resting with Two Sheep", Cleveland Museum of Art, 2010.8, CC0) and writes
assets/shepherds-rest: the photo cropped to 4:3, 2880 x 2160 px, with a little
more light in its dark parts, and without the head of the sheep that lies in
front. `shepherds-sheep` is that head, cut out by its outline with a soft edge,
so that it can sink. The pixels from beside it fill the place behind it (D6,
D39). It always writes the same files.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/shepherdesses.png").expanduser()

# The outline of the head, in the finished picture. It ends in the neck.
HEAD = [(831, 1590), (838, 1574), (853, 1558), (887, 1552), (922, 1555), (951, 1566), (971, 1584), (993, 1602),
        (987, 1636), (949, 1679), (912, 1695), (893, 1695), (873, 1702), (862, 1710), (846, 1717), (823, 1717),
        (810, 1708), (809, 1695), (819, 1668), (832, 1639), (832, 1615)]


def head(photo):
    """The head as a sheet of its own, and the photo without it."""
    size = photo.shape[::-1]
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(HEAD, fill=255)
    x, y = np.arange(size[0])[None, :], np.arange(size[1])[:, None]
    # There the wool goes on. The ear is higher, and it goes with the head.
    neck = ramp((x - 905 - 75 * ramp((1606 - y) / 24)) / 60)
    cut = np.asarray(page.filter(ImageFilter.GaussianBlur(2.5)), float) / 255
    soft = np.asarray(page.filter(ImageFilter.GaussianBlur(14)), float) / 255
    alpha = cut * (1 - neck) + soft * neck
    wide = page.filter(ImageFilter.MaxFilter(17))
    gone = np.asarray(wide.filter(ImageFilter.GaussianBlur(4)), float) / 255 * (1 - neck)
    y0, y1, x0, x1 = 1300, 1900, 600, 1200
    part = photo[y0:y1, x0:x1]
    see = (np.asarray(wide)[y0:y1, x0:x1] == 0) & (part < 95)
    back = photo.copy()
    g = gone[y0:y1, x0:x1]
    dark = photo[1000:1600, 60:660]  # the grain of a dark, even place
    grain = dark - blur(dark, 4)
    back[y0:y1, x0:x1] = part * (1 - g) + (beside(part, see, (6, 16, 40, 100)) + grain) * g
    box = (640, 1420, 1040, 1770)
    grey = Image.fromarray(photo.astype(np.uint8)).crop(box)
    write("shepherds-sheep", Image.merge("LA", (grey, Image.fromarray((alpha * 255).astype(np.uint8)).crop(box))),
          [-box[0], -box[1]])
    return back


if __name__ == "__main__":
    img = Image.open(SRC).convert("L").crop((350, 40, 4537, 3180)).resize((2880, 2160), Image.Resampling.LANCZOS)
    v = np.asarray(img, float)
    low, high = np.percentile(v, (0.2, 99.9))
    out = 10 + 232 * np.clip((v - low) / (high - low), 0, 1) ** 0.8
    out = out // 3 * 3  # fewer greys make a smaller file, and the grain hides it
    out = head(out)
    write("shepherds-rest", Image.fromarray(out.astype(np.uint8)), [0, 0])
    print("wrote shepherds-rest, shepherds-sheep", img.size)
