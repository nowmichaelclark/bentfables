"""The first snow comes into the wood of the skunk film (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/snowwood.py

The wood is baked once as one picture of the stage, because it does not move:
rows of leaf banks (rows.py), the trunks of the walk, and `walk-wood-2` behind.

- `snowwood`: the wood before the snow.
- `snowwood-1` to `-5`: only the snow, each one a little more than the last. It
  lies where it would lie: on the upper edges and the bright upper sides of the
  leaves, first far away, then near. Dark gaps stay. Its patches and its grain
  are those of thin.jpg (real thin snow on leaves). The trunks get a thin line
  on the left side only.
- `snowtwig`: a hemlock branch, cut out of twig.jpg. `snowtwig-white-1` to `-3`:
  more and more snow on its needles, with the grain of pads.jpg (real snow on a
  hemlock). `snowpowder-1` to `-3`: crumbs in the tones of that snow.
- `snowclump-1` to `-4`: pieces of that snow that fall as a whole.
- `snowfall-far`, `-mid`, `-near`, `-1` and `-2`: sheets of the flakes of `icy-snow-*`.
- `snowblob`: one falling flake of `icy-snow-near-1`, larger. `snowleaf`: a leaf of
  the library near the eye, `snowleaf-1` to `-3`: the snow on it.
"""

import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ratsnake import bilinear  # noqa: E402
from rows import KINDS, ground  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = Path("~/.cache/bentfables/sources/snowwood").expanduser()
W, H, M = 2880, 2160, 40
F, HOR, EYE = 2400, 900, 1.6  # the lens, the horizon on the stage, the eye in metres
TREES = [("158", 335, 1.72, 5.0, False), ("262", 285, -0.86, 9.6, True), ("168", 250, 0.42, 13.5, False), ("25", 250, -4.05, 12.0, False), ("168", 250, 3.9, 11.0, True)]  # name, pixels a metre, x, distance, mirrored
SHOW = (0.08, 0.26, 0.48, 0.70, 0.88)  # how much of the ground is white near the eye, step by step
FAR = (0.30, 0.58, 0.80, 0.92, 0.975)  # and far away


def save(name, img, pin):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    img.save(d / "parts/body.png", optimize=True)
    p = {"name": "body", "file": "parts/body.png", "pin": [round(float(v), 1) for v in pin], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [p]}, indent=2) + "\n")
    print(name, img.size, round((d / "parts/body.png").stat().st_size / 1e6, 1), "MB")


def soft(a, r):
    """A soft copy: three plain means, one after the other, each way."""
    a = np.asarray(a, float)
    n = max(1, round(r * 1.0))
    for ax in (0, 1) * 3:
        q = np.moveaxis(a, ax, 0)
        c = np.cumsum(np.pad(q, ((n + 1, n), (0, 0)), mode="edge"), 0)
        a = np.moveaxis((c[2 * n + 1 :] - c[: -2 * n - 1]) / (2 * n + 1), 0, ax)
    return a


def part(name):
    d = ROOT / "assets" / name
    p = json.loads((d / f"{name}.rig.json").read_text())["parts"][0]
    return Image.open(d / p["file"]).convert("LA"), p["pin"]


def down(a, n):
    return np.vstack([np.zeros((n, a.shape[1])), a[:-n]])


def right(a, n):
    return np.hstack([np.zeros((a.shape[0], n)), a[:, :-n]])


def hill(x, z):
    """How much higher the ground is at x, z: slow rises, more of them far away. In metres."""
    a = 0.30 * np.clip((z - 4.2) / 9, 0, 1) * (1 + np.clip((z - 14) / 25, 0, 1))
    return a * (np.sin(0.36 * x + 0.21 * z + 0.6) + 0.42 * np.sin(0.83 * x - 0.24 * z + 1.9))


def light(x, z):
    """Soft light and shade over the rises: the light comes from the left and from above."""
    d = 0.05
    return np.clip(1 + 1.5 * (hill(x + d, z) - hill(x - d, z)) / (2 * d) - 0.9 * (hill(x, z + d) - hill(x, z - d)) / (2 * d), 0.55, 1.35)


