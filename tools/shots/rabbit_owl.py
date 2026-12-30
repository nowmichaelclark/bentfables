"""The rabbit, the owl and the clover (B-057): one rabbit from three, one owl from two.

    ~/.cache/bentfables/venv/bin/python tools/shots/rabbit_owl.py

It reads the photos in ~/.cache/bentfables/sources/rabbitowl (iNaturalist, see
THIRD-PARTY-NOTICES.md) and their masks by BiRefNet-lite (MIT), NAME-mask.png.
A name after the script makes one group only: branch, rabbit, run, clover, owl, fern, lawn.

    clover-rabbit-low, -half, -high, -face    four poses of one rabbit, with -ear, -nose, -chew, -lid, -lip as sheets of their own
    clover-rabbit-run-1, -2, -3               three phases of its leap
    clover-perch-look                         the owl on its branch: the whole photo
    clover-perch-empty, -limb, -owl-lean      the same tree without the owl, its branch, the owl
    clover-owl-up, -down, -shade-up, -down    the owl flies, and its shadow
    clover-tall, -head, -stalk                the clover, its flower, what is left of it
    clover-fern, clover-lawn-*                a dark fern, four lawns
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = Path("~/.cache/bentfables/sources/rabbitowl").expanduser()
# pale blurred stalks before the rabbit: (half width, points)
STALKS = {
    "74.1": [(17, [(672, 1022), (800, 1062), (925, 1112), (1060, 1168), (1190, 1226)]), (20, [(372, 1272), (560, 1312), (764, 1334)]), (20, [(1222, 764), (1330, 832), (1424, 884)]), (18, [(420, 1000), (490, 974), (590, 984)])],
    "74.2": [(20, [(640, 530), (730, 598), (800, 652)]), (33, [(850, 676), (920, 712), (1080, 802), (1190, 890), (1290, 990)]), (17, [(640, 746), (770, 850), (912, 962)]), (17, [(972, 575), (985, 640), (1020, 690)]),
             (22, [(1064, 750), (1062, 670), (1084, 606)]), (22, [(1160, 670), (1250, 652), (1330, 710), (1430, 806)])],
    "74.3": [(13, [(1150, 712), (1300, 710), (1450, 704), (1625, 702)]), (30, [(1150, 690), (1290, 778), (1370, 826), (1470, 866)]), (14, [(500, 842), (600, 806), (710, 788)])],
    "74.0": [(17, [(640, 890), (720, 958), (887, 1077), (1000, 1132), (1095, 1172), (1210, 1250), (1345, 1350)]), (14, [(738, 1154), (800, 1200), (862, 1250)]), (15, [(1088, 620), (1086, 740), (1076, 870)]), (20, [(1376, 952), (1330, 990), (1280, 1034)])],
}


def grey(v):
    return Image.fromarray(np.clip(v, 0, 255).astype("uint8"))


def soft(a, r):
    """A soft copy of any size: three means each way."""
    a, n = np.asarray(a, float), max(1, round(r))
    for ax in (0, 1) * 3:
        q = np.moveaxis(a, ax, 0)
        c = np.cumsum(np.pad(q, ((n + 1, n), (0, 0)), mode="edge"), 0)
        a = np.moveaxis((c[2 * n + 1 :] - c[: -2 * n - 1]) / (2 * n + 1), 0, ax)
    return a


def photo(name):
    a = np.asarray(Image.open(SRC / f"{name}.jpg").convert("L"), float)
    return a, np.asarray(Image.open(SRC / f"{name}-mask.png"), float) / 255


def take(a, y, x):
    return a[np.clip(np.round(y).astype(int), 0, a.shape[0] - 1), np.clip(np.round(x).astype(int), 0, a.shape[1] - 1)]


def clean(name, a, m):
    """The fur goes on where a stalk lies: its fine part comes from right beside it, its tone from both sides."""
    a = a.copy()
    for w, pts in STALKS.get(name, ()):
        gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
        best, nx, ny = np.full(a.shape, 1e9), np.zeros(a.shape), np.zeros(a.shape)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            ln = np.hypot(x1 - x0, y1 - y0)
            u = np.clip(((gx - x0) * (x1 - x0) + (gy - y0) * (y1 - y0)) / ln**2, 0, 1)
            d = np.hypot(gx - x0 - u * (x1 - x0), gy - y0 - u * (y1 - y0))
            on = d < best
            best[on], nx[on], ny[on] = d[on], -(y1 - y0) / ln, (x1 - x0) / ln
        f = np.clip((w + 7 - best) / 8, 0, 1) * (m > 0.5)
        free = (m > 0.6) * (best > w + 5)
        tone = soft(a * free, 16) / np.maximum(soft(free.astype(float), 16), 1e-3)
        good = soft(free.astype(float), 16) > 0.02
        fine = a - tone
        k = 2 * w + 12
        one, two = take(fine, gy + ny * k, gx + nx * k), take(fine, gy - ny * k, gx - nx * k)
        ok1, ok2 = take(free.astype(float), gy + ny * k, gx + nx * k), take(free.astype(float), gy - ny * k, gx - nx * k)
        side = ((gx - gx[0, 0]) * nx + (gy) * ny) * 0
        use = np.where(ok1 >= ok2, one * ok1, two * ok2) + side
        new = tone + use
        f = f * good
        a = a * (1 - f) + new * f
    return a


def save(name, g, m, pin, box=None):
    h, w = m.shape
    if box is None:
        ys, xs = np.nonzero(m > 0.02)
        box = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(w, xs.max() + 5), min(h, ys.max() + 5))
    x0, y0, x1, y1 = box
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    img = Image.merge("LA", (grey(g[y0:y1, x0:x1]), grey(m[y0:y1, x0:x1] * 255)))
    img.save(d / "parts/body.png", optimize=True)
    part = {"name": "body", "file": "parts/body.png", "pin": [round(float(pin[0] - x0), 1), round(float(pin[1] - y0), 1)], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")
    print(name, img.size)


def area(shape, pts, r):
    from PIL import ImageDraw

    m = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(r)), float) / 255


def biggest(m):
    """Only the largest piece of a mask: bits of straw beside the animal go."""
    k = 8
    small = m[::k, ::k] > 0.35
    lab, n, best = np.zeros(small.shape, int), 0, (0, 0)
    for y, x in zip(*np.nonzero(small)):
        if lab[y, x]:
            continue
        n += 1
        todo, size = [(y, x)], 0
        lab[y, x] = n
        while todo:
            v, u = todo.pop()
            size += 1
            for q, p in ((v + 1, u), (v - 1, u), (v, u + 1), (v, u - 1)):
                if 0 <= q < small.shape[0] and 0 <= p < small.shape[1] and small[q, p] and not lab[q, p]:
                    lab[q, p] = n
                    todo.append((q, p))
        best = max(best, (size, n))
    keep = np.kron((lab == best[1]).astype(float), np.ones((k, k)))[: m.shape[0], : m.shape[1]]
    keep = np.pad(keep, ((0, m.shape[0] - keep.shape[0]), (0, m.shape[1] - keep.shape[1])), mode="edge")
    return m * np.clip(soft(keep, 7) * 3, 0, 1)


def warp(a, dx, dy):
    """The picture a, each pixel taken from (x - dx, y - dy)."""
    gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
    x, y = np.clip(gx - dx, 0, a.shape[1] - 1.001), np.clip(gy - dy, 0, a.shape[0] - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


# name: photo, the place on the ground (pin), the ears (outline, where they turn), the eye (x, y, half width, half height), nose, jaw
POSES = {
    "low": ("74.2", (980, 1010), [([(1190, 300), (1240, 212), (1330, 205), (1410, 280), (1405, 480), (1372, 512), (1310, 590), (1250, 575), (1195, 440)], (1300, 545))], (1449, 677, 44, 36), (1592, 820), (1519, 846)),
    "half": ("74.3", (900, 1215), [([(1135, 300), (1160, 210), (1240, 198), (1315, 235), (1350, 420), (1345, 500), (1290, 572), (1240, 588), (1200, 545), (1145, 430)], (1265, 545))], (1425, 633, 46, 36), (1611, 742), (1523, 802)),
    "high": ("74.1", (900, 1390), [([(1110, 300), (1150, 205), (1215, 130), (1270, 115), (1360, 150), (1375, 480), (1330, 520), (1285, 560), (1225, 600), (1175, 520), (1120, 420)], (1270, 540))], (1405, 668, 46, 40), (1585, 798), (1493, 864)),
    "face": ("74.0", (930, 1480), [([(1025, 300), (1055, 215), (1120, 205), (1205, 330), (1222, 480), (1195, 525), (1130, 562), (1055, 470)], (1175, 530)), ([(1250, 505), (1272, 380), (1340, 265), (1440, 215), (1482, 300), (1455, 450), (1375, 545), (1330, 578), (1270, 525)], (1310, 540))], None, (1245, 793), (1245, 846)),
}


def rabbit(only=None):
    for pose, (name, pin, ears, eye, nose, jaw) in POSES.items():
        if only and pose not in only:
            continue
        a, m = photo(name)
        a, m = clean(name, a, m), biggest(m)
        g = np.clip((a - 12) * 1.06, 0, 255)
        body = m.copy()
        gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
        for i, (pts, turn) in enumerate(ears, 1):
            save(f"clover-rabbit-{pose}-ear-{i}", g, m * area(a.shape, pts, 5), turn)
            cx, cy = turn
            inner = [(cx + (x - cx) * 0.98, y - 34 * np.clip((y - (cy - 170)) / 170, 0, 1)) for x, y in pts]  # under the ear the fur goes on a little
            grown = [(cx + (x - cx) * 1.35, cy + (y - cy) * 1.12 if y < cy - 60 else y - 34) for x, y in pts]
            body *= 1 - np.maximum(area(a.shape, inner, 4), area(a.shape, grown, 4) * (gy < cy - 90))
        save(f"clover-rabbit-{pose}", g, body, pin)
        for i, (ax, ay) in enumerate(((0, -6), (-3, 5)), 1):  # the nose
            far = np.hypot(gx - nose[0], gy - nose[1])
            f = np.exp(-((far / 30) ** 2))
            b = np.clip((78 - far) / 24, 0, 1)
            save(f"clover-rabbit-{pose}-nose-{i}", warp(g, ax * f, ay * f), warp(body, ax * f, ay * f) * b, pin)
        lip = body * area(a.shape, [(1160, 812), (1160, 838), (1197, 852), (1245, 861), (1277, 850), (1300, 824), (1308, 812)], 1.5) * np.clip((gy - 812) / 14, 0, 1)
        if pose == "face":
            save("clover-rabbit-face-lip-4", g, lip, pin)
        for i, (ax, ay) in enumerate(((3, 6), (-3, 10), (-5, 4)), 1):  # the jaw goes round when it chews
            far = np.hypot((gx - jaw[0]) / 1.35, gy - jaw[1])
            f = np.exp(-((far / 44) ** 2))
            b = np.clip((118 - far) / 34, 0, 1)
            save(f"clover-rabbit-{pose}-chew-{i}", warp(g, ax * f, ay * f), warp(body, ax * f, ay * f) * b, pin)
            if pose == "face":  # the lip, once more, to lie over a stem
                save(f"clover-rabbit-face-lip-{i}", warp(g, ax * f, ay * f), warp(lip, ax * f, ay * f), pin)
        if eye:
            x, y, rx, ry = eye
            for i, shut in enumerate((0.5, 0.9), 1):  # the fur over the eye comes down, and the eye gets low
                u = np.clip(1 - ((gx - x) / rx) ** 2, 0, 1) ** 0.5
                top, bot = y - ry * u, y + ry * u * 0.86
                lid = top + (bot - top) * shut
                src = np.where(gy < lid, top - (top - (gy - 0) + (lid - top)) * 0 - (lid - gy) * 0.55, top + (gy - lid) * (bot - top) / np.maximum(bot - lid, 1))
                src = np.where((gy >= top) & (gy <= bot) & (u > 0), src, gy)
                b = np.clip((1.12 - np.hypot((gx - x) / rx, (gy - y) / ry)) / 0.10, 0, 1)
                save(f"clover-rabbit-{pose}-lid-{i}", warp(g, 0 * gx, gy - src), b * body, pin)


def run():
    """Three phases of the leap, turned over so that it goes to the right, in the tone of the other photos."""
    ref, rm = photo("74.1")
    r = np.clip((ref - 12) * 1.06, 0, 255)[rm > 0.9]
    for i, (name, pin) in enumerate((("47.1", (640, 930)), ("47.2", (1190, 890)), ("47.3", (980, 1010))), 1):
        a, m = photo(name)
        m = biggest(m)
        on = m > 0.9
        v = (a - a[on].mean()) / a[on].std()
        g = np.clip(v * r.std() * 0.95 + r.mean(), 4, 245)
        save(f"clover-rabbit-run-{i}", g[:, ::-1], m[:, ::-1], (a.shape[1] - pin[0], pin[1]))


def clover():
    a, m = photo("clover138")
    m = biggest(m) * (1 - area(m.shape, [(1052, 240), (1536, 240), (1536, 820), (1230, 770), (1196, 650), (1120, 575), (1058, 540), (1040, 400)], 3))  # a leaf that the photo cuts off
    m = m * (1 - area(m.shape, [(590, 1888), (640, 1888), (760, 1925), (868, 1985), (868, 2047), (590, 2047)], 1))  # a straw
    gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
    ball = np.clip((1.0 - np.hypot((gx - 790) / 372, (gy - 572) / 350)) / 0.03, 0, 1)
    lit = np.clip((soft(a, 2) - 112) / 30, 0, 1)
    core = np.clip((0.80 - np.hypot((gx - 780) / 372, (gy - 590) / 368)) / 0.06, 0, 1)
    head = np.clip(np.maximum(core, ball * lit), 0, 1) * m
    stem = area(a.shape, [(905, 900), (970, 880), (1000, 1000), (1015, 1300), (1030, 1600), (1040, 2047), (935, 2047), (935, 1500), (930, 1200), (918, 1000)], 2) * np.clip(m * 1.5, 0, 1)
    g = np.clip(a * 1.02, 0, 250)
    save("clover-tall", g, m, (985, 2040))
    save("clover-head", g, np.maximum(head, stem * (gy < 1420)), (960, 1400))
    rest = m * (1 - np.clip(soft(head, 3) * 2.5, 0, 1))
    rest *= ~((gy < 905) & (np.hypot((gx - 790) / 400, (gy - 580) / 400) < 1))
    # what is left after the bite: the leaf that hung on the flower is gone, and the two others get a round upper edge
    up = lambda pts: [(90 + 2 * x, 598 + 2 * y) for x, y in pts]  # noqa: E731
    rest *= 1 - area(a.shape, up([(-20, -10), (205, -10), (205, 142), (-20, 150)]), 1)
    rest *= 1 - area(a.shape, up([(190, 130), (190, 178), (212, 164), (235, 160), (258, 168), (272, 196), (281, 200), (290, 178), (308, 164), (330, 160), (356, 168), (376, 182), (386, 158), (386, 130)]), 1)
    save("clover-stalk", g, rest, (985, 2040))


def owl():
    for name, new, pin in (("267.0", "clover-owl-up", (920, 620)), ("267.2", "clover-owl-down", (1010, 560))):
        a, m = photo(name)
        m = biggest(m)
        save(new, np.clip((a - 16) * 0.72, 0, 235), np.clip((m - 0.12) / 0.8, 0, 1), pin)
        k = 4  # its shadow on the ground: soft, and small
        low = soft(np.pad(m, 60), 14)[::k, ::k]
        save(new.replace("owl-", "owl-shade-"), low * 0, low, ((pin[0] + 60) / k, (pin[1] + 60) / k))


def branch():
    """The owl's place: the whole photo in the light of dusk. For the second one the owl is a figure of its own, and the sky goes on behind it."""
    for name, new, box in (("273.5", "clover-perch-look", (228, 0, 2048, 1365)), ("273.7", "clover-perch-empty", (0, 0, 1820, 1365))):
        a, m = photo(name)
        dusk = lambda v: np.clip(8 + 172 * (v / 235) ** 1.2, 0, 225)  # noqa: E731
        if new.endswith("empty"):
            m = biggest(m)
            save("clover-owl-lean", dusk(a) * 1.0, np.clip((m - 0.1) / 0.8, 0, 1), (1180, 830))
            tone, limb = a.copy(), area(a.shape, [(322, 800), (420, 770), (560, 735), (700, 760), (800, 742), (900, 700), (1000, 700), (1110, 770), (1290, 850), (1290, 1000), (1215, 1180), (1130, 1190), (1100, 1050), (1000, 1010), (980, 1180), (850, 1190), (840, 1020), (700, 1040), (560, 1060), (420, 1110), (322, 1090)], 1)
            limb *= np.clip((205 - soft(a, 1)) / 24, 0, 1) * np.clip((np.arange(a.shape[1])[None, :] - 322) / 10, 0, 1)
            limb = biggest(limb) * (1 - np.clip(m * 1.3, 0, 1))
            save("clover-limb", dusk(tone), limb, (330, 930))
            wide = np.clip(np.maximum(soft(m, 5), soft(limb, 4)) * 6, 0, 1) * np.maximum(np.clip((np.arange(a.shape[1])[None, :] - 330) / 14, 0, 1), m)
            hole = [(238, 172), (340, 172), (470, 222), (775, 298), (985, 412), (1005, 650), (830, 785), (640, 790), (380, 718), (238, 690)]
            wide = np.maximum(wide, area(a.shape, [(1.5 * x, 1.5 * y) for x, y in hole], 3))  # ends of twigs that the owl hid
            sky = (a > 188) * (wide < 0.05)
            low = a[::8, ::8] * 0
            w8, s8 = sky[::8, ::8].astype(float), (a * sky)[::8, ::8]
            fill, done = low.copy(), np.zeros(low.shape)
            for rad in (3, 8, 20, 50):
                k = soft(w8, rad)
                new_ = soft(s8, rad) / np.maximum(k, 1e-4)
                on = (done == 0) & (k > 0.03)
                fill[on], done[on] = new_[on], 1
            fill = np.asarray(Image.fromarray(soft(fill, 3).astype(np.float32)).resize((a.shape[1], a.shape[0]), Image.Resampling.BICUBIC), float)
            grain = a[1020:1300, 1420:1720] - soft(a[1020:1300, 1420:1720], 8)
            grain = np.tile(np.block([[grain, grain[:, ::-1]], [grain[::-1], grain[::-1, ::-1]]]), (3, 4))[: a.shape[0], : a.shape[1]]
            a = a * (1 - wide) + (fill + grain) * wide
        x0, y0, x1, y1 = box
        save(new, dusk(a), np.ones(a.shape), (x0, y0), box)


