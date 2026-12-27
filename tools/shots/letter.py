"""The free end of a letter sways in a draught, for scenes/quiet-letter (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/letter.py

It reads ~/.cache/bentfables/sources/walk/letter.jpg ("Writing a Letter", Herbert G.
Ponting, 1904 to 1910, J. Paul Getty Museum 84.XP.220.37, CC0, 4939 x 6920 px). The person is not
cut and not changed. Where the hand holds the sheet and where its corner lies on the
knee, nothing moves. The photo is taller than the stage.

- `letter-far`, `letter-near`: the photo, cut to the stage, whole and near.
- `letter-*-sheet-00` to `-20`: the lower end of the sheet. The photo is step 06, and 20 is out to the left.
- `letter-far-leaves-1` to `-8`: the leaves of the small plant. The photo is between 4 and 5.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/letter.jpg").expanduser()
W, H = 2880, 2160
VIEWS = {"far": (25, 1790, 4890), "near": (640, 3430, 2500)}  # left, top and width of the stage in the photo
ROW = 503  # one row of the paper window


def sheet_at(points):
    """A view of the sheet: 0.8 times the photo, from (1950, 3450)."""
    return [(1950 + x / 0.8, 3450 + y / 0.8) for x, y in points]


def plant_at(points):
    """A view of the plant: 1015 / 1100 times the photo, from (1450, 2350)."""
    return [(1450 + x * 1.0837, 2350 + y * 1.0837) for x, y in points]


SHEET = sheet_at([(330, 180), (300, 240), (262, 320), (235, 400), (200, 500), (165, 610), (147, 665), (133, 745), (122, 830), (110, 980), (104, 1060), (100, 1145), (160, 1143), (240, 1135), (320, 1115), (420, 1083), (520, 1041), (600, 1013), (644, 998), (643, 960), (638, 870), (632, 770), (640, 690), (668, 620), (695, 500), (600, 400), (505, 310)])
LEAVES = plant_at([(76, 300), (150, 200), (225, 105), (390, 85), (475, 170), (460, 262), (440, 340), (520, 300), (610, 255), (680, 262), (770, 325), (850, 435), (920, 445), (922, 525), (840, 520), (790, 610), (700, 575), (640, 500), (470, 470), (330, 420), (240, 445), (90, 465)])


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[1900:5300, 100:4800], (0.2, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.15 * 212 + 8

    def stage(a, view):
        x, y, wide = VIEWS[view]
        way = Image.Resampling.LANCZOS if wide > W else Image.Resampling.BICUBIC
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), way, box=(x, y, x + wide, y + wide * 0.75)), float)

    def put(name, box, part, views):
        a, b, c, d = box
        gx, gy = np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))
        page, cover = raw.copy(), np.zeros((h, w))
        page[b:d, a:c] = part
        cover[b:d, a:c] = np.minimum.reduce([ramp((gx - a) / 8), ramp((c - 1 - gx) / 8), ramp((gy - b) / 8), ramp((d - 1 - gy) / 8)])
        for view in views:
            x, y, wide = VIEWS[view]
            one(f"letter-{view}-{name}", stage(tone(page), view) // 3 * 3, np.clip(stage(cover, view), 0, 1), ((a - x) * W / wide, (b - y) * W / wide))

    def grid(box):
        a, b, c, d = box
        return np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))

    for view in VIEWS:
        write(f"letter-{view}", grey(stage(tone(raw), view) // 4 * 4), [0, 0])

    box = a, b, c, d = (1960, 3990, 2800, 4940)
    gx, gy = grid(box)
    mask = ramp((blur(shape(SHEET, 1, size), 4)[b:d, a:c] - 0.12) / 0.45)  # a little wider than the outline
    part = raw[b:d, a:c]
    # Behind it: the wood and the floor from farther left, and at the lower edge the skirt from below.
    left = raw[b:d, a - 130 : c - 130]
    under = raw[b + 46 : d + 46, a:c]
    low = np.interp(gx[0], *np.array(sheet_at([(100, 1145), (160, 1143), (240, 1135), (320, 1115), (420, 1083), (520, 1041), (600, 1013), (644, 998)])).T)[None, :]
    knee = ramp((gx - 2125) / 30) * ramp((gy - low + 60) / 20)
    hide = np.clip(blur(mask, 6) * 7, 0, 1)
    ground = part * (1 - hide) + (left * (1 - knee) + under * knee) * hide
    down = np.clip((gy - 4050) / 830, 0, 1.1)
    free = ramp((2745 - gx) / 560)  # the right edge lies on the knee
    for k in range(-6, 15):
        go = 2.6 * k
        dx = -go * down**1.6 * free + 0.20 * go * np.sin(np.pi * down) * free
        dy = -0.22 * abs(go) * down**2 * free
        sx, sy = gx - dx, gy - dy
        for _ in range(3):
            q = np.clip((sy - 4050) / 830, 0, 1.1)
            f = ramp((2745 - sx) / 560)
            sx = gx + go * q**1.6 * f - 0.20 * go * np.sin(np.pi * q) * f
            sy = gy + 0.22 * abs(go) * q**2 * f
        # Where it bends away from the window it gets a little darker.
        light = 1 - 0.0045 * k * np.sin(np.pi * np.clip(down * 1.05, 0, 1)) * free
        m = take(mask, sx - a, sy - b)
        pic = ground * (1 - m) + take(raw, sx, sy) * light * m
        loose = ramp(free * 5) * ramp(down * 6)  # the rest is the photo
        put(f"sheet-{k + 6:02d}", box, part * (1 - loose) + pic * loose, ("far", "near"))

    box = a, b, c, d = (1500, 2420, 2470, 3080)
    gx, gy = grid(box)
    part = raw[b:d, a:c]
    ground = raw[b - ROW : d - ROW, a:c] * (blur(part, 60) / blur(raw[b - ROW : d - ROW, a:c], 60)).clip(1.0, 1.0)
    area = np.clip(blur(shape(LEAVES, 3, size), 4)[b:d, a:c], 0, 1)
    dark = np.clip((ground - blur(part, 1) - 5) / 30, 0, 1) * area
    dark = np.maximum(dark, ramp((blur(dark, 7) - 0.45) / 0.2) * area)  # also where a bar of the window is behind a leaf
    rock = shape(plant_at([(300, 700), (315, 440), (350, 360), (420, 370), (520, 520), (640, 560), (660, 700)]), 8, size)[b:d, a:c]
    for k, s in enumerate((-4, -3, -2, -1, 1, 2, 3, 4), 1):
        up = np.clip((2350 + 560 * 1.0837 - gy) / 420, 0, 1.2)
        wave = np.sin(gx / 41.0 + gy / 67.0)
        dx = s * (2.0 * up + 0.9 * wave * up) * (1 - rock)
        dy = s * 0.9 * np.cos(gx / 53.0 - gy / 45.0) * np.minimum(up * 2, 1) * (1 - rock)
        m = take(dark, gx - dx - a, gy - dy - b)
        still = part * (1 - dark) + ground * dark  # the window, where the leaves were
        put(f"leaves-{k}", box, still * (1 - m) + take(raw, gx - dx, gy - dy) * m, ("far",))


if __name__ == "__main__":
    main()