class Page:
    """g: the grey, take: how well snow lies there, dist: metres from the eye, kind: 0 wood, 1 leaves, 2 trunk"""

    def __init__(s):
        shape = (H + 2 * M, W + 2 * M)
        s.g, s.take, s.dist, s.kind = np.zeros(shape), np.zeros(shape), np.full(shape, 60.0), np.zeros(shape)
        s.lit = np.ones(shape)

    def lay(s, img, pin, x, y, k, flip, dist, kind):
        img = img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.Resampling.LANCZOS)
        px = pin[0] * k
        if flip:
            img, px = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT), img.width - px
        if kind == 1:  # the ground goes up and down
            m = (x - px + np.arange(img.width) - 1440) * dist / F
            up = hill(m, dist) * F / dist
            q = np.asarray(img)
            row = np.clip(np.arange(img.height)[:, None] + np.round(up).astype(int), 0, img.height - 1)
            img = Image.fromarray(q[row, np.arange(img.width)[None, :]], "LA")
        x0, y0 = round(x - px) + M, round(y - pin[1] * k) + M
        a0, b0, a1, b1 = max(0, x0), max(0, y0), min(s.g.shape[1], x0 + img.width), min(s.g.shape[0], y0 + img.height)
        if a1 <= a0 or b1 <= b0:
            return
        g, a = (np.asarray(v, float)[b0 - y0 : b1 - y0, a0 - x0 : a1 - x0] for v in img.split())
        a = a / 255
        u = max(1.0, F / dist / 420)  # a small size of a leaf edge, in pixels
        if kind == 1:
            n = round(2.2 * u) + 1
            up = np.clip(a - down(a, n), 0, 1)
            near, wide = soft(g, 1.2 * u), soft(g, 14 * u)
            q = np.clip((near - wide) / 34, -1.6, 1.6)
            t = 0.50 + 0.24 * q + 0.35 * up + 0.10 * np.clip((near - down(near, n)) / 22, -1, 1.5)
        else:
            n = max(3, round(0.055 * F / dist))
            edge = soft(np.clip(a - right(a, n), 0, 1), n / 3)
            t = -0.5 + 1.05 * edge + 0.30 * np.clip((g - soft(g, 5 * u)) / 26, -1, 1)
        haze = 0.42 * (1 - np.exp(-max(0, dist - 4) / 26))
        lit = np.ones(g.shape)
        if kind == 1:
            lit = lit * light((np.arange(a0, a1) - M - 1440) * dist / F, dist)[None, :]
            g = g * (0.5 + 0.5 * lit)
        g = g * (1 - haze) + 92 * haze
        box = np.s_[b0:b1, a0:a1]
        for old, new in ((s.g, g), (s.take, t), (s.lit, lit)):
            old[box] = old[box] * (1 - a) + new * a
        on = a > 0.5
        s.dist[box][on] = dist
        s.kind[box][on] = kind


def wood():
    rr = random.Random(23)
    p = Page()
    img, _ = part("walk-wood-2")
    k = 3000 / img.width
    b = np.asarray(img.getchannel(0).resize((3000, round(img.height * k)), Image.Resampling.BICUBIC), float)
    top = 40  # so much of the photo is above the frame
    n = min(p.g.shape[0], b.shape[0] - top)
    p.g[:n] = b[top : top + n, : p.g.shape[1]] * 0.72 + 52
    n = np.clip((soft(p.g, 1) - soft(p.g, 14)) / 26, -1.5, 1.5)
    floor = np.clip((np.mgrid[0 : p.g.shape[0], 0:1][0] - M - 700) / 170, 0, 1)  # the photo has its own floor behind the rows
    p.take = 0.40 + 0.26 * n + 0.10 * floor
    p.floor = floor * np.ones(p.g.shape)
    zs, z = [], 2.35
    while z < 27:
        zs.append(z)
        z = z + 0.40 if z < 9 else z * 1.09
    things = [(z, "row") for z in zs]
    for t in TREES:
        things.append((min(zs, key=lambda q: abs(q - t[3])) + 0.02, t))
    for z, what in sorted(things, key=lambda q: -q[0]):
        d = z
        y = HOR + F * (EYE - ground(z) - 0.10 * np.sin(z * 0.9)) / d
        if what == "row":
            kind = "far" if d > 10 else "wide" if d > 3.6 else "big"
            ppm, wide, _ = KINDS[kind]
            img, pin = part(f"bank-{kind}-{rr.choice((1, 2))}")
            k = F / d / ppm
            step = wide * k
            x = 1440 + rr.uniform(-0.5, 0.5) * step
            flip = rr.random() < 0.5
            while x - step / 2 > -M:
                x -= step
            while x - step / 2 < W + M:
                p.lay(img, pin, x, y, k, flip, d, 1)
                x += step
        else:
            name, ppm, X, _, flip = what
            img, pin = part(f"walk-tree-{name}")
            p.lay(img, pin, 1440 + X * F / d, y + (0.05 - float(hill(X, d))) * F / d, F / d / ppm, flip, d, 2)
    dim = np.clip((p.dist - 9) / 6, 0, 1) * (p.kind == 1)
    p.g = p.g * (1 - dim) + soft(p.g, 2) * dim
    return p


