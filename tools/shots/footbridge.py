"""Still water that a slow ripple crosses, for scenes/quiet-footbridge (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/footbridge.py

It reads `footbridge.png` in ~/.cache/bentfables/sources ("Footbridge Near
Chingford", Peter Henry Emerson, 1888, Cleveland Museum of Art 1974.49, CC0,
the full TIFF in grey, 3288 x 4240 px). It writes, with the pin of [0, 0] of
the place:

- `footbridge-place`: the photo, cut to the shape of the stage.
- `footbridge-water`: the water in bands, one part for each. A band lies along
  the front of a wave that comes from a point behind the camera, a little to the left, seen in
  the perspective of the water. Each band goes on under the next one, so no gap
  opens when they move by turns.
- `footbridge-land`: the house, the bridge, the trees and the grass, in front
  of the water. They do not move.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
W, H = 2880, 2160
TOP, U, K = 348, 2.88, 3.288  # outlines are in a view of the photo, 1000 wide
SHORE = [(-20, 634), (250, 636), (300, 640), (380, 636), (392, 622), (780, 629), (800, 645), (1020, 650)]
LEGS = [(550, 588, 652), (754, 802, 655)]
GRASS = [(1020, 715), (966, 730), (974, 800), (965, 826), (930, 836), (882, 855), (858, 880), (835, 888), (810, 892), (808, 950),
         (796, 1000), (776, 1022), (762, 1060), (750, 1090), (726, 1130), (690, 1150), (690, 1200), (1020, 1200)]
SEA, FROM, STEP = 500, (-1.0, -4.0), 0.03  # the height of the horizon, the point of the wave, the width of a band


def at(points):
    return [(x * U, (y - TOP) * U) for x, y in points]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(at(points), fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def main():
    img = Image.open(SRC / "footbridge.png").convert("L")
    img = img.resize((W, H), Image.Resampling.LANCZOS, box=(0, TOP * K, 1000 * K, (TOP + 750) * K))
    a, b = at([(918, 486), (942, 508)])  # a white speck of the print
    spot = img.crop((*map(round, a), *map(round, b)))
    img.paste(ImageChops.darker(spot, spot.filter(ImageFilter.MedianFilter(25))), tuple(map(round, a)))
    calm = img.filter(ImageFilter.MedianFilter(5))
    raw = np.asarray(img, float)
    lo, hi = np.percentile(raw, (0.3, 99.7))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.03) ** 1.05 * 208 + 12

    pic, water = tone(raw), tone(blur(np.asarray(calm, float), 1.6))
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    hidden = ramp((y / U + TOP - 640) / 20)  # the water and the land lie over this part: keep it small
    write("footbridge-place", grey((pic * (1 - hidden) + blur(pic, 30) * hidden) // 5 * 5), [0, 0])

    # The land. At the grass only the dark blades belong to it.
    up = shape([(-20, 300)] + SHORE + [(1020, 300)], 2)
    for a, b, foot in LEGS:
        up = np.maximum(up, shape([(a, 615), (b, 615), (b, foot), (a, foot)], 2) * ramp((120 - water) / 40))
    grass = shape(GRASS, 3)
    fringe = shape(GRASS, 1).copy()
    fringe = np.asarray(grey(fringe * 255).resize((W // 4, H // 4)).filter(ImageFilter.MaxFilter(19)).resize((W, H)), float) / 255
    blades = blur(fringe, 6) * ramp((128 - water) / 45) * (x > 690 * U - (y - (1040 - TOP) * U).clip(0))
    land = np.clip(np.maximum(np.maximum(up, grass), blades), 0, 1) * ramp((y / U + TOP - 600) / 6)  # above that the place is enough
    la = Image.merge("LA", (grey(pic // 4 * 4), grey(land * 255)))
    la = Image.composite(la, Image.new("LA", la.size, (0, 0)), la.getchannel("A").point(lambda v: 255 if v > 3 else 0))
    write("footbridge-land", la, [0, 0])

    # Under the grass the water goes on, so that no second blade comes out behind a blade.
    bank = np.asarray(grey(np.maximum(grass, blades) * 255).filter(ImageFilter.MaxFilter(9)), float) / 255
    under = beside(water, bank < 0.02, (8, 24, 70, 200))
    water = water * (1 - bank) + under * bank

    far = 630 / np.maximum(y / U + TOP - SEA, 60)
    side = (x / U - 500) * far / 630
    r = np.hypot(side - FROM[0], far - FROM[1])
    wet = (y / U + TOP) > np.interp(np.arange(W) / U, *zip(*SHORE))[None, :] - 4
    d = ROOT / "assets/footbridge-water"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    for old in (d / "parts").glob("*.png"):
        old.unlink()
    slope = np.hypot(*np.gradient(r))  # how much r changes from one pixel to the next
    first, last = int(r[wet].min() / STEP), int(r[wet].max() / STEP)
    parts = []
    for z, n in enumerate(range(last, first - 1, -1)):  # from far to near
        a = n * STEP
        edge = ramp((a + STEP - r) / np.maximum(slope * 4, STEP * 0.45) + 0.5)  # soft toward the far side
        on = ramp((r - a) / np.maximum(slope * 4, 1e-9) + 5)  # it goes on under the next band
        alpha = grey(edge * on * wet * 255)
        seen = alpha.point(lambda v: 255 if v > 3 else 0)
        box = seen.getbbox()
        if not box:
            continue
        la = Image.composite(Image.merge("LA", (grey(water // 8 * 8), alpha)), Image.new("LA", (W, H), (0, 0)), seen)
        la.crop(box).save(d / f"parts/b{n}.png", optimize=True)
        parts.append({"name": f"b{n}", "file": f"parts/b{n}.png", "pin": [0, 0], "at": [box[0], box[1]], "z": z + 1})
    (d / "footbridge-water.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "footbridge-water", "parts": parts}, indent=2) + "\n")
    print("wrote the place, the land and", len(parts), "bands of water, from", first, "to", last)


if __name__ == "__main__":
    main()
