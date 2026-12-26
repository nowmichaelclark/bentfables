"""A young snail that comes out of its shell, from six photos of one snail (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/snail_out.py

It reads N.jpg and N-mask.png in ~/.cache/bentfables/sources/snailout (iNaturalist
observation 253722765, CC BY, the photos counted from 0). The masks come from
BiRefNet-lite (MIT). `LEAF` lays the leaf of each photo over photo 2, `SHELL`
lays the shell of photos 3 and 0 over it (scale, turn part, x, y, measured).
All figures are on the stage, with the pin of [0, 0]:

- `snailout-place`: the dry leaf without the snail.
- `snailout-shell`: the shell, from photo 2. It lies in front of the body.
- `snailout-body-0` to `-22`: the body without the feelers. 0 is photo 2, 6 is
  photo 3 and 22 is photo 0. Between them both photos are stretched to one shape
  (stretch.py). `POINTS` are set by hand.
- `snailout-feeler-1` and `-2`: the long feelers of photos 3 and 0. They lie
  behind the body and slide out of it.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import wren
from kettle import ROOT, ramp
from rufous import soft
from stretch import between
from wren import arr, blur, grow, img8, lay, rig

SRC = Path("~/.cache/bentfables/sources/snailout").expanduser()
W, H = wren.W, wren.H
K, LEFT, TOP = 2880 / 1960, 345, -34  # stage pixels for one pixel of photo 2, and the corner
wren.K, wren.LEFT, wren.TOP = K, LEFT, TOP  # lay() reads these
LEAF = {2: (1, 0, 0, 0), 3: (1.0013, -0.0007, -40.48, -1.19), 0: (1.0011, -0.0052, 568.51, 40.61), 4: (1.0606, 0.0282, 823.08, -5.88), 1: (0.9444, 0.0284, -369.99, 16.37), 5: (0.9519, 0.0069, -380.59, -67.94)}
SHELL = {2: (1, 0, 0, 0), 3: (0.9832, 0.0448, 109.47, -9.13), 0: (0.9774, -0.1161, 113.90, 73.19)}
LIP = [(1300, 470), (1274, 512), (1262, 532), (1200, 586), (1130, 632), (1050, 665), (960, 686), (880, 692), (800, 688), (768, 692), (766, 712), (742, 742), (696, 768), (600, 900), (300, 900), (300, 50), (1300, 50)]
FEELER_1 = {2: [(1345, 490), (1360, 547), (1450, 604), (1700, 570), (1680, 380), (1480, 400)], 3: [(1322, 545), (1345, 590), (1418, 636), (1720, 540), (1680, 370), (1480, 420)], 0: [(1490, 670), (1520, 740), (1552, 812), (1720, 770), (1920, 690), (1850, 530), (1680, 580)]}
FEELER_2 = [(1446, 856), (1476, 925), (1493, 1000), (1470, 1220), (1660, 1220), (1590, 1000), (1550, 850)]
SOCKET = [(1462, 905), (1468, 878), (1484, 858), (1506, 850), (1526, 860), (1538, 884), (1600, 1000), (1660, 1220), (1470, 1220), (1491, 1000), (1474, 925)]  # where it comes out of the head
# the same places on the body in photos 2, 3 and 0
POINTS = np.array([
    (1268, 530, 1240, 556, 1275, 535), (1330, 530, 1295, 564, 1395, 622), (1352, 534, 1335, 580, 1500, 697), (1450, 600, 1418, 634, 1546, 808),
    (1520, 634, 1500, 676, 1542, 846), (1456, 668, 1426, 708, 1530, 872), (1432, 740, 1410, 772, 1488, 896), (1406, 735, 1386, 846, 1466, 1000),
    (1392, 792, 1330, 822, 1420, 892), (1270, 816, 1200, 836, 1290, 846), (1130, 818, 1100, 806, 1150, 782), (1000, 790, 1000, 792, 1050, 756),
    (880, 770, 900, 790, 900, 765), (1385, 660, 1315, 755, 1478, 862), (1290, 720, 1240, 735, 1360, 770), (1150, 655, 1150, 655, 1150, 655),
    (1000, 700, 1000, 700, 1000, 700), (860, 710, 860, 710, 860, 710), (760, 720, 760, 720, 760, 720), (1240, 540, 1220, 545, 1240, 540),
    (400, 100, 400, 100, 400, 100), (1300, 0, 1300, 0, 1300, 0), (2350, 0, 2350, 0, 2350, 0), (2350, 1400, 2350, 1400, 2350, 1400), (1300, 1400, 1300, 1400, 1300, 1400), (400, 1400, 400, 1400, 400, 1400), (400, 760, 400, 760, 400, 760), (2350, 700, 2350, 700, 2350, 700),
], float)  # fmt: skip
FIRST, SECOND = 6, 16  # steps from photo 2 to 3, and from 3 to 0


def shape(points, r):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([((x - LEFT) * K, (y - TOP) * K) for x, y in points], fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def tone(p):
    v = np.clip(p / 255 * 1.12, 0, 1)
    return 4 + 240 * np.clip(v + 0.2 * (v - 0.42) * (1 - np.abs(v - 0.42)), 0, 1)


def clean(p, m):
    """The colour at the edge of the animal comes from inside it."""
    inner = (m > 0.95).astype(float)
    near = blur(inner, 3)
    fill = blur(p / 255 * inner, 3) * 255 / np.maximum(near, 0.02)
    return np.where((m < 0.95) & (near > 0.05), fill, p)


def place():
    P, F = {}, {}
    for i, lie in LEAF.items():
        img = Image.open(SRC / f"{i}.jpg").convert("L")
        P[i] = lay(img, *lie)
        m = lay(Image.open(SRC / f"{i}-mask.png").convert("L"), *lie) / 255
        F[i] = (lay(Image.new("L", img.size, 255), *lie) > 250) * (grow((m > 0.05).astype(float), 120) < 0.05)
    total, left = np.zeros((H, W)), np.ones((H, W))
    for i in LEAF:
        both = F[i] & F[2]
        P[i] *= P[2][both].mean() / P[i][both].mean()
        w = ramp((soft(F[i].astype(float), 50) - 0.5) * 2) * left
        total, left = total + P[i] * w, left - w
    known = 1 - left
    out = np.where(known > 0.02, total / np.maximum(known, 0.02), 0)
    # right of the leaf there is only the dark
    dark = shape([(1990, 925), (2110, 815), (2230, 700), (2400, 560), (2400, 1500), (1700, 1500), (1850, 1080)], 22) * (1 - ramp(known * 1.05))
    out, known = out * (1 - dark) + 5 * dark, np.maximum(known, dark)
    # where no photo shows the leaf: the leaf from beside it, moved along its grain, in the light of the place
    for dx, dy in ((-150, 252), (150, -252), (-230, 390), (230, -390), (-300, 505), (300, -505), (-440, 740)):
        x, y = round(dx * K), round(dy * K)
        o, k = np.zeros((H, W)), np.zeros((H, W))
        a = (slice(max(y, 0), H + min(y, 0)), slice(max(x, 0), W + min(x, 0)))
        b = (slice(max(-y, 0), H - max(y, 0)), slice(max(-x, 0), W - max(x, 0)))
        o[a], k[a] = out[b], known[b]
        w = ramp((soft((k > 0.9).astype(float), 30) - 0.5) * 2) * (1 - ramp(known * 1.05))
        near = [soft(v * (q > 0.9), 90) / np.maximum(soft((q > 0.9).astype(float), 90), 0.02) for v, q in ((out, known), (o, k))]
        o = o * np.clip(near[0] / np.maximum(near[1], 4), 0.6, 1.6)
        out, known = out * (1 - w) + o * w, np.maximum(known, known * (1 - w) + w)
    rest = 1 - ramp(known * 1.05)
    sure = (known > 0.9) + 1e-5
    out = out * (1 - rest) + soft(out * sure, 60) / np.maximum(soft(sure, 60), 1e-5) * rest
    # behind the shell no photo is good: the leaf from the right of it, in the light of the place
    hole = shape([(280, 190), (560, 190), (600, 300), (600, 800), (540, 860), (280, 860)], 34)
    o = np.roll(out, round(-330 * K), 1)
    light = [soft(v, 120) for v in (out, o)]
    out = out * (1 - hole) + o * np.clip(light[0] / np.maximum(light[1], 4), 0.6, 1.6) * hole
    edge = shape([(1900, 975), (1978, 905), (2155, 728), (2313, 560), (2400, 470), (2400, 1500), (1900, 1500)], 20)
    out = out * (1 - edge) + 5 * edge
    print("not known", float((known < 0.5).mean()))
    return out


def main():
    rig("snailout-place", tone(place() * 0.72), None)
    if "place" in sys.argv:
        return
    P, M = {}, {}
    for i, lie in SHELL.items():
        P[i] = lay(Image.open(SRC / f"{i}.jpg").convert("L"), *lie)
        M[i] = lay(Image.open(SRC / f"{i}-mask.png").convert("L"), *lie) / 255
    lip = shape(LIP, 2.2)
    rig("snailout-shell", tone(clean(P[2], M[2])), ramp((M[2] - 0.08) / 0.84) * lip)
    under = 1 - shape([(x - 26, y - 34) for x, y in LIP], 8)
    grown = [FEELER_1[3][0], (1300, 600), (1380, 670), *FEELER_1[3][2:]]
    rig("snailout-feeler-1", tone(clean(P[3], M[3])), ramp((M[3] - 0.08) / 0.84) * shape(grown, 5))
    rig("snailout-feeler-2", tone(clean(P[0], M[0])), ramp((M[0] - 0.08) / 0.84) * shape(FEELER_2, 4))
    B = {i: M[i] * (1 - shape(FEELER_1[i], 5)) for i in SHELL}
    B[0] = B[0] * (1 - shape(SOCKET, 7))
    at = {i: (POINTS[:, k : k + 2] - (LEFT, TOP)) * K for i, k in ((2, 0), (3, 2), (0, 4))}
    for n in range(FIRST + SECOND + 1):
        a, b, s = (3, 2, n / FIRST) if n <= FIRST else (0, 3, (n - FIRST) / SECOND)
        p, ma, mb = between(P[a], P[b], B[a], B[b], at[a], at[b], s)
        m = ma * s + mb * (1 - s)
        rig(f"snailout-body-{n}", tone(clean(p, m)), ramp((m - 0.2) / 0.6) * under)


if __name__ == "__main__":
    main()
