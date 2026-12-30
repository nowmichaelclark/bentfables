"""The horse on the roof, for scenes/quiet-roof-horse (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/roof_horse.py

It reads, in ~/.cache/bentfables/sources/walk, `vane.jpg` (Smithsonian American Art Museum 1986.65.358, the horse) and
photos from iNaturalist: `ridge2.jpg` (673778733, the roof), `land2.jpg` (132213537, the fields and the sky), `herd9.jpg`
(708161444, the herd), `herd87.jpg` (129758649, the tall grass) and `mare.jpg` (627953887, a wild horse from near), with
their masks (`bent cut mask`). It writes the figures `roofhorse-*`:

- `turn-<n>`: the horse turned round its rod, 5 degrees more in each. `head-0`: its head from near; in `head-1` to
  `head-8` a light runs over it. `glow-<n>`: the light of a wave on its side. `breath`: the spot of a warm breath on it.
- `rod`, `collar`, `rope-<wind>-<n>`: the wind goes from the left (0) to the right (20). The rope is `rope-length`.
- `ridge`, `land`, `storm`, `flash` (its sky in a lightning), `far` (the land out of focus), `field` (the ground before the legs of the herd), `herd-<n>`.
- `pack-<n>`: the meadow with one wave of wind that runs through it. `wave-<n>`: many waves, a loop. `green`: the meadow
  out of focus. `bank`, `tuft`, `earth`. `mare`: the wild horse from near.
- `mid`, `near-0`, `near-1`, `wisp`: grass that runs past, from the tufts `clover-tuft-<name>` of `rabbit_owl.py`.
"""

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from hermit import sand  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160


def load(name):
    return np.asarray(Image.open(SRC / f"{name}.jpg").convert("L"), float)


def mask(name):
    pic = Image.open(SRC / f"{name}.jpg")
    return np.asarray(Image.open(SRC / f"{name}-mask.png").convert("L").resize(pic.size, Image.Resampling.BICUBIC), float) / 255


def scaled(a, k):
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize((round(a.shape[1] * k), round(a.shape[0] * k)), Image.Resampling.LANCZOS), float)


def spot(a, box, dx, dy=0):
    """Cover a small thing (a bird, a mast) with the picture beside it."""
    x0, y0, x1, y1 = box
    h, w = a.shape
    m = shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 5, (w, h))
    return a * (1 - m) + np.roll(a, (-dy, -dx), (0, 1)) * m


def land():
    """Wide fields under a big sky (`land2.jpg`), without the mast, the storks and the car in it."""
    a = load("land2")
    a = spot(a, (1748, 465, 1830, 525), -140)
    a = spot(a, (1800, 690, 1845, 775), 0, -95)
    a = spot(a, (415, 795, 470, 835), 0, -45)
    a = spot(a, (820, 885, 905, 925), 130)
    a = spot(a, (1240, 915, 1330, 955), -130)
    return scaled(a, W / a.shape[1])[:H]


def ridge():
    """The roof (`ridge2.jpg`) without the owl on it, and its mask along the ridge."""
    a = load("ridge2")
    h, w = a.shape
    s = blur(a, 2)
    edge = np.array([np.argmax(s[560:, x] < 150) + 560 for x in range(w)], float)
    owl = (np.arange(w) > 955) & (np.arange(w) < 1150)
    x = np.arange(w)
    edge[owl] = np.interp(x[owl], x[~owl], edge[~owl])
    # Under the owl its feet lie on the tile: the tile goes on from its right side.
    feet = shape([(960, 735), (1140, 735), (1140, 772), (960, 772)], 4, (w, h))
    a = a * (1 - feet) + np.roll(a, (3, -45), (0, 1)) * feet
    m = np.clip((np.arange(h)[:, None] - edge[None, :] - 2) / 2 + 0.5, 0, 1)
    a = np.where((np.arange(h)[:, None] < edge[None, :] + 22) & (a > 105), 78.0, a)  # no sky on the tiles
    return a, m, edge


def meadow():
    """The tall grass (`herd87.jpg`) without the three horses and the fence."""
    a = load("herd87")
    h, w = a.shape
    m = mask("herd87")
    gone = np.clip(blur(m, 12) * 6, 0, 1)
    posts = np.zeros((h, w))
    for x in (580, 1070, 1385, 1996):
        posts = np.maximum(posts, shape([(x - 22, 755), (x + 22, 755), (x + 22, 880), (x - 22, 880)], 6, (w, h)))
    wire = shape([(0, 775), (2048, 775), (2048, 800), (0, 800)], 5, (w, h))
    a = sand(a, np.maximum(np.maximum(gone, posts), wire * 0.999), 3, top=60)
    a = spot(a, (915, 790, 1025, 850), 170)
    return scaled(a, W / w)[:H]


