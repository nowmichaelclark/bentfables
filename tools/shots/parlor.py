"""A breeze fills two lace curtains in an empty room, for scenes/quiet-parlor (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/parlor.py

It reads ~/.cache/bentfables/sources/walk/parlor.jpg ("View from parlor window, Presqu'ile", John Coates Browne,
1864 to 1865, J. Paul Getty Museum 84.XO.748.12, CC0, 5508 x 4186 px). The people on the
lawn are not cut and not changed. A curtain only moves toward the opening. So it covers more
of the view and never uncovers a place that the photo does not show.

- `parlor-far`, `parlor-near`: the photo, cut to the stage, whole and near.
- `parlor-far-left-01` to `-16`: the left curtain over its tie, each time a little fuller.
- `parlor-far-right-01` to `-10`: the right curtain.
- `parlor-*-end-01` to `-14`: the loose end of the left curtain under its tie.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/parlor.jpg").expanduser()
W, H = 2880, 2160
VIEWS = {"far": (645, 490, 4290), "near": (1230, 2240, 2040)}  # left, top and width of the stage in the photo


def a_view(x0, y0, k):
    return lambda points: [(x0 + x * k, y0 + y * k) for x, y in points]


top, low, right = a_view(1200, 130, 1.25), a_view(1200, 1500, 1.5306), a_view(3250, 130, 1.7638)
# Each curtain: its edge at the opening, and the line where nothing moves, from the top to the tie.
LEFT_IN = top([(937, 10), (922, 75), (872, 150), (862, 235), (868, 300), (858, 375), (826, 450), (776, 530), (751, 575), (761, 640), (761, 690), (756, 770), (721, 850), (676, 910), (660, 960), (664, 1010), (661, 1060), (661, 1120)]) + low([(534, 10), (516, 100), (492, 185), (465, 270), (435, 335), (396, 425), (358, 520), (328, 600), (303, 655), (248, 745), (203, 803)])
LEFT_OUT = top([(170, 10), (120, 600), (80, 1190)]) + low([(45, 300), (30, 560), (90, 700), (100, 803)])
RIGHT_IN = right([(42, 10), (56, 180), (88, 220), (106, 262), (94, 300), (94, 370), (109, 440), (144, 500), (166, 532), (163, 600), (163, 660), (183, 750), (232, 785), (246, 830), (233, 890), (238, 960), (264, 1040), (304, 1110), (354, 1200), (404, 1290), (434, 1370), (484, 1440), (540, 1508)])
RIGHT_OUT = right([(305, 10), (420, 560), (522, 960), (585, 1190), (590, 1400), (562, 1508)])
END_IN = low([(203, 806), (293, 885), (339, 930), (359, 960), (379, 1080), (389, 1180), (404, 1270), (429, 1360), (439, 1440), (474, 1565)])


def at(points, y):
    p = np.array(points, float)
    order = np.argsort(p[:, 1])
    return np.interp(y, p[order, 1], p[order, 0])


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[500:3700, 700:4900], (0.2, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.35 * 210 + 7

    def stage(a, view):
        x, y, wide = VIEWS[view]
        way = Image.Resampling.LANCZOS if wide > W else Image.Resampling.BICUBIC
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), way, box=(x, y, x + wide, y + wide * 0.75)), float)

    for view in VIEWS:
        write(f"parlor-{view}", grey(stage(tone(raw), view) // 4 * 4), [0, 0])

    def piece(name, box, mask, across, bell, reach, steps, side, views):
        """`across`: how far each point of the cloth goes, 0 to 1. `bell`: the same down the cloth. `side`: 1 is to the right."""
        a, b, c, d = box
        xs = np.arange(a, c, dtype=float)
        gx, gy = xs[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))
        for k in range(1, steps + 1):
            t = k / steps
            fold = 0.10 * np.sin(2 * np.pi * (across * 1.6 + 0.35 * t)) * np.sin(np.pi * np.clip(across, 0, 1)) * np.sin(np.pi * t * 0.8 + 0.4)
            go = side * reach * t * bell * (across + fold)
            new = xs[None, :] + go
            sx = np.stack([np.interp(xs, np.maximum.accumulate(new[i]) + xs * 1e-7, xs) for i in range(d - b)])
            m = take(mask, sx, gy)
            # Where the cloth is pulled wide it lets a little more light through, where it folds it is darker.
            pull = np.gradient(go, axis=1)
            light = 1 + np.clip(take(blur(pull, 9), sx - a, gy - b) * 0.35, -0.07, 0.05)
            page, cover = raw.copy(), np.zeros((h, w))
            page[b:d, a:c] = raw[b:d, a:c] * (1 - m) + np.clip(take(raw, sx, gy) * light, 0, 255) * m
            near = ramp((blur(m, 6) - 0.02) / 0.2)
            near *= np.minimum.reduce([ramp((gx - a) / 8), ramp((c - 1 - gx) / 8), ramp((gy - b) / 8) if b > 200 else 1 + 0 * gy, ramp((d - 1 - gy) / 8) if d < 3800 else 1 + 0 * gy])
            cover[b:d, a:c] = near
            for view in views:
                x, y, wide = VIEWS[view]
                ka = max(0, round((a - x) * W / wide)), max(0, round((b - y) * W / wide))
                one(f"parlor-{view}-{name}-{k:02d}", stage(tone(page), view) // 5 * 5, np.clip(stage(cover, view), 0, 1), ka)

    def grid(box):
        a, b, c, d = box
        return np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))

    def cloth(points):
        return np.clip(blur(shape(points, 1.5, size), 1), 0, 1)

    def curtain(name, box, inner, outer, tie, reach, steps, side):
        gx, gy = grid(box)
        rows = gy[:, :1]
        i, o = at(inner, rows), at(outer, rows)
        u = np.clip((gx - o) / (i - o), 0, 1.15)
        s = np.clip((gy - 140) / (tie - 140), 0, 1)
        bell = np.sin(np.pi * s**1.25) ** 1.35  # fullest a little under the middle
        piece(name, box, cloth(inner + outer[::-1]), u**1.25, bell, reach, steps, side, ("far",))

    curtain("left", (1230, 140, 2560, 2740), LEFT_IN, LEFT_OUT, 2730, 105, 16, 1)
    curtain("right", (3120, 140, 4330, 2800), RIGHT_IN, RIGHT_OUT, 2790, 62, 10, -1)

    box = (900, 2800, 2140, 3880)
    gx, gy = grid(box)
    mask = cloth([(880, 2700), (1440, 2700)] + END_IN + [(880, 3900)])
    s = np.clip((gy - 2890) / 960, 0, 1.1)
    piece("end", box, mask, ramp((gx - 920) / 560), s**1.5, 92, 14, 1, ("far", "near"))


if __name__ == "__main__":
    main()
