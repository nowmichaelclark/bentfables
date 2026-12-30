"""The stone (B-053): one box turtle and one chipmunk, each from one series of photos, on a forest floor without its own bird.

    ~/.cache/bentfables/venv/bin/python tools/shots/the_stone.py

It reads the photos in ~/.cache/bentfables/sources/stone (iNaturalist, see
THIRD-PARTY-NOTICES.md) and their masks by BiRefNet-lite (MIT), NAME-mask.png.
A name after the script makes one group only: floor, rocks, box, door, far, chip, bed.
"""

import sys

import numpy as np
import rabbit_owl as kit
import wren_fox
from rabbit_owl import area, biggest, photo, save, soft, take

kit.SRC = kit.Path("~/.cache/bentfables/sources/stone").expanduser()
near_line = wren_fox.near_line


def floor():
    """The forest floor. The thrush that stood on the log is gone: blurred leaves and bark from beside it lie over it."""
    a, m = photo("floor")
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    bird = np.maximum(m, area(a.shape, [(840, 1100), (900, 930), (1050, 880), (1215, 870), (1255, 890), (1190, 960), (1150, 1090), (1000, 1110), (900, 1100)], 4))
    legs = near_line(a.shape, [[(905, 1070), (875, 1130), (862, 1200), (858, 1300)], [(1030, 1085), (985, 1150), (970, 1200)], [(1118, 1080), (1125, 1210)]], 24)
    up = np.clip(soft(bird, 8) * 2.2, 0, 1) * np.clip((1085 - gy) / 24, 0, 1)
    low = np.clip(soft(np.maximum(bird * (gy > 1060), legs), 5) * 2, 0, 1) * (1 - np.clip((1085 - gy) / 24, 0, 1))
    b = a * (1 - up) + take(a, gy - 20, gx - 370) * up
    b = b * (1 - low) + take(b, gy + 16, gx - 84) * low
    tone = np.clip(8 + 190 * (b / 255) ** 1.25, 0, 215)
    save("stone-floor", tone, np.ones(a.shape), (0, 0), (0, 0, w, h))
    log = [(0, 1215), (210, 1212), (300, 1180), (320, 1178), (400, 1182), (520, 1186), (560, 1178), (660, 1170), (690, 1184), (755, 1192), (765, 1202), (860, 1186), (892, 1170), (905, 1130), (935, 1105), (962, 1108), (958, 1158), (1000, 1140), (1022, 1105), (1024, 1072), (1046, 1072), (1050, 1103), (1010, 1160), (1090, 1155), (1240, 1130), (1320, 1105), (1385, 1072), (1385, 1052), (1700, 1052), (2047, 1075), (2047, 1400), (0, 1400)]
    stalk = near_line(a.shape, [[(470, 940), (458, 1190)], [(515, 950), (542, 1040), (505, 1185)], [(772, 960), (782, 1100), (783, 1200)], [(866, 1050), (866, 1185)], [(722, 1082), (775, 1175)]], 5)
    save("stone-log", tone, np.maximum(area(a.shape, log, 1), stalk), (0, 0), (0, 0, w, h))  # the log and the stalks before the far turtle
    line = [(0, 1560), (400, 1530), (700, 1512), (800, 1520), (850, 1515), (905, 1525), (932, 1545), (926, 1588), (942, 1575), (975, 1580), (1010, 1587), (1032, 1625), (1062, 1655), (1088, 1640), (1092, 1608), (1110, 1575), (1116, 1549), (1135, 1575), (1151, 1597), (1167, 1620), (1177, 1662), (1202, 1665), (1240, 1650), (1266, 1622), (1310, 1605), (1341, 1622), (1382, 1648), (1410, 1622), (1436, 1655), (1470, 1638), (1492, 1668), (1530, 1650), (1556, 1631), (1580, 1660), (1618, 1672), (1640, 1640), (1668, 1652), (1690, 1682), (1722, 1660), (1748, 1634), (1772, 1668), (1810, 1680), (1836, 1648), (1870, 1660), (1896, 1690), (1940, 1652), (1980, 1672), (2047, 1640), (2047, 2048), (0, 2048)]
    front = tone * (1 - 0.24 * np.clip((gy - 1560) / 120, 0, 1))
    save("stone-front", front, area(a.shape, line, 1), (0, 0), (0, 0, w, h))  # the leaves before the stone
    flat = [q for q in line if not 1032 < q[0] < 1178]
    flat[flat.index((1032, 1625)) + 1 : flat.index((1032, 1625)) + 1] = [(1060, 1668), (1090, 1690), (1120, 1678), (1150, 1694)]
    save("stone-front-low", front, area(a.shape, flat, 1), (0, 0), (0, 0, w, h))  # the same, after the tall leaf has gone from before the crack
    near = np.clip((gy - 1230) / 90, 0, 1)
    calm = tone * (1 - near) + (soft(tone, 2) * 0.66 + 4) * near  # for the wide view: the leaves are darker and softer, so that the stones stand out
    save("stone-floor-calm", calm, np.ones(a.shape), (0, 0), (0, 0, w, h))
    save("stone-front-calm", calm, area(a.shape, flat, 1), (0, 0), (0, 0, w, h))
    # the print of the stone: leaves pressed flat, damp and dark, with a raised edge that catches the light
    ph, pw = 190, 520
    py, px = np.mgrid[0:ph, 0:pw].astype(float)
    r = np.hypot((px - pw / 2) / 205, (py - 100) / 70)
    rag = (soft(take(tone, 1700 + py * 1.6, 380 + px), 3) - 90) / 520
    inside = np.clip((1.0 + rag - r) / 0.07, 0, 1)
    ring = np.clip(1.25 * np.exp(-(((r - 1.10 - rag) / 0.12) ** 2)), 0, 1)
    wet = 9 + 0.27 * take(tone, 1690 + py * 2.4, 330 + px * 1.1)
    wet *= np.clip(0.55 + 0.75 * (py - 32) / 130, 0.45, 1.25)  # the shade of the far edge
    edge_ = 18 + 0.44 * soft(take(tone, 1650 + py * 2.2 + px * 0.35, 330 + px * 0.8), 1)
    seen = np.clip(inside + ring * 0.95, 0, 1)
    save("stone-print", (wet * inside + edge_ * (1 - inside)), seen, (pw / 2, 100), (0, 0, pw, ph))