def runs(form, seed):
    """Pale lines that rain has left: thin, uneven, and drawn down along the form of the horse (a grey picture)."""
    q = 2
    f = blur(scaled(form, 1 / q), 9)
    h, w = f.shape
    dy, dx = np.gradient(f)
    big = np.hypot(dx, dy)
    n = np.clip(big / (np.percentile(big, 90) + 1e-6), 0, 1)
    ux, uy = dx / np.maximum(big, 1e-6), dy / np.maximum(big, 1e-6)
    # Water falls, but not up a slope: what goes against the form is taken out of its way.
    vx, vy = -0.92 * n * ux * uy, 1 - 0.92 * n * uy * uy
    vx, vy = blur(vx, 4), blur(vy, 4)
    rng = np.random.default_rng(seed)
    drops = (rng.random((h, w)) > 0.9965) * rng.uniform(0.3, 1, (h, w))
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    long = 34 + 46 * np.clip(blur(rng.normal(0, 1, (h, w)), 60) * 60 + 0.5, 0, 1)
    out = np.zeros((h, w))
    x, y = gx.copy(), gy.copy()
    for i in range(80):
        out = np.maximum(out, take(blur(drops, 0.8), np.clip(x, 0, w - 1), np.clip(y, 0, h - 1)) * np.clip(1 - i / long, 0, 1))
        j, k = np.clip(y, 0, h - 1).astype(int), np.clip(x, 0, w - 1).astype(int)
        x, y = x - vx[j, k], y - vy[j, k]
    some = np.clip(blur(rng.normal(0, 1, (h, w)), 45) * 90 + 0.35, 0, 1)
    out = out / np.percentile(out[out > 0.01], 95) * some
    return np.asarray(Image.fromarray(np.clip(out, 0, 1.3).astype(np.float32)).resize(form.shape[::-1], Image.Resampling.BICUBIC), float)


