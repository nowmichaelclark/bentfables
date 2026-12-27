"""An old lion in the sun narrows one eye and lifts its tail once, for scenes/quiet-lion (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/lion.py

It reads ~/.cache/bentfables/sources/walk/lion.jpg ("[Lion at Zoo]", Thomas James Dixon,
1879, J. Paul Getty Museum 84.XP.675.25, CC0, 6368 x 4776 px).

- `lion-far`, `lion-near`: the photo, cut to the stage, whole and the head. `near` has the photo's own size.
- `lion-*-breath-1` to `-5`: chest and mane, each time a little fuller.
- `lion-near-eye-1` to `-7`: the lids come together until a slit stays open. They are the fur round the eye.
- `lion-tail-00` to `-66`: the tail goes up and comes down again, one picture for each frame of
  the film (`way` says how). The floor goes on behind it, and its shade stays on the floor.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/lion.jpg").expanduser()
W, H = 2880, 2160
VIEWS = {"far": (215, 30, 6100), "near": (1750, 420, 2880)}  # left, top and width of the stage in the photo
FRAMES = 67  # the way of the tail


def tail_at(points):
    """The outline of the tail is in a view of 2/3 of the photo, from (0, 2950)."""
    return [(x * 1.5, 2950 + y * 1.5) for x, y in points]


TAIL = tail_at([(482, 214), (520, 168), (580, 122), (640, 98), (700, 100), (760, 135), (810, 185), (850, 232), (900, 240), (1000, 238), (1120, 236), (1250, 236), (1300, 238), (1300, 342), (1150, 332), (1000, 322), (860, 306), (700, 302), (580, 298), (530, 272)])
BASE = 1890  # from here on the tail is under the mane and still


def way(i):
    """How high the tail is, 0 to 1, and how far its tuft hangs behind, in the frame i."""
    def up(j):
        t = j / 30
        return float(ramp(t / 1.05) * (1 - ramp((t - 1.25) / 0.95)))
    return up(i), up(i) - up(i - 5)


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[100:4500, 300:6200], (0.2, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.12 * 212 + 7

    def stage(a, view):
        x, y, wide = VIEWS[view]
        if wide == W:
            return a[y : y + H, x : x + W]
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.LANCZOS, box=(x, y, x + wide, y + wide * 0.75)), float)

    def grid(box):
        a, b, c, d = box
        return np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))

    def put(name, view, box, part, cover=None, q=5):
        a, b, c, d = box
        gx, gy = grid(box)
        soft = np.minimum.reduce([ramp((gx - a) / 14), ramp((c - 1 - gx) / 14), ramp((gy - b) / 14), ramp((d - 1 - gy) / 14)])
        page, alpha = raw.copy(), np.zeros((h, w))
        page[b:d, a:c], alpha[b:d, a:c] = part, soft if cover is None else soft * cover
        x, y, wide = VIEWS[view]
        one(name, stage(tone(page), view) // q * q, np.clip(stage(alpha, view), 0, 1), (round((a - x) * W / wide), round((b - y) * W / wide)))

    for view in VIEWS:
        write(f"lion-{view}", grey(stage(tone(raw), view) // 5 * 5), [0, 0])

    for view, box in (("far", (2250, 1950, 4950, 3950)), ("near", (2700, 1700, 4615, 2565))):
        gx, gy = grid(box)
        bump = np.exp(-(((gx - 3650) / 620) ** 2) - (((gy - 2750) / 520) ** 2))
        bump = np.clip((bump - 0.06) / 0.94, 0, 1)
        for k in range(1, 6):
            go = 2.6 * k * bump
            put(f"lion-{view}-breath-{k}", view, box, take(raw, gx - go * (gx - 3650) / 620, gy + go * (0.9 - (gy - 2750) / 900)), ramp(bump * 12))

    box = a, b, c, d = (2740, 1270, 2990, 1520)
    gx, gy = grid(box)
    part = raw[b:d, a:c]
    u = np.clip((gx - 2862) / 58, -1, 1)
    arch = np.sqrt(1 - u**2)
    middle = 1402 + 4 * u
    top, low = middle - 27 * arch, middle + 24 * arch
    for k in range(1, 8):
        t = k / 7
        new_top, new_low = top + 21 * t * arch, low - 16 * t * arch
        roof, ground = 1300.0, 1495.0  # beyond these nothing moves
        above = roof + (gy - roof) * (top - roof) / (new_top - roof)
        under = ground - (ground - gy) * (ground - low) / (ground - new_low)
        upper = take(raw, gx, np.where(gy > roof, above, gy))
        lower = take(raw, gx, np.where(gy < ground, under, gy))
        one_, two = ramp((new_top - gy) / 5 + 0.5), ramp((gy - new_low) / 5 + 0.5)
        pic = part * (1 - one_) + upper * one_
        pic = pic * (1 - two) + lower * two
        rim = np.exp(-(((gy - new_top) / 3.5) ** 2)) * arch * 0.45 * t
        pic = pic * (1 - rim) + 45 * rim
        put(f"lion-near-eye-{k}", "near", box, pic, q=3)

    box = a, b, c, d = (520, 2640, 2010, 3560)
    gx, gy = grid(box)
    part = raw[b:d, a:c]
    mask = np.clip(blur(shape(TAIL, 2, size), 5)[b:d, a:c], 0, 1)
    hide = np.clip(blur(mask, 16) * 9, 0, 1) * ramp((BASE + 40 - gx) / 60)
    calm = beside(part, hide < 0.02, (10, 30, 80))
    grain = raw[b + 330 : d + 330, a:c]
    floor = part * (1 - hide) + (calm + np.clip(grain - blur(grain, 14), -12, 12)) * hide
    along = np.clip((BASE - gx) / (BASE - 730), 0, 1.15)
    for i in range(FRAMES):
        high, lag = way(i)
        lift = 235 * high * along**1.7 - 150 * lag * along**4
        pull = 0.20 * 235 * high * along**2.4  # a tail that goes up gets a little shorter in the picture
        # The curl of the tuft needs where each point came from, so two rounds of looking back.
        sx, sy = gx - pull, gy + lift
        for _ in range(2):
            far = np.clip((BASE - sx) / (BASE - 730), 0, 1.15)
            lift = 235 * high * far**1.7 - 150 * lag * far**4
            pull = 0.20 * 235 * high * far**2.4
            sx, sy = gx - pull, gy + lift
        m = take(mask, sx - a, sy - b)
        # The shade: the tail once more on the floor, to the left of it, softer and weaker the higher the tail is.
        shift = 0.45 * lift
        shade = take(blur(mask, 8 + 26 * high), gx + shift - a, gy - 6 - b) * (0.62 - 0.34 * high) * min(1, high * 9)
        pic = floor * (1 - shade * 0.62)
        pic = pic * (1 - m) + take(raw, sx, sy) * m
        moved = ramp(high * 30)
        cover = ramp((blur(np.maximum.reduce([hide, m, shade]), 10) - 0.004) / 0.06)  # the rest is the photo below it
        put(f"lion-tail-{i:02d}", "far", box, part * (1 - moved) + pic * moved, cover)


if __name__ == "__main__":
    main()