# The real snow: (photo, x0, y0, x1, y1 of it, width and height on the stage, middle x, upper y, turned over)
REAL = [("middle", 0, 40, 1536, 560, 1900, 400, 480, 735, 0), ("middle", 0, 40, 1536, 560, 1900, 400, 2300, 735, 1), ("slope", 0, 1560, 1230, 2048, 1700, 420, 1400, 1010, 1),
        ("middle", 0, 200, 1536, 640, 1750, 500, 420, 1090, 1), ("middle", 0, 200, 1536, 640, 1750, 500, 2250, 1090, 0), ("slope", 0, 1560, 1230, 2048, 1500, 540, 300, 1400, 0), ("slope", 0, 1560, 1230, 2048, 1500, 540, 2560, 1430, 1),
        ("middle", 0, 1300, 1536, 2048, 1250, 640, 260, 1640, 0), ("middle", 0, 1300, 1536, 2048, 1250, 640, 2480, 1640, 1), ("near", 60, 0, 2048, 1536, 1240, 950, 1560, 1290, 0)]
# plants that were not there before the snow: (photo, x0, y0, x1, y1, and where the snow comes from that covers them)
COVER = [("middle", 560, 1560, 900, 1890, -310, -20), ("middle", 1150, 1230, 1480, 1530, -330, 260), ("middle", 1230, 1880, 1420, 2048, -420, -150)]


