"""One snail in one place, horns in and horns out (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/snail.py

It reads s3933032.png and s3933033.png (two photos of iNaturalist observation
3399033, CC BY, at the size of the stage) and their masks by `bent cut mask`,
in ~/.cache/bentfables/sources/snail. For each photo it writes, with the pin
of [0, 0] of the photo:

- `snail-place-in`, `snail-place-out`: the whole photo, with the snail.
- `snail-horns-in`, `snail-horns-out`: the snail alone. Each of the two long
  horns is a part with its joint.

The camera moved a little between the photos, so the two places do not fit
over each other.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, write  # noqa: E402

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


def main():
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
    print("wrote two places and two snails")


if __name__ == "__main__":
    main()
