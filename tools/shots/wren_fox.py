"""The wren and the fox (B-053): one fox from nine photos, one wren from four, an oak without its own fox.

    ~/.cache/bentfables/venv/bin/python tools/shots/wren_fox.py

It reads the photos in ~/.cache/bentfables/sources/wrenfox (iNaturalist, see
THIRD-PARTY-NOTICES.md) and their masks by BiRefNet-lite (MIT), NAME-mask.png.
A name after the script makes one group only: foxes, wrens, oak.
"""

import sys

import numpy as np
import rabbit_owl as kit
from PIL import Image
from rabbit_owl import area, biggest, photo, save, soft, take

kit.SRC = kit.Path("~/.cache/bentfables/sources/wrenfox").expanduser()

# this fox has a bare sore beside one eye: (outline, from where the fur comes)
BARE = {
    "358": [([(1345, 690), (1400, 655), (1470, 605), (1530, 595), (1565, 640), (1500, 695), (1440, 745), (1425, 795), (1390, 850), (1355, 950), (1290, 950), (1255, 895), (1250, 855), (1305, 825), (1300, 795), (1350, 765)], (-110, -210))],
    "451": [([(1345, 640), (1400, 595), (1450, 555), (1505, 535), (1535, 570), (1510, 640), (1555, 700), (1500, 765), (1400, 865), (1330, 865), (1268, 805), (1258, 765), (1320, 700)], (-130, -150))],
    "418": [([(1432, 568), (1478, 566), (1484, 616), (1440, 614)], (-75, -60))],
    "374": [([(1000, 372), (1055, 325), (1125, 255), (1165, 210), (1235, 205), (1250, 300), (1195, 362), (1135, 445), (1080, 530), (940, 530)], (-235, 25)), ([(940, 520), (1090, 500), (1070, 560), (1055, 645), (1015, 765), (930, 755), (878, 695), (868, 655), (925, 600)], (-130, -235))],
}


def heal(a, m, patches):
    """Fur over a bare place: its fine part comes from the fur beside it, its tone from all round the place."""
    a = a.copy()
    gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
    holes = [area(a.shape, p, 7) for p, _ in patches]
    free = (m > 0.6) * (np.max(holes, 0) < 0.02)
    low = soft(a * free, 22) / np.maximum(soft(free.astype(float), 22), 1e-3)
    for f, (_, (dx, dy)) in zip(holes, patches):
        src = take(a, gy + dy, gx + dx)
        fine = src - soft(src, 22)
        near = free * (soft((f > 0.02).astype(float), 40) > 0.02)
        tone = soft(low * near, 60) / np.maximum(soft(near.astype(float), 60), 1e-3)
        a = a * (1 - f) + (np.minimum(tone, np.percentile(a[near > 0], 60)) + fine) * f
    return a


# name: photo, the place on the ground
FOXES = {"asleep": ("358", (1000, 1080)), "deep": ("451", (1000, 1080)), "up": ("418", (1000, 1130)), "blink": ("476", (1000, 1010)), "shake": ("558", (1000, 1000)), "sits": ("531", (1000, 1180)), "eye": ("374", (715, 1072)), "looks": ("507", (1000, 1535))}


def foxes():
    for name, (n, pin) in FOXES.items():
        a, m = photo(f"fox-{n}")
        m = biggest(m)
        a = heal(a, m, BARE[n]) if n in BARE else a
        if name in ("eye", "looks"):
            m = np.ones(a.shape)
        save(f"wrenfox-{name}", np.clip((a - 10) * 0.86, 0, 240), m, pin)


WRENS = {"stands": ("117", (1130, 1075)), "low": ("118", (1000, 1130)), "picks": ("102", (1000, 1430)), "bold": ("109", (1080, 1000))}


def wrens():
    for name, (n, pin) in WRENS.items():
        a, m = photo(f"wren-{n}")
        save(f"wrenfox-wren-{name}", np.clip(a * 1.22 + 4, 0, 245), biggest(m, 4), pin)


def oak():
    """The foot of the oak. The grey fox that lay there is gone: bark from above it, dead leaves from before it."""
    a, m = photo("oak-304")
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    f = np.clip(soft((m > 0.2).astype(float), 9) * 4, 0, 1)
    ears = take(a, gy - 235, gx + 10)  # first the ears, from the bark over them, then the body, from there
    b = a * (1 - f) + ears * f
    side = np.clip((gx - 760) / 160, 0, 1)
    bark = take(b, gy - 430, gx + 350) * (1 - side) + take(b, gy - 430, gx + 30) * side
    ground = 1035 + 60 * np.sin(gx / 260) + 25 * np.sin(gx / 67)  # where the bark ends
    down = np.clip((gy - 640) / 50, 0, 1)
    k = np.clip((gy - ground) / 40, 0, 1)
    new = (ears * (1 - down) + bark * down * 0.86) * (1 - k) + take(a, gy + 215, gx + 130) * 0.72 * k
    hole = np.clip(1.25 - np.hypot((gx - 1452 - (gy - 505) * 0.10) / 62, (gy - 505) / 108), 0, 1) ** 0.8  # the hollow is a little deeper than in the photo
    save("wrenfox-oak", np.clip(6 + (a * (1 - f) + new * f) * 0.86 * (1 - 0.88 * np.clip(hole, 0, 1)), 0, 235), np.ones(a.shape), (0, 0), (0, 0, w, h))
    line = [(560, 1185), (700, 1120), (860, 1060), (1040, 1000), (1250, 948), (1360, 905), (1470, 850), (1500, 905), (1640, 960), (2048, 1000), (2048, 1367), (0, 1367), (0, 1260), (330, 1262)]
    save("wrenfox-front", np.clip(6 + a * 0.86, 0, 235), area(a.shape, line, 2), (0, 0), (0, 0, w, h))


if __name__ == "__main__":
    for n in sys.argv[1:] or ("foxes", "wrens", "oak"):
        globals()[n]()
