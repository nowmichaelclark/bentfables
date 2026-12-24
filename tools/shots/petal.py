"""One petal falls on a garden table, for scenes/quiet-petal (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/petal.py

It reads ~/.cache/bentfables/sources/walk/a77261.jpg ("Frank Eugene Seated at
Table", Alfred Stieglitz, 1907, Art Institute of Chicago 77261, public domain,
3000 px wide). The person is not cut and not changed. It writes:

- `petal-place`: the photo without one petal and two leaves. The dark of the
  garden beside them stands there.
- `petal-one`: the petal, the lowest of a flower at the left of the bunch. Its
  joint is its middle. `petal-free` is the same petal after it has come off.
- `petal-leaf-1`, `-2`: the two leaves. Their joint is their stalk.
- `petal-shade`: a soft shade for the petal on the cloth.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from flax import grey, one, shape  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/a77261.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 30, 2, 2724  # the stage in pixels of the photo
U = W / WIDE
PETAL = [(1950, 293), (1966, 289), (1985, 291), (1999, 297), (2005, 312), (2007, 335), (2004, 356), (1996, 368), (1980, 376), (1966, 374), (1954, 363), (1944, 346), (1938, 328), (1940, 308)]
FREE = [(1986, 284), (1991, 297), (2002, 318), (2009, 340), (2003, 360), (1991, 373), (1984, 369), (1977, 377), (1963, 374), (1948, 360), (1938, 338), (1942, 318), (1962, 302), (1979, 293)]
LEAVES = [([(1800, 104), (1840, 78), (1900, 66), (1950, 74), (1992, 104), (1996, 124), (1960, 148), (1925, 154), (1920, 134), (1860, 126), (1808, 122)], (1988, 118)),
          ([(1898, 520), (1912, 470), (1950, 428), (2000, 398), (2012, 412), (1995, 440), (1960, 466), (1925, 500), (1908, 520)], (2006, 412))]


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    size = raw.shape[::-1]
    box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
    inside = raw[Y0 : Y0 + 2043, X0 : X0 + WIDE]
    lo, hi = np.percentile(inside, (0.5, 99.6))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.0 * 222 + 9

    def stage(a):
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    petal = shape(PETAL, 1.6, size)
    sy, sx = slice(20, 640), slice(1700, 2160)
    part = raw[sy, sx]
    dark = blur(part, 3) < 48
    grain = np.clip(raw[60:680, 1180:1640] - blur(raw[60:680, 1180:1640], 5), -9, 9)
    out = blur(np.clip(petal + sum(shape(p, 1, size) for p, _ in LEAVES), 0, 1), 5) * 2.2
    out = np.clip(out, 0, 1)[sy, sx]
    garden = beside(part, dark & (out < 0.02), (8, 25, 70)) + grain
    hide = np.clip(blur(petal, 5) * 3.2, 0, 1)
    for p, _ in LEAVES:
        hide = np.maximum(hide, np.clip(blur(shape(p, 1, size), 2) * 2, 0, 1))
    # Behind the petal stands the shaded inside of the flower: a little lighter than the garden at its right side.
    x = np.arange(1700, 2160)[None, :]
    garden = garden + 24 * ramp((x - 1945) / 80) * hide[sy, sx]
    room = raw.copy()
    room[sy, sx] = part * (1 - hide[sy, sx]) + garden * hide[sy, sx]
    write("petal-place", grey(tone(stage(room)) // 3 * 3), [0, 0])

    k = 1.5  # it comes nearer as it falls, so it is larger in its file
    cx, cy = 1972, 333
    near = (cx - 60, cy - 60, cx + 60, cy + 60)
    n = round(120 * U * k)

    def view(a):
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((n, n), Image.Resampling.BICUBIC, box=near), float)

    # Its own tones go on to its edge, so that no dark of the garden comes along.
    py, px = slice(cy - 80, cy + 80), slice(cx - 80, cx + 80)
    own = raw.copy()
    own[py, px] = beside(blur(raw, 1)[py, px], petal[py, px] > 0.97, (2, 5, 12, 30))
    seen = np.clip(view(petal) * 1.15 - 0.1, 0, 1)
    one("petal-one", tone(view(own)), seen, (n / 2, n / 2))
    # Free, one sees its narrow foot, and it comes out of the shade of the leaves into the sun of the table.
    foot = view(shape(FREE, 1.3, size))
    look = tone(view(own))
    look = 186 + (look - look[seen > 0.9].mean()) * 1.15
    one("petal-free", np.clip(look, 120, 236), seen * foot, (n / 2, n / 2))
    y, x = np.arange(120)[:, None] - 59.5, np.arange(200)[None, :] - 99.5
    one("petal-shade", np.full((120, 200), 20.0), 0.42 * np.exp(-((x / 62) ** 2 + (y / 22) ** 2)), (100, 60))
    back = np.median(raw[80:560, 1200:1700])
    alpha = np.clip((blur(raw, 0.6) - back - 14) / 60, 0, 1)
    for i, (points, joint) in enumerate(LEAVES, 1):
        a = stage(alpha * shape(points, 1.2, size))
        one(f"petal-leaf-{i}", tone(stage(raw)), np.clip(a, 0, 1), ((joint[0] - X0) * U, (joint[1] - Y0) * U))


if __name__ == "__main__":
    main()