ROCKS = {
    "1": (4.231, [(26, 130), (60, 52), (130, 28), (250, 28), (340, 42), (420, 68), (463, 108), (478, 180), (470, 250), (380, 270), (300, 292), (200, 300), (100, 272), (40, 205)], 1.75),
    "2": (2.645, [(24, 180), (40, 92), (92, 14), (180, 10), (262, 60), (282, 82), (400, 98), (410, 160), (436, 260), (402, 330), (290, 330), (180, 312), (140, 262), (60, 232)], 0.74),
}


def rim_light(m, wide=60, much=0.75):
    """The light from above on the upper edge of a dome, by how far a place is below that edge."""
    gy = np.mgrid[0 : m.shape[0], 0 : m.shape[1]][0].astype(float)
    top = np.where((m > 0.5).any(0), (m > 0.5).argmax(0), 0).astype(float)
    top = soft(np.tile(top, (3, 1)), 12)[1][None, :]
    return 1 + much * np.exp(-np.clip(gy - top, 0, None) / wide)


def rocks():
    """Two real stones of the forest, cut out along their edges."""
    for n, (k, pts, light) in ROCKS.items():
        a = np.asarray(kit.Image.open(kit.SRC / f"rock-{n}.jpg").convert("L"), float)
        m = area(a.shape, [(x * k, y * k) for x, y in pts], 5)
        gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
        if n == "1":  # two pale spots of lichen go, and the dark leafy one becomes a sheet of its own, for the back of the other stone
            spots = [[(92, 205), (110, 172), (150, 166), (182, 180), (180, 222), (150, 252), (104, 250)], [(228, 160), (250, 138), (290, 138), (308, 165), (298, 208), (240, 208)]]
            a = wren_fox.heal(a, m, [([(x * k, y * k) for x, y in q], (0, dy)) for q, dy in zip(spots, (-330, 300))])
            spot = area(a.shape, [(x * k, y * k) for x, y in [(160, 72), (205, 40), (290, 42), (312, 112), (180, 128), (164, 116)]], 10)
            rough = np.clip((abs(a - soft(a, 30)) - 7) / 14, 0, 1)
            save("stone-lichen", np.clip(10 + a * 1.1, 0, 170), np.clip(soft(rough, 2) * 1.6, 0, 1) * spot, (235 * k, 84 * k))
        else:  # light from above, shade below
            light = light * (1.15 - 0.75 * np.clip(gy / a.shape[0], 0, 1))
        ys, xs = np.nonzero(m > 0.5)
        g = 6 + a * light * rim_light(m)
        save(f"stone-rock-{n}", np.clip(np.where(g > 95, 95 + (g - 95) * 0.18, g), 0, 215), m, ((xs.min() + xs.max()) / 2, ys.max()))


