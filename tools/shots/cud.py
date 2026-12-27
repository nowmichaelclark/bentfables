"""A sheep chews the cud at a shepherd's feet, for scenes/quiet-cud (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/cud.py

It reads ~/.cache/bentfables/sources/walk/shepherdess.jpg ("Shepherdess Leaning
Against a Tree, with Two Sheep", 1870, Art Institute of Chicago 197686, public
domain, 3000 x 1976 px). The person is not cut and not changed. Each part
is a small piece of the photo itself, bent in numbered steps, with a soft edge:

- `cud-place`: the photo, cut to the stage.
- `cud-chew-01` to `-22`: one round of the lower jaw. The mouth stays shut: the lips and
  the wool of the cheek go with the jaw. The photo itself is step 0.
- `cud-lump-01` to `-22`: a small lump goes up the neck.
- `cud-ear-1` to `-4`: the ear of the same sheep.
- `cud-breath-1` to `-8`: its side, each time a little wider.
- `cud-far-breath-1` to `-6`, `cud-far-nose-1` to `-9`: the side and the head of the sheep that eats.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flax import grey, one, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/shepherdess.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 850, 102, 1560  # the stage in pixels of the photo
U = W / WIDE
MOUTH = [(1920, 1113), (1945, 1115), (1967, 1117), (1985, 1121), (2003, 1121), (2015, 1119)]  # the line where the lips meet
NECK = [(1806, 1146), (1816, 1122), (1829, 1099), (1845, 1082), (1866, 1084)]  # the way of the lump, on the lit side of the neck


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    lo, hi = np.percentile(raw[Y0 : Y0 + 1170, X0 : X0 + WIDE], (0.3, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.04 * 222 + 8

    big = np.asarray(Image.fromarray(raw.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=(X0, Y0, X0 + WIDE, Y0 + 1170)), float)
    write("cud-place", grey(tone(big) // 4 * 4), [0, 0])

    def piece(name, box, move, light=None):
        """The photo in the box, where each point has gone by `move`. The edge of the box is soft.
        It lies on whole pixels of the stage, so a point that does not move is the same as in the place."""
        x0, x1 = (round((v - X0) * U) for v in box[::2])
        y0, y1 = (round((v - Y0) * U) for v in box[1::2])
        px, py = np.meshgrid(np.arange(x0, x1, dtype=float), np.arange(y0, y1, dtype=float))
        gx, gy = (px + 0.5) / U + X0 - 0.5, (py + 0.5) / U + Y0 - 0.5
        dx, dy = move(gx, gy)
        dx, dy = move(gx - dx, gy - dy)  # once more, so that a point comes from where it was
        soft = np.minimum.reduce([ramp((px - x0) / 15), ramp((x1 - 1 - px) / 15), ramp((py - y0) / 15), ramp((y1 - 1 - py) / 15)])
        new = take(big, px - dx * U, py - dy * U) * (1 if light is None else light(gx, gy))
        one(name, tone(new) // 4 * 4, np.maximum(soft, 0.04), (0, 0))

    def hill(gx, gy, x, y, a, b):
        return np.exp(-(((gx - x) / a) ** 2 + ((gy - y) / b) ** 2))

    def jaw(gx, gy):
        line = np.interp(gx, *zip(*MOUTH))
        lip = 0.22 + 0.78 * ramp((gy - line + 5) / 10)  # the upper lip goes with it a little: no gap opens
        chin = np.maximum(hill(gx, gy, 1982, 1126, 26, 15), 0.75 * hill(gx, gy, 1945, 1118, 28, 13)) * lip
        return chin, hill(gx, gy, 1893, 1098, 26, 24)

    for k in range(1, 23):
        turn = 2 * np.pi * k / 23

        def chew(gx, gy):
            chin, cheek = jaw(gx, gy)
            return 2.7 * np.sin(turn) * chin + 1.9 * np.sin(turn - 0.4) * cheek, 1.2 * (1 - np.cos(turn)) * chin + 0.8 * (1 - np.cos(turn)) * cheek

        piece(f"cud-chew-{k:02d}", (1840, 1050, 2040, 1160), chew)

        s = (k / 23) * (len(NECK) - 1)
        nx, ny = np.interp(s, range(len(NECK)), [p[0] for p in NECK]), np.interp(s, range(len(NECK)), [p[1] for p in NECK])
        high = np.sin(np.pi * k / 23) ** 0.6

        def lump(gx, gy):
            near = hill(gx, gy, nx, ny, 17, 15) * high
            return 0.34 * near * (gx - nx) + 0.8 * near, 0.34 * near * (gy - ny)

        def shade(gx, gy):  # the light comes from above
            return 1 + high * (0.24 * hill(gx, gy, nx - 1, ny - 6, 12, 9) - 0.15 * hill(gx, gy, nx + 3, ny + 11, 15, 9))

        piece(f"cud-lump-{k:02d}", (1770, 1035, 1925, 1190), lump, shade)

    for k in range(1, 5):
        piece(f"cud-ear-{k}", (1860, 1010, 1920, 1075), lambda gx, gy: (-1.3 * k * hill(gx, gy, 1888, 1064, 13, 24), -0.4 * k * hill(gx, gy, 1888, 1064, 13, 24)))
    for k in range(1, 9):
        def side(gx, gy):
            w = hill(gx, gy, 1610, 1110, 90, 60)
            return k * 0.45 * w * (gx - 1610) / 60, k * 0.55 * w * np.minimum((gy - 1150) / 70, 0.15)

        piece(f"cud-breath-{k}", (1460, 1010, 1800, 1230), side)
    for k in range(1, 7):
        def far(gx, gy):
            w = hill(gx, gy, 1135, 935, 75, 45)
            return k * 0.35 * w * (gx - 1135) / 50, k * 0.6 * w * np.clip((gy - 925) / 45, -1, 1)

        piece(f"cud-far-breath-{k}", (960, 820, 1310, 1040), far)
    for k in range(1, 10):
        turn = 2 * np.pi * k / 10

        def nose(gx, gy):
            w = ramp((gx - 1365) / 70) * ramp((gy - 985) / 60) * ramp((1482 - gx) / 14)
            return 1.6 * np.sin(turn) * w, -1.3 * (1 - np.cos(turn)) * w

        piece(f"cud-far-nose-{k}", (1350, 970, 1500, 1165), nose)


if __name__ == "__main__":
    main()
