"""Soft trunks and single leaves for the skunk film (B-057).

    python3 tools/shots/wood.py          writes the figures (Pillow and NumPy)

- `soft-tree-25`, `-168`, `-262`, `-467`: trunks of the walk, not sharp, for a
  wood far behind. 125 pixels are one metre.
- `bank-leaf-1` to `-4`: single leaves in the tone of the banks (rows.py), to move.
  3000 pixels are one metre.
- `soft-wood`: the wood of the walk's last place (`walk-wood-3`), not sharp.
- `soft-leaf-1` to `-3`: the same leaves, not sharp, for very near the eye.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def leaf(n, name, size, mean, soft=0):
    """One leaf in the tone of the banks, 3000 pixels for a metre, its middle at [0, 0]."""
    import numpy as np
    from PIL import Image, ImageFilter

    rig = ROOT / "assets" / f"{name}.rig.json"
    img = Image.open(rig.parent / json.loads(rig.read_text())["parts"][0]["file"]).convert("LA")
    k = size * 3000 * 1.12 / max(img.size)
    img = img.resize((round(img.width * k), round(img.height * k)), Image.Resampling.LANCZOS)
    g, a = (np.asarray(b, float) for b in img.split())
    inner = a > 200
    g = mean + (g - g[inner].mean()) / max(20, g[inner].std()) * 26
    figure = f"soft-leaf-{n}" if soft else f"bank-leaf-{n}"
    d = ROOT / "assets" / figure
    (d / "parts").mkdir(parents=True, exist_ok=True)
    solid = np.clip((a - 110) / 90, 0, 1) * 255
    out = Image.merge("LA", (Image.fromarray(np.clip(np.where(inner, g, mean), 8, 225).astype("uint8")), Image.fromarray(solid.astype("uint8"))))
    if soft:
        grey, alpha = out.split()
        room = 3 * soft
        page = Image.new("LA", (out.width + 2 * room, out.height + 2 * room), (mean, 0))
        page.paste(Image.merge("LA", (Image.composite(grey, Image.new("L", out.size, mean), alpha), alpha)), (room, room))
        img = out = page.filter(ImageFilter.GaussianBlur(soft)).resize((page.width // 2, page.height // 2), Image.Resampling.BOX)
    out.save(d / "parts/leaf.png", optimize=True)
    part = {"name": "leaf", "file": "parts/leaf.png", "pin": [round(img.width / 2, 1), round(img.height / 2, 1)], "at": [0, 0], "z": 1}
    (d / f"{figure}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": figure, "parts": [part]}, indent=2) + "\n")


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
    out = Image.merge("LA", (wide.filter(ImageFilter.GaussianBlur(1.7)), alpha.filter(ImageFilter.GaussianBlur(1.7))))
    d = ROOT / f"assets/soft-tree-{n}"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    out.save(d / "parts/tree.png", optimize=True)
    pin = [round(p["pin"][0] * k + room, 1), round(p["pin"][1] * k + room, 1)]
    part = {"name": "tree", "file": "parts/tree.png", "pin": pin, "at": [0, 0], "z": 1}
    (d / f"soft-tree-{n}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": f"soft-tree-{n}", "parts": [part]}, indent=2) + "\n")


def soft_wood():
    from PIL import Image, ImageFilter

    src = ROOT / "assets/walk-wood-3/walk-wood-3.rig.json"
    p = json.loads(src.read_text())["parts"][0]
    img = Image.open(src.parent / p["file"]).convert("L").filter(ImageFilter.GaussianBlur(3.4))
    d = ROOT / "assets/soft-wood"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    img.resize((img.width // 2, img.height // 2), Image.Resampling.BOX).save(d / "parts/wood.png", optimize=True)
    part = {"name": "wood", "file": "parts/wood.png", "pin": [p["pin"][0] / 2, p["pin"][1] / 2], "at": [0, 0], "z": 1}
    (d / "soft-wood.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "soft-wood", "parts": [part]}, indent=2) + "\n")


if __name__ == "__main__":
    soft_wood()
    for n, ppm in ((25, 250), (168, 250), (262, 335), (467, 434)):
        soft_tree(n, ppm)
    for n, (name, size, mean) in enumerate((("leaves-tulip-poplar/props/t1", 0.17, 118), ("leaves-maple/props/m1", 0.17, 100), ("leaves-scarlet-oak/props/o2", 0.20, 108), ("leaves-birch/props/b2", 0.11, 122)), 1):
        leaf(n, name, size, mean)
    for n, (name, size, mean) in enumerate((("leaves-tulip-poplar/props/t1", 0.17, 84), ("leaves-maple/props/m1", 0.17, 72), ("leaves-scarlet-oak/props/o2", 0.20, 78)), 1):
        leaf(n, name, size, mean, 14)
