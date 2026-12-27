"""The first snow comes into the wood of the skunk film (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/snowwood.py

The wood is baked once as one picture of the stage, because it does not move:
rows of leaf banks (rows.py), the trunks of the walk, and `walk-wood-2` behind.

- `snowwood`: the wood before the snow.
- `snowwood-1` to `-5`: only the snow, each one a little more than the last. It
  lies where it would lie: on the upper edges and the bright upper sides of the
  leaves, first far away, then near. Dark gaps stay. Its patches and its grain
  are those of middle.jpg, slope.jpg and near.jpg (real thin snow on leaves). The trunks get a thin line
  on the left side only.
- `snowpowder-1` to `-3`: crumbs of falling snow in the tones of pads.jpg (real
  snow on a hemlock).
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
    img = Image.open(d / p["file"]).convert("LA")
    return img, p["pin"]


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
        if kind == 1 and dist != 4.98:  # the ground goes up and down
            m = (x - px + np.arange(img.width) - 1440) * dist / F
            up = hill(m, dist) * F / dist
            more = int(np.abs(up).max()) + 2  # room above, so that no row gets a straight upper edge
            q = np.pad(np.asarray(img), ((more, 0), (0, 0), (0, 0)))
            y -= more
            row = np.clip(np.arange(q.shape[0])[:, None] + np.round(up).astype(int), 0, q.shape[0] - 1)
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
    r2, used = random.Random(77), []
    for z, what in sorted(things, key=lambda q: -q[0]):
        d = z
        y = HOR + F * (EYE - ground(z) - 0.10 * np.sin(z * 0.9)) / d
        if what == "row":
            kind = "far" if d > 10 else "wide" if d > 3.6 else "big"
            ppm, wide, _ = KINDS[kind]
            n, u, flip = rr.choice((1, 2)), rr.uniform(-0.5, 0.5), rr.random() < 0.5
            if kind != "far":  # the same leaf must not stand behind itself in the next rows
                m = wide / ppm
                for _ in range(400):
                    n, u, flip = r2.choice((1, 2, 3) if kind == "big" else (1, 2)), r2.uniform(-0.5, 0.5), r2.random() < 0.5
                    if not any(q == (kind, n, flip) and q2 - z < 3 and abs((u * m - c + m / 2) % m - m / 2) < 0.7 for q, q2, c in used):
                        break
                used.append(((kind, n, flip), z, u * m))
            img, pin = part(f"bank-{kind}-{n}")
            k = F / d / ppm
            step = wide * k
            x = 1440 + u * step
            while x - step / 2 > -M:
                x -= step
            while x - step / 2 < W + M:
                p.lay(img, pin, x, y, k, flip, d, 1)
                x += step
        else:
            name, ppm, X, _, flip = what
            img, pin = part(f"walk-tree-{name}")
            p.lay(img, pin, 1440 + X * F / d, y + (0.05 - float(hill(X, d))) * F / d, F / d / ppm, flip, d, 2)
    # a hole between two rows, through which the far wood looks: the row above goes on there
    row = np.arange(p.g.shape[0])[:, None] * np.ones((1, p.g.shape[1]), int)
    last = np.maximum.accumulate(np.where(p.kind == 1, row, -1), 0)
    ys, xs = np.nonzero((p.kind == 0) & (last >= 0))
    from_ = np.clip(2 * last[ys, xs] - ys, 0, None)  # its mirror picture
    from_ = np.where(p.kind[from_, xs] == 1, from_, last[ys, xs])
    print("holes between the rows:", len(ys), "pixels")
    for v in (p.g, p.take, p.dist, p.kind, p.lit):
        v[ys, xs] = v[from_, xs]
    # leaves lie over the end of the big root, which the photo cuts off
    for i in range(26):
        n = r2.choice((1, 2, 3, 4))
        img, pin = part(f"bank-leaf-{n}")
        img = img.rotate(r2.uniform(0, 360), Image.Resampling.BICUBIC, expand=True)
        img = img.resize((img.width, round(img.height * r2.uniform(0.45, 0.8))), Image.Resampling.LANCZOS)
        u = i / 25
        x, y = 2700 - 230 * u + r2.gauss(0, 22), 1478 + 95 * u + r2.gauss(0, 16)
        p.lay(img, (img.width / 2, img.height / 2), x, y, 0.21 * r2.uniform(0.8, 1.25) * (1.5 if n == 4 else 1), False, 4.98, 1)
    dim = np.clip((p.dist - 9) / 6, 0, 1) * (p.kind == 1)
    p.g = p.g * (1 - dim) + soft(p.g, 2) * dim
    return p


# The real snow: (photo, x0, y0, x1, y1 of it, width and height on the stage, middle x, upper y, turned over)
REAL = [("middle", 0, 30, 1536, 250, 1700, 210, 460, 850, 0), ("middle", 0, 30, 1536, 250, 1700, 210, 2250, 850, 1), ("slope", 40, 1660, 1200, 2048, 1500, 330, 1400, 940, 1), ("slope", 0, 1700, 1230, 2048, 1500, 300, 260, 1000, 0), ("slope", 0, 1700, 1230, 2048, 1500, 300, 2640, 1000, 1),
        ("slope", 0, 1560, 1230, 2048, 1650, 470, 1180, 1130, 0), ("slope", 60, 1600, 1230, 2048, 1650, 480, 2380, 1160, 1), ("slope", 0, 1560, 1230, 2048, 1800, 640, 180, 1230, 1), ("slope", 0, 1560, 1230, 2048, 1800, 640, 2700, 1400, 0),
        ("slope", 60, 1600, 1230, 2048, 1700, 600, 1060, 1290, 1), ("slope", 0, 1580, 1230, 2048, 1700, 600, 2150, 1330, 0),
        ("middle", 0, 1300, 1536, 2048, 1250, 640, 260, 1640, 0), ("middle", 0, 1300, 1536, 2048, 1250, 640, 2480, 1640, 1), ("near", 480, 860, 1420, 1420, 1150, 660, 960, 1610, 0), ("near", 1000, 780, 2048, 1440, 1250, 680, 1930, 1600, 1), ("near", 130, 480, 2048, 1536, 1200, 655, 1725, 1338, 0)]
# plain snow (from middle.jpg) over too large dark places: middle x and y on the stage, half width, half height
HEAPS = [(2350, 1960, 230, 170), (2430, 1790, 120, 80), (1330, 2060, 210, 105), (1190, 1800, 90, 70)]
# plants that were not there before the snow: (photo, x0, y0, x1, y1, and where the snow comes from that covers them)
COVER = [("middle", 560, 1560, 900, 1890, -310, -20), ("middle", 1150, 1230, 1480, 1530, -330, 260), ("middle", 1230, 1880, 1420, 2048, -420, -150)]


def real(shape):
    """The snow of the photos, laid together: its light (1 is plain snow), and how surely it is snow."""
    light_, sure, weight = np.ones(shape), np.full(shape, 0.6), np.zeros(shape)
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
        f = np.clip((side * 1.6 - rag * 0.8 - 0.06) / 0.16 + (rel - 1) * 0.8, 0, 1) * np.clip(side / 0.04, 0, 1)  # one photo lies over the other: mixed, their leaves look like ghosts
        X, Y = round(x - w / 2) + M, y + M
        a0, b0, a1, b1 = max(0, X), max(0, Y), min(shape[1], X + w), min(shape[0], Y + h)
        box, src = np.s_[b0:b1, a0:a1], np.s_[b0 - Y : b1 - Y, a0 - X : a1 - X]
        light_[box] = light_[box] * (1 - f[src]) + rel[src] * f[src]
        sure[box] = sure[box] * (1 - f[src]) + s[src] * f[src]
        weight[box] = np.maximum(weight[box], f[src])
    photo = np.asarray(Image.open(SRC / "middle.jpg").convert("L"), float)
    photo = photo / np.maximum(soft(photo, 9), 40)  # only the fine grain
    near = np.ones((760, 1000))  # plain snow, laid from many ragged pieces, so that nothing repeats
    for _ in range(420):
        x0, y0, x1, y1 = 170, 1500, 600, 1800
        size = 150
        i, j = int(rng.integers(x0, x1 - size)), int(rng.integers(y0, y1 - size))
        q = photo[j : j + size, i : i + size][:, :: int(rng.choice((1, -1)))]
        gy, gx = np.mgrid[0:size, 0:size]
        f = np.clip((0.92 - np.hypot(gx - 75, gy - 75) / 75 + (q - 1) * 0.6) / 0.3, 0, 1)
        i, j = int(rng.integers(0, 1000 - size)), int(rng.integers(0, 760 - size))
        near[j : j + size, i : i + size] = near[j : j + size, i : i + size] * (1 - f) + q * f
    near = np.clip(near, 0.82, 1.15)
    for i, (x, y, rx, ry) in enumerate(HEAPS):
        h, w = 2 * round(ry * 1.6), 2 * round(rx * 1.6)
        gy, gx = np.mgrid[0:h, 0:w].astype(float)
        rag = np.asarray(Image.fromarray(rng.uniform(0, 255, (max(3, h // 45), max(3, w // 45))).astype("uint8")).resize((w, h), Image.Resampling.BICUBIC), float) / 255
        q = near[40 + 9 * i : 40 + 9 * i + h, 60 + 31 * i : 60 + 31 * i + w]
        far = np.hypot((gx - w / 2) / rx, (gy - h / 2) / ry) + (rag - 0.5) * 0.7
        f = np.clip((1 - far) / 0.16 + (q - 1) * 3, 0, 1) * np.clip((1.12 - far) / 0.08, 0, 1)
        shade = 0.95 - 0.16 * np.clip((gy - h / 2) / ry, -0.3, 1)
        X, Y = x - w // 2 + M, y - h // 2 + M
        a0, b0, a1, b1 = max(0, X), max(0, Y), min(shape[1], X + w), min(shape[0], Y + h)
        box, src = np.s_[b0:b1, a0:a1], np.s_[b0 - Y : b1 - Y, a0 - X : a1 - X]
        light_[box] = light_[box] * (1 - f[src]) + (q * shade)[src] * f[src]
        sure[box] = sure[box] * (1 - f[src]) + f[src]
    low = weight[M + 960 : M + 2160, M : -M]
    print("ground with no photo of snow over it:", round(float((low < 0.5).mean()) * 100, 2), "%")
    return light_, sure


def snow(p):
    rel, sure = real(p.g.shape)
    leaf, trunk, behind = p.kind == 1, p.kind == 2, p.kind == 0
    rng = np.random.default_rng(4)
    h, w = p.g.shape
    broad = np.asarray(Image.fromarray(rng.uniform(0, 255, (h // 70, w // 130)).astype("uint8")).resize((w, h), Image.Resampling.BICUBIC), float) / 255
    line3 = np.sort(p.take[behind & (p.floor > 0.5)][::7])
    deep = np.clip((p.dist - 3) / 9, 0, 1)
    haze = 0.42 * (1 - np.exp(-np.clip(p.dist - 4, 0, None) / 26))
    tone = 200 * np.clip(rel, 0, 1.14) * (0.72 + 0.28 * p.lit)
    tone = tone * (1 - 0.30 * haze) + 176 * 0.30 * haze
    first = 0.55 * p.take + 0.25 * sure + 0.35 * broad  # on the leaves
    later = 0.62 * sure + 0.16 * p.take + 0.36 * broad  # then as in the photos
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
        al = np.where(leaf, al, 0)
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


def powder():
    rng = np.random.default_rng(3)
    white = np.asarray(Image.open(SRC / "pads.jpg").convert("L"), float)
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
    near = np.asarray(Image.open(SRC / "near.jpg").convert("L"), float)[930:1170, 600:1020]
    near = np.block([[near, near[:, ::-1]], [near[::-1], near[::-1, ::-1]]])
    near = np.tile(near, (2, 2))[: a.shape[0], : a.shape[1]]
    near = near / np.maximum(soft(near, 60), 40)
    vein = np.clip((soft(g, 1.5) - soft(g, 9)) / 14, 0, 1)
    rim = np.clip((0.97 - soft(al, 7)) / 0.3, 0, 1)
    grain = near - soft(near, 3)
    t = 0.80 * lump + 1.5 * grain + 0.5 * (soft(near, 3) - 1) - 0.34 * vein - 0.30 * rim
    line = np.sort(t[al > 0.5])
    for n, show in enumerate((0.10, 0.36, 0.60), 1):
        q = np.clip((t - line[int(len(line) * (1 - show))]) / 0.42, 0, 1) * al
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
    powder()
    p = wood()
    save("snowwood", Image.fromarray(np.clip(p.g, 0, 255).astype("uint8")), (M, M))
    for n, (g, a) in enumerate(snow(p), 1):
        g = np.where(a > 0.02, np.round(g / 6) * 6, 200)
        save(f"snowwood-{n}", Image.merge("LA", (Image.fromarray(np.clip(g, 0, 255).astype("uint8")), Image.fromarray((np.round(a * 12) / 12 * 255).astype("uint8")))), (M, M))


if __name__ == "__main__":
    main()
