"""Rows of leaf banks: a forest floor with no floor of a photo in it (B-057).

    python3 tools/shots/rows.py          writes the figures `bank-*` (Pillow and NumPy)

Each bank is a long strip of real, single leaves from the library (oak, maple,
sweetgum, tulip poplar, birch). It is solid from its ragged upper edge down, a
little darker lower down, and its left end fits its right end. A floor is many of
them, one behind the other: small and soft far away, large and sharp near. The
feet of the trunks stand between two rows.

- `bank-near-1`, `-2`: 3000 pixels are one metre. For a look from close to the ground.
- `bank-mid-1`, `-2`: 1000 pixels are one metre. For 3 to 9 metres from the eye.
- `bank-far-1`, `-2`: 300 pixels are one metre, and a little soft.
- `soft-tree-25`, `-168`, `-262`, `-467`: trunks of the walk, not sharp, for a wood
  far behind. 125 pixels are one metre.
The pin [0, 0] is at the middle of the strip, on the ground line of the row.

A scene script takes the numbers from here:
    from rows import ground, spread, KINDS
"""

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
KINDS = {"near": (3000, 3000, 1500), "mid": (1000, 3000, 560), "far": (300, 3000, 230)}  # pixels for a metre, width, height
UP = 0.13  # metres of the strip above the ground line
LEAVES = (("leaves-scarlet-oak/props/o1", 0.125, 3), ("leaves-scarlet-oak/props/o2", 0.13, 4), ("leaves-scarlet-oak/props/o3", 0.12, 4), ("leaves-tulip-poplar/props/t1", 0.115, 4), ("leaves-maple/props/m1", 0.10, 3), ("leaves-maple/props/m2", 0.11, 3), ("leaves-sweetgum/props/g1", 0.10, 2), ("leaves-birch/props/b2", 0.065, 2), ("leaves-birch/props/b5", 0.065, 2))


def ground(z):
    """How high the ground is at z metres: flat, then a slow slope up, so that the far rows close the picture."""
    u = max(0.0, z - 11)
    return 0.115 * u * u / (u + 6)


def spread(near, far, step=1.13):
    """The distances of the rows from near to far, in metres. They grow farther apart."""
    out, z = [], near
    while z < far:
        out.append(z)
        z *= step
    return out


