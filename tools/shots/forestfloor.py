"""Bare earth, roots and moss between the fallen leaves, for the skunk film (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/forestfloor.py

It reads photos in ~/.cache/bentfables/sources/forestfloor (iNaturalist, see
THIRD-PARTY-NOTICES.md). Each figure is one patch that lies on the ground, seen
from above, with the pin of [0, 0] in its middle. A scene makes it flat: at a
distance d its width is F / d and its depth F * h / d² for each metre.

- `floor-earth-1`, `-2`: bare earth, `floor-earth-3`: earth with pebbles. 800 pixels are one metre.
- `floor-earth-near`: earth for close to the eye. 2000 pixels are one metre.
- `floor-roots`: beech roots over bare earth, to lie before the foot of a trunk.
- `floor-moss-1`, `-2`: cushions of moss.

The edge of a patch is ragged, and single leaves of the banks lie over it.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = Path("~/.cache/bentfables/sources/forestfloor").expanduser()


def soft(a, r):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float) / 255


def slow(rng, shape, cell):
    h, w = shape
    n = rng.uniform(0, 255, (max(2, h // cell + 1), max(2, w // cell + 1))).astype("uint8")
    return np.asarray(Image.fromarray(n).resize((w, h), Image.Resampling.BICUBIC), float) / 255


def patch(name, photo, box, size, seed, mean, spread, leaves, leaf=0.27, mound=False, reach=0.86):
    rng, rr = np.random.default_rng(seed), random.Random(seed)
    m = round(130 * leaf / 0.27)  # room for the leaves over the edge
    w, h = size
    a = np.asarray(Image.open(SRC / photo).convert("L").crop(box).resize(size, Image.Resampling.LANCZOS), float)
    broad = np.asarray(Image.fromarray(a.astype("uint8")).filter(ImageFilter.GaussianBlur(w / 9)), float)
    a = a - 0.7 * (broad - broad.mean())  # no light from one side
    a = (a - a.mean()) / a.std() * spread + mean
    gy, gx = np.mgrid[0:h, 0:w]
    far = np.hypot((gx - w / 2) / (w / 2), (gy - h / 2) / (h / 2))
    grain = (a - mean) / spread
    edge = reach - 0.62 * (slow(rng, (h, w), w // 6) - 0.5) - 0.34 * (slow(rng, (h, w), w // 22) - 0.5) + 0.02 * np.clip(grain, -2, 2) - far
    al = np.clip(edge / (0.035 if not mound else 0.05), 0, 1)
    if name == "floor-roots":  # it begins under the leaves at the foot of a trunk: no straight upper end
        top = (0.10 + 0.20 * slow(rng, (h, w), w // 9)) * h
        al = al * np.clip((gy - top) / 14, 0, 1)
    al[[0, -1]], al[:, [0, -1]] = 0, 0
    if mound:  # light above, shade below
        a = a * (1.12 - 0.42 * np.clip(gy / h, 0, 1)) * (1 - 0.45 * np.clip((far - 0.55) / 0.4, 0, 1))
    else:  # the leaves throw a little shade on its edge
        a = a * (1 - 0.55 * np.clip(1 - edge / 0.22, 0, 1))
    g, al = np.pad(a, m), np.pad(al, m)
    for i in range(leaves):
        ang = 2 * math.pi * (i + rr.uniform(-0.35, 0.35)) / leaves * (1 if i < leaves * 0.62 else rr.random() * 3)
        r = rr.uniform(0.70, 0.95) if i < leaves * 0.62 else rr.uniform(0.1, 0.68)
        n = rr.choice((1, 2, 3, 4))
        img = Image.open(ROOT / f"assets/bank-leaf-{n}/parts/leaf.png").convert("LA")
        k = leaf * rr.uniform(0.8, 1.15) * (1.5 if n == 4 else 1)
        img = img.resize((round(img.width * k), round(img.height * k)), Image.Resampling.LANCZOS).rotate(rr.uniform(0, 360), Image.Resampling.BICUBIC, expand=True)
        lg, la = (np.asarray(v, float) for v in img.split())
        la = la / 255
        x = round(m + w / 2 + r * w / 2 * math.cos(ang) - img.width / 2)
        y = round(m + h / 2 + r * h / 2 * math.sin(ang) - img.height / 2)
        x, y = min(max(x, 12), g.shape[1] - img.width - 12), min(max(y, 12), g.shape[0] - img.height - 12)
        p = 10
        sh = soft(np.pad(la, p), 5)
        b = np.s_[y - p + 6 : y + p + 6 + img.height, x - p + 2 : x + p + 2 + img.width]
        g[b] *= 1 - 0.55 * sh
        b = np.s_[y : y + img.height, x : x + img.width]
        g[b] = g[b] * (1 - la) + lg * rr.uniform(0.66, 0.95) * la
        al[b] = np.maximum(al[b], la)
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    out = Image.merge("LA", tuple(Image.fromarray(np.clip(v, 0, 255).astype("uint8")) for v in (g, al * 255)))
    out.save(d / "parts/body.png", optimize=True)
    part = {"name": "body", "file": "parts/body.png", "pin": [out.width / 2, out.height / 2], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")
    print(name, out.size, round((d / "parts/body.png").stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    patch("floor-earth-1", "earth.jpg", (0, 500, 1000, 1300), (1200, 860), 1, 74, 27, 48)
    patch("floor-earth-2", "earth.jpg", (60, 1000, 1060, 1720), (1000, 820), 2, 70, 26, 44)
    patch("floor-earth-3", "pebbles.jpg", (820, 60, 2040, 960), (1150, 850), 3, 76, 27, 44)
    patch("floor-earth-near", "earth.jpg", (30, 560, 960, 1180), (1500, 1000), 4, 66, 25, 30, leaf=0.62)
    patch("floor-roots", "roots.jpg", (0, 1190, 1536, 2030), (1350, 780), 5, 74, 32, 26, reach=0.93)
    patch("floor-moss-1", "moss-pale.jpg", (300, 640, 1050, 1580), (420, 400), 6, 74, 17, 5, leaf=0.2, mound=True, reach=0.98)
    patch("floor-moss-2", "moss-dark.jpg", (60, 480, 1476, 2000), (520, 460), 7, 74, 26, 6, leaf=0.2, mound=True, reach=0.98)
