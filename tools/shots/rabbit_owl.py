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
    clover-fern, clover-tuft-*                a dark fern, tufts of grass
    clover-wide-*, -high-*, -near-*           meadows of the tufts: the edge at the wood, behind the rabbit, before it
    clover-leaf                               the pale leaf that falls
    clover-dusk, clover-shade                 the evening, the shade under the rabbit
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


def biggest(m, k=8):
    """Only the largest piece of a mask: bits of straw beside the animal go."""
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
        low = soft(np.pad(m, 60), 26)[::k, ::k]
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
            limb *= np.clip((soft(limb, 6) - 0.42) / 0.12, 0, 1)  # no loose hairs at its edge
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


# tufts of grass: photo, box, the outline of the tuft in the box (0 to 1), how far down (0 to 1) one can look between the blades, how bright
TUFTS = {
    "arch": ("grass-a53", (0, 900, 1536, 2048), [(0, 0.42), (0.10, 0.20), (0.30, 0.10), (0.5, 0.16), (0.72, 0.02), (0.9, 0.14), (1, 0.3), (1, 1), (0, 1)], 0.62, 1.0),
    "tall": ("grass-a53", (0, 150, 1536, 1400), [(0, 0.35), (0.08, 0.12), (0.22, 0.02), (0.38, 0.0), (0.6, 0.10), (0.75, 0.05), (0.92, 0.2), (1, 0.4), (1, 1), (0, 1)], 0.75, 1.0),
    "field": ("grass-a47", (0, 150, 2048, 1536), [(0, 0.3), (0.12, 0.12), (0.3, 0.2), (0.5, 0.03), (0.66, 0.16), (0.82, 0.08), (1, 0.3), (1, 1), (0, 1)], 0.6, 1.0),
    "heads": ("grass-b48", (0, 0, 1024, 768), [(0, 0.45), (0.12, 0.28), (0.3, 0.06), (0.5, 0.02), (0.72, 0.12), (0.9, 0.24), (1, 0.4), (1, 1), (0, 1)], 0.7, 1.0),
}


def tuft(name):
    """One tuft: its grey and its mask. High up only what is lighter than its surroundings stays: the blades and the heads."""
    src, (x0, y0, x1, y1), pts, deep, gain = TUFTS[name]
    a = np.asarray(Image.open(SRC / f"{src}.jpg").convert("L"), float)[y0:y1, x0:x1]
    h, w = a.shape
    low = soft(a, 60)
    dev = soft((a - low) ** 2, 60) ** 0.5
    v = (a - low) / np.maximum(dev, 6)
    y = np.arange(h)[:, None] / h
    need = 0.55 - 3.2 * np.clip((y - 0.25 * deep) / (0.75 * deep), 0, 1)  # how light a blade must be
    key = np.clip((soft(v, 1) - need) / 0.7, 0, 1)
    side = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / (0.09 * w), 0, 1)[None, :]
    side = np.clip((soft(v, 1) + 2.6 * side - 1.1) / 0.6, 0, 1) * np.clip(side * 6, 0, 1)
    m = key * side * area(a.shape, [(x * w, yy * h) for x, yy in pts], 14)
    return np.clip(108 + 34 * v * gain, 6, 245), biggest(m, 4)


def tufts():
    for n in TUFTS:
        g, m = tuft(n)
        y = np.arange(g.shape[0])[:, None] / g.shape[0]
        g, m = g * (0.94 - 0.28 * np.clip(y, 0, 0.8)), m * np.clip((1 - y) / 0.4, 0, 1)  # its foot goes over into the meadow
        save(f"clover-tuft-{n}", g, m, (g.shape[1] / 2, g.shape[0]), (0, 0, g.shape[1], g.shape[0]))


# a meadow: its far edge, where the rabbit stands, how large the grass is there, its lower end (all as in the scene, 2880 wide), seed
MEADOWS = {"wide": (1010, 1990, 0.30, 2200, 3), "high": (560, 1560, 0.17, 2200, 11), "near": (1000, 2070, 0.40, 2260, 8)}


