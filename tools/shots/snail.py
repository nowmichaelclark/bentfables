"""One snail in one place, horns in and horns out (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/snail.py

It reads s3933032.png and s3933033.png (two photos of iNaturalist observation
3399033, CC BY, at the size of the stage) and their masks by `bent cut mask`,
in ~/.cache/bentfables/sources/snail. For each photo it writes, with the pin
of [0, 0] of the photo:

- `snail-place-in`, `snail-place-out`: the whole photo, with the snail.
- `snail-horns-in`, `snail-horns-out`: the snail alone. Each of the two long
  horns is a part with its joint.

- `snail-ground-out`: a sheet that fits over `snail-place-out` and hides the
  two horns, the head and the neck. The ground there is real: from the other
  photo, warped to fit (WARP), or the same straw and stalk a little farther on.

The camera moved a little between the photos, so the two places do not fit
over each other.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/snail").expanduser()
# photo, then for each horn: its outline and its joint
SNAILS = {
    "in": (3933032, {
        "horn_far": ([(2260, 1154), (2300, 1114), (2440, 976), (2524, 976), (2520, 1048), (2392, 1136), (2336, 1198), (2300, 1206)], (2302, 1178)),
        "horn_near": ([(2252, 1412), (2256, 1366), (2300, 1342), (2350, 1362), (2502, 1500), (2502, 1560), (2458, 1574), (2404, 1556), (2318, 1456)], (2284, 1382))}),
    "out": (3933033, {
        "horn_far": ([(2130, 1000), (2176, 944), (2214, 794), (2282, 590), (2350, 590), (2336, 660), (2262, 954), (2248, 1034), (2188, 1044)], (2216, 1016)),
        "horn_near": ([(2236, 1222), (2238, 1134), (2280, 1122), (2390, 1164), (2520, 1224), (2660, 1280), (2660, 1340), (2620, 1360), (2556, 1328), (2408, 1258), (2288, 1230)], (2262, 1166))}),
}


# Where the ground of the photo with the horns out lies in the other photo. A middle
# point, then shift and size. They were found by measuring (the best correlation).
WARP = {
    "node": ((2145, 885), (239.6, -188.8, 1.151, -0.186, 0.089, 1.179)),
    "twig": ((2575, 1260), (186.4, -194.4, 1.233, -0.177, 0.140, 1.070)),
    "log": ((2555, 1390), (163.0, -179.3, 1.043, -0.061, 0.003, 1.190)),
}
HEAD = [(1950, 900), (2150, 900), (2230, 560), (2420, 560), (2420, 1000), (2720, 1200), (2720, 1420), (2300, 1420), (2140, 1470), (1950, 1470)]
STRAW = [(1700, 672), (1700, 762), (2880, 1172), (2880, 1078)]
STALK = [(2010, 890), (2075, 905), (2480, 400), (2400, 400)]


def shape(points, soft):
    page = Image.new("L", (2880, 2160), 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def ground():
    pic, snail = {}, {}
    for name, (photo, _) in SNAILS.items():
        pic[name] = np.asarray(Image.open(SRC / f"s{photo}.png").convert("L"), float)
        snail[name] = np.asarray(Image.open(SRC / f"mask-{photo}.png").convert("L").filter(ImageFilter.MaxFilter(21)), float) > 8
    out = pic["out"]
    hole = snail["out"] & (shape(HEAD, 1) > 0.5)
    cover = blur(hole.astype(float), 7)
    cover = np.maximum(ramp(cover / 0.5), hole)
    know = ~snail["out"]
    tone = beside(out, know, (24, 60, 160, 400))
    result, done = np.zeros(out.shape), np.zeros(out.shape)
    y, x = np.mgrid[0:2160, 0:2880].astype(float)

    def add(picture, good, where, level):
        """Put a picture where nothing is yet. level: bring it to the light of the place."""
        nonlocal result, done
        w = ramp((blur(good.astype(float), 7) - 0.5) / 0.4) * where * (1 - done)
        if level:
            picture = picture + (blur(tone, 30) - beside(picture, good, (40, 120))) * level
        result, done = result + w * picture, done + w

    def moved(dx, dy):
        return np.roll(out, (-dy, -dx), (0, 1)), np.roll(know, (-dy, -dx), (0, 1))

    def warped(key):
        (cx, cy), (tx, ty, a, b, c, d) = WARP[key]
        u, v = cx + tx + a * (x - cx) + b * (y - cy), cy + ty + c * (x - cx) + d * (y - cy)
        ok = (u > 4) & (v > 4) & (u < 2874) & (v < 2154)
        u, v = u.clip(0, 2878), v.clip(0, 2158)
        i, j = u.astype(int), v.astype(int)
        f, g = u - i, v - j
        q = pic["in"]
        got = (q[j, i] * (1 - f) + q[j, i + 1] * f) * (1 - g) + (q[j + 1, i] * (1 - f) + q[j + 1, i + 1] * f) * g
        return got, ok & ~snail["in"][j, i]

    for dx, dy in ((92, -112), (-76, 92), (150, -182)):
        add(*moved(dx, dy), shape(STALK, 3) * (y < 860), 0)
    for dx, dy in ((150, 52), (-130, -45), (250, 87)):
        add(*moved(dx, dy), shape(STRAW, 3), 0)
    # Only above the straw: below it the other photo knows better.
    far = ramp((672 + 0.345 * (x - 1700) + 6 - y) / 14) * ramp((x - 2130) / 40)
    for dx, dy in ((130, -30), (200, -46), (-120, 28)):
        add(*moved(dx, dy), far, 0.6)
    add(*warped("twig"), ramp((x - 2290) / 60), 1)
    add(*warped("node"), ramp((1160 - y) / 60), 1)
    add(*warped("log"), np.ones(out.shape), 1)
    for dx, dy in ((430, 230), (560, 130), (330, 330), (650, 240), (480, -40), (260, 420)):
        add(*moved(dx, dy), np.ones(out.shape), 0.9)
    result = result + tone * (1 - done)
    la = Image.merge("LA", (Image.fromarray(np.clip(result, 0, 255).astype(np.uint8) // 3 * 3), Image.fromarray((cover * 255).astype(np.uint8))))
    seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
    box = seen.getbbox()
    write("snail-ground-out", Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box), [-box[0], -box[1]])


def main():
    ground()
    for name, (photo, horns) in SNAILS.items():
        img = Image.open(SRC / f"s{photo}.png").convert("L")
        mask = np.asarray(Image.open(SRC / f"mask-{photo}.png").convert("L"), float) / 255
        if name == "in":  # a scrap of a plant at the neck is not a part of the snail
            page = Image.new("L", img.size, 255)
            ImageDraw.Draw(page).polygon([(1846, 1456), (1880, 1448), (1910, 1440), (1912, 1520), (1846, 1520)], fill=0)
            mask = mask * np.asarray(page.filter(ImageFilter.GaussianBlur(2)), float) / 255
        write(f"snail-place-{name}", img.point(lambda v: v // 5 * 5), [0, 0])
        folder = ROOT / f"assets/snail-horns-{name}"
        (folder / "parts").mkdir(parents=True, exist_ok=True)
        rest, layers = np.ones(mask.shape), []
        for part, (points, joint) in horns.items():
            page = Image.new("L", img.size, 0)
            ImageDraw.Draw(page).polygon(points, fill=255)
            a = np.asarray(page.filter(ImageFilter.GaussianBlur(5)), float) / 255
            rest *= 1 - a
            layers.append((part, a, joint))
        # The body lies over the feet of the horns: a small turn opens no gap.
        layers = [(layers[0]), ("body", rest, (1500, 1400)), layers[1]]
        parts = []
        for z, (part, a, joint) in enumerate(layers):
            alpha = Image.fromarray((mask * a * 255).astype(np.uint8))
            seen = alpha.point(lambda v: 255 if v > 2 else 0)
            la = Image.composite(Image.merge("LA", (img.point(lambda v: v // 3 * 3), alpha)), Image.new("LA", img.size, (0, 0)), seen)
            box = seen.getbbox()
            la.crop(box).save(folder / f"parts/{part}.png", optimize=True)
            parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": list(joint), "z": z + 1})
        rig = {"format": "bentfables-rig 1", "name": f"snail-horns-{name}", "parts": parts}
        (folder / f"snail-horns-{name}.rig.json").write_text(json.dumps(rig, indent=2) + "\n")
    print("wrote two places, two snails and the ground")


if __name__ == "__main__":
    main()