def weather(size, seed, k=1.0):
    """Dull patches, and pale streaks that rain has drawn downward on the rod. `k`: how large the picture is."""
    rng = np.random.default_rng(seed)
    h, w = size

    def cloud(g):
        q = max(1, int(g * k / 3))
        v = blur(rng.normal(0, 1, (h // q + 2, w // q + 2)), 3)
        v = np.asarray(Image.fromarray((v / v.std()).astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC), float)
        return v

    patch = 0.6 * cloud(150) + 0.4 * cloud(45) + 0.3 * cloud(12)
    long = round(110 * k)
    q = np.repeat(blur(rng.normal(0, 1, (h // long + 3, w)), 1.4), long, 0)[:h, :w]
    streak = blur(q, 1.6 * k)
    streak = np.clip(streak / streak.std() - 1.0, 0, 2.2) * np.clip(0.6 + 0.7 * cloud(120), 0, 1)
    return patch, streak


def vane():
    """The horse alone, looking to the left: dull metal with weather on it, lit mostly from above."""
    a, m = load("vane")[:, ::-1], mask("vane")[:, ::-1]
    h, w = a.shape
    x0 = w - 1744
    rod = shape([(x0 - 34, 1562), (x0 + 34, 1562), (x0 + 34, h), (x0 - 34, h)], 1, (w, h))
    m = np.clip((m - 0.1) / 0.8, 0, 1) * (1 - rod)
    slow = blur(a * m, 40) / np.maximum(blur(m, 40), 0.03)
    a = 74 + 0.42 * (slow - 60) + 0.86 * (a - slow)
    a = np.where(a > 120, 120 + 0.45 * (a - 120), a)  # nothing shines much
    # Light from above: what lies under an edge of the horse gets less of it.
    above = blur(np.roll(m, 90, 0), 46)
    a = a * (1.22 - 0.42 * above)
    patch, _ = weather(a.shape, 8, 3.0)
    a = a * (1 + 0.085 * patch) + 20 * runs(np.where(m > 0.5, a, 74), 8)
    return np.clip(a, 14, 215), m, (x0, 1545)


TURNS, THICK = 72, 0.085  # pictures of one whole turn; how thick the horse is against its length
VANE = 0.40  # its size against the photo


def turned(job):
    """The horse turned round its rod by `deg`: two sides and the edge between them, as a solid body."""
    k, deg = job
    global BODY
    if "BODY" not in globals():
        a, m, pin = vane()
        s = 0.8
        q = np.clip(scaled(m, s), 0, 1)
        a = np.clip(scaled(a * m, s) / np.maximum(q, 0.03), 0, 255)
        wide = THICK * a.shape[1] / 2
        soft = np.clip(blur(q, 26) * 2 - 1, 0, 1)  # round toward its edges
        deep = np.sqrt(np.clip(1 - (1 - soft) ** 2, 0, 1)) * wide * (0.45 + 0.55 * np.clip(blur(q, 70) * 2 - 1, 0, 1)) + 7
        BODY = a, q > 0.5, deep, (pin[0] * s, pin[1] * s), s
    a, q, deep, pin, s = BODY
    h, w = a.shape
    size = VANE / s
    out_w, out_h = round(2 * 1780 * VANE), round(h * size) + 4
    over = 2
    th = np.radians(deg)
    c, sn = np.cos(th), np.sin(th)
    gy, gx = np.mgrid[0:h, 0:w]
    x, y = (gx - pin[0])[q].astype(float), gy[q].astype(float)
    tone, d = a[q], deep[q]
    slope_x, slope_y = np.gradient(blur(deep, 3))[1][q], np.gradient(blur(deep, 3))[0][q]
    page, zbuf = np.zeros(out_h * out_w * over * over), np.full(out_h * out_w * over * over, -1e9)
    for t_ in np.linspace(-1, 1, 3 + 2 * int(abs(sn) * 26)):
        # Slices through the body: the outer two are its sides, those between make the edge.
        z = t_ * d
        side = 1.0 if abs(t_) == 1 else 0.0
        px, pz = x * c + z * sn, -x * sn + z * c
        nz = np.sign(t_) * c if side else 0.0
        nx = -slope_x * abs(c) + (np.sign(t_) * sn if side else 0.35)
        light = 0.80 + 0.20 * abs(nz) + 0.10 * np.clip(-nx, -1, 1) - 0.10 * np.clip(slope_y, -1.5, 1.5) * -1
        ink = tone * np.clip(light, 0.4, 1.3) if side else tone * 0.72
        near = 5200 / (5200 - pz)
        ix = np.round((px * near * size + out_w / 2) * over).astype(int)
        iy = np.round(((y - pin[1]) * near + pin[1]) * size * over).astype(int)
        ok = (ix >= 0) & (ix < out_w * over) & (iy >= 0) & (iy < out_h * over)
        at, dz, v = iy[ok] * out_w * over + ix[ok], pz[ok], ink[ok]
        o = np.argsort(dz, kind="stable")
        at, dz, v = at[o], dz[o], v[o]
        best = np.full(len(page), -1e9)
        best[at] = dz
        val = np.zeros(len(page))
        val[at] = v
        win = best > zbuf
        page[win], zbuf[win] = val[win], best[win]
    cover = (zbuf > -1e8).astype(float).reshape(out_h, over, out_w, over)
    page = (page.reshape(out_h, over, out_w, over) * cover).mean((1, 3))
    cover = cover.mean((1, 3))
    ink = page / np.maximum(cover, 1e-3)
    one(f"roofhorse-turn-{k:02d}", np.where(cover < 0.03, 0, ink // 8 * 8), cover, (out_w / 2, pin[1] * size))


def near_vane():
    """Head, neck and mane from near, in the full size of the photo, with a light that runs over them in eight steps."""
    a, m, pin = vane()
    part = np.s_[180:1560, 440:1960]
    a, m = a[part], m[part]
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w]
    m = m * np.clip((w - gx) / 6, 0, 1)
    for k in range(9):
        b = a
        if k:
            mid = -300 + (w + 900) * (k - 1) / 7
            band = np.exp(-(((gx - 0.45 * gy - mid + 300) / 190) ** 2))
            b = a * (0.90 + 0.42 * band) + 10 * band
        one(f"roofhorse-head-{k}", np.where(m < 0.03, 0, np.clip(b, 0, 235) // 7 * 7), m, (pin[0] - 440, pin[1] - 180))


def iron():
    """The rod with its rust, the collar on the ridge, and a loose end of rope in the wind."""
    patch, streak = weather((900, 60), 21, 0.5)
    gy, gx = np.mgrid[0:900, 0:60]
    round_ = np.sqrt(np.clip(1 - ((gx - 30) / 15.0) ** 2, 0, 1))
    m = np.clip(15.5 - np.abs(gx - 30), 0, 1)
    ink = (46 + 46 * round_ - 0.9 * (gx - 30)) * (1 + 0.16 * patch) + 16 * streak
    one("roofhorse-rod", np.clip(ink, 14, 190) // 4 * 4, m, (30, 0))
    gy, gx = np.mgrid[0:120, 0:160]
    wide = np.where(gy < 34, 30, np.where(gy < 92, 40 + (gy - 34) * 0.32, 0))
    m = np.clip(wide - np.abs(gx - 80) + 0.5, 0, 1)
    round_ = np.sqrt(np.clip(1 - ((gx - 80) / np.maximum(wide, 1)) ** 2, 0, 1))
    patch, _ = weather((120, 160), 22, 0.4)
    ink = (34 + 52 * round_ - 0.5 * (gx - 80)) * (1 + 0.18 * patch) * np.where(np.abs(gy - 34) < 3, 0.5, 1) * np.where(np.abs(gy - 12) < 2, 0.6, 1)
    one("roofhorse-collar", np.clip(ink, 10, 170) // 4 * 4, m, (80, 78))
    rope = straight_rope()
    for k in range(21):
        f = (k - 10) / 10  # the wind: 1 blows it out to the right
        for q in range(4):
            gy, gx = np.mgrid[0:700, 0:1400].astype(float)
            page, cover = np.zeros((700, 1400)), np.zeros((700, 1400))
            n, long = 420, 270
            s = np.linspace(0, 1, n)
            ang = 1.42 * np.tanh(1.7 * f) + (0.05 + 0.42 * abs(f)) * s * np.sin(2 * np.pi * (1.15 * s - q / 4))
            x, y = 700 + np.cumsum(np.sin(ang)) * long / n, 160 + np.cumsum(np.cos(ang)) * long / n
            # The rope is one body; at its end its strands go apart, each with the same photo on it.
            lines = [(0, 330, 0.0, 5.2)] + [(322, n - d, b, 1.25) for d, b in ((0, -0.42), (38, -0.20), (12, -0.05), (50, 0.10), (22, 0.27), (4, 0.5))]
            for i0, i1, off, r_ in lines:
                for i in range(i0, i1):
                    u = max(0.0, (i - 322) / 98)
                    side = off * (7 * min(1, u * 5) + 34 * u * u) if off else 0
                    cx, cy = x[i] + side * np.cos(ang[i]), y[i] - side * np.sin(ang[i])
                    x0, y0 = int(cx) - 9, int(cy) - 9
                    wx, wy = gx[y0 : y0 + 19, x0 : x0 + 19], gy[y0 : y0 + 19, x0 : x0 + 19]
                    c = np.clip(r_ + 0.5 - np.hypot(wx - cx, wy - cy), 0, 1)
                    across = ((wx - cx) * np.cos(ang[i]) - (wy - cy) * np.sin(ang[i])) / max(r_, 2)
                    row = np.clip((across * 0.5 + 0.5) * (rope.shape[0] - 1), 0, rope.shape[0] - 1).astype(int)
                    ink = rope[row, int(i * long / n * rope.shape[0] / 10.4) % rope.shape[1]]
                    page[y0 : y0 + 19, x0 : x0 + 19] = page[y0 : y0 + 19, x0 : x0 + 19] * (1 - c) + ink * c
                    cover[y0 : y0 + 19, x0 : x0 + 19] = np.maximum(cover[y0 : y0 + 19, x0 : x0 + 19], c)
            one(f"roofhorse-rope-{k:02d}-{q}", np.where(cover < 0.03, 0, page // 5 * 5), cover, (700, 160))


def layer(name):
    """The largest picture of a figure of the library, and how much it covers."""
    f = max((ROOT / f"assets/{name}/parts").glob("*.png"), key=lambda p: p.stat().st_size)
    la = np.asarray(Image.open(f).convert("LA"), float)
    return la[..., 0], la[..., 1] / 255


def straight_rope():
    """The photographed rope (`rope-length`, John Vachon) laid straight: 24 rows across, its length along."""
    a, m = layer("rope-length")
    deg = 31.0
    turn = lambda v: np.asarray(Image.fromarray(v.astype(np.float32)).rotate(deg, Image.Resampling.BICUBIC, expand=True), float)  # noqa: E731
    a, m = turn(a * m), turn(m)
    x = np.arange(m.shape[1])
    mid = (m * np.arange(m.shape[0])[:, None]).sum(0) / np.maximum(m.sum(0), 1)
    wide = np.median(m.sum(0)[m.sum(0) > 30]) * 0.46
    use = x[m.sum(0) > 1.6 * wide][60:-60]
    rows = np.linspace(-1, 1, 24)[:, None]
    xx = np.broadcast_to(use[None, :], (24, len(use))).astype(float)
    yy = mid[use][None, :] + rows * wide
    v = blur(take(a, xx, yy) / np.maximum(take(m, xx, yy), 0.4), 2.0)
    v = 112 + 0.8 * (v - v.mean())
    v = np.concatenate([v, v[:, ::-1]], 1)
    return np.clip(v * (1.12 - 0.34 * np.abs(rows - 0.0) ** 2 - 0.14 * rows), 26, 205)


def herd():
    """The herd in its two groups, so that each goes with its own step; the ground hides their legs."""
    a, m = load("herd9"), np.clip((mask("herd9") - 0.1) / 0.8, 0, 1)
    x = np.arange(a.shape[1])[None, :]
    for n, side, foot in ((0, x < 1365, (780, 1045)), (1, x >= 1365, (1590, 1080))):
        c = np.clip(scaled(m * side, 0.42), 0, 1)
        b = np.clip(scaled(0.80 * a * m * side, 0.42) / np.maximum(c, 0.02), 0, 235)
        one(f"roofhorse-herd-{n}", np.where(c < 0.03, 0, b // 3 * 3), c, (foot[0] * 0.42, foot[1] * 0.42))
    # The near field begins in front of their legs: a low rise, from the same field.
    b = land()[1340:1700]
    rng = np.random.default_rng(4)
    line = sum(s * (lambda v: v / v.std())(np.convolve(rng.normal(0, 1, W + 600), np.hanning(g), "same")[300:-300]) for g, s in ((90, 3), (16, 2.5), (6, 2)))
    line = line + 1462 - 82 * np.arange(W) / W - 1340
    gy = np.arange(360)[:, None]
    m = np.clip((gy - line[None, :]) / 3 + 0.5, 0, 1) * np.clip((352 - gy) / 60, 0, 1)
    one("roofhorse-field", np.where(m < 0.03, 0, b // 3 * 3), m, (0, 0))


def mare():
    """A wild horse from near (`mare.jpg`): the whole photo's animal with a soft border, its head on a joint, an ear, a lid."""
    a, m = load("mare"), np.clip((mask("mare") - 0.08) / 0.84, 0, 1)
    h, w = a.shape
    a = np.clip(12 + 0.86 * a, 0, 232)
    m = m * np.clip(blur(m, 5) * 2.4 - 0.9, 0, 1)
    # Light of the old background lies along the chin: there the edge takes the tone of the skin beside it.
    core = np.clip(blur(m, 11) * 6 - 5, 0, 1)
    skin = blur(a * core, 16) / np.maximum(blur(core, 16), 0.02)
    low = np.clip((np.arange(h)[:, None] - 760) / 120, 0, 1) * (np.arange(w)[None, :] > 940) * (1 - core)
    a = np.where(low > 0, a * (1 - low) + np.minimum(a, 0.9 * skin) * low, a)
    m = m * (1 - low) + np.clip(blur(m, 4) * 3 - 1.9, 0, 1) * low
    head = shape([(880, -200), (1700, -200), (1700, 500), (1700, 900), (1700, 1330), (1060, 1330), (1010, 1120), (965, 900), (930, 640), (900, 420), (860, 180)], 42, (w, h))
    ear = shape([(1310, 10), (1400, 0), (1425, 110), (1405, 230), (1355, 262), (1300, 200)], 9, (w, h))
    body = m * (1 - np.clip(head * 1.6 - 0.8, 0, 1))
    gy, gx = np.mgrid[0:h, 0:w]
    lid = a[np.clip(gy - 62, 0, h - 1), gx] * 0.96
    lids = [np.clip(1.5 - 1.5 * np.hypot((gx - x) / 50, (gy - y) / 34), 0, 1) for x, y in ((1040, 528), (1384, 505))]
    parts = [("body", None, a, body, (700, 1200), 1), ("head", "body", a, m * head * (1 - ear), (960, 330), 3), ("ear", "head", a, m * ear, (1345, 245), 4),
             ("lid_l", "head", lid, lids[0], (1040, 494), 5), ("lid_r", "head", lid, lids[1] * m, (1384, 471), 5)]
    d = ROOT / "assets/roofhorse-mare"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    out, boxes, k = [], {}, 0.9
    for n, up, ink, q, at, z in parts:
        c = np.clip(scaled(q, k), 0, 1)
        v = np.clip(scaled(ink * q, k) / np.maximum(c, 0.02), 0, 245)
        c = np.where(c < 0.03, 0, c)
        la = Image.merge("LA", (grey(np.where(c > 0, v // 3 * 3, 0)), grey(c * 255)))
        boxes[n] = box = la.getchannel("A").getbbox()
        la.crop(box).save(d / f"parts/{n}.png", optimize=True)
        x, y = at[0] * k, at[1] * k
        part = {"name": n, "file": f"parts/{n}.png", "pin": [int(x - box[0]), int(y - box[1])], "z": z}
        part |= {"parent": up, "at": [int(x - boxes[up][0]), int(y - boxes[up][1])]} if up else {"at": [int(x - box[0]), int(y - box[1])]}
        out.append(part)
    (d / "roofhorse-mare.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "roofhorse-mare", "parts": out}, indent=2) + "\n")


GW, GH, LOOP, PACK = 1120, 840, 22, 22  # the size of the moving grass; pictures of its loop, and of one single wave


def blown(job):
    """The meadow with the wind in it. A wave is a place where the grass leans to the right and turns its pale side up."""
    kind, k = job
    global GRASS
    if "GRASS" not in globals():
        GRASS = np.asarray(Image.fromarray(meadow().astype(np.float32)).resize((GW, GH), Image.Resampling.LANCZOS), float)
    gy, gx = np.mgrid[0:GH, 0:GW].astype(float)
    deep = np.clip((gy - 40) / (GH - 40), 0, 1)  # 0 far, 1 near
    long = 190 + 520 * deep  # the length of a wave: far ones look short
    bent = 60 * np.sin(gy / 97.0) + 26 * np.sin(gy / 31.0 + gx / 210.0)
    if kind == "wave":
        ph = (gx + bent) / long - k / LOOP + 1.1 * np.sin(gy / 150.0)
        s = 0.5 + 0.5 * np.sin(2 * np.pi * ph)
        s = s**1.6
        size = 0.75 + 0.25 * np.sin(2 * np.pi * (gx / 900.0 + gy / 300.0))
        s = s * size
    else:
        mid = -420 + (GW + 840) * k / (PACK - 1)
        s = np.exp(-(((gx + bent + 0.5 * (gy - 450) - mid) / (150 + 150 * deep)) ** 2)) * 1.1
    lean = s * (3 + 21 * deep)
    drop = s * (1 + 6 * deep)
    b = take(GRASS, np.clip(gx - lean, 0, GW - 1), np.clip(gy - drop, 0, GH - 1))
    b = b * (0.93 + 0.20 * s) + 5 * s
    write(f"roofhorse-{kind}-{k:02d}", grey(np.clip(b, 0, 238) // 7 * 7), [0, 0])


def streams():
    """The grass that runs past, from real tufts: `mid` stands behind the legs, `near-0` and `near-1` are close to us and
    out of focus, `wisp` is one thick tuft. Each strip fits its own end. The light in `mid` lies in three waves."""
    tufts = [layer(f"clover-tuft-{n}") for n in ("tall", "field", "heads", "arch")]

    def strip(seed, w, h, tips, size, many, tones, soft, way, rows):
        """`tips`: how far down the tufts begin; `size`: their scale; `tones`: dark to light; `way`: the blur of the run."""
        rng = np.random.default_rng(seed)
        ink, cover = np.zeros((h, w)), np.zeros((h, w))
        for row in range(rows):
            for q in range(many):
                a, m = tufts[rng.integers(4)]
                k = rng.uniform(*size)
                a, m = scaled(a * m, k), np.clip(scaled(m, k), 0, 1)
                a = a / np.maximum(m, 0.05)
                if rng.random() < 0.5:
                    a, m = a[:, ::-1], m[:, ::-1]
                tone = rng.uniform(*tones)
                fine = a - blur(a * m, 14) / np.maximum(blur(m, 14), 0.05)
                a = np.clip(tone + 1.5 * fine + rng.uniform(-6, 6), 8, 236)
                x0 = int((q + rng.uniform(-0.3, 0.3)) * w / many)
                y0 = int(tips + rng.uniform(-0.5, 0.5) * 0.10 * h + row * 0.20 * h)
                hh = min(a.shape[0], h - y0)
                if hh < 8 or y0 < 0:
                    continue
                at = (x0 + np.arange(a.shape[1])) % w
                c = m[:hh]
                ink[y0 : y0 + hh][:, at] = ink[y0 : y0 + hh][:, at] * (1 - c) + a[:hh] * c
                cover[y0 : y0 + hh][:, at] = 1 - (1 - cover[y0 : y0 + hh][:, at]) * (1 - c)
        n = 60
        pad = lambda v: np.pad(v, ((0, 0), (n, n)), "wrap")  # noqa: E731
        c = blur(pad(cover), soft)
        v = blur(pad(ink), soft)
        if way > 1:
            box = np.ones(way) / way
            c, v = (np.apply_along_axis(lambda z: np.convolve(z, box, "same"), 1, u) for u in (c, v))
        c, v = c[:, n:-n], v[:, n:-n]
        return v / np.maximum(c, 0.03), np.clip(c, 0, 1)

    gx = np.arange(2880)[None, :]
    a, c = strip(31, 2880, 640, 70, (0.24, 0.40), 17, (128, 170), 1.6, 5, 4)
    wave = 0.5 + 0.5 * np.sin(2 * np.pi * (3 * gx / 2880 + 0.12 * np.sin(np.arange(640)[:, None] / 70.0)))
    a = a * (0.80 + 0.42 * wave**1.5)
    # Where a wave is, the grass bows: the whole tuft goes down a little.
    yy, xx = np.mgrid[0:640, 0:2880].astype(float)
    dip = 26 * wave
    a, c = take(a, xx, np.clip(yy - dip, 0, 639)), take(c, xx, np.clip(yy - dip, 0, 639))
    deep = np.clip((yy - 330) / 120, 0, 1)
    c = 1 - (1 - c) * (1 - deep)
    a = np.where(c > 0.03, np.clip(a, 0, 238), 0)
    full = blur(a, 30)
    a = np.where((deep > 0) & (a < 40), full, a)
    one("roofhorse-mid", np.where(c < 0.03, 0, a // 5 * 5), np.where(c < 0.03, 0, c), (0, 70))
    for n, (size, tones, soft, way) in enumerate((((0.34, 0.52), (62, 190), 3.4, 15), ((0.62, 0.90), (38, 150), 6.5, 23))):
        a, c = strip(41 + n, 1440, 420, 60, size, 11 - 4 * n, tones, soft, way, 3)
        one(f"roofhorse-near-{n}", np.where(c < 0.03, 0, np.clip(a, 0, 236) // 4 * 4), np.where(c < 0.03, 0, c), (0, 60))
    rng = np.random.default_rng(52)
    ink, cover = np.zeros((620, 1100)), np.zeros((620, 1100))
    for q in range(16):
        a, m = tufts[int(rng.integers(4))]
        k = min(rng.uniform(0.38, 0.62), 1000 / a.shape[1])
        a, m = scaled(a * m, k), np.clip(scaled(m, k), 0, 1)
        a = np.clip(rng.uniform(48, 138) + 1.4 * (a / np.maximum(m, 0.05) - 90), 10, 232)
        u = rng.uniform(-1, 1)
        x0 = int(550 + u * 300 - a.shape[1] / 2)
        y0 = int(40 + 300 * abs(u) ** 1.6 + 150 * (q / 16))
        x0, hh = int(np.clip(x0, 20, max(20, 1080 - a.shape[1]))), min(a.shape[0], 620 - y0)
        s = np.s_[y0 : y0 + hh, x0 : x0 + a.shape[1]]
        ink[s] = ink[s] * (1 - m[:hh]) + a[:hh] * m[:hh]
        cover[s] = 1 - (1 - cover[s]) * (1 - m[:hh])
    gy, gx = np.mgrid[0:620, 0:1100]
    box = np.ones(27) / 27
    c, v = (np.apply_along_axis(lambda z: np.convolve(z, box, "same"), 1, blur(u, 5)) for u in (cover, ink))
    c = np.clip(c * 1.15, 0, 1)
    one("roofhorse-wisp", np.where(c < 0.03, 0, np.clip(v / np.maximum(c / 1.15, 0.03), 0, 236) // 4 * 4), np.where(c < 0.03, 0, c), (550, 60))


def glow():
    """The light of a passing wave on the horse (its side view, `turn-00`): on head and neck, on the back, on the croup.
    And `breath`: the dull spot that warm breath leaves on cold metal."""
    a, m = layer("roofhorse-turn-00")
    rig = json.loads((ROOT / "assets/roofhorse-turn-00/roofhorse-turn-00.rig.json").read_text())
    pin = rig["parts"][0]["pin"]
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w]
    slow = blur(a * m, 7) / np.maximum(blur(m, 7), 0.03)
    up = np.clip((slow - 52) / 46, 0.12, 1)  # what already looks to the sky takes more of it
    ink = np.clip(a * 1.62 + 26, 0, 226)
    for n, (x, y, rx, ry) in enumerate(((0.27, 0.22, 0.20, 0.34), (0.52, 0.48, 0.17, 0.20), (0.78, 0.50, 0.19, 0.24))):
        zone = np.exp(-(((gx - x * w) / (rx * w)) ** 2) - ((gy - y * h) / (ry * h)) ** 2)
        c = np.clip(m * zone * up * 1.1, 0, 0.92) * (m > 0.6)
        one(f"roofhorse-glow-{n}", np.where(c < 0.03, 0, ink // 5 * 5), np.where(c < 0.03, 0, c), tuple(pin))
    gy, gx = np.mgrid[0:170, 0:240]
    rng = np.random.default_rng(6)
    rough = blur(rng.normal(0, 1, (170, 240)), 14)
    d = np.hypot((gx - 120) / 92, (gy - 85) / 60) + 0.10 * rough / rough.std()
    c = 0.72 * np.clip(1.35 - 1.2 * d, 0, 1) ** 1.1
    one("roofhorse-breath", np.where(c < 0.03, 0, 168.0), np.where(c < 0.03, 0, c), (120, 85))


def blades():
    """The rise before the herd in the meadow, the tuft at the foot of the rod, and the earth there."""
    rng = np.random.default_rng(15)
    # The bank of grass before the herd: it lies exactly on the same meadow.
    a = np.asarray(Image.fromarray(meadow().astype(np.float32)).resize((GW, GH), Image.Resampling.LANCZOS), float) * 0.93
    a = np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC), float)
    line = sum(s * (lambda v: v / v.std())(np.convolve(rng.normal(0, 1, W + 600), np.hanning(g), "same")[300:-300]) for g, s in ((300, 8), (40, 7), (9, 9)))
    gy = np.arange(H)[:, None]
    m = np.clip((gy - 826 - line[None, :]) / 12 + 0.5, 0, 1) * np.clip((1010 - gy) / 70, 0, 1)
    one("roofhorse-bank", np.where(m < 0.03, 0, a // 3 * 3), m, (0, 0))
    a = meadow()
    part = a[1180:1700, 1080:1920]
    h, w = part.shape
    gy, gx = np.mgrid[0:h, 0:w]
    m = np.clip((gy - 318 - 10 * np.sin(gx / 37.0)) / 26 + 0.5, 0, 1)
    tone = np.ones((h, w))
    for c in rng.uniform(90, w - 90, 420):  # single blades, thin and bowed
        tall = rng.uniform(70, 270) * (1 - 0.6 * abs(c - w / 2) / (w / 2))
        bow, wide, y0 = rng.uniform(-0.55, 0.75), rng.uniform(1.6, 3.4), rng.uniform(300, 380)
        shade = rng.uniform(0.72, 1.06)
        for s in np.linspace(0, 1, int(tall / 2)):
            px, py, r_ = c + bow * tall * 0.5 * s * s, y0 - tall * s, wide * (1 - 0.85 * s)
            x0, x1, y1, y2 = int(px - 5), int(px + 6), int(py - 5), int(py + 6)
            if x0 < 0 or y1 < 0 or x1 >= w or y2 >= h:
                continue
            q = np.clip(r_ + 0.5 - np.hypot(gx[y1:y2, x0:x1] - px, gy[y1:y2, x0:x1] - py), 0, 1)
            m[y1:y2, x0:x1] = np.maximum(m[y1:y2, x0:x1], q)
            tone[y1:y2, x0:x1] = np.where(q > 0.3, shade, tone[y1:y2, x0:x1])
    m = m * np.clip((w / 2 - np.abs(gx - w / 2)) / 170, 0, 1) * np.clip((h - gy) / 120, 0, 1)
    ink = blur(part, 3) * tone
    one("roofhorse-tuft", np.where(m < 0.03, 0, np.clip(ink, 0, 235) // 3 * 3), m, (w / 2, 330))
    m = 0.62 * np.clip(1.15 - np.hypot((gx - w / 2) / 170, (gy - 330) / 46), 0, 1) ** 1.2  # dark earth where the rod went in
    one("roofhorse-earth", np.where(m < 0.03, 0, 34.0), np.where(m < 0.03, 0, m), (w / 2, 330))


def storm():
    a = land()
    slow = blur(a, 50)
    b = 40 + 0.62 * (slow - 150) + 1.5 * (a - slow)
    b = np.where(np.arange(H)[:, None] > 1230, 0.26 * a, np.clip(b, 6, 120))
    s = np.clip((np.arange(H)[:, None] - 1190) / 60, 0, 1)
    b = np.clip(b * (1 - s) + 0.24 * a * s, 4, 120)
    small = np.asarray(Image.fromarray(b.astype(np.float32)).resize((W // 2, H // 2), Image.Resampling.BICUBIC), float)
    noise = np.random.default_rng(3).normal(0, 1.2, small.shape)
    write("roofhorse-storm", grey((small + noise) // 2 * 2), [0, 0])
    # The same sky for the moment of a lightning: pale behind the clouds, the land still dark.
    c = np.clip(118 + 0.55 * (slow - 150) + 1.6 * (a - slow), 40, 205) * (1 - s) + 0.36 * a * s
    c = np.asarray(Image.fromarray(c.astype(np.float32)).resize((W // 2, H // 2), Image.Resampling.BICUBIC), float)
    write("roofhorse-flash", grey((c + noise) // 3 * 3), [0, 0])
    write("roofhorse-black", grey(np.full((54, 72), 3.0)), [0, 0])
    c = land()
    c = np.asarray(Image.fromarray(blur(c, 26).astype(np.float32)).resize((W // 2, H // 2), Image.Resampling.BICUBIC), float)
    write("roofhorse-far", grey((c + noise) // 2 * 2), [0, 0])
    c = meadow()
    c = np.asarray(Image.fromarray(blur(c, 22).astype(np.float32)).resize((W // 2, H // 2), Image.Resampling.BICUBIC), float)
    write("roofhorse-green", grey((c + noise) // 2 * 2), [0, 0])


def main():
    a = land()
    write("roofhorse-land", grey(a // 2 * 2), [0, 0])
    a, m, edge = ridge()
    k = W / a.shape[1]
    a, m = scaled(a[560:], k), np.clip(scaled(m[560:], k), 0, 1)
    one("roofhorse-ridge", np.where(m < 0.03, 0, np.clip(a * 1.25 + 8, 0, 240) // 3 * 3), m, (1440, (edge[1024] - 560) * k))
    near_vane()
    iron()
    herd()
    mare()
    blades()
    streams()
    storm()
    with Pool(3) as pool:
        pool.map(blown, [("wave", k) for k in range(LOOP)] + [("pack", k) for k in range(PACK)], chunksize=3)
        pool.map(turned, [(k, 360 * k / TURNS) for k in range(TURNS)], chunksize=3)
    glow()


if __name__ == "__main__":
    main()
