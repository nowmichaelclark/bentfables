"""A fern in a pot trembles in the draught beside a person who sits still, for scenes/quiet-porch-fern (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/porch_fern.py

It reads ~/.cache/bentfables/sources/walk/porchfern.jpg (Doris Ulmann, Smithsonian
American Art Museum 1994.91.185, CC0, 2256 x 3000 px). The person is not cut and not
changed. The upper fronds are already blurred in the photo: they moved on that day.
The photo is taller than the stage, so there are two places. It writes:

- `fern-porch`: the upper part of the photo, with the person. Nothing is changed.
- `fern-place`: the lower part, without four fronds. The chair and the skirt go on behind them.
- `fern-left-..`, `fern-mid-..`, `fern-tall-..`, `fern-right-..`: the four fronds, bent in
  steps. The photo itself is step 05 of the left and the middle one, and step 03 of the other two.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/porchfern.jpg").expanduser()
W, H, WIDE = 2880, 2160, 2256
U = W / WIDE
TOP, LOW = 232, 1308  # the first row of the photo in each place


def near(points):
    """Outlines are in a view of the fern at the size of the photo, from (560, 1700)."""
    return [(560 + x, 1700 + y) for x, y in points]


# name: outline, the line of the stem from the foot to the tip, the slope of what lies behind it,
# steps to the left, steps to the right, pixels of the photo at the tip per step
FRONDS = {
    "left": ([(56, 410), (92, 420), (112, 515), (212, 530), (232, 600), (196, 648), (258, 720), (306, 800), (356, 900), (392, 1010), (322, 1030), (276, 930), (236, 780), (150, 660), (84, 650), (66, 560)], [(345, 1010), (300, 850), (235, 705), (75, 440)], 0.3, 5, 13, 1.4),
    "mid": ([(424, 1070), (430, 830), (400, 620), (430, 500), (478, 470), (524, 550), (566, 660), (572, 745), (540, 850), (536, 1070)], [(480, 1040), (485, 860), (480, 640), (465, 490)], 0.0, 5, 13, 1.4),
    "tall": ([(596, 800), (640, 650), (650, 480), (625, 345), (560, 230), (480, 90), (470, -40), (545, -40), (590, 130), (660, 270), (745, 330), (745, 440), (775, 500), (770, 620), (700, 800)], [(650, 800), (700, 600), (700, 380), (600, 200), (510, 0)], -0.2, 3, 6, 1.4),
    "right": ([(690, 760), (760, 640), (815, 510), (900, 440), (1000, 380), (1090, 400), (1090, 470), (960, 590), (850, 660), (770, 740)], [(720, 730), (820, 600), (930, 510), (1060, 430)], 0.9, 3, 6, 1.4),
}


PILLAR = [(-560, -400), (44, -400), (50, 100), (62, 400), (80, 680), (88, 830), (100, 1300), (-560, 1300)]  # it stands before the left frond


def along(raw, mask, slope, shut):
    """The ground behind `mask`, from both sides along lines of this slope."""
    h, w = raw.shape
    soft = blur(raw, 1.2)
    ys, xs = np.nonzero(mask > 0.02)
    n = np.hypot(1, slope)
    total, weight = np.zeros(len(xs)), np.zeros(len(xs))
    for side in (-1, 1):
        open_ = np.zeros(len(xs))
        for k in range(1, 330):
            x = np.clip(np.round(xs + side * k / n).astype(int), 0, w - 1)
            y = np.clip(np.round(ys + side * k * slope / n).astype(int), 0, h - 1)
            free = (mask[y, x] <= 0.02) & (shut[y, x] <= 0.02) & (open_ < 14)
            part = free / (k + 6.0) ** 2
            total += part * soft[y, x]
            weight += part
            open_ += free
    out = raw.copy()
    out[ys, xs] = total / np.maximum(weight, 1e-9)
    return out


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[200:2950, 100:2200], (0.2, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.1 * 220 + 8

    def stage(a, top):
        box = (0, top, WIDE, top + WIDE * 0.75)
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    pic = tone(raw)
    write("fern-porch", grey(stage(pic, TOP) // 4 * 4), [0, 0])
    pillar = np.clip(blur(shape(near(PILLAR), 1, size), 3) * 2, 0, 1)
    masks = {n: np.clip(blur(shape(near(f[0]), 3, size), 3), 0, 1) * (1 - pillar) for n, f in FRONDS.items()}
    every = np.maximum.reduce(list(masks.values()))
    room = pic.copy()
    for n, f in FRONDS.items():
        fill = blur(along(pic, every, f[2], pillar), 2.5)
        m = np.clip(masks[n] * 1.6, 0, 1)
        room = room * (1 - m) + fill * m
    grain = pic[2300:2440, 1500:1700] - blur(pic[2300:2440, 1500:1700], 4)
    rough = np.tile(grain, (h // 140 + 1, w // 200 + 1))[:h, :w]
    room = room + rough * 0.8 * np.clip(every * 1.6, 0, 1)
    write("fern-place", grey(stage(room, LOW) // 4 * 4), [0, 0])
    gx, gy = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
    for n, (_, stem, _, back, on, reach) in FRONDS.items():
        m = masks[n]
        # How much of a pixel is frond: where it is lighter (or darker) than the ground behind it.
        gap = blur(pic - room, 1.0)
        alpha = np.clip(np.maximum(gap / np.maximum(205 - room, 40), -gap / np.maximum(room, 40)) * 1.5 + 0.03, 0, 1) * m
        solid = np.maximum(alpha, 1e-3)
        ink = np.clip(room + (pic - room) * m / solid, 8, 235)
        ink = np.where(alpha > 0.02, ink, pic)
        line = np.array(near(stem), float)
        foot, tip = line[0], line[-1]
        axis = (tip - foot) / np.hypot(*(tip - foot))
        length = np.hypot(*(tip - foot))
        across = np.array([-axis[1], axis[0]])
        if across[0] < 0:
            across = -across
        far = np.clip(((gx - foot[0]) * axis[0] + (gy - foot[1]) * axis[1]) / length, 0, 1.2)
        bend = far**1.8
        ys, xs = np.nonzero(m > 0.01)
        a, b, c, d = xs.min() - 30, ys.min() - 30, xs.max() + 30, ys.max() + 10
        a, b = max(a, 0), max(b, LOW)
        for k in range(-back, on + 1):
            go = reach * k
            sx, sy = gx[b:d, a:c] - go * across[0] * bend[b:d, a:c], gy[b:d, a:c] - go * across[1] * bend[b:d, a:c]
            moved, thick = np.zeros((h, w)), np.zeros((h, w))
            thick[b:d, a:c] = take(alpha, sx, sy) * (1 - pillar[b:d, a:c])
            moved[b:d, a:c] = take(ink, sx, sy)
            one(f"fern-{n}-{k + back:02d}", stage(moved, LOW) // 4 * 4, np.clip(stage(thick, LOW), 0, 1), (foot[0] * U, (foot[1] - LOW) * U))


if __name__ == "__main__":
    main()