def lawn():
    """The strip of grass of the library as three lawns: many rows, one behind the other, each a little smaller and darker.
    Only the half of the strip that is no mirror image. Between the blades of an upper edge one can look through."""
    img = Image.open(ROOT / "assets/grass-photo-long/parts/body.png").convert("LA").crop((0, 0, 2593, 808))
    g, al = (np.asarray(v, float) for v in img.split())
    on = np.clip(al / 255, 0, 1)
    low = soft(g * on, 45) / np.maximum(soft(on, 45), 1e-2)
    y = np.arange(808)[:, None]
    flat = 124 + (g - low) * 0.66
    gap = np.clip((flat - 38 - 120 * np.clip((420 - y) / 400, 0, 1)) / 34, 0, 1)
    top = on * np.where(y < 420, np.maximum(gap, np.clip((y - 200) / 220, 0, 1) ** 2), 1)
    # name: width, height, the size of the first and the last row, how dark it is far away
    for name, w, h, k0, k1, far, seed in (("wide", 2200, 980, 0.09, 0.48, 0.62, 3), ("near", 2200, 860, 0.18, 0.56, 0.66, 8), ("high", 2200, 1240, 0.08, 0.36, 0.70, 11), ("front", 2200, 420, 0.44, 0.60, 1.0, 5)):
        rng = np.random.default_rng(seed)
        tone, seen, k = np.zeros((h + 500, w)), np.zeros((h + 500, w)), k0
        while True:
            hh, ww = round(808 * k), round(2593 * k)
            small = [np.asarray(Image.fromarray(v.astype(np.float32)).resize((ww, hh), Image.Resampling.LANCZOS), float) for v in (flat, top)]
            base = (h + 40) * (k - k0) / (k1 - k0) + 100 * k
            j, x = round(ww * 0.16), -int(rng.integers(0, ww))
            ramp = np.minimum(1, np.minimum(np.arange(ww) + 1, np.arange(ww)[::-1] + 1) / j)[None, :]
            light = far + (1 - far) * ((k - k0) / (k1 - k0)) ** 0.6
            while x < w:
                turned = rng.random() < 0.5
                gg, aa = (v[:, ::-1] if turned else v for v in small)
                lift = np.interp(np.arange(ww), np.linspace(0, ww, 9), rng.uniform(-60, 60, 9) * k)
                yy = np.arange(hh)[:, None] + lift[None, :]
                pick = lambda v, yy=yy: v[np.clip(yy.round().astype(int), 0, hh - 1), np.arange(ww)[None, :]] * (yy >= 0)  # noqa: E731
                x0, x1, y0 = max(0, x), min(w, x + ww), round(base)
                if x1 > x0 and y0 < h + 500 - hh:
                    s = np.s_[:, x0 - x : x1 - x]
                    al_ = np.clip(pick(aa) * ramp, 0, 1)[s]
                    d = np.s_[y0 : y0 + hh, x0:x1]
                    tone[d] = tone[d] * (1 - al_) + pick(gg)[s] * light * al_
                    seen[d] = seen[d] * (1 - al_) + al_
                x += ww - j
            if base > h:
                break
            k *= 1.075
        patch = np.asarray(Image.fromarray(rng.uniform(0, 1, (7, 11)).astype(np.float32)).resize((w, h + 500), Image.Resampling.BICUBIC), float)
        save(f"clover-lawn-{name}", tone / np.maximum(seen, 0.02) * (1.02 + 0.30 * patch), seen, (w / 2, 0), (0, 0, w, h))


