"""A twig lets go of its snow before an old window, for scenes/quiet-thaw (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/thaw.py

It reads ~/.cache/bentfables/sources/walk/snowwin.jpg ("Window: Wood, Glass,
Snow", Alfred Stieglitz, 1923, Art Institute of Chicago 66539, public domain,
2401 px wide). It writes:

- `thaw-place`: the photo without the twig, its snow and its shade on the glass.
  What they hide is the tone of the wood and the glass above and below them.
- `thaw-twig`: the twig without snow. Its joint is far to the right.
- `thaw-snow-1` to `-6`: the snow on the twig, in pieces, with the same joint.
- `thaw-shade-snow`, `thaw-shade`: the shade on the glass, with the snow and without.
- `thaw-dust-1`, `-2`: small flakes, the photo's own, from the glass at the left.
- `thaw-drop`: a drop, the smallest round light spot on the glass.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import curve, grey, one, shape  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/snowwin.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 340, 900, 2000  # the stage in pixels of the photo
U = W / WIDE
LINE = [(1716, 1078), (1721, 1112), (1735, 1133), (1770, 1165), (1800, 1199), (1840, 1229), (1866, 1257), (1905, 1294), (1935, 1319), (1960, 1341), (1990, 1373),
        (2015, 1401), (2040, 1432), (2075, 1465), (2105, 1484), (2150, 1520), (2200, 1550), (2245, 1590), (2290, 1620), (2320, 1650), (2345, 1700)]
BASE = (2345, 1700)
AWAY = (-62, 71)  # how far the shade lies from the twig
SNOW = [(1714, 1068), (1735, 1100), (1772, 1108), (1782, 1140), (1812, 1172), (1848, 1205), (1870, 1230), (1908, 1250), (1924, 1300), (1950, 1326), (1972, 1326), (1990, 1356),
        (2010, 1380), (2012, 1400), (1990, 1374), (1960, 1342), (1935, 1320), (1905, 1295), (1866, 1258), (1840, 1230), (1800, 1200), (1770, 1166), (1735, 1134), (1720, 1112)]


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    x, y = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
    inside = raw[Y0 : Y0 + 1500, X0 : X0 + WIDE]
    lo, hi = np.percentile(inside, (0.3, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) * 224 + 8

    def stage(a):
        box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    def cut(name, alpha, joint, pic):
        one(name, tone(stage(pic)) // 2 * 2, np.clip(stage(alpha), 0, 1), ((joint[0] - X0) * U, (joint[1] - Y0) * U))

    line = curve(LINE, 0.5)
    # The nearest point of the twig, for each pixel near it: how far, how far along.
    a, b, c, d = 1600, 1040, 2360, 1760
    far, along = np.full((h, w), 999.0), np.zeros((h, w))
    px, py = x[b:d, a:c], y[b:d, a:c]
    near, at = np.full(px.shape, 1e9), np.zeros(px.shape)
    for i in range(0, len(line), 3):
        q = (px - line[i, 0]) ** 2 + (py - line[i, 1]) ** 2
        less = q < near
        near, at = np.where(less, q, near), np.where(less, i / len(line), at)
    far[b:d, a:c], along[b:d, a:c] = np.sqrt(near), at
    half = 3.6 + 5.2 * along
    calm = blur(raw, 0.8)

    # The snow that lies free on the twig.
    pane = 95.0
    snow = np.clip((calm - pane - 14) / 45, 0, 1) * shape(SNOW, 2.5, size)
    # The twig: its own dark, over the snow at the right; at the left its own tone along its middle.
    body = np.clip((half + 0.8 - far) / 1.6, 0, 1)
    dark = np.clip((150 - calm) / 60, 0, 1) * np.clip((26 - far) / 8, 0, 1) * ramp((x - 2008) / 12) * (y > 1385) * (abs(y - 1480) < 400)
    dark = dark * ((far < half + 3) | (x < 2300))
    keep = np.array([np.percentile(calm[max(0, int(qy) - 4) : int(qy) + 7, max(0, int(qx) - 6) : int(qx) + 4], 12) for qx, qy in line[::3]])
    keep = np.convolve(np.pad(keep, 6, mode="edge"), np.ones(13) / 13, "valid")
    own = np.interp(along, np.linspace(0, 1, len(keep)), keep)
    round_it = 1 + 0.22 * np.clip(-(far / half), -1, 0) + 0.12  # a little lighter in its middle
    rng = np.random.default_rng(1923)
    own = own * round_it + blur(rng.normal(size=(h, w)), 0.8) * 9
    pic = np.where(x > 2012, np.minimum(raw, own * 1.3), own)

    # The place without them.
    room = raw.copy()
    mask = np.clip(blur(np.maximum(np.maximum(body, dark), np.clip(snow * 1.5, 0, 1)), 3) * 3.2, 0, 1)
    ty = np.interp(x[0], line[:, 0] + AWAY[0], line[:, 1] + AWAY[1])[None, :]
    off = y - ty  # how far below the middle of the shade
    glass = ramp((x - 1648) / 6) * ramp((1903 - x) / 6)
    band = ramp((off + 62) / 14) * ramp((34 - off) / 12) * glass
    glass_grain = raw[1290:1350, 1700:1760]
    grain = blur(rng.normal(size=(760, 800)), 0.8)
    grain = grain / grain.std() * (glass_grain - blur(glass_grain, 3)).std()  # as strong as in the print
    for m in (mask, band):
        for col in range(1600, 2360):
            rows = np.where(m[1040:1760, col] > 0.01)[0] + 1040
            if len(rows) == 0:
                continue
            splits = np.split(rows, np.where(np.diff(rows) > 6)[0] + 1)
            for part in splits:
                top, low = part[0], part[-1]
                up, down = np.median(room[top - 12 : top - 1, col]), np.median(room[low + 2 : low + 13, col])
                if col < 2008 and abs(up - down) > 28:  # one side is snow: only the glass or the wood counts
                    up = down = min(up, down)
                t = (part - top) / max(1, low - top)
                fill = up + (down - up) * ramp(t) + grain[part - 1040, col - 1600]
                room[part, col] = room[part, col] * (1 - m[part, col]) + fill * m[part, col]
    write("thaw-place", grey(tone(stage(room)) // 3 * 3), [0, 0])

    twig = np.maximum(body * np.where(x > 2008, 1, 1), dark)
    cut("thaw-twig", twig, BASE, pic)
    ends = [1690, 1762, 1812, 1862, 1905, 1945, 2020]
    for k in range(6):
        cut(f"thaw-snow-{k + 1}", snow * ramp((x - ends[k] + 6) / 12) * ramp((ends[k + 1] + 6 - x) / 12), BASE, np.maximum(raw, 120))

    # The shade: how much of the light of the glass it takes.
    loss = np.clip(1 - blur(raw, 1.5) / np.maximum(blur(room, 1.5), 1), 0, 0.7) * band
    loss = np.clip(loss * 1.1 - 0.03, 0, 0.6)
    joint = (BASE[0] + AWAY[0], BASE[1] + AWAY[1])
    black = np.full((h, w), lo + 6.0)
    cut("thaw-shade-snow", loss, joint, black)
    deep = np.percentile(loss[(abs(off) < 5) & (x > 1700) & (x < 1880)], 60)
    print("the shade takes", round(100 * deep), "% of the light")
    thin = blur(np.clip((7.5 - abs(off * 0.74)) / 3, 0, 1), 2) * deep * ramp((x - 1656) / 20) * ramp((1903 - x) / 6)
    cut("thaw-shade", thin, joint, black)

    # Flakes: only the small ones.
    for name, (a, b, c, d) in (("thaw-dust-1", (325, 985, 580, 1245)), ("thaw-dust-2", (345, 1090, 575, 1262))):
        part = calm[b:d, a:c]
        back = blur(np.minimum(part, np.percentile(part, 55)), 10)
        f = np.clip((part - back - 14) / 26, 0, 1)
        f = f * (1 - np.clip(blur(f, 9) * 5 - 1.7, 0, 1))  # a clump goes away as a whole
        ey, ex = np.arange(d - b)[:, None] / (d - b), np.arange(c - a)[None, :] / (c - a)
        f = f * ramp(ex / 0.2) * ramp((1 - ex) / 0.2) * ramp(ey / 0.2) * ramp((1 - ey) / 0.2)
        n = (round((c - a) * 1.2), round((d - b) * 1.2))
        f = np.asarray(Image.fromarray(f.astype(np.float32)).resize(n, Image.Resampling.BICUBIC), float)
        one(name, np.full(f.shape, 226.0), np.clip(f, 0, 1), (n[0] / 2, n[1] / 2))
    a, b = 1796, 1370
    part = blur(raw, 1.2)[b : b + 30, a : a + 36]
    f = np.clip((part - 108) / 22, 0, 1)
    one("thaw-drop", 150 + 90 * np.clip((part - 108) / 45, 0, 1), f * 0.95, (18, 14))


if __name__ == "__main__":
    main()