BOX = {"shut": "27157", "crack": "27369", "nose": "27221", "face": "27355", "near-crack": "27230", "near-eye": "27243", "near-face": "27303", "goes": "27166", "side": "27193"}


def box():
    for name, n in BOX.items():
        a, m = photo(f"box-{n}")
        h, w = a.shape
        bar = np.zeros(a.shape)
        if h < 1000:  # the telephone drew a short line near the lower edge: the shell from over it lies on it
            gy = np.mgrid[0:h, 0:w][0].astype(float)
            bar = np.clip((gy - 896) / 8, 0, 1) * np.clip((940 - gy) / 6, 0, 1)
            gx = np.mgrid[0:h, 0:w][1].astype(float)
            a = a * (1 - bar) + take(a, gy - 46, gx) * bar
        m = np.ones(a.shape) if name.startswith("near") else biggest(m)
        if name in ("nose", "face"):  # the photo ends at the top of the shell: a round edge in place of the straight one
            gy, gx = np.mgrid[0:h, 0:w].astype(float)
            top = np.nonzero(m[3] > 0.5)[0]
            mid, half = (top.min() + top.max()) / 2, (top.max() - top.min()) / 2 + 60
            m = m * np.clip((gy - 46 * np.clip(abs(gx - mid) / half, 0, 1) ** 2 - 3) / 4, 0, 1)
        ys, xs = np.nonzero(m > 0.5)
        light = 0.86 if name.startswith("near") else 0.58 * rim_light(m, 70, 0.45)
        save(f"stone-box-{name}", np.clip(6 + a * light, 0, 225), m, ((xs.min() + xs.max()) / 2, ys.max()))


FLAP = [(0, 1000), (120, 940), (340, 812), (540, 692), (690, 620), (716, 584), (770, 594), (880, 588), (1040, 560), (1200, 536), (1340, 528), (1480, 512), (1660, 508), (1780, 470), (1830, 458), (1880, 490), (2060, 575), (2060, 1000)]
ROOF = [(-20, 690), (0, 680), (200, 490), (420, 392), (600, 320), (780, 252), (840, 236), (1000, 156), (1200, 94), (1340, 78), (1600, 110), (1800, 165), (2060, 218), (2060, -20), (-20, -20)]
NUT = [(546, 1055), (552, 1005), (605, 976), (695, 990), (805, 995), (868, 1027), (882, 1073), (859, 1105), (768, 1117), (641, 1111), (568, 1092)]


