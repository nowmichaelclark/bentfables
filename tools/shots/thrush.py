"""One hermit thrush at the edge of a creek, from eight photos of one visit (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/thrush.py

It reads N.jpg and N-mask.png in ~/.cache/bentfables/sources/thrush (iNaturalist
observation 411862637, CC BY, the photos counted from 0). The masks come from
BiRefNet-lite (MIT). The stone is the same in all of them, so `LIES` lays each
photo over photo 7 (scale, turn part, x, y, measured with 270 to 380 points).
All figures are on the stage, with the pin of [0, 0]:

- `thrush-place`: the stone, the creek and the dead leaves without the bird. Each
  pixel comes from a photo in which the bird is not there. Where it is in all of
  them, the soft leaves behind go on.
- `thrush-water-1` to `-4`: the same water in other photos. A slow change from
  one to the next is how the creek moves.
- `thrush-N`: the bird, one figure for each photo (not 0 and 6). In `thrush-8`
  the tail is a part of its own, because this bird lifts it.
- `thrush-near-N`: the water at the bird in that photo, with its own ripples.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import wren
from kettle import ROOT, ramp
from rufous import soft
from wren import arr, blur, grow, img8, lay, tone

SRC = Path("~/.cache/bentfables/sources/thrush").expanduser()
W, H = wren.W, wren.H
K, TOP = 2880 / 2320, -275
wren.K, wren.LEFT, wren.TOP = K, 0, TOP  # lay() reads these
LIES = {0: (0.8484, 0.0015, 208.01, -212.13), 1: (0.9446, 0.0141, 245.82, -419.89), 2: (0.9631, 0.0011, 419.71, -453.61), 3: (0.9429, 0.0038, 68.04, -633.64), 4: (0.9054, 0.0016, 302.07, -323.08), 5: (0.8244, 0.0016, 132.11, 2.47), 6: (0.785, 0.0083, 247.11, 9.08), 7: (1.0, 0.0, 0.0, 0.0), 8: (0.8573, -0.0023, 120.40, -374.98)}
ORDER = (7, 8, 4, 3, 2, 5, 1, 0, 6)
BIRDS = (1, 2, 3, 4, 5, 7, 8)
SHORE = [(-20, 640), (60, 638), (170, 628), (262, 612), (330, 630), (400, 642), (480, 654), (560, 640), (606, 598), (690, 570), (760, 528), (800, 484), (850, 460), (1040, 470), (1040, 780), (-20, 780)]
POOL = [(106, 562), (180, 548), (262, 556), (318, 570), (318, 592), (262, 600), (180, 574)]

TAIL = [(650, 1398), (830, 1338), (975, 1310), (910, 1438), (830, 1528), (500, 1838), (370, 1838)]  # stage pixels


def patch(points, r):
    """A soft shape. The points are pixels of photo 7, divided by 2.2917, from 190 above it."""
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([(x * 2.2917 * K, (y * 2.2917 - 190 - TOP) * K) for x, y in points], fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def stage(points, r):
    """A soft shape, in stage pixels."""
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def down(m, n):
    """The mask, drawn out downwards: where the bird is mirrored in the water."""
    out = m.copy()
    for k in range(24, n + 1, 24):
        out[k:] = np.maximum(out[k:], m[:-k] * (1 - 0.6 * k / n))
    return out


def inside(seen, n):
    """1 inside a photo, to 0 at its edge in n pixels."""
    return ramp((soft(seen.astype(float), n / 2) - 0.5) * 2)


def part(name, picture, alpha):
    la = Image.merge("LA", (img8(np.round(picture / 2) * 2), img8(alpha * 255)))
    seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
    la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
    box = seen.getbbox()
    return name, la.crop(box), box


def rig(name, parts, pins=None):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    out = []
    for z, (n, img, box) in enumerate(parts, 1):
        img.save(d / f"parts/{n}.png", optimize=True)
        at = (pins or {}).get(n, (0, 0))
        out.append({"name": n, "file": f"parts/{n}.png", "pin": [at[0] - box[0], at[1] - box[1]], "at": list(at), "z": z})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": out}, indent=2) + "\n")


def main():
    P, M, S, F = {}, {}, {}, {}
    for i in ORDER:
        img = Image.open(SRC / f"{i}.jpg").convert("L")
        P[i] = lay(img, *LIES[i])
        M[i] = lay(Image.open(SRC / f"{i}-mask.png").convert("L"), *LIES[i]) / 255
        S[i] = lay(Image.new("L", img.size, 255), *LIES[i]) > 250
        F[i] = S[i] * (grow((M[i] > 0.05).astype(float), 26) < 0.05)
        both = F[i] & F[7]
        P[i] *= P[7][both].mean() / P[i][both].mean()
    # what is near and sharp has narrow seams, the soft leaves behind have wide ones
    land = patch([(-20, 518), (240, 500), (372, 464), (480, 438), (600, 424), (720, 412), (790, 410), (806, 432), (850, 450), (1040, 460), (1040, 780), (-20, 780)], 4)
    known, place = 0, 0
    for n, where in ((26, land), (150, 1 - land)):
        total, left = np.zeros((H, W)), np.ones((H, W))
        for i in ORDER:
            w = inside(F[i], n) * left
            total, left = total + P[i] * w, left - w
        known = known + (1 - left) * where
        place = place + total / np.maximum(1 - left, 0.02) * where
    # right of the last photo: the leaves go on as in a mirror, and the water from beside it goes on
    x, end = np.arange(W), 1990 * K
    side = ramp((x - end) / 40)[None, :] * np.ones((H, 1))
    far = [place[:, np.clip(np.where(x > end, end - (x - end) * q, x), 0, W - 1).round().astype(int)] for q in (0.95, 0.28)]
    low = ramp((np.arange(H) / K + TOP - 440) / 220)[:, None]
    far = far[0] * (1 - low) + far[1] * low
    near = np.roll(np.roll(place, round(300 * K), 1), round(20 * K), 0)
    place = place * (1 - side * (1 - land)) + far * side * (1 - land)
    wide = ramp((x - end + 200) / 220)[None, :] * land
    place = place * (1 - wide) + near * wide
    # white glints in the corner draw the eye: the water from beside them goes there
    glint = patch([(-20, 684), (60, 684), (110, 700), (130, 800), (-20, 800)], 12)
    place = place * (1 - glint) + np.roll(place, round(-420 * K), 1) * glint
    good = (known > 0.5) | (side > 0.5) & (np.arange(H) > (20 - TOP) * K)[:, None]
    # behind the bird and in the upper corners: the soft leaves around it go on
    top = patch([(360, 474), (386, 460), (430, 449), (478, 438), (478, 497), (440, 502), (360, 496)], 6)
    place = place * (1 - top) + np.roll(np.roll(place, round(-300 * K), 1), round(66 * K), 0) * top
    zone = ramp(blur(grow((~good).astype(float), 60), 24) * 1.5) * (1 - land)
    sure = (1 - zone) * good * (1 - land) + 1e-5
    air, some = np.zeros((H, W)), np.zeros((H, W))
    for r in (40, 90, 200, 420):
        n = soft(sure, r)
        w = np.clip(n * 4, 0, 1) * (1 - some)
        air, some = air + soft(place * sure, r) / np.maximum(n, 1e-5) * w, some + w
    air = soft(air / np.maximum(some, 1e-3), 24)
    place = place * (1 - zone) + air * zone
    back = soft(place * (1 - land), 12) / np.maximum(soft(1 - land, 12), 0.02)
    place = place * land + back * (1 - land)
    print("empty", float((place < 1).mean()))
    rig("thrush-place", [("body", img8(tone(place)), (0, 0))])
    water = np.maximum(patch(SHORE, 9), patch(POOL, 7))
    for k, (i, dx, dy) in enumerate(((8, -300, 14), (4, 420, -20), (5, -560, 26), (2, 250, 10)), 1):
        w = inside(F[i] & (down(grow((M[i] > 0.05).astype(float), 26), 260) < 0.1), 90)
        other = np.roll(np.roll(place, dx, 1), dy, 0)
        shore = np.roll(np.roll(patch(SHORE, 9), dx, 1), dy, 0)
        seam = np.abs(np.arange(W) - dx % W)[None, :]
        rest = ramp((shore - 0.6) * 2.5) * ramp((seam - 6) / 120)
        a = np.maximum(w, rest)
        p = P[i] * w + other * (1 - w)
        rig(f"thrush-water-{k}", [part("body", tone(p), a * water)])
    for i in BIRDS:
        m, p = M[i], P[i]
        near = patch(SHORE, 9) * inside(S[i], 50) * ramp(blur(down(grow((m > 0.3).astype(float), 60), 300), 40) * 1.7)
        rig(f"thrush-near-{i}", [part("body", tone(p), near)])
        inner = (m > 0.95).astype(float)
        wide = blur(inner, 3)
        fill = blur(p / 255 * inner, 3) * 255 / np.maximum(wide, 0.02)
        p, m = tone(np.where((m < 0.95) & (wide > 0.05), fill, p)), ramp((m - 0.08) / 0.84)
        if i != 8:
            rig(f"thrush-{i}", [part("body", p, m)])
            continue
        cut = stage(TAIL, 9)
        root = stage([(x + 40, y - 90) if k < 3 else (x, y) for k, (x, y) in enumerate(TAIL)], 9)
        rig("thrush-8", [part("tail", p, m * np.maximum(cut, root)), part("body", p, m * (1 - cut))], {"tail": (822, 1344)})


if __name__ == "__main__":
    main()
