"""A horse turns one ear to the person before it, for scenes/quiet-team (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/team.py

It reads ~/.cache/bentfables/sources/walk/team.jpg (Lewis Hine, about 1935, Smithsonian
National Museum of African American History and Culture 2011.165.16, 3000 x 2178 px).
The person, the hand and the nose of the horse are not cut and not changed. It writes:

- `team-place`: the photo, cut to the stage, with the sky a little darker.
- `team-ear-01` to `-24`: the near ear of the near horse. It turns round its own long axis, so its
  shape changes, and it leans to the front.
- `team-breath-1` to `-6`: the flank of the near horse, each time a little fuller.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/team.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 150, 124, 2560  # the stage in pixels of the photo
U = W / WIDE
STEPS = 24


def near(points):
    """Outlines are in a view of the ears: 1.5 times the photo, from (1250, 480)."""
    return [(1250 + x / 1.5, 480 + y / 1.5) for x, y in points]


# The two edges of the ear from its foot to its tip.
LEFT = near([(196, 572), (186, 520), (192, 480), (210, 440), (222, 400), (240, 355), (266, 312), (298, 275), (320, 260), (335, 254)])
RIGHT = near([(318, 522), (338, 498), (352, 470), (366, 438), (376, 400), (374, 362), (364, 325), (355, 290), (347, 264), (337, 254)])


def line(points, n):
    p = np.array(points, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[Y0 : Y0 + 1920, X0 : X0 + WIDE], (0.3, 99.7))

    def tone(a):
        v = np.clip((a - lo) / (hi - lo), 0, 1.02)
        return v**1.12 * 212 + 8

    def stage(a):
        box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    # The bright sky a little darker, the same everywhere. The heads of the horses stay.
    y = np.arange(h)[:, None]
    heads = blur(shape([(1360, 900), (1360, 640), (1500, 640), (1560, 738), (1700, 612), (1745, 600), (1765, 655), (1850, 712), (1850, 900)], 2, size), 3)
    sky = ramp((blur(raw, 2) - 178) / 30) * (1 - ramp((y - np.where(np.arange(w)[None, :] < 880, 800, 660)) / 60)) * (1 - heads)
    full = tone(raw) * (1 - 0.17 * sky)
    write("team-place", grey(stage(full) // 4 * 4), [0, 0])

    a, b, c, d = 130, 1130, 800, 1760  # the flank: it goes down and a little back
    gx, gy = np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))
    bump = np.exp(-(((gx - 420) / 150) ** 2) - (((gy - 1480) / 105) ** 2))
    edge = np.minimum.reduce([ramp((gx - a) / 12), ramp((c - 1 - gx) / 12), ramp((gy - b) / 12), ramp((d - 1 - gy) / 12)])
    for k in range(1, 7):
        page, alpha = full.copy(), np.zeros((h, w))
        page[b:d, a:c], alpha[b:d, a:c] = take(full, gx + 0.35 * k * bump, gy - 0.85 * k * bump), edge
        one(f"team-breath-{k}", stage(page) // 4 * 4, np.clip(stage(alpha), 0, 1), ((a - X0) * U, (b - Y0) * U))

    a, b, c, d = 1340, 600, 1560, 890  # the ear with room beside it
    gx, gy = np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))
    n = 121
    left, right = line(LEFT, n), line(RIGHT, n)
    whole = [tuple(p) for p in left] + [tuple(p) for p in right[::-1]]
    ear = np.clip(blur(shape(whole, 2.0, size), 2)[b:d, a:c], 0, 1)
    part = raw[b:d, a:c]
    # Behind the ear: the dark mane and trees from beside it. Its foot and the strap stay.
    hide = np.clip(blur(ear, 4) * 5, 0, 1) * ramp((800 - gy) / 40)
    calm = beside(part, (hide < 0.02) & (part < 150), (5, 14, 40))
    other = raw[b + 6 : d + 6, a - 108 : c - 108]  # the hairs of the mane and the leaves farther left
    ground = part * (1 - hide) + (calm + np.clip(other - blur(other, 8), -22, 14) * 0.9) * hide

    middle, half = (left + right) / 2, (right - left) / 2
    for k in range(1, STEPS + 1):
        turn = np.radians(40) * k / STEPS
        lean = np.radians(9) * k / STEPS
        s = np.linspace(0, 1, n)[:, None]
        grow = ramp(s / 0.45)  # nothing turns at the foot
        foot = middle[0]
        ang = lean * grow
        rel = middle - foot
        mid = foot + np.concatenate([rel[:, :1] * np.cos(ang) - rel[:, 1:] * np.sin(ang), rel[:, :1] * np.sin(ang) + rel[:, 1:] * np.cos(ang)], 1)
        wide = half * (1 - 0.30 * (k / STEPS) * grow)
        # A fine net of the new ear, and where each point of it was before.
        m = 161
        v = np.linspace(-1.12, 1.12, m)[None, :]
        phi = np.arcsin(np.clip(v, -1, 1)) - turn * grow
        old = np.where(np.abs(v) > 1, v, np.sin(phi) * 0.93)
        old = np.where(v > 1, v, old)
        new_x, new_y = mid[:, :1] + wide[:, :1] * v, mid[:, 1:] + wide[:, 1:] * v
        old_x, old_y = middle[:, :1] + half[:, :1] * old, middle[:, 1:] + half[:, 1:] * old
        seen, hit = np.zeros((d - b, c - a)), np.zeros((d - b, c - a))
        light = 1 - 0.10 * (k / STEPS) * grow * np.clip(-v - 0.2, 0, 1)
        tex = take(raw, old_x, old_y) * light
        solid = ramp((1.07 - np.abs(v)) / 0.20) * np.ones((n, 1))
        # Lay the net on the pixels: many fine points, each spread over its four pixels.
        fine = 6
        yi, xi = np.linspace(0, n - 1, n * fine), np.linspace(0, m - 1, m * 2)
        px, py, pt, ps = (take(q, np.tile(xi, (len(yi), 1)), np.tile(yi[:, None], (1, len(xi)))) for q in (new_x, new_y, tex, solid))
        cover = np.zeros_like(seen)
        fx, fy = np.floor(px).astype(int), np.floor(py).astype(int)
        for ox in (0, 1):
            for oy in (0, 1):
                g = (1 - np.abs(px - fx - ox)) * (1 - np.abs(py - fy - oy))
                ix, iy = fx + ox - a, fy + oy - b
                ok = (ix >= 0) & (iy >= 0) & (ix < c - a) & (iy < d - b)
                np.add.at(seen, (iy[ok], ix[ok]), (g * pt)[ok])
                np.add.at(cover, (iy[ok], ix[ok]), (g * ps)[ok])
                np.add.at(hit, (iy[ok], ix[ok]), g[ok])
        inside = np.clip(cover / np.maximum(hit, 1e-6), 0, 1) * (hit > 0.05)
        pic = ground * (1 - inside) + seen / np.maximum(hit, 1e-6) * inside
        keep = ramp((gy - 800) / 44)  # the foot is the photo
        pic = pic * (1 - keep) + part * keep
        page, alpha = raw.copy(), np.zeros((h, w))
        page[b:d, a:c] = pic
        alpha[b:d, a:c] = np.minimum.reduce([ramp((gx - a) / 10), ramp((c - 1 - gx) / 10), ramp((gy - b) / 10), ramp((d - 1 - gy) / 10)])
        one(f"team-ear-{k:02d}", stage(tone(page) * (1 - 0.17 * sky)) // 3 * 3, np.clip(stage(alpha), 0, 1), ((a - X0) * U, (b - Y0) * U))


if __name__ == "__main__":
    main()
