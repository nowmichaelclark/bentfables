"""One great blue heron in one place, from five photos of one hunt (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/heron.py

It reads 0.jpg, 1.jpg, 2.jpg, 3.jpg and 5.jpg in
~/.cache/bentfables/sources/heron (iNaturalist observation 131808864, CC BY,
the numbers count the photos of the observation from 0). Beside each photo
lies its mask, for example 0-mask.png, made by BiRefNet-lite (MIT): one look
at the whole photo, and a second look at the bird alone.

The legs stand in the same place in photos 0 to 3, so all figures have the pin
of [0, 0] of the place and fit over each other:

- `heron-water`: the water without her. `heron-water-far` and
  `heron-water-near`: the same water with a soft edge, to let it drift.
- `heron-sparks`: the sun on the ripples of photo 5, in six groups.
- `heron-wait`: her body with the neck of photo 3, and the head of photo 5
  with the bill shut.
- `heron-strike`: the head under the water. `heron-splash`: its splash.
  `heron-churn`: the foot of the splash, for in front of her head.
- `heron-weed`, `heron-catch`, `heron-catch-high`: the head comes up with weed,
  and then the small catch is in the bill.
- `heron-shade-wait`, `heron-shade-weed`, `heron-shade-strike`: her dark
  picture on the water.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/heron").expanduser()
W, H = 2880, 2160
K = 2880 / 1860  # stage pixels for one pixel of photo 1
LEFT = 30
# Where a photo lies on photo 1: scale, turn part, x, y. Measured with 600 to 730 points of the water.
LIES = {0: (1.197, 0.017, -249.202, -152.895), 1: (1, 0, 0, 0), 2: (1.097, -0.017, -76.879, -146.108), 3: (1.101, -0.005, -100.089, -194.698)}


def lay(img, a, b, x, y):
    """The picture on the stage. a, b: scale and turn. x, y: where its corner lies."""
    n = a * a + b * b
    # from a stage pixel back to a pixel of the picture
    c, s = a / n / K, b / n / K
    ox, oy = LEFT - x, -y
    m = (c, s, (a * ox + b * oy) / n, -s, c, (-b * ox + a * oy) / n)
    return img.transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BICUBIC, fillcolor=0)


def arr(img):
    return np.asarray(img, float)


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def blur(a, r):
    return arr(grey(a * 255).filter(ImageFilter.GaussianBlur(r))) / 255


def grow(a, n):
    small = grey(a * 255).resize((W // 8, H // 8))
    return arr(small.filter(ImageFilter.MaxFilter(n // 8 * 2 + 1)).resize((W, H))) / 255


def shape(points, soft):
    """points: pixels of photo 1."""
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([((x - LEFT) * K, y * K) for x, y in points], fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(soft))) / 255


def box(x0, y0, x1, y1, soft=0):
    return shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], soft)


def rig(name, layers):
    """layers: (part, picture, alpha, joint in stage pixels), from the back to the front."""
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, picture, alpha, joint) in enumerate(layers):
        if alpha is None:
            img, at = grey(picture), (0, 0)
        else:
            la = Image.merge("LA", (grey(picture), grey(alpha * 255)))
            seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
            la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
            at = seen.getbbox()
            img = la.crop(at)
        img.save(d / f"parts/{part}.png", optimize=True)
        joint = [round(v) for v in joint]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - at[0], joint[1] - at[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def fray(a, seed):
    """Both ends of her dark picture run out into the ripples: each row is pulled to a side."""
    q = np.random.RandomState(seed)
    y = np.arange(H)
    pull = sum(k * np.interp(y, np.arange(0, H + step, step), q.uniform(-1, 1, len(np.arange(0, H + step, step)))) for k, step in ((46, 11), (34, 27), (26, 70)))
    lit = np.nonzero(a.max(axis=0) > 0.5)[0]
    first, last = lit[0], lit[-1]
    x = np.arange(W, dtype=float)
    ends = np.maximum(ramp((first + 330 - x) / 330), ramp((x - last + 330) / 330))
    deep = ramp((y - 1640) / 200)[:, None]  # not at her legs
    sx = np.clip(x[None, :] + pull[:, None] * ends[None, :] * deep, 0, W - 1)
    low = sx.astype(int)
    part = sx - low
    high = np.minimum(low + 1, W - 1)
    r = y[:, None]
    return a[r, low] * (1 - part) + a[r, high] * part


def clean(p, m):
    """No light water in the soft edge of the mask: the colour there comes from inside the bird."""
    inside = (m > 0.93).astype(float)
    near = blur(inside, 5)
    fill = blur(p / 255 * inside, 5) * 255 / np.maximum(near, 0.02)
    return np.where((m < 0.93) & (near > 0.03), np.minimum(p, fill), p)


def bright(p):
    """The water in more light: her dark shape stands out."""
    v = np.maximum(p * 1.34 - 10, 0)
    return np.where(v > 200, 200 + 55 * (1 - np.exp(-(v - 200) / 55)), v)


def main():
    P, M, seen = {}, {}, {}
    for i, (a, b, x, y) in LIES.items():
        img = Image.open(SRC / f"{i}.jpg").convert("L")
        P[i] = arr(lay(img, a, b, x, y))
        M[i] = arr(lay(Image.open(SRC / f"{i}-mask.png").convert("L"), a, b, x, y)) / 255
        seen[i] = arr(lay(Image.new("L", img.size, 255), a, b, x, y)) / 255
    # ---- the water: each place from a photo where she does not stand
    hide = {
        0: np.maximum(np.maximum(box(110, 880, 1160, 1300), box(110, 1290, 890, 1420)), box(770, 330, 1370, 1350)),
        1: np.maximum(box(110, 880, 1200, 1410), box(850, 700, 1200, 940)),
        2: np.maximum(box(70, 880, 640, 1140), box(70, 1110, 890, 1400)),
        3: np.maximum(box(70, 880, 640, 1140), box(70, 1110, 860, 1400)),
    }
    free = {i: (1 - np.maximum(grow((M[i] > 0.1).astype(float), 40), hide[i])) * (seen[i] > 0.99) for i in P}
    free = {i: (blur(f, 10) > 0.97).astype(float) for i, f in free.items()}
    both = free[0] * free[1] * free[2] * free[3]
    level = {i: float((P[0] * both).sum() / (P[i] * both).sum()) for i in P}
    print("level", {i: round(v, 3) for i, v in level.items()})
    for i in P:
        P[i] *= level[i]
    turn = 2 * round((880 - LEFT) * K)

    def beside(i):
        # the water on the right of her, mirrored, so that it goes on without a step
        x = turn - np.arange(W)
        ok = (x >= 0) & (x < W) & (np.arange(W) < 1130)
        x = np.clip(x, 0, W - 1)
        return P[i][:, x], free[i][:, x] * ok

    def shift(i, by):
        by, p, f = round(by * K), np.zeros((H, W)), np.zeros((H, W))
        p[:, : W - by], f[:, : W - by] = P[i][:, by:], free[i][:, by:]
        return p, f

    first = [(P[0], free[0]), (P[2], free[2]), (P[3], free[3]), (P[1], free[1]), beside(2), beside(3), beside(1), beside(0)]
    first += [shift(i, by) for by in (390, 520, 700) for i in (2, 3, 1, 0)]

    def edge(f):
        wide = np.pad(f, 90, mode="edge")
        small = grey(wide * 255).filter(ImageFilter.GaussianBlur(26))
        return arr(small)[90:-90, 90:-90] / 255

    left, total, weight = np.ones((H, W)), np.zeros((H, W)), np.zeros((H, W))
    for p, f in first:
        w = np.clip(edge(f) * 2 - 1, 0, 1)
        total, weight, left = total + p * w * left, weight + w * left, left * (1 - w)
    print("water without a source:", float((weight < 0.05).mean()))
    water = total / np.maximum(weight, 1e-3)
    low = blur(water / 255, 60) * 255
    water = np.where(weight < 0.05, low, water)
    water = bright(water)
    rig("heron-water", [("body", water, None, (0, 0))])
    rows = np.arange(H)[:, None]
    side = ramp(np.arange(W) / 90) * ramp((W - 1 - np.arange(W)) / 90)
    zero = (0, 0)
    rig("heron-water-far", [("body", water, ramp((1190 - rows) / 420) * np.ones((1, W)), zero)])
    rig("heron-water-near", [("body", water, ramp((rows - 1000) / 420) * ramp((H + 60 - rows) / 200) * side, zero)])
    # ---- the sun on the ripples
    img = Image.open(SRC / "5.jpg").convert("L")
    light = arr(lay(img, 1.1, 0, -180, -10))
    her = grow((arr(lay(Image.open(SRC / "5-mask.png").convert("L"), 1.1, 0, -180, -10)) > 20).astype(float), 24)
    light = np.clip((light - 172) / 60, 0, 1) * (1 - her) * ramp((1150 - rows) / 300)
    # each spark is whole in one group: the largest number in it goes to all its pixels
    on = light > 0.02
    number = np.where(on, np.arange(H * W).reshape(H, W) % 9973 + 1, 0).astype(np.int32)
    for _ in range(150):
        bigger = np.max([number, np.roll(number, 1, 0), np.roll(number, -1, 0), np.roll(number, 1, 1), np.roll(number, -1, 1)], axis=0)
        number = np.where(on, bigger, 0)
    whole = [light * on * (number % 6 == g) for g in range(6)]
    rig("heron-sparks", [(f"s{g}", np.full((H, W), 250.0), whole[g], zero) for g in range(6)])
    # the mask of photo 1 misses the wet weed at the tip of the bill
    M[1] = np.maximum(M[1], np.clip((84 - P[1]) / 30, 0, 1) * shape([(1000, 700), (1060, 690), (1130, 720), (1150, 800), (1185, 880), (1120, 880), (1080, 800), (1040, 800)], 3))
    # ---- the birds
    foot = ((440 - LEFT) * K, 905 * K)
    for i, name in ((0, "heron-strike"), (1, "heron-weed"), (2, "heron-catch"), (3, "heron-catch-high")):
        rig(name, [("body", clean(P[i], M[i]), M[i], foot)])
    # the head of photo 5 on the neck of photo 3
    s = 1.24
    neck5, neck3 = (930, 135), (806, 205)  # the middle of the neck in photo 5, and in photo 1's pixels
    x, y = neck3[0] - neck5[0] * s, neck3[1] - neck5[1] * s
    p5 = arr(lay(Image.open(SRC / "5.jpg").convert("L"), s, 0, x, y))
    m5 = arr(lay(Image.open(SRC / "5-mask.png").convert("L"), s, 0, x, y)) / 255
    m5 *= 1 - shape([(838, 236), (838, 206), (850, 196), (920, 196), (920, 236)], 4)  # her throat is wider in photo 5
    cut = (neck3[1] + 10) * K
    top = ramp((cut + 30 - rows) / 60) * np.ones((1, W))
    three = np.abs(M[3] - 0)
    keep = 1 - ramp((cut - 10 - rows) / 40) * box(560, 0, 1400, 400)
    keep *= 1 - shape([(824, 100), (1400, 0), (1400, 420), (960, 420), (915, 300), (884, 236), (862, 224), (836, 222), (826, 205)], 2)
    inner = (three > 0.9) & (np.abs(rows - cut) < 60)
    five = (m5 > 0.9) & (np.abs(rows - cut) < 60)
    print("neck: photo 3", P[3][inner].mean(), "photo 5", p5[five].mean())
    p5 *= P[3][inner].mean() / p5[five].mean()
    rig("heron-wait", [("body", clean(P[3], M[3]), M[3] * keep, foot), ("head", clean(p5, m5), m5 * top, ((neck3[0] - LEFT) * K, neck3[1] * K))])
    # ---- the splash, and her dark picture on the water
    splash = shape([(800, 860), (960, 780), (990, 640), (1040, 400), (1100, 320), (1300, 330), (1330, 700), (1380, 860), (1330, 960), (1290, 1330), (1080, 1330), (1040, 990), (900, 960)], 26)
    rig("heron-splash", [("body", bright(P[0]), splash * (1 - blur((M[0] > 0.25).astype(float), 3)), ((1160 - LEFT) * K, 880 * K))])
    churn = shape([(900, 850), (960, 800), (1060, 790), (1200, 830), (1290, 880), (1240, 930), (1100, 960), (960, 950), (890, 900)], 16)
    rig("heron-churn", [("body", bright(P[0]) * (1 - M[0]) + P[0] * M[0], churn, ((1160 - LEFT) * K, 880 * K))])
    for i, name, area in (
        (2, "heron-shade-wait", [(70, 895), (900, 895), (900, 1400), (70, 1400)]),
        (1, "heron-shade-weed", [(110, 895), (1190, 895), (1190, 1400), (110, 1400)]),
        (0, "heron-shade-strike", [(110, 895), (1130, 880), (1130, 1400), (110, 1400)]),
    ):
        dark = np.clip((0.86 * low - blur(P[i] / 255, 1) * 255) / (0.86 * low - 38), 0, 1)
        a = dark * shape(area, 14) * (blur(seen[i], 6) > 0.99) * (1 - np.where(rows > 895 * K, 0, M[i]))
        rig(name, [("body", np.full((H, W), 36.0), fray(a, 7 + i), foot)])


if __name__ == "__main__":
    main()
