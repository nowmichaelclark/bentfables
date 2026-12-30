"""The horse on the roof, for scenes/quiet-roof-horse (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/roof_horse.py

It reads, in ~/.cache/bentfables/sources/walk, `vane.jpg` (Smithsonian American Art Museum 1986.65.358, the horse) and
photos from iNaturalist: `ridge2.jpg` (673778733, the roof), `land2.jpg` (132213537, the fields and the sky), `herd9.jpg`
(708161444, the herd), `herd87.jpg` (129758649, the tall grass) and `mare.jpg` (627953887, a wild horse from near), with
their masks (`bent cut mask`). It writes the figures `roofhorse-*`:

- `turn-<n>`: the horse turned round its rod, 5 degrees more in each. `head-0`: its head from near; in `head-1` to
  `head-8` a light runs over it. `rod`, `collar`, `rope-<wind>-<n>`: the wind goes from the left (0) to the right (20).
- `ridge`, `land`, `storm`, `far` (the land out of focus), `field` (the ground before the legs of the herd), `herd-<n>`.
- `pack-<n>`: the meadow with one wave of wind that runs through it. `wave-<n>`: many waves, a loop. `green`: the meadow
  out of focus. `blades`: near grass that runs past. `bank`, `tuft`, `earth`. `mare`: the wild horse from near.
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


def weather(size, seed, k=1.0):
    """Dull patches, and pale streaks that rain has drawn downward. `k`: how large the picture is."""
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
    patch, streak = weather(a.shape, 8, 3.0)
    a = a * (1 + 0.085 * patch) + 11 * streak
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
    patch, _ = weather((700, 1400), 23, 0.3)
    for k in range(21):
        f = (k - 10) / 10  # the wind: 1 blows it out to the right
        for q in range(4):
            gy, gx = np.mgrid[0:700, 0:1400].astype(float)
            page, cover = np.zeros((700, 1400)), np.zeros((700, 1400))
            n = 420
            s = np.linspace(0, 1, n)
            ang = 1.42 * np.tanh(1.7 * f) + (0.05 + 0.42 * abs(f)) * s * np.sin(2 * np.pi * (1.15 * s - q / 4))
            x, y = 700 + np.cumsum(np.sin(ang)) * 400 / n, 160 + np.cumsum(np.cos(ang)) * 400 / n
            for i in range(n):
                r_ = 8.5 if i < n - 34 else 8.5 + 7 * (i - n + 34) / 34
                x0, x1, y0, y1 = int(x[i] - r_ - 3), int(x[i] + r_ + 4), int(y[i] - r_ - 3), int(y[i] + r_ + 4)
                d = np.hypot(gx[y0:y1, x0:x1] - x[i], gy[y0:y1, x0:x1] - y[i])
                c = np.clip(r_ + 0.5 - d, 0, 1) * (1 if i < n - 34 else np.clip(0.9 - 0.7 * np.random.default_rng(i).random(d.shape), 0, 1))
                across = ((gx[y0:y1, x0:x1] - x[i]) * np.cos(ang[i]) - (gy[y0:y1, x0:x1] - y[i]) * np.sin(ang[i])) / r_
                lay = 0.5 + 0.5 * np.sin(i * 0.55 + across * 2.2)  # the strands of the rope
                ink = (92 + 62 * lay) * (1 - 0.34 * across)
                page[y0:y1, x0:x1] = page[y0:y1, x0:x1] * (1 - c) + ink * c
                cover[y0:y1, x0:x1] = np.maximum(cover[y0:y1, x0:x1], c)
            one(f"roofhorse-rope-{k:02d}-{q}", np.where(cover < 0.03, 0, page // 5 * 5), cover, (700, 160))


def herd():
    """The herd in its two groups, so that each goes with its own step; the ground hides their legs."""
    a, m = load("herd9"), np.clip((mask("herd9") - 0.1) / 0.8, 0, 1)
    x = np.arange(a.shape[1])[None, :]
    for n, side, foot in ((0, x < 1365, (780, 1045)), (1, x >= 1365, (1590, 1080))):
        c = np.clip(scaled(m * side, 0.42), 0, 1)
        b = np.clip(scaled(0.80 * a * m * side, 0.42) / np.maximum(c, 0.02), 0, 235)
        one(f"roofhorse-herd-{n}", np.where(c < 0.03, 0, b // 3 * 3), c, (foot[0] * 0.42, foot[1] * 0.42))
    # A low wave of the field before their legs, from the same field.
    b = land()[1500:1760]
    rng = np.random.default_rng(4)
    line = sum(s * (lambda v: v / v.std())(np.convolve(rng.normal(0, 1, W + 600), np.hanning(g), "same")[300:-300]) for g, s in ((90, 4), (16, 5), (6, 4)))
    gy = np.arange(260)[:, None]
    m = np.clip((gy - 40 - line[None, :]) / 3 + 0.5, 0, 1) * np.clip((250 - gy) / 60, 0, 1)
    one("roofhorse-field", np.where(m < 0.03, 0, b // 3 * 3), m, (0, 40))


def mare():
    """A wild horse from near (`mare.jpg`): the whole photo's animal with a soft border, its head on a joint, an ear, a lid."""
    a, m = load("mare"), np.clip((mask("mare") - 0.08) / 0.84, 0, 1)
    h, w = a.shape
    a = np.clip(12 + 0.86 * a, 0, 232)
    m = m * np.clip(blur(m, 5) * 2.4 - 0.9, 0, 1)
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


