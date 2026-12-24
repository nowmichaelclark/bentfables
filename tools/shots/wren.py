"""One winter wren on one branch, from twelve photos of a few minutes (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/wren.py

It reads N.jpg and N-mask.png in ~/.cache/bentfables/sources/wren (iNaturalist
observation 147225118, CC BY, the photos counted from 0). The masks come from
BiRefNet-lite (MIT). The branch and the log behind it are the same in all twelve,
so `LIES` lays each photo over photo 17 (scale, turn part, x, y, measured with
400 to 3200 points). All figures are on the stage, with the pin of [0, 0]:

- `wren-place`: the branch, the log and the dead leaves without the bird. Each
  pixel comes from a photo in which the bird is not there. Where it is in all of
  them, the log from beside it goes on, and the soft wood behind is blurred.
- `wren-1` to `wren-17`: the bird, one figure for each photo but 9.
- `wren-leaf`: the dead leaf at the right of the bird, to rock.
- `wren-stem`: the thin stem in front.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp  # noqa: E402
from rufous import soft  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/wren").expanduser()
W, H = 2880, 2160
K, LEFT, TOP = 1.55, 190, 90  # stage pixels for one pixel of photo 17, and the corner of the stage
LIES = {1: (0.4972, -0.0029, 698.87, 364.05), 2: (0.4970, -0.0032, 802.37, 256.44), 3: (0.4970, -0.0022, 755.62, 318.94), 4: (0.4975, -0.0037, 721.77, 236.54), 5: (0.4971, -0.0028, 743.90, 239.76), 6: (0.4970, -0.0029, 781.18, 314.02), 9: (0.4972, -0.0027, 706.95, 368.89), 10: (0.9914, -0.0598, 102.40, 89.38), 11: (0.9945, -0.0065, 235.32, 27.81), 12: (0.4972, -0.0033, 755.90, 358.51), 16: (1.0001, -0.0008, 126.20, -106.39), 17: (1.0000, 0.0000, 0.00, 0.00)}
ORDER = (17, 16, 11, 10, 3, 6, 2, 1, 9, 12, 4, 5)
BIRDS = (1, 2, 3, 4, 5, 6, 10, 11, 12, 16, 17)  # in photo 9 the edge cuts the bird
LEAF = [(1372, 700), (1380, 650), (1396, 628), (1426, 634), (1450, 626), (1462, 660), (1478, 690), (1490, 738), (1440, 742), (1396, 726)]
STEM = [(1548, 80), (1636, 80), (1660, 420), (1700, 760), (1722, 1100), (1748, 1500), (1650, 1500), (1652, 1250), (1636, 900), (1606, 560), (1572, 330)]


def arr(img):
    return np.asarray(img, float)


def img8(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def blur(a, r):
    return arr(img8(a * 255).filter(ImageFilter.GaussianBlur(r))) / 255


def grow(a, n):
    small = img8(a * 255).resize((W // 4, H // 4))
    return arr(small.filter(ImageFilter.MaxFilter(n // 4 * 2 + 1)).resize((W, H))) / 255


def lay(img, a, b, x, y):
    n = a * a + b * b
    c, s = a / n / K, b / n / K
    ox, oy = LEFT - x, TOP - y
    m = (c, s, (a * ox + b * oy) / n, -s, c, (-b * ox + a * oy) / n)
    return arr(img.transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BICUBIC, fillcolor=0))


def shape(points, r):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([((x - LEFT) * K, (y - TOP) * K) for x, y in points], fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def moved(p, dx, dy):
    """The picture, moved by pixels of photo 17."""
    return np.roll(np.roll(p, round(dx * K), axis=1), round(dy * K), axis=0)


def tone(p):
    v = p / 255
    v = np.clip(v + 0.28 * (v - 0.45) * (1 - np.abs(v - 0.45)), 0, 1)
    return 4 + 240 * v


def rig(name, picture, alpha):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    if alpha is None:
        img, box = img8(picture), (0, 0)
    else:
        la = Image.merge("LA", (img8(np.round(picture / 2) * 2), img8(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
        la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
        box = seen.getbbox()
        img = la.crop(box)
    img.save(d / "parts/body.png", optimize=True)
    part = {"name": "body", "file": "parts/body.png", "pin": [-box[0], -box[1]], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")


def main():
    P, M, F = {}, {}, {}
    for i in ORDER:
        img = Image.open(SRC / f"{i}.jpg").convert("L")
        P[i] = lay(img, *LIES[i])
        M[i] = lay(Image.open(SRC / f"{i}-mask.png").convert("L"), *LIES[i]) / 255
        seen = lay(Image.new("L", img.size, 255), *LIES[i]) > 250
        F[i] = seen * (grow((M[i] > 0.05).astype(float), 22) < 0.05)
    total, left = np.zeros((H, W)), np.ones((H, W))
    for i in ORDER:
        both = (F[i] > 0) & (F[17] > 0)
        P[i] *= P[17][both].mean() / P[i][both].mean()
        w = np.clip(blur(F[i].astype(float), 5) * 2 - 1, 0, 1) * left
        total, left = total + P[i] * w, left - w
    # beyond the edge of a photo: its own edge goes on
    known = 1 - left
    place = np.where(known > 0.02, total / np.maximum(known, 0.02), 0)
    small = np.clip((0.6 - known) / 0.4, 0, 1)
    round_ = soft(place * (known > 0.6), 14) / np.maximum(soft((known > 0.6).astype(float), 14), 0.02)
    place = place * (1 - small) + round_ * small
    # the log goes on behind the bird
    log = moved(place, 400, 21)
    gap = np.clip(blur(((left > 0.03) & (shape([(1000, 480), (1500, 480), (1500, 960), (1000, 960)], 0) > 0.5)).astype(float), 9) * 2.4, 0, 1)
    low = shape([(1030, 716), (1200, 724), (1440, 738), (1440, 1000), (1030, 1000)], 5)
    place = place * (1 - gap) + log * gap
    knot = shape([(1148 + 74 * np.cos(q), 812 + 34 * np.sin(q)) for q in np.linspace(0, 6.28, 24)], 14)
    place = place * (1 - knot) + moved(place, -150, -26) * knot
    # the soft wood behind it: one wide blur of what the photos show there
    zone = shape([(1050, 520), (1066, 470), (1150, 438), (1215, 408), (1290, 352), (1370, 306), (1470, 268), (1552, 262), (1586, 560), (1606, 690), (1490, 690), (1478, 640), (1370, 620), (1366, 726), (1070, 716), (1050, 640)], 11)
    zone = zone * (1 - low) * (1 - shape(LEAF, 3))
    good = zone * (1 - gap) + 1e-4
    air, some = np.zeros((H, W)), np.zeros((H, W))
    for r in (54, 120, 260):
        n = soft(good, r)
        w = np.clip(n * 4, 0, 1) * (1 - some)
        air, some = air + soft(place * good, r) / np.maximum(n, 1e-4) * w, some + w
    air = soft(air / np.maximum(some, 1e-3), 30)
    place = place * (1 - zone) + air * zone
    # toes that stay on the branch in every photo
    for x, y, rx, ry in ((1088, 1036, 34, 40), (1352, 1010, 46, 46)):
        o = shape([(x + rx * np.cos(q), y + ry * np.sin(q)) for q in np.linspace(0, 6.28, 24)], 6)
        place = place * (1 - o) + moved(place, 110, -7) * o
    print("empty", float((place < 1).mean()))
    rig("wren-place", tone(place), None)
    for i in BIRDS:
        m, p = M[i], P[i]
        if i == 1:
            # the edge of the photo cuts the tail: the end of the tail of photo 17 goes on there
            right = np.arange(W) > (1340 - LEFT) * K
            row = np.nonzero(((m > 0.9) & right).sum(axis=1) > 60)[0][0] + 10
            here = np.nonzero((m[row] > 0.5) & right)[0]
            tail = M[17] * right
            wide = ((tail > 0.5).sum(axis=1)).astype(float)
            first = np.nonzero(wide)[0][0]
            other = first + 40 + int(np.argmin(np.abs(wide[first + 40 : first + 260] - len(here))))
            there = np.nonzero(tail[other] > 0.5)[0]
            dx, dy = round(here.mean() - there.mean()), row - other
            print("tail", i, row, len(here), len(there), dx, dy)
            mt, pt = np.roll(np.roll(tail, dx, 1), dy, 0), np.roll(np.roll(P[17], dx, 1), dy, 0)
            near = np.abs(np.arange(H) - row) < 60
            band = (mt > 0.9) & (m > 0.9) & near[:, None]
            pt = pt * p[band].mean() / pt[band].mean()
            t = ramp((row + 16 - np.arange(H)) / 16)[:, None]
            p, m = p * (1 - t) + pt * t, m * (1 - t) + mt * t
        inner = (m > 0.95).astype(float)
        near = blur(inner, 3)
        fill = blur(p / 255 * inner, 3) * 255 / np.maximum(near, 0.02)
        rig(f"wren-{i}", tone(np.where((m < 0.95) & (near > 0.05), fill, p)), ramp((m - 0.08) / 0.84))
    rig("wren-leaf", tone(place), shape(LEAF, 2))
    rig("wren-stem", tone(P[17]), shape(STEM, 3))


if __name__ == "__main__":
    main()
