"""A rufous hummingbird and her two chicks at the nest, from four photos (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/rufous.py

It reads 0.jpg to 3.jpg in ~/.cache/bentfables/sources/rufous (iNaturalist
observation 369584767, CC0, the photos in their order there) and two masks for
each, made by BiRefNet-lite (MIT): 0-wide.png from the whole photo, and
0-mask.png from a nearer look. All figures have the pin of [0, 0] of the place:

- `rufous-place`: the nest, the branches and the soft wood behind them.
- `rufous-light`: other light in the soft wood, from photo 1. `rufous-sun`: the
  sun on the nest, from photo 1. Fade them in and out.
- `rufous-chick-a`, `rufous-chick-b`: the chicks alone, from photo 0.
- `rufous-rim-0` to `-3`: she stands on the rim and bends her head a little more.
- `rufous-feed-0` to `-4`: she feeds a chick. Her head goes down by small steps.
- `rufous-wings`: she opens her wings over the nest. `rufous-hover`: the same,
  and the wings are smeared, as in a slow photo.
- `rufous-sit-0` to `-4`: she sits on the nest. The bill goes from low to high.

The steps are one photo, bent a little (stretch.py). Nothing is drawn.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp  # noqa: E402
from stretch import bend  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/rufous").expanduser()
W, H = 2880, 2160
LEFT, TOP = 380, 215
K = 2880 / 1300  # stage pixels for one pixel of photo 1
# Where a photo lies on photo 1, by the nest: scale, turn part, x, y
LIES = {0: (1.527, -0.0171, -586.34, -549.87), 1: (1, 0, 0, 0), 2: (0.9986, -0.0221, -32.05, 0.39), 3: (0.9894, -0.0821, -17.76, 60.92)}


def arr(img):
    return np.asarray(img, float)


def grey(a):
    a = np.where(a < 252, np.round(np.asarray(a) / 2) * 2, a)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def soft(a, r):
    """A blur of any numbers. A wide one is made on a small picture."""
    n = max(1, int(r // 6))
    f = Image.fromarray(np.asarray(a, np.float32))
    if n == 1:
        return arr(Image.fromarray(np.clip(np.asarray(a) * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) / 255
    small = arr(f.resize((W // n, H // n), Image.Resampling.BOX))
    t = np.arange(-18, 19)
    g = np.exp(-(t**2) / (2 * (r / n) ** 2))
    g /= g.sum()
    small = np.pad(small, 18, mode="edge")
    small = np.apply_along_axis(lambda v: np.convolve(v, g, "valid"), 0, small)
    small = np.apply_along_axis(lambda v: np.convolve(v, g, "valid"), 1, small)
    return arr(Image.fromarray(small.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC))


def grow(a, n):
    small = Image.fromarray((a * 255).astype(np.uint8)).resize((W // 4, H // 4))
    return arr(small.filter(ImageFilter.MaxFilter(n // 4 * 2 + 1)).resize((W, H))) / 255


def lay(img, a, b, x, y):
    n = a * a + b * b
    c, s = a / n / K, b / n / K
    ox, oy = LEFT - x, TOP - y
    m = (c, s, (a * ox + b * oy) / n, -s, c, (-b * ox + a * oy) / n)
    return arr(img.transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BICUBIC, fillcolor=0))


def at(points):
    return [((x - LEFT) * K, (y - TOP) * K) for x, y in points]


def shape(points, r=3):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(at(points), fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def rig(name, picture, alpha):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    if alpha is None:
        img, box = grey(picture), (0, 0)
    else:
        la = Image.merge("LA", (grey(picture), Image.fromarray(np.clip(alpha * 255, 0, 255).astype(np.uint8))))
        seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
        la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
        box = seen.getbbox()
        img = la.crop(box)
    img.save(d / "parts/body.png", optimize=True)
    part = {"name": "body", "file": "parts/body.png", "pin": [-box[0], -box[1]], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")


def clean(p, m):
    """No light from behind in the soft edge: the grey there comes from inside the bird."""
    inside = (m > 0.95).astype(float)
    near = soft(inside, 4)
    fill = soft(p / 255 * inside, 4) * 255 / np.maximum(near, 0.02)
    return np.where((m < 0.95) & (near > 0.03), fill, p)


def turned(points, about, degrees, dx=0, dy=0):
    t = np.radians(degrees)
    p = np.array(points, float) - about
    return np.stack([p[:, 0] * np.cos(t) - p[:, 1] * np.sin(t), p[:, 0] * np.sin(t) + p[:, 1] * np.cos(t)], 1) + about + (dx, dy)


def steps(name, p, m, still, head, about, moves):
    """One figure for each move of the head: (degrees, dx, dy)."""
    fix = np.array([(0, 0), (W, 0), (0, H), (W, H), (W / 2, 0), (W / 2, H), (0, H / 2), (W, H / 2)], float)
    frm = np.vstack([np.array(at(still + head)), fix])
    for i, move in enumerate(moves):
        if any(move):
            to = np.vstack([np.array(at(still)), np.array(at(turned(head, about, *move))), fix])
            rig(f"{name}-{i}", bend(p, to, frm), bend(m, to, frm))
        else:
            rig(f"{name}-{i}", p, m)


def main():
    P, N, V = {}, {}, {}
    for i, lie in LIES.items():
        img = Image.open(SRC / f"{i}.jpg").convert("L")
        P[i] = lay(img, *lie)
        near, wide = (lay(Image.open(SRC / f"{i}-{n}.png").convert("L"), *lie) / 255 for n in ("mask", "wide"))
        N[i] = np.maximum(near, wide) if i in (0, 2) else near
        V[i] = (lay(Image.new("L", img.size, 255), *lie) > 250).astype(float)
    # what BiRefNet does not see: the chick that is fed, and the shade in the nest
    hide = {
        0: shape([(870, 500), (990, 560), (1090, 590), (1190, 690), (1110, 700), (985, 672), (890, 668)], 1),
        1: shape([(840, 500), (1200, 480), (1300, 700), (1190, 730), (1000, 690), (840, 672)], 1),
        2: shape([(690, 330), (1000, 330), (1040, 420), (1370, 350), (1370, 700), (1130, 690), (985, 672), (850, 655), (860, 560), (690, 580)], 1),
        3: shape([(860, 500), (900, 560), (950, 460), (1070, 480), (1090, 700), (985, 680), (860, 655)], 1),
    }
    free = {i: (1 - np.maximum(grow((N[i] > 0.08).astype(float), 14), hide[i])) * V[i] for i in P}
    # ---- the place. The other photos get the light of photo 2 before they fill its gaps
    base = P[2]
    total, left = base * soft(free[2], 5), 1 - soft(free[2], 5)
    for i in (0, 3, 1):
        both = free[i] * free[2]
        lift = soft((base - P[i]) * both, 110) / np.maximum(soft(both, 110), 0.02)
        w = soft(free[i], 5) * left
        total, left = total + (P[i] + lift) * w, left - w
    print("place without a source", float((left > 0.5).mean()))
    low = soft(total, 40) / np.maximum(soft(1 - left, 40), 0.05)
    place = total + low * left
    rig("rufous-place", place, None)
    # ---- the light
    tree = np.clip(np.abs(place - soft(place, 26)) / 14 - 0.5, 0, 1)
    wood = 1 - np.clip(soft(grow(soft(tree, 5), 16), 9) * 1.6 - 0.1, 0, 1)
    rig("rufous-light", soft(P[1] * free[1], 24) / np.maximum(soft(free[1], 24), 0.05), wood * soft(free[1], 12))
    nest = shape([(700, 640), (870, 600), (985, 668), (1090, 690), (1200, 720), (1210, 860), (1150, 1000), (1060, 1080), (760, 1080), (640, 960), (650, 760)], 22)
    rig("rufous-sun", P[1], nest * soft(free[1], 3))
    # ---- the chicks alone
    m0 = np.maximum(N[0], 0)
    rig("rufous-chick-a", clean(P[0], m0), m0 * shape([(880, 490), (930, 490), (985, 600), (990, 690), (880, 690)], 2))
    wide = lay(Image.open(SRC / "0-wide.png").convert("L"), *LIES[0]) / 255
    rig("rufous-chick-b", clean(P[0], wide), wide * shape([(960, 590), (1030, 585), (1062, 620), (1100, 662), (1110, 690), (965, 690)], 2))
    # ---- on the rim
    m = N[0] * shape([(995, 340), (1420, 340), (1420, 900), (1160, 820), (1158, 684), (1100, 674), (1052, 612), (1030, 540), (995, 420)], 2)
    body = [(1035, 500), (1040, 580), (1060, 640), (1110, 674), (1160, 684), (1180, 520), (1240, 600), (1270, 700), (1340, 770), (1325, 850), (1110, 560), (1160, 460)]
    head = [(1010, 389), (1040, 390), (1080, 360), (1130, 370), (1150, 400), (1135, 402), (1080, 400), (1060, 440), (1110, 440)]
    steps("rufous-rim", clean(P[0], m), m, body, head, (1120, 470), [(0, 0, 0), (-4, 0, 1), (-9, -1, 3), (-14, -3, 6)])
    # ---- she feeds
    m = N[3] * shape([(850, 330), (1400, 330), (1400, 860), (1170, 850), (1168, 712), (1100, 690), (985, 678), (850, 660)], 2)
    body = [(1070, 560), (1075, 640), (1140, 690), (1190, 830), (1270, 800), (1260, 600), (1200, 470), (1130, 510), (870, 640), (890, 640), (880, 560), (930, 660), (1000, 670), (1060, 670)]
    head = [(960, 430), (980, 380), (1030, 350), (1080, 370), (1060, 470), (1000, 470), (970, 480), (1000, 540), (980, 540), (1010, 570), (1000, 595)]
    steps("rufous-feed", clean(P[3], m), m, body, head, (1110, 450), [(1.5, 2, -5), (0, 0, 0), (-1, -1, 5), (-2, -2, 10), (-3, -3, 15)])
    # ---- the wings
    m = N[2] * shape([(690, 330), (1380, 330), (1380, 720), (1130, 690), (985, 684), (855, 660), (860, 610), (690, 590)], 2)
    p2 = clean(P[2], m)
    rig("rufous-wings", p2, m)
    far = shape([(1070, 460), (1230, 340), (1390, 340), (1390, 430), (1195, 545), (1165, 520)], 3)
    near = shape([(790, 330), (880, 330), (985, 455), (965, 480), (930, 455)], 3)
    a, q = m * (1 - far) * (1 - near), p2
    whole, light = a, q * a
    for wing, root, first, last in ((far, (1120, 500), -34, 26), (near, (1000, 490), -30, 30)):
        n, sa, sp = 13, 0, 0
        for k in range(n):
            t = np.radians(first + (last - first) * k / (n - 1))
            (cx, cy), c, s = at([root])[0], np.cos(t), np.sin(t)
            go = (c, s, cx - c * cx - s * cy, -s, c, cy + s * cx - c * cy)
            ga, gp = (arr(Image.fromarray(v.astype(np.float32)).transform((W, H), Image.Transform.AFFINE, go, Image.Resampling.BILINEAR)) for v in (m * wing, m * wing * p2))
            sa, sp = sa + ga / n, sp + gp / n
        sa, sp = sa * 1.7, sp * 1.7
        over = np.maximum(sa, 1)
        sa, sp = sa / over, sp / over
        light, whole = light + sp * (1 - whole), whole + sa * (1 - whole)
    rig("rufous-hover", light / np.maximum(whole, 1e-3), whole)
    # ---- she sits
    m = N[1] * shape([(560, 440), (1300, 440), (1300, 760), (1160, 735), (1000, 676), (838, 664), (838, 560), (560, 540)], 2)
    body = [(850, 660), (900, 640), (960, 670), (1100, 720), (1230, 720), (1190, 630), (1100, 540), (1100, 510), (1020, 590), (1060, 640), (845, 610), (850, 560)]
    head = [(660, 497), (740, 502), (820, 507), (850, 515), (880, 490), (930, 475), (980, 490), (905, 530), (870, 540), (950, 540)]
    steps("rufous-sit", clean(P[1], m), m, body, head, (950, 560), [(-5, 0, 5), (-2.5, 0, 2), (0, 0, 0), (2.5, 1, -2), (5.5, 2, -5)])


if __name__ == "__main__":
    main()
