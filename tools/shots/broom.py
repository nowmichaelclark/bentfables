"""An open door with a broom, and leaves for the wind, for scenes/quiet-broom (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/broom.py

It reads `broom.jpg` in ~/.cache/bentfables/sources ("The Soliloquy of the
Broom", William Henry Fox Talbot, 1843, Art Institute of Chicago 38995, public
domain, 3000 x 2484 px) and leaves of the library. It writes, with the pin of
[0, 0] of the stage:

- `broom-place`: the pale old print. Only the dark inside the door is deeper.
- `broom-twigs`: soft patches of the creepers at the wall, which stir in the wind.
- `broom-leaf-1` to `-4`: single leaves in the tones and the grain of the print.
  They turn, so they hold no light from one side: their shade does. `broom-leaf-in-N`: the same in the dark of the house.
- `broom-shade`: a small soft shade.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
W, H = 2880, 2160
X0, Y0, U = 480, 620, 2880 / 2200  # the stage shows 2200 x 1650 px of the photo
# In pixels of the photo. The dark of the door, round the broom and its handle.
DOOR = [(893, 60), (1948, 60), (1945, 300), (1903, 560), (1912, 1000), (1916, 1330), (1870, 1530), (1800, 1715), (1745, 1745), (1722, 1880),
        (1650, 1950), (1600, 1990), (1470, 2022), (1180, 2090), (906, 2150), (906, 1890), (940, 1880), (940, 1500), (930, 1405), (897, 1405)]
BEHIND = [(1925, 1400), (1924, 1850), (1805, 1890), (1830, 1745), (1812, 1720), (1880, 1540)]  # between the handle and the post
TWIGS = [(560, 960, 150, 260, (520, 1240)), (620, 1330, 120, 240, (560, 1590)), (2440, 1250, 110, 230, (2480, 1500)), (2580, 1050, 110, 260, (2560, 1330)),
         (2560, 1560, 130, 200, (2540, 1790)), (2640, 1750, 110, 220, (2600, 2000)), (2370, 1700, 90, 200, (2400, 1930))]
LEAVES = [("leaves-maple", 1), ("leaves-scarlet-oak", 0), ("leaves-birch", 1), ("leaves-maple", 0)]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([((x - X0) * U, (y - Y0) * U) for x, y in points], fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, pic, alpha, joint) in enumerate(layers):
        la = Image.merge("LA", (grey(pic // 4 * 4), grey(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 3 else 0)
        box = seen.getbbox()
        Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box).save(d / f"parts/{part}.png", optimize=True)
        joint = [round(v) for v in joint]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def main():
    img = Image.open(SRC / "broom.jpg").convert("L")
    img = img.resize((W, H), Image.Resampling.LANCZOS, box=(X0, Y0, X0 + 2200, Y0 + 1650))
    raw, y, x = np.asarray(img, float), np.arange(H)[:, None], np.arange(W)[None, :]
    print("wall", np.percentile(raw, (50, 90, 99)), "dark", np.percentile(raw, (1, 10, 25)))
    # The print stays pale: only a little more depth in its own shadows.
    wall = np.interp(raw, [120, 150, 175, 200, 215, 228, 245], [70, 108, 144, 184, 207, 224, 238])
    # The dark of the house: first without the coarse grain, then deep. The door keeps its wood.
    calm = blur(np.asarray(img.filter(ImageFilter.MedianFilter(7)), float), 1.5)
    calm = calm + 0.35 * (raw - calm)
    house = np.interp(calm, [130, 143, 153, 163, 176, 190, 206, 230], [9, 16, 28, 52, 90, 128, 168, 220])
    inside = np.maximum(shape(DOOR, 2.5), shape(BEHIND, 2.0))
    place = wall * (1 - inside) + house * inside
    write("broom-place", grey(place // 4 * 4), [0, 0])

    layers = []
    for i, (cx, cy, a, b, joint) in enumerate(TWIGS):
        r = np.hypot((x - (cx - X0) * U) / (a * U), (y - (cy - Y0) * U) / (b * U))
        alpha = ramp((1 - r) / 0.5) * (1 - inside)
        layers.append((f"t{i + 1}", place, alpha, ((joint[0] - X0) * U, (joint[1] - Y0) * U)))
    rig("broom-twigs", layers)

    for n, (fig, part) in enumerate(LEAVES):
        d = ROOT / "assets" / fig
        leaf = Image.open(d / json.loads((d / f"{fig}.rig.json").read_text())["parts"][part]["file"]).convert("LA")
        leaf.thumbnail((300, 300), Image.Resampling.LANCZOS)
        page = Image.new("LA", (leaf.width + 20, leaf.height + 20), (0, 0))
        page.paste(leaf, (10, 10))
        a, m = (np.asarray(c, float) for c in page.split())
        # As soft as the straw of the broom, middle grey, and hardly a vein. The grain is as coarse and strong as in the print.
        solid = m > 240
        lo, hi = np.percentile(a[solid], (2, 98))
        k = np.clip((a - lo) / (hi - lo), 0, 1)
        k = blur(k * solid + 0.5 * ~solid, 4)
        m = np.clip(blur(m, 4) / 255, 0, 1)
        rng = np.random.default_rng(1843 + n)
        grain = blur(rng.normal(size=k.shape), 2)
        grain = grain / grain.std()
        v, u = np.nonzero(m > 0.5)
        mid = (np.median(u), np.median(v))  # the middle of the blade, not of the stalk
        rig(f"broom-leaf-{n + 1}", [("leaf", 108 + k * 66 + grain * 9, m * (0.93 + 0.05 * np.clip(grain, -1, 1)), mid)])
        rig(f"broom-leaf-in-{n + 1}", [("leaf", 112 + k * 46 + grain * 8, m * 0.92, mid)])
    v, u = np.mgrid[-1:1:80j, -1:1:200j]
    grain = blur(np.random.default_rng(1844).normal(size=u.shape), 1)
    alpha = ramp(1 - np.hypot(u, v)) ** 1.1 * np.clip(0.5 + 0.14 * grain / grain.std(), 0, 1)
    rig("broom-shade", [("shade", np.zeros(u.shape) + 96, alpha, (100, 40))])
    print("wrote the place, the twigs, the leaves and the shade")


if __name__ == "__main__":
    main()
