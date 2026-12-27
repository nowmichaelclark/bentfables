"""A small cat blinks behind a person who sits at a hearth, for scenes/quiet-hearth (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/hearth.py

It reads ~/.cache/bentfables/sources/walk/hearth.jpg (Rudolf Eickemeyer Jr., about 1900,
J. Paul Getty Museum 84.XP.208.183, CC0, 6104 x 4835 px). The person is not cut and not
changed. All pictures are there twice: `far` for the whole and `near` for the fire and the cat.

- `hearth-far`, `hearth-near`: the photo, cut to the stage.
- `hearth-near-blink-1` to `-6`: the lids of the cat come down. They are the fur over each eye, drawn down.
- `hearth-far-ear-1` to `-8`: one ear turns back.
- `hearth-*-breath-1` to `-5`: the flank of the cat, each time a little fuller.
- `hearth-*-glow`: the stones before the fire, a little lighter. The flames and the person are not in it.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from ear import turned  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/hearth.jpg").expanduser()
W, H = 2880, 2160
VIEWS = {"far": (140, 180, 5800), "near": (1720, 1470, 2400)}  # left, top and width of the stage in the photo


def near(points):
    """Outlines are in a view of the cat's head: 3 times the photo, from (3080, 2020)."""
    return [(3080 + x / 3, 2020 + y / 3) for x, y in points]


EYES = [(3231, 2262, 21, 16), (3323, 2253, 21, 18)]  # middle, half the width, half the height
LEFT = near([(790, 450), (716, 384), (758, 316), (830, 255), (890, 182), (936, 141)])
RIGHT = near([(962, 612), (990, 545), (1015, 470), (1026, 390), (1020, 290), (1002, 215), (968, 160), (940, 141)])


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[200:4500, 200:5900], (0.2, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.2 * 214 + 7

    def stage(a, view):
        x, y, wide = VIEWS[view]
        way = Image.Resampling.LANCZOS if wide > W else Image.Resampling.BICUBIC
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), way, box=(x, y, x + wide, y + wide * 0.75)), float)

    def put(name, box, part, q=3, alpha=None, views=tuple(VIEWS)):
        """The changed box of the photo, with a soft edge, for both views."""
        a, b, c, d = box
        gx, gy = np.arange(a, c)[None, :], np.arange(b, d)[:, None]
        soft = np.minimum.reduce([ramp((gx - a) / 8) * np.ones_like(gy), ramp((c - 1 - gx) / 8) * np.ones_like(gy), ramp((gy - b) / 8) * np.ones_like(gx), ramp((d - 1 - gy) / 8) * np.ones_like(gx)])
        page, cover = raw.copy(), np.zeros((h, w))
        page[b:d, a:c], cover[b:d, a:c] = part, soft if alpha is None else soft * alpha
        for view in views:
            x, y, wide = VIEWS[view]
            one(f"hearth-{view}-{name}", stage(tone(page), view) // q * q, np.clip(stage(cover, view), 0, 1), ((a - x) * W / wide, (b - y) * W / wide))

    def grid(box):
        a, b, c, d = box
        return np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))

    for view in VIEWS:
        write(f"hearth-{view}", grey(stage(tone(raw), view) // 4 * 4), [0, 0])

    box = (3180, 2205, 3370, 2310)
    gx, gy = grid(box)
    for k in range(1, 7):
        part, shut = raw[box[1] : box[3], box[0] : box[2]].copy(), k / 6
        for x, y, half, tall in EYES:
            u = (gx - x) / half
            arch = np.sqrt(np.clip(1 - u**2, 0, 1))
            top, low = y - tall * arch, y + tall * 0.72 * arch
            lid = top + (low - top) * shut
            from_ = top - 17  # the fur from here to the eye is drawn down over it
            sy = from_ + (gy - from_) * (top - from_) / np.maximum(lid - from_, 1)
            fur = take(raw, gx, sy)
            on = ramp((lid - gy) / 2.2 + 0.5) * (gy > from_) * ramp((1 - np.abs(u)) / 0.12)
            rim = np.exp(-(((gy - lid) / 2.0) ** 2)) * ramp((1 - np.abs(u)) / 0.25) * 0.42 * ramp(shut / 0.5)
            part = part * (1 - on) + fur * on
            part = part * (1 - rim) + 88 * rim
        put(f"blink-{k}", box, part, views=("near",))

    box = (3290, 2035, 3450, 2250)
    a, b, c, d = box
    gx, gy = grid(box)
    ear = np.clip(blur(shape(LEFT + RIGHT[::-1], 1.5, size), 2)[b:d, a:c], 0, 1)
    part = raw[b:d, a:c]
    hide = np.clip(blur(ear, 3) * 5, 0, 1) * ramp((2196 - gy) / 24)
    calm = beside(part, (hide < 0.02) & (part < 104), (4, 10, 30))  # the dark behind the ear
    grain = raw[2070 : 2070 + d - b, 3200 : 3200 + c - a]
    ground = part * (1 - hide) + (calm + np.clip(grain - blur(grain, 5), -8, 8)) * hide
    for k in range(1, 9):
        pic = turned(raw, ground, LEFT, RIGHT, box, 30 * k / 8, 6 * k / 8, 0.22 * k / 8, 0.8)
        keep = np.maximum(ramp((gy - 2190) / 26), 1 - ramp(blur(np.maximum(ear, hide), 3) * 4))
        put(f"ear-{k}", box, pic * (1 - keep) + part * keep, views=("far",))

    box = (3300, 2380, 3700, 2880)
    gx, gy = grid(box)
    for k in range(1, 6):
        bump = np.exp(-(((gx - 3545) / 75) ** 2) - (((gy - 2625) / 105) ** 2))
        put(f"breath-{k}", box, take(raw, gx - 1.5 * k * bump, gy + 0.5 * k * bump))

    box = (1300, 2350, 2700, 3700)
    gx, gy = grid(box)
    glow = np.exp(-(((gx - 2150) / 270) ** 2) - (((gy - 2890) / 170) ** 2)) * ramp((gy - 2700) / 60)
    cloth = blur(shape([(2460, 3300), (2500, 2900), (2600, 2500), (2780, 2200), (2900, 2200), (2900, 3800), (2460, 3800)], 6, size), 6)[2350:3700, 1300:2700]
    part = raw[2350:3700, 1300:2700]
    put("glow", box, part + (part - lo) * 0.24 + 2, alpha=glow * (1 - np.clip(cloth * 1.3, 0, 1)))


if __name__ == "__main__":
    main()