def fern():
    """The fern of the library as one picture, dark, for before the eye."""
    d = ROOT / "assets/fern-rosette"
    page = Image.new("LA", (1484, 1680), (0, 0))
    for p in sorted(json.loads((d / "fern-rosette.rig.json").read_text())["parts"], key=lambda p: p.get("z", 0)):
        img = Image.open(d / p["file"]).convert("LA")
        page.paste(img, (round(p["at"][0] - p["pin"][0]), round(p["at"][1] - p["pin"][1])), img.getchannel(1))
    cut = Image.fromarray(np.uint8(255 * area((1680, 1484), [(410, -20), (715, -20), (715, 300), (640, 480), (540, 480), (480, 330)], 1)))
    page.paste((0, 0), (0, 0), cut)  # a leaf that the photo cuts off
    under = page.transpose(Image.Transpose.FLIP_LEFT_RIGHT).rotate(17, center=(716, 700))  # a second fern behind it, for the gaps
    dim = Image.merge("LA", (under.getchannel(0).point(lambda v: v * 0.7), under.getchannel(1)))
    page = Image.alpha_composite(dim.convert("RGBA"), page.convert("RGBA")).convert("LA")
    g, a = (np.asarray(v, float) for v in page.split())
    save("clover-fern", 6 + 84 * (g / 255) ** 1.5, a / 255, (768, 1678))


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        for n in sys.argv[1:]:
            globals()[n]()
        sys.exit()
    branch()
    rabbit()
    run()
    clover()
    owl()
    fern()
    lawn()