def lawn():
    """Meadows of the tufts, row before row, each blade line a little nearer and larger. One picture ends where the
    rabbit stands, the other one begins there and covers its feet. A third one is the dark edge before the wood."""
    all_ = [tuft(n) for n in TUFTS]
    z = 1.4  # one pixel of the picture is that much of the scene
    for name, (hor, foot, size, end, seed) in MEADOWS.items():
        rng = np.random.default_rng(seed)
        w, y0 = 2200, hor - 330
        h = round((end - y0) / z)
        sheets = {s: [np.zeros((h, w)), np.zeros((h, w))] for s in ("edge", "back", "front")}

        def put(sheet, x, top, k, light, rng=rng, h=h, w=w, sheets=sheets):
            g, m = all_[int(rng.integers(0, len(all_)))]
            hh, ww = max(4, round(g.shape[0] * k)), max(4, round(g.shape[1] * k * rng.uniform(0.9, 1.25)))
            g, m = (np.asarray(Image.fromarray(v.astype(np.float32)).resize((ww, hh), Image.Resampling.BOX if k < 0.4 else Image.Resampling.LANCZOS), float) for v in (g, m))
            if rng.random() < 0.5:
                g, m = g[:, ::-1], m[:, ::-1]
            g = g * light * (1.26 - 0.80 * np.clip(np.arange(hh)[:, None] / hh, 0, 0.8))
            m = m * np.clip((hh - np.arange(hh)[:, None]) / (0.35 * hh), 0, 1)
            m = m * np.clip(np.minimum(np.arange(ww), np.arange(ww)[::-1]) / (0.22 * ww), 0, 1)[None, :]  # no straight sides
            x, top = round(x - ww / 2), round(top)
            u0, u1, v0, v1 = max(0, x), min(w, x + ww), max(0, top), min(h, top + hh)
            if u1 <= u0 or v1 <= v0:
                return
            c, d = np.s_[v0 - top : v1 - top, u0 - x : u1 - x], np.s_[v0:v1, u0:u1]
            tone, seen = sheets[sheet]
            al = np.clip(m[c], 0, 1)
            new = al + seen[d] * (1 - al)
            tone[d] = (g[c] * al + tone[d] * seen[d] * (1 - al)) / np.maximum(new, 1e-3)
            seen[d] = new

        rise = [(rng.uniform(0, 6.3), rng.uniform(0.6, 2.2)) for _ in range(4)]
        hill = lambda x, y, rise=rise: sum(np.sin(x / w * 6.3 * f + p + y / 160) for p, f in rise) / 4  # noqa: E731
        for i in range(3):  # tall dark growth before the wood
            for x in np.arange(-60, w + 60, 46):
                k = (0.10 + 0.085 * max(0, hill(x * 1.6, 40 * i)) + 0.03 * rng.random()) * (1 + 0.2 * i) * (0.8 if name == "high" else 1.25)
                put("edge", x + rng.uniform(-30, 30), (hor - y0 + 26 * i) / z - 1000 * k * 0.8, k, 0.40 + 0.07 * i)
        y = hor + 8.0
        while y < end + 60:
            k = max(0.030, size * ((y - hor) / (foot - hor)) ** 0.85) / z
            tall = 1200 * k  # in the picture
            deep = (y - hor) / (foot - hor)
            for x in np.arange(-100, w + 100, 1500 * k * 0.42):
                x += rng.uniform(-0.3, 0.3) * 1500 * k
                kk = k * rng.uniform(0.7, 1.15) * (1.35 if rng.random() < 0.07 else 1)
                top = (y - y0) / z + (hill(x, y) * 0.30 + rng.uniform(-0.12, 0.12)) * tall - (kk - k) * 1000
                put("back" if y < foot - 40 else "front", x, top, kk, (0.74 + 0.24 * min(1, deep)) * rng.uniform(0.86, 1.1) * (1 + 0.12 * hill(x * 1.7, y * 1.3)))
            y += max(5, tall * z * 0.17)
        for s, (tone, seen) in sheets.items():
            rows = np.nonzero(seen.max(1) > 0.02)[0]
            r0, r1 = rows[0], rows[-1] + 1
            save(f"clover-{name}-{s}", tone[r0:r1], seen[r0:r1], (w / 2, h - r0), (0, 0, w, r1 - r0))


def dusk():
    """The evening: a black sheet with a soft hole for the last light, and a soft shade for under the rabbit."""
    w, h = 960, 720
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    far = np.hypot((gx - w / 2) / 150, (gy - h / 2) / 105)
    m = 1 - np.exp(-((far / 1.5) ** 1.7))
    m += np.random.default_rng(1).uniform(-0.004, 0.004, m.shape)
    save("clover-dusk", m * 0 + 6, np.clip(m, 0, 1), (w / 2, h / 2), (0, 0, w, h))
    far = np.hypot((gx[:200, :480] - 240) / 240, (gy[:200, :480] - 100) / 100)
    save("clover-shade", far * 0 + 4, np.clip(1 - far, 0, 1) ** 1.3, (240, 100), (0, 0, 480, 200))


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
    fill = np.clip((soft(a / 255, 15) - 0.66) / 0.08, 0, 1)  # no light through the middle of it
    g, a = g * a / np.maximum(np.maximum(a, 255 * fill), 1), np.maximum(a, 255 * fill)
    save("clover-fern", 6 + 84 * (g / 255) ** 1.5, a / 255, (768, 1678))


def leaf():
    """The dry leaf of the library, pale, so that one sees it before the dark wood and on the grass."""
    d = ROOT / "assets/bank-leaf-2"
    part = json.loads((d / "bank-leaf-2.rig.json").read_text())["parts"][0]
    g, a = (np.asarray(v, float) for v in Image.open(d / part["file"]).convert("LA").split())
    on = a > 200
    save("clover-leaf", 168 + 30 * (g - g[on].mean()) / g[on].std(), a / 255, (a.shape[1] / 2, a.shape[0] / 2), (0, 0, a.shape[1], a.shape[0]))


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
    tufts()
    lawn()
    dusk()
    leaf()