def blades():
    """Grass near us, out of focus: a long strip that fits its own end, to run past; and the tuft at the foot of the rod."""
    a = meadow()[1130:1790]
    a = np.concatenate([a, a[::-1]], 0)  # tall enough to fill the picture below
    a = np.concatenate([a, a[:, ::-1]], 1)  # its mirror makes the ends match
    a = np.asarray(Image.fromarray(a.astype(np.float32)).resize((2880, 660), Image.Resampling.LANCZOS), float)
    h, w = a.shape
    rng = np.random.default_rng(15)

    def run(v, n):  # it runs past: drawn out along its way
        v = np.pad(v, ((0, 0), (n, n)), "wrap")
        s = np.pad(np.cumsum(v, 1), ((0, 0), (1, 0)))
        return ((s[:, n:] - s[:, :-n]) / n)[:, n // 2 : n // 2 + w]

    # A coarse grain of stalks, so that one sees it run.
    grain = blur(rng.normal(0, 1, (h, w)), 3)
    a = a + 13 * grain / grain.std()
    b = run(blur(np.pad(a, ((0, 0), (60, 60)), "wrap"), 3)[:, 60:-60], 46)
    edge = np.convolve(np.tile(rng.normal(0, 1, w), 3), np.hanning(130), "same")[w : 2 * w]
    fine = np.convolve(np.tile(rng.normal(0, 1, w), 3), np.hanning(40), "same")[w : 2 * w]
    line = 150 + 26 * edge / edge.std() + 14 * fine / fine.std()
    gy = np.arange(h)[:, None]
    m = run(np.clip((gy - line[None, :]) / 60 + 0.5, 0, 1), 46)
    ink = 150 + 1.25 * (b - 150) - 0.05 * gy
    one("roofhorse-blades", np.where(m < 0.03, 0, np.clip(ink, 0, 235) // 3 * 3), m, (0, 150))
    # The bank of grass before the herd: it lies exactly on the same meadow.
    a = np.asarray(Image.fromarray(meadow().astype(np.float32)).resize((GW, GH), Image.Resampling.LANCZOS), float) * 0.93
    a = np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC), float)
    line = sum(s * (lambda v: v / v.std())(np.convolve(rng.normal(0, 1, W + 600), np.hanning(g), "same")[300:-300]) for g, s in ((300, 8), (40, 7), (9, 9)))
    gy = np.arange(H)[:, None]
    m = np.clip((gy - 1320 - line[None, :]) / 26 + 0.5, 0, 1) * np.clip((1560 - gy) / 90, 0, 1)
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
    storm()
    with Pool(3) as pool:
        pool.map(blown, [("wave", k) for k in range(LOOP)] + [("pack", k) for k in range(PACK)], chunksize=3)
        pool.map(turned, [(k, 360 * k / TURNS) for k in range(TURNS)], chunksize=3)


if __name__ == "__main__":
    main()