def door():
    """The front of the lower shell goes up and down on its hinge, as it does in life. It and the edge of the upper shell are sheets of their own."""
    a, _ = photo("box-27230")
    gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
    bar = np.clip((gy - 896) / 8, 0, 1) * np.clip((940 - gy) / 6, 0, 1)
    g = np.clip(6 + 0.80 * (a * (1 - bar) + take(a, gy - 46, gx) * bar), 0, 225)
    save("stone-door", g * 1.07, area(a.shape, FLAP, 2), (1024, 946))
    save("stone-roof", g * 1.07, area(a.shape, ROOF, 2), (1024, 946))
    a, _ = photo("box-27243")  # one blink: the wrinkled skin from under the eye comes up over it
    g = np.clip(6 + 0.80 * a, 0, 225)
    far_ = np.hypot((gx - 962) / 66, (gy - 296) / 74)
    for i, up in enumerate((0.3, -1.1), 1):
        m = np.clip((1 - far_) / 0.14, 0, 1) * np.clip(((gy - 296) / 74 - up) / 0.14, 0, 1)
        rim = np.exp(-((((gy - 296) / 74 - up - 0.12) / 0.09) ** 2))
        save(f"stone-lid-{i}", np.clip(take(g, gy + 128, gx + 26) * 0.9 * (1 - 0.5 * rim), 0, 225), m, (1024, 946))


def far():
    """Another turtle of the same kind, whole and walking: small, far away and out of focus."""
    a, m = photo("old-77454")
    m = biggest(m)
    leg = area(a.shape, [(826, 640), (838, 608), (868, 598), (902, 606), (928, 640), (944, 690), (958, 765), (964, 830), (992, 838), (1040, 888), (1030, 900), (996, 912), (950, 914), (905, 896), (866, 850), (850, 800), (846, 745), (832, 712)], 1.5)
    g = np.clip(6 + 0.66 * a * rim_light(m, 70, 0.45), 0, 215)
    save("stone-walks-leg", g, leg, (882, 640))
    wide_ = np.clip(soft(leg, 4) * 2.5, 0, 1)
    under = take(g, *(lambda y, x: (y, x))(*[v.astype(float) for v in np.mgrid[0 : a.shape[0], 0 : a.shape[1]]] - np.array([0, 150])[:, None, None])) * 0.75
    belly = area(a.shape, [(780, 560), (960, 560), (990, 690), (900, 742), (820, 760), (780, 770)], 3)
    save("stone-walks", g * (1 - wide_) + under * wide_, np.maximum(m * (1 - wide_), belly * m), (560, 800))
    s = soft(m, 3)
    save("stone-far", np.clip(4 + 0.42 * rim_light(m, 60, 0.6) * soft(a * m, 3) / np.maximum(s, 1e-3), 0, 200), s, (560, 800))


CHIP = {"holds": "11462", "bites": "12003", "takes": "12032", "sits": "12067", "eats": "12110", "back": "12190", "runs": "12216", "looks": "12262", "carries": "12278"}


def chip():
    for name, n in CHIP.items():
        a, m = photo(f"chip-{n}")
        m = biggest(m, 4)
        if name == "takes":  # the nut is a thing of its own, and the chipmunk has a pose without it
            nut = area(a.shape, NUT, 2)
            save("stone-nut", np.clip(4 + a * 0.92, 0, 235), nut, (713, 1108))
            save("stone-chip-sniffs", np.clip(6 + a * 1.10, 0, 244), m * (1 - area(a.shape, [(x + (x - 713) * 0.03, y - 3) for x, y in NUT], 2)), (1050, 1190))
        ys, xs = np.nonzero(m > 0.5)
        a = a * 0.70 if name == "looks" else a  # this photo was taken in full sun
        save(f"stone-chip-{name}", np.clip(6 + a * 1.10, 0, 244), m, (1050, 1190) if name == "takes" else ((xs.min() + xs.max()) / 2, ys.max() - 12))


def bed():
    """Darker leaves of the library for the beds of the stones."""
    for i, (n, light) in enumerate((("bank-leaf-3", 0.50), ("bank-leaf-1", 0.42), ("leaves-scarlet-oak", 0.45)), 1):
        img = kit.Image.open(sorted((kit.ROOT / f"assets/{n}/parts").glob("*.png"))[0]).convert("LA")
        img.thumbnail((620, 620))
        g, m = (np.asarray(v, float) for v in img.split())
        save(f"stone-leaf-{i}", 6 + g * light, m / 255, (g.shape[1] / 2, g.shape[0] / 2), (0, 0, g.shape[1], g.shape[0]))


if __name__ == "__main__":
    for n in sys.argv[1:] or ("floor", "rocks", "box", "door", "far", "chip", "bed"):
        globals()[n]()
