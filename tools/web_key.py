#!/usr/bin/env python3
"""The parts of `assets/web-orb`: only the bright threads of the photo (B-056).

    ~/.cache/bentfables/venv/bin/python -I tools/web_key.py

The alpha is how much brighter each pixel is than the soft background round
it, so the dark goes away and each thread keeps its own light. Nothing is
drawn (D39). Two twigs are left out. The spider is a part of its own. The
picture is the one that cut.json names. The same picture gives the same files.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FIGURE = Path(__file__).resolve().parent.parent / "assets/web-orb"
# In pixels of the photo (1536 x 2048).
TWIGS = [[(800, 110), (1536, 240), (1536, 440), (1340, 430), (1350, 370), (1050, 260), (800, 175)],
         [(1190, 1440), (1536, 1650), (1536, 1710), (1400, 1610), (1185, 1475)]]
SPIDER = [(760, 760), (840, 720), (905, 770), (905, 960), (830, 980), (770, 975), (735, 880)]


def shape(size, polygons, blur):
    page = Image.new("L", size, 0)
    for p in polygons:
        ImageDraw.Draw(page).polygon(p, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(blur)), float) / 255


def main():
    cut = json.loads((FIGURE / "cut.json").read_text())
    img = Image.open(Path(cut["source"]["path"]).expanduser()).convert("L")
    w, h = img.size
    small = img.resize((w // 4, h // 4), Image.Resampling.BOX)
    soft = small.filter(ImageFilter.MedianFilter(13)).filter(ImageFilter.GaussianBlur(6))
    light = np.asarray(img, float)
    over = light - np.asarray(soft.resize((w, h), Image.Resampling.BICUBIC), float)
    alpha = np.clip((over - 14) / 80, 0, 1)
    x, y = np.arange(w)[None, :], np.arange(h)[:, None]
    edge = np.minimum(np.minimum(x, w - 1 - x) / 160, np.minimum(y, h - 1 - y) / 160)
    alpha *= np.clip(edge, 0, 1) * (1 - shape((w, h), TWIGS, 6))
    spider = shape((w, h), [SPIDER], 5)
    grey = np.clip(light * 1.15 + 40, 0, 255)
    pin = (825, 850)

    def save(name, a, box):
        out = Image.merge("LA", [Image.fromarray(np.round(v).astype(np.uint8)) for v in (grey, a * 255)])
        out.crop(box).save(FIGURE / f"parts/{name}.png", optimize=True)

    save("body", alpha * (1 - spider), (0, 0, w, h))
    box = (700, 690, 940, 1010)
    save("spider", np.clip(alpha * 1.3, 0, 1) * spider, box)
    rig = {"format": "bentfables-rig 1", "name": "web-orb", "parts": [
        {"name": "body", "file": "parts/body.png", "pin": list(pin), "at": list(pin), "z": 4},
        {"name": "spider", "file": "parts/spider.png", "parent": "body",
         "pin": [pin[0] - box[0], pin[1] - box[1]], "at": list(pin), "z": 5, "limit": [-20, 20]}]}
    (FIGURE / "web-orb.rig.json").write_text(json.dumps(rig, indent=2) + "\n")
    print(f"web-orb: {w}x{h}")


if __name__ == "__main__":
    main()
