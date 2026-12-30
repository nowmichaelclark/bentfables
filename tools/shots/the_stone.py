"""The stone (B-053): one box turtle and one chipmunk, each from one series of photos, on a forest floor without its own bird.

    ~/.cache/bentfables/venv/bin/python tools/shots/the_stone.py

It reads the photos in ~/.cache/bentfables/sources/stone (iNaturalist, see
THIRD-PARTY-NOTICES.md) and their masks by BiRefNet-lite (MIT), NAME-mask.png.
A name after the script makes one group only: floor, rocks, box, chip.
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
    line = [(0, 1560), (400, 1530), (700, 1512), (800, 1520), (850, 1515), (905, 1525), (932, 1545), (926, 1588), (942, 1575), (975, 1580), (1010, 1587), (1032, 1625), (1062, 1655), (1088, 1640), (1092, 1608), (1110, 1575), (1116, 1549), (1135, 1575), (1151, 1597), (1167, 1620), (1177, 1662), (1202, 1665), (1240, 1650), (1266, 1622), (1310, 1605), (1341, 1622), (1400, 1650), (1700, 1660), (2047, 1660), (2047, 2048), (0, 2048)]
    save("stone-front", tone, area(a.shape, line, 1), (0, 0), (0, 0, w, h))  # the leaves before the stone


ROCKS = {
    "1": (4.231, [(26, 130), (60, 52), (130, 28), (250, 28), (340, 42), (420, 68), (463, 108), (478, 180), (470, 250), (380, 270), (300, 292), (200, 300), (100, 272), (40, 205)], 1.25),
    "2": (2.645, [(24, 180), (40, 92), (92, 14), (180, 10), (262, 60), (282, 82), (400, 98), (410, 160), (436, 260), (402, 330), (290, 330), (180, 312), (140, 262), (60, 232)], 0.62),
}


def rocks():
    """Two real stones of the forest, cut out along their edges."""
    for n, (k, pts, light) in ROCKS.items():
        a = np.asarray(kit.Image.open(kit.SRC / f"rock-{n}.jpg").convert("L"), float)
        m = area(a.shape, [(x * k, y * k) for x, y in pts], 5)
        ys, xs = np.nonzero(m > 0.5)
        save(f"stone-rock-{n}", np.clip(6 + a * light, 0, 215), m, ((xs.min() + xs.max()) / 2, ys.max()))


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
        ys, xs = np.nonzero(m > 0.5)
        save(f"stone-box-{name}", np.clip(6 + a * (0.80 if name.startswith("near") else 0.62), 0, 225), m, ((xs.min() + xs.max()) / 2, ys.max()))


CHIP = {"holds": "11462", "bites": "12003", "takes": "12032", "sits": "12067", "eats": "12110", "back": "12190", "runs": "12216", "looks": "12262", "carries": "12278"}


def chip():
    for name, n in CHIP.items():
        a, m = photo(f"chip-{n}")
        m = biggest(m, 4)
        ys, xs = np.nonzero(m > 0.5)
        save(f"stone-chip-{name}", np.clip(4 + a * 0.98, 0, 240), m, ((xs.min() + xs.max()) / 2, ys.max() - 12))


if __name__ == "__main__":
    for n in sys.argv[1:] or ("floor", "rocks", "box", "chip"):
        globals()[n]()