def real(shape):
    """The snow of the photos, laid together: its light (1 is plain snow), and how surely it is snow."""
    light_, sure, weight = np.zeros(shape), np.zeros(shape), np.full(shape, 1e-6)
    rng = np.random.default_rng(12)
    for name, x0, y0, x1, y1, w, h, x, y, flip in REAL:
        a = np.asarray(Image.open(SRC / f"{name}.jpg").convert("L"), float)
        for who, i0, j0, i1, j1, di, dj in COVER:
            if who == name:
                gy, gx = np.mgrid[j0:j1, i0:i1].astype(float)
                f = np.clip((1 - np.hypot((gx - (i0 + i1) / 2) / ((i1 - i0) / 2), (gy - (j0 + j1) / 2) / ((j1 - j0) / 2))) / 0.18, 0, 1)
                a[j0:j1, i0:i1] = a[j0:j1, i0:i1] * (1 - f) + a[j0 + dj : j1 + dj, i0 + di : i1 + di] * f
        s = np.clip((soft(a, 1.5) - 118) / 50, 0, 1)
        plain = soft(a * s, 110) / np.maximum(soft(s, 110), 0.05)
        rel = (a / np.maximum(plain, 60))[y0:y1, x0:x1]
        s = (s * np.clip((soft(a, 3) / np.maximum(plain, 60) - 0.60) / 0.16, 0, 1))[y0:y1, x0:x1]
        rel, s = (np.asarray(Image.fromarray(v.astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC), float) for v in (rel, s))
        if flip:
            rel, s = rel[:, ::-1], s[:, ::-1]
        gy, gx = np.mgrid[0:h, 0:w].astype(float)
        rag = np.asarray(Image.fromarray(rng.uniform(0, 255, (max(2, h // 90), w // 110)).astype("uint8")).resize((w, h), Image.Resampling.BICUBIC), float) / 255
        side = np.minimum(np.minimum(gx, w - 1 - gx) / (0.16 * w), np.minimum(gy, h - 1 - gy) / (0.22 * h))
        f = np.clip(side * 1.6 - rag * 0.8, 0, 1) ** 2 + 1e-5
        X, Y = round(x - w / 2) + M, y + M
        a0, b0, a1, b1 = max(0, X), max(0, Y), min(shape[1], X + w), min(shape[0], Y + h)
        box, src = np.s_[b0:b1, a0:a1], np.s_[b0 - Y : b1 - Y, a0 - X : a1 - X]
        light_[box] += rel[src] * f[src]
        sure[box] += s[src] * f[src]
        weight[box] += f[src]
    return light_ / weight, sure / weight


def snow(p):
    rel, sure = real(p.g.shape)
    leaf, trunk, behind = p.kind == 1, p.kind == 2, p.kind == 0
    rng = np.random.default_rng(4)
    h, w = p.g.shape
    broad = np.asarray(Image.fromarray(rng.uniform(0, 255, (h // 70, w // 130)).astype("uint8")).resize((w, h), Image.Resampling.BICUBIC), float) / 255
    # edges and stems of leaves that look out of the snow, here and there
    ridge = np.clip((soft(p.g, 1) - soft(p.g, 11)) / 26 - 0.35, 0, 1) * np.clip((broad - 0.45) / 0.2, 0, 1) * np.clip((p.dist < 9).astype(float), 0, 1)
    ridge = np.clip((soft(ridge, 1) - 0.34) / 0.14, 0, 1)
    line3 = np.sort(p.take[behind & (p.floor > 0.5)][::7])
    deep = np.clip((p.dist - 3) / 9, 0, 1)
    haze = 0.42 * (1 - np.exp(-np.clip(p.dist - 4, 0, None) / 26))
    tone = 200 * np.clip(rel, 0, 1.14) * (0.72 + 0.28 * p.lit)
    tone = tone * (1 - 0.30 * haze) + 176 * 0.30 * haze
    first = 0.55 * p.take + 0.25 * sure + 0.35 * broad  # on the leaves
    later = 0.62 * sure + 0.16 * p.take + 0.36 * broad - 0.10 * ridge  # then as in the photos
    out = []
    for n, (show, back) in enumerate(zip(SHOW, FAR)):
        mix_ = (0.0, 0.35, 0.75, 1.0, 1.0)[n]
        v = first * (1 - mix_) + later * mix_
        q = np.sort(v[leaf & (p.dist < 6)][::7])
        q2 = np.sort(v[leaf & (p.dist > 9)][::7])
        cut = q[int(len(q) * (1 - show))] * (1 - deep) + q2[int(len(q2) * (1 - back))] * deep
        al = np.clip((v - cut) / 0.13 + 0.3, 0, 1)
        if n == 4:
            al = np.maximum(al, np.clip(sure * 1.5 - 0.1, 0, 1))
        al = np.where(leaf, al * (1 - 0.85 * ridge), 0)
        al = np.where(trunk, np.clip((p.take - (0.62 - 0.07 * n)) / 0.16, 0, 1) * (0.25 + 0.17 * n), al)
        # the wood far behind gets softer and paler
        veil = soft(p.g, 1 + 1.1 * n) * (1 - 0.10 * (n + 1)) + 172 * 0.10 * (n + 1)
        lies = np.clip((p.take - line3[int(len(line3) * (1 - min(0.9, back)))]) / 0.2, 0, 1) * p.floor * 0.8
        g = np.where(behind, veil * (1 - lies) + 178 * lies, np.where(trunk, 176, tone))
        al = np.where(behind, 1.0, al)
        out.append((g, np.clip(al, 0, 1)))
    return out


def inside(shape, pts, r):
    m = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(q) for q in pts], fill=255)
    return soft(np.asarray(m, float) / 255, r)


def branch():
    a = np.asarray(Image.open(SRC / "twig.jpg").convert("L"), float)[:1800, :1140]
    k = 2.926
    keep = inside(a.shape, [(x * k, y * k) for x, y in ((-9, -9), (236, -9), (246, 60), (205, 140), (290, 185), (296, 215), (255, 300), (350, 340), (345, 395), (384, 520), (355, 570), (150, 615), (60, 520), (-9, 470))], 4)
    back = soft(np.maximum(a, 120), 40)
    al = np.clip((back * 0.70 - a) / 26, 0, 1) * keep
    g = 12 + np.clip(a - 20, 0, 90) * 0.62
    save("snowtwig", Image.merge("LA", (Image.fromarray(np.clip(g, 0, 255).astype("uint8")), Image.fromarray((al * 255).astype("uint8")))), (0, 610))
    # a thin snow on the upper sides of the needles, in two steps
    white = np.asarray(Image.open(SRC / "pads.jpg").convert("L"), float)
    u = soft(np.clip(al - down(al, 9), 0, 1), 2) + 0.5 * np.clip(soft(al, 9) - 0.35, 0, 1)
    rng = np.random.default_rng(3)
    lump = np.asarray(Image.fromarray((rng.uniform(0, 255, (60, 38))).astype("uint8")).resize((a.shape[1], a.shape[0]), Image.Resampling.BICUBIC), float) / 255
    real = white[420:760, 120:430]  # the grain of the snow, laid side by side and turned over, so that no seam is seen
    real = np.tile(np.block([[real, real[:, ::-1]], [real[::-1], real[::-1, ::-1]]]), (3, 2))[: a.shape[0], : a.shape[1]]
    for n, cut in ((1, 0.62), (2, 0.40), (3, 0.36)):
        q = np.clip((u * 0.9 + 0.5 * lump - cut) / 0.12, 0, 1) * np.clip(soft(al, 2) * 2, 0, 1)
        if n == 3:  # a heavy load: the snow stands up over the needles
            high = q.copy()
            for k in range(3, 14, 2):
                high = np.maximum(high, np.vstack([q[k:], np.zeros((k, q.shape[1]))]))
            q = np.clip((soft(high, 3) - 0.46) / 0.2, 0, 1)
        shade = np.clip(q - np.vstack([q[14:], np.zeros((14, q.shape[1]))]), 0, 1)  # darker at its lower edge
        s = 150 + 52 * lump + 1.0 * (real - soft(real, 14)) - 84 * soft(shade, 4)
        save(f"snowtwig-white-{n}", Image.merge("LA", (Image.fromarray(np.clip(s, 0, 255).astype("uint8")), Image.fromarray((np.round(q * 15) * 17).astype("uint8")))), (0, 610))
        if n == 3:
            for c, (x0, y0, x1, y1) in enumerate(((470, 1020, 830, 1300), (180, 1050, 480, 1420), (760, 1240, 1080, 1560), (440, 520, 800, 740)), 1):
                gy, gx = np.mgrid[0 : y1 - y0, 0 : x1 - x0]
                far = np.hypot((gx - (x1 - x0) / 2) / ((x1 - x0) / 2), (gy - (y1 - y0) / 2) / ((y1 - y0) / 2)) + 0.35 * (lump[y0:y1, x0:x1] - 0.5)
                m = np.maximum(q[y0:y1, x0:x1], 0.9 * np.clip((0.62 - far) / 0.1, 0, 1)) * np.clip((0.95 - far) / 0.12, 0, 1)
                save(f"snowclump-{c}", Image.merge("LA", (Image.fromarray(np.clip(s[y0:y1, x0:x1], 0, 255).astype("uint8")), Image.fromarray((m * 255).astype("uint8")))), ((x1 - x0) / 2, (y1 - y0) / 2))
    # powder: small crumbs with the light of that snow, many in the middle and few outside
    snowy = np.tile(white[420:760, 120:430], (2, 2))
    for n in (1, 2, 3):
        w, h = 700, 900
        gy, gx = np.mgrid[0:h, 0:w].astype(float)
        al, g = np.zeros((h, w)), np.full((h, w), 205.0)
        for _ in range(6500):
            y = h * np.clip(rng.beta(2.2, 1.6), 0, 1)
            x = w / 2 + rng.normal() * (55 + 0.10 * y)
            r = min(8, 0.8 + rng.exponential(1.1))
            i, j = int(x), int(y)
            if not (20 < i < w - 20 and 20 < j < h - 20):
                continue
            b = np.s_[j - 18 : j + 19, i - 18 : i + 19]
            d = np.clip((r + 0.8 - np.hypot(gx[b] - x, (gy[b] - y) * 0.85)) / 1.6, 0, 1) * rng.uniform(0.35, 0.95)
            g[b] = np.where(d > al[b], np.clip(snowy[int(rng.integers(0, 640)), int(rng.integers(0, 600))], 175, 235) * 0.8 + 24, g[b])
            al[b] = np.maximum(al[b], d)
        cloud = soft(al, 26) * 1.5
        al = np.maximum(al, np.clip(cloud, 0, 0.8))
        fall = np.clip(np.minimum(np.minimum(gx, w - gx) / 90, np.minimum(gy, h - gy) / 90), 0, 1)
        save(f"snowpowder-{n}", Image.merge("LA", (Image.fromarray(np.clip(g, 0, 255).astype("uint8")), Image.fromarray((np.round(al * fall * 30) / 30 * 255).astype("uint8")))), (w / 2, h / 2))


def leaf():
    img, _ = part("icy-snow-near-1")
    g, a = (np.asarray(v, float) for v in img.split())
    y, x = np.unravel_index(np.argmax(soft(a, 3)[40:-40, 40:-40]), a[40:-40, 40:-40].shape)
    c = a[y + 12 : y + 69, x + 12 : x + 69]
    c = c * np.clip((26 - np.hypot(*(np.mgrid[0:57, 0:57] - 28))) / 8, 0, 1)
    c = Image.fromarray(np.clip(c / c.max() * 245, 0, 255).astype("uint8")).resize((228, 228), Image.Resampling.BICUBIC)
    save("snowblob", Image.merge("LA", (Image.new("L", c.size, 226), c)), (114, 114))
    img, pin = part("rainleaf-3")
    g, a = (np.asarray(v, float) for v in img.split())
    save("snowleaf", Image.merge("LA", (Image.fromarray(np.clip(g * 0.50, 0, 255).astype("uint8")), Image.fromarray(a.astype("uint8")))), pin)
    al = a / 255
    rng = np.random.default_rng(8)
    lump = np.asarray(Image.fromarray(rng.uniform(0, 255, (9, 14)).astype("uint8")).resize(img.size, Image.Resampling.BICUBIC), float) / 255
    # the grains: snow of near.jpg that gets thin, as it is there. The veins and the edge of the leaf stay free
    near = np.asarray(Image.open(SRC / "near.jpg").convert("L"), float)[820 : 820 + a.shape[0], 330 - 330 : 330 - 330 + a.shape[1]]
    near = near / np.maximum(soft(near, 60), 40)
    vein = np.clip((soft(g, 1.5) - soft(g, 9)) / 14, 0, 1)
    rim = np.clip((0.97 - soft(al, 7)) / 0.3, 0, 1)
    grain = near - soft(near, 3)
    t = 0.55 * lump + 2.2 * grain + 0.5 * (soft(near, 3) - 1) - 0.30 * vein - 0.42 * rim
    line = np.sort(t[al > 0.5])
    for n, show in enumerate((0.10, 0.36, 0.64), 1):
        q = np.clip((t - line[int(len(line) * (1 - show))]) / 0.10, 0, 1) * al
        s = 196 * np.clip(near, 0.7, 1.2)
        save(f"snowleaf-{n}", Image.merge("LA", (Image.fromarray(np.clip(s, 0, 240).astype("uint8")), Image.fromarray((np.round(q * 15) * 17).astype("uint8")))), pin)


def falling():
    """Sheets with many flakes of `icy-snow-*`. Below and to the right each flake has a grey side, so that it shows before white ground too."""
    rng = np.random.default_rng(31)
    for kind, copies, big in (("far", 7, 1.0), ("mid", 6, 1.0), ("near", 5, 1.0)):
        for n in (1, 2):
            al = np.zeros((1720, 2060))
            for c in range(copies):
                img, _ = part(f"icy-snow-{kind}-{rng.integers(1, 4)}")
                a = np.asarray(img.getchannel(1), float) / 255
                a = np.vstack([a, a[::-1] if c % 2 else a[:, ::-1]])
                a = np.roll(a[:, ::-1] if rng.random() < 0.5 else a, (int(rng.integers(0, 1720)), int(rng.integers(0, 2060))), (0, 1))
                al = np.maximum(al, a)
            k = {"far": 2, "mid": 4, "near": 8}[kind]
            grey = np.roll(soft(al, k / 2), (k, k // 2), (0, 1)) * 0.75
            g = np.where(al > grey * 0.9, 232, 74)
            g = soft(g, 1)
            save(f"snowfall-{kind}-{n}", Image.merge("LA", (Image.fromarray((np.round(g / 8) * 8).clip(0, 255).astype("uint8")), Image.fromarray((np.round(np.maximum(al, grey) * 30) / 30 * 255).astype("uint8")))), (1030, 860))


def main():
    falling()
    leaf()
    branch()
    p = wood()
    save("snowwood", Image.fromarray(np.clip(p.g, 0, 255).astype("uint8")), (M, M))
    for n, (g, a) in enumerate(snow(p), 1):
        g = np.where(a > 0.02, np.round(g / 6) * 6, 200)
        save(f"snowwood-{n}", Image.merge("LA", (Image.fromarray(np.clip(g, 0, 255).astype("uint8")), Image.fromarray((np.round(a * 12) / 12 * 255).astype("uint8")))), (M, M))


if __name__ == "__main__":
    main()
