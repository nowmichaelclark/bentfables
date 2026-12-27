"""A cloud goes over outside and the light sinks in an empty room, for scenes/quiet-cottage (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/cottage.py

It reads ~/.cache/bentfables/sources/walk/broomroom.jpg (John Whistler, about 1855 to 1865,
J. Paul Getty Museum 90.XM.19.13, CC0, 5503 x 5074 px). Nothing in the photo is cut or bent.

- `cottage-far`, `cottage-near`: the photo, cut to the stage. `near` has the photo's own size, and the scene makes it larger.
- `cottage-far-shade-0` to `-6` and the same for `near`: soft shades. 0 is the window. 1 to 6 lie one after the other from
  the window over the floor to the wall at the right. Together they take away the light that comes from the window.
  Outside that light they are empty. They have 1/16 of the size of the stage, because they have no edges.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, shape  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/broomroom.jpg").expanduser()
W, H = 2880, 2160
VIEWS = {"far": (815, 1350, 3830), "near": (1900, 2400, 1800)}  # left, top and width of the stage in the photo
CELL = 16  # one point of a shade on the stage
EDGE = 2  # points of a shade outside the stage
BANDS = 6
LEFT_OVER = 0.42  # how much of the window light stays when all shades are full


def seen(points):
    """Outlines are in a view of 1300 px for 4030 px of the photo, from (720, 620)."""
    return [(720 + x * 3.1, 620 + y * 3.1) for x, y in points]


WINDOW = seen([(98, 388), (490, 384), (494, 632), (140, 632), (55, 640)])
FLOOR = seen([(20, 890), (440, 868), (700, 860), (1010, 975), (1030, 1300), (0, 1300)])
WALL = seen([(690, 330), (830, 315), (960, 330), (1000, 500), (1000, 980), (860, 940), (690, 880)])  # with the stockings and the trestle


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    lo, hi = np.percentile(raw[1400:4200, 900:4600], (0.3, 99.7))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.08 * 214 + 7

    full = tone(raw)
    for view, (x, y, wide) in VIEWS.items():
        size = (W, H) if wide > W else (wide, wide * 3 // 4)
        cut = Image.fromarray(full.astype(np.float32)).resize(size, Image.Resampling.LANCZOS, box=(x, y, x + wide, y + wide * 0.75))
        write(f"cottage-{view}", grey(np.asarray(cut, float) // 4 * 4), [0, 0])

    # How much of the light in each place comes from the window, on a page of 1/10 of the photo.
    h, w = raw.shape[0] // 10, raw.shape[1] // 10
    gx, gy = (np.arange(w)[None, :] * 10 - 720) / 3.1, (np.arange(h)[:, None] * 10 - 620) / 3.1

    def area(points, soft):
        return blur(shape([(px / 10, py / 10) for px, py in points], 1, (w, h)), soft)

    window, floor, wall = area(WINDOW, 1.5), area(FLOOR, 5), area(WALL, 5)
    room = 0.62 * np.ones((h, w))  # the back wall and the ceiling
    room = np.maximum.reduce([room, floor, wall])
    room = room * ramp((1062 - gx) / 60)  # the post and all to its right are in the dark
    room = room * (1 - window) + 0.50 * window
    window = window * ramp((1062 - gx) / 60)
    # The way of the shade: from the window to the right, and on the floor a little later toward us.
    way = np.clip((gx - 90) / 900 * 0.78 + np.clip((gy - 860) / 330, 0, 1) * 0.22, 0, 1) * np.ones((h, w))
    shades = [window]
    for k in range(BANDS):
        shades.append(np.clip(1 - np.abs(way * (BANDS - 1) - k), 0, 1) * (1 - window))
    for view, (x, y, wide) in VIEWS.items():
        k = wide / W * CELL
        box = tuple(v / 10 for v in (x - EDGE * k, y - EDGE * k, x + wide + EDGE * k, y + wide * 0.75 + EDGE * k))
        size = (W // CELL + 2 * EDGE, H // CELL + 2 * EDGE)
        for i, s in enumerate(shades):
            a = 1 - LEFT_OVER ** (room * blur(s, 2))
            a = np.asarray(Image.fromarray(a.astype(np.float32)).resize(size, Image.Resampling.BICUBIC, box=box), float)
            a = np.clip(np.where(a < 0.004, 0, a), 0, 1)
            write(f"cottage-{view}-shade-{i}", Image.merge("LA", (grey(np.full(a.shape, 7.0)), grey(a * 255 + 0.5))), [EDGE, EDGE])


if __name__ == "__main__":
    main()
