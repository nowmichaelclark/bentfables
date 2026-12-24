"""A trail of footprints that falling snow fills, for scenes/quiet-icy-night (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/icy_night.py

It reads two files in ~/.cache/bentfables/sources: `icy.jpg` ("An Icy Night,
New York", Alfred Stieglitz, 1898, Art Institute of Chicago 66258, public
domain, 3000 px wide) and `snowfall.jpg` (iNaturalist photo 249119250, CC0:
real snow that falls in front of a dark bank). It writes, with the pin of
[0, 0] of the stage:

- `icy-place`: the photo. The footprints on the path are the photo's own, with
  more contrast, because they are very faint.
- `icy-soft`, `icy-smooth`: the path with half filled footprints, and with none.
  The tone comes from the snow round them, the fine texture from the path farther left.
- `icy-glow`: the lamps, spread wide, as they look through falling snow.
- `icy-snow-far-N`, `-mid-N`, `-near-N`: sheets of half size with the single
  flakes of the snow photo, in other places. The flakes keep the slant of their fall.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
W, H = 2880, 2160
BOX = (330, 490, 2700, 2267.5)  # of the photo
U = W / (BOX[2] - BOX[0])
# the trail on the path, in pixels of the photo
TRAIL = [(1640, 1780), (1790, 1780), (1790, 1960), (1880, 2120), (1960, 2290), (1360, 2290), (1420, 2060), (1560, 1900)]
SHEET = (1900, 700)
KINDS = {"far": (150, 0.42, 0.62, 3), "mid": (34, 0.9, 0.8, 3), "near": (7, 2.1, 0.62, 3)}  # flakes on a sheet, size, alpha, sheets


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def flakes():
    """Single flakes of the photo: what is brighter than its surroundings, on the dark bank and the water."""
    a = np.asarray(Image.open(SRC / "snowfall.jpg").convert("L"), float)
    near = blur(a, 1.2)
    up = np.clip(near - blur(a, 11), 0, None)
    out, used = [], np.zeros(a.shape, bool)
    order = np.argsort(up[20:480, 20:1343].ravel())[::-1]
    for i in order[:60000]:
        y, x = divmod(int(i), 1323)
        y, x = y + 20, x + 20
        if used[y, x] or up[y, x] < 9:
            continue
        used[y - 13 : y + 14, x - 13 : x + 14] = True
        if y < 190 and x > 580 or y < 340 and x > 860 or blur_dark(a, x, y) > 105:
            continue  # the snow on the branches, and bright ground
        cut = up[y - 12 : y + 13, x - 12 : x + 13]
        v, u = np.mgrid[-12:13, -12:13]
        cut = np.clip(cut / up[y, x] - 0.12, 0, 1) / 0.88 * ramp((11.5 - np.hypot(u, v)) / 4)
        if cut.sum() < 90:
            out.append(cut)
    return out


def blur_dark(a, x, y):
    return a[max(0, y - 15) : y + 16, max(0, x - 15) : x + 16].mean()


def main():
    img = Image.open(SRC / "icy.jpg").convert("L").resize((W, H), Image.Resampling.LANCZOS, box=BOX)
    raw, y, x = np.asarray(img, float), np.arange(H)[:, None], np.arange(W)[None, :]
    calm = blur(raw, 1.4)
    grain = raw - calm
    lo, hi = np.percentile(calm, (0.5, 99.7))
    print("tones", lo, hi)
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([((a - BOX[0]) * U, (b - BOX[1]) * U) for a, b in TRAIL], fill=255)
    on = np.asarray(page.filter(ImageFilter.GaussianBlur(45)), float) / 255

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.12 * 226 + 8

    base = blur(calm, 60)
    prints = blur(calm, 4) - base
    first = calm + on * prints * 1.7
    low = ramp((y - 1680) / 110)  # farther up lies the shade of the tree: take only the finest texture there
    fine = np.roll((calm - blur(calm, 26)) * 1.15 * low + (calm - blur(calm, 5)) * (1 - low), 700, 1)  # the fine texture of the path, from 700 px farther left
    half = (base + fine + blur(prints, 9) * 1.5) * on + calm * (1 - on)
    none = (base + fine) * on + calm * (1 - on)
    write("icy-place", grey(tone(first + grain * 0.45) // 3 * 3), [0, 0])
    alpha = np.clip(on * 1.6, 0, 1)
    seen = alpha > 0.01
    y0, y1 = np.nonzero(seen.any(1))[0][[0, -1]]
    x0, x1 = np.nonzero(seen.any(0))[0][[0, -1]]
    for name, a in (("icy-soft", half), ("icy-smooth", none)):
        la = Image.merge("LA", (grey(tone(a + grain * 0.45) // 3 * 3), grey(alpha * 255))).crop((x0, y0, x1 + 1, y1 + 1))
        write(name, la, [-int(x0), -int(y0)])

    # The lamps through the snow.
    small = np.asarray(grey(tone(calm)).resize((W // 4, H // 4), Image.Resampling.BOX), float)
    lamps = np.clip(small - 118, 0, None) * ramp((np.arange(H // 4)[:, None] - 170) / 40) * ramp((315 - np.arange(H // 4)[:, None]) / 25) * (np.arange(W // 4)[None, :] > 105)
    wide = blur(lamps, 9) * 1.4 + blur(lamps, 26) * 3.2 + blur(lamps, 60) * 4
    write("icy-glow", Image.merge("LA", (Image.new("L", (W // 4, H // 4), 226), grey(np.clip(wide / 150, 0, 0.62) * 255))), [0, 0])

    bits = flakes()
    print(len(bits), "flakes")
    rng = np.random.default_rng(1898)
    for kind, (count, size, strong, sheets) in KINDS.items():
        for n in range(sheets):
            sheet = np.zeros((SHEET[1] + 160, SHEET[0] + 160))
            for _ in range(count):
                k = size * rng.uniform(0.65, 1.35)
                b = grey(bits[rng.integers(len(bits))] * 255)
                s = max(5, round(25 * k))
                b = np.asarray(b.resize((s, s), Image.Resampling.BICUBIC), float) / 255 * rng.uniform(0.55, 1)
                u, v = int(rng.uniform(40, SHEET[0] + 60)), int(rng.uniform(40, SHEET[1] + 60))
                sheet[v : v + s, u : u + s] = np.maximum(sheet[v : v + s, u : u + s], b)
            write(f"icy-snow-{kind}-{n + 1}", Image.merge("LA", (Image.new("L", (sheet.shape[1], sheet.shape[0]), 214), grey(sheet * strong * 255))), [80, 80])
    print("wrote the place, two states of the path, the glow and the snow")


if __name__ == "__main__":
    main()