def build(kind, n):
    import numpy as np
    from PIL import Image, ImageChops, ImageFilter

    ppm, w, h = KINDS[kind]
    r = random.Random(f"{kind}{n}")
    pool = []
    for name, size, often in LEAVES:
        rig = ROOT / "assets" / f"{name}.rig.json"
        img = Image.open(rig.parent / json.loads(rig.read_text())["parts"][0]["file"]).convert("LA")
        k = size * ppm * 1.12 / max(img.size)
        img = img.resize((max(4, round(img.width * k)), max(4, round(img.height * k))), Image.Resampling.LANCZOS)
        g, a = (np.asarray(b, float) for b in img.split())
        inner = a > 200
        g = (g - g[inner].mean()) / max(20, g[inner].std())
        pool += [(g, img.getchannel("A"), size)] * often
    page = Image.new("L", (w, h), 14)
    seen = Image.new("L", (w, h), 0)
    waves = [(r.uniform(0.008, 0.02), q, r.uniform(0, 6.28)) for q in (1, 2, 3, 5, 7)]
    edge = lambda x: UP * ppm * 0.62 - ppm * sum(a * np.sin(6.2832 * q * x / w + p) for a, q, p in waves)  # noqa: E731
    lie = 0.032 * ppm
    y = -0.1
    while y * lie < h + 0.05 * ppm:
        for i in range(round(w / (0.03 * ppm))):
            x = (i + r.random()) * 0.03 * ppm
            g, a, size = r.choice(pool)
            t, sq, k = r.uniform(0, 360), r.uniform(0.42, 0.85), r.uniform(0.75, 1.15)
            mean, dev = r.gauss(122, 24), r.uniform(20, 30)
            img = Image.merge("LA", (Image.fromarray(np.clip(mean + g * dev, 8, 225).astype("uint8")), a)).rotate(t, expand=True, resample=Image.Resampling.BICUBIC)
            img = img.resize((max(3, round(img.width * k)), max(3, round(img.height * k * sq))), Image.Resampling.LANCZOS)
            cy = edge(x) + (y + r.random() * 0.8) * lie
            alpha = img.getchannel("A")
            dark = alpha.filter(ImageFilter.GaussianBlur(max(0.8, 0.007 * ppm))).point(lambda v: v * 0.62)
            for dx in (-w, 0, w):
                at = (round(x + dx - img.width / 2), round(cy - img.height / 2))
                if at[0] > w or at[0] + img.width < 0:
                    continue
                low = (at[0] + round(0.004 * ppm), at[1] + round(0.010 * ppm))
                here = Image.new("L", (w, h), 0)
                here.paste(dark, low)
                box = (max(0, low[0]), max(0, low[1]), min(w, low[0] + img.width), min(h, low[1] + img.height))
                if box[2] > box[0] and box[3] > box[1]:
                    shade = ImageChops.multiply(here.crop(box), seen.crop(box))
                    page.paste(12, box[:2] + box[2:], shade)
                page.paste(img.getchannel("L"), at, alpha)
                full = Image.new("L", (w, h), 0)
                full.paste(alpha, at)
                box = (max(0, at[0]), max(0, at[1]), min(w, at[0] + img.width), min(h, at[1] + img.height))
                if box[2] > box[0] and box[3] > box[1]:
                    seen.paste(ImageChops.lighter(seen.crop(box), full.crop(box)), box[:2])
        y += 1
    x = np.arange(w)
    top = np.asarray([edge(v) for v in x])
    yy = np.arange(h)[:, None]
    solid = np.asarray(seen, float)
    solid = np.maximum(solid, 255.0 * (yy > top + 0.10 * ppm))
    deep = np.clip((yy - top - 0.02 * ppm) / (0.24 * ppm), 0, 1)
    out = np.asarray(page, float) * (1 - 0.30 * deep)
    la = Image.merge("LA", (Image.fromarray((np.round(out / 2) * 2).clip(0, 255).astype("uint8")), Image.fromarray(solid.astype("uint8"))))
    if kind == "far":
        la = la.filter(ImageFilter.GaussianBlur(0.8))
    name = f"bank-{kind}-{n}"
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    la.save(d / "parts/leaves.png", optimize=True)
    part = {"name": "leaves", "file": "parts/leaves.png", "pin": [w / 2, UP * ppm], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")
    print(name, la.size)


def soft_tree(n, ppm):
    from PIL import Image, ImageFilter

    src = ROOT / f"assets/walk-tree-{n}/walk-tree-{n}.rig.json"
    p = json.loads(src.read_text())["parts"][0]
    img = Image.open(src.parent / p["file"]).convert("LA")
    k, room = 125 / ppm, 24
    img = img.resize((round(img.width * k), round(img.height * k)), Image.Resampling.LANCZOS)
    page = Image.new("LA", (img.width + 2 * room, img.height + 2 * room), (60, 0))
    g, a = img.split()
    page.paste(Image.merge("LA", (g, a)), (room, room))
    # the grey of the trunk goes on beyond its edge, so that the soft edge has no light line
    grey, alpha = page.split()
    solid = alpha.point(lambda v: 255 if v > 200 else 0)
    wide = grey.copy()
    for _ in range(6):
        near = Image.composite(wide, Image.new("L", wide.size, 0), solid).filter(ImageFilter.GaussianBlur(4))
        much = solid.filter(ImageFilter.GaussianBlur(4))
        filled = Image.merge("L", (Image.eval(near, lambda v: v),))
        px, mx = filled.load(), much.load()
        for y in range(wide.height):
            for x in range(wide.width):
                if solid.getpixel((x, y)) == 0 and mx[x, y] > 6:
                    wide.putpixel((x, y), min(255, px[x, y] * 255 // mx[x, y]))
        solid = much.point(lambda v: 255 if v > 6 else 0)
    out = Image.merge("LA", (wide.filter(ImageFilter.GaussianBlur(3.2)), alpha.filter(ImageFilter.GaussianBlur(3.2))))
    d = ROOT / f"assets/soft-tree-{n}"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    out.save(d / "parts/tree.png", optimize=True)
    pin = [round(p["pin"][0] * k + room, 1), round(p["pin"][1] * k + room, 1)]
    part = {"name": "tree", "file": "parts/tree.png", "pin": pin, "at": [0, 0], "z": 1}
    (d / f"soft-tree-{n}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": f"soft-tree-{n}", "parts": [part]}, indent=2) + "\n")


if __name__ == "__main__":
    for n, ppm in ((25, 250), (168, 250), (262, 335), (467, 434)):
        soft_tree(n, ppm)
    for kind in KINDS:
        for n in (1, 2):
            build(kind, n)
