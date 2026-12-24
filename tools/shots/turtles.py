"""Pond turtles on a log, and the same pond without them (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/turtles.py

It reads two iNaturalist photos (CC BY) and four masks by `bent cut mask` from
~/.cache/bentfables/sources. It writes:

- `pond-log`: the pond with the log and the duck, 2880 x 2160, without the
  turtles. The log and the water beside them fill their places (D6, D39).
- `pond-turtle-1` to `-4`, from left to right, and `pond-mirror-1` to `-4`,
  their mirror images. All have the pin [0, 0] of `pond-log`: with `at` [0, 0]
  and scale 1 they stand where they sat. Turtle 2 hides the end of turtle 1,
  so turtle 1 must leave before turtle 2.
- `turtle-head`: a head that looks out of the water, and its `mirror`.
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
CROP = (70, 0, 1890, 1365)
BIG = 2880 / 1820
# mask: its box in the photo, and the pixels of the outlines below for each photo pixel
MASKS = {"a": ((490, 500, 960, 800), 745 / 470), "b": ((860, 610, 1190, 830), 742 / 330),
         "c": ((1130, 660, 1530, 900), 745 / 400)}
SECOND = [(345, 55), (440, 55), (560, 125), (706, 295), (668, 308), (664, 330), (676, 352), (560, 347), (512, 337),
          (500, 480), (425, 480), (425, 330), (350, 290), (345, 385), (288, 394), (292, 290), (320, 255), (345, 250),
          (330, 215), (333, 185), (372, 158), (348, 120)]
FIRST = [(50, 40), (345, 40), (348, 120), (372, 158), (333, 185), (330, 215), (345, 250), (320, 255), (292, 290),
         (280, 340), (50, 340)]
THIRD = [(109, 206), (165, 160), (250, 70), (400, 55), (560, 90), (650, 220), (710, 330), (740, 440), (590, 382),
         (480, 362), (292, 372), (292, 432), (190, 432), (180, 345), (40, 424), (40, 370), (140, 262), (116, 240)]
FOURTH = [(105, 50), (730, 50), (730, 410), (42, 410), (42, 345), (105, 300)]
TURTLES = [("a", FIRST), ("a", SECOND), ("b", THIRD), ("c", FOURTH)]
# The top edge of the log, and where the water stands at it.
EDGE = [(440, 612), (530, 640), (740, 692), (948, 742), (1190, 801), (1400, 838), (1475, 853), (1890, 930)]
WATER = [(440, 720), (560, 742), (700, 770), (920, 822), (1160, 905), (1360, 965), (1480, 1010), (1890, 1090)]
# The mirror images: a box, and the way to clean water.
MIRROR = [((512, 752, 706, 906), (20, 325)), ((676, 772, 900, 964), (-30, 290)), ((884, 850, 1150, 955), (0, 215)),
          ((1160, 958, 1504, 1106), (-230, 165))]


def shape(points, size, soft):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def large(a, box=None):
    """A layer of the photo at the size of the stage."""
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop(CROP)
    return img.resize((2880, 2160), Image.Resampling.LANCZOS)


def layer(name, grey, alpha):
    la = Image.merge("LA", (large(grey), large(alpha * 255)))
    box = la.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    write(name, la.crop(box), [-box[0], -box[1]])


def main():
    img = Image.open(SRC / "turtles-log.jpg").convert("L")
    photo = np.asarray(img, float)
    h, w = photo.shape
    alphas = []
    for key, outline in TURTLES:
        box, k = MASKS[key]
        m = Image.new("L", img.size, 0)
        small = Image.open(SRC / f"turtle-mask-{key}.png").convert("L")
        m.paste(small.resize((box[2] - box[0], box[3] - box[1]), Image.Resampling.LANCZOS), box[:2])
        keep = shape([(box[0] + x / k, box[1] + y / k) for x, y in outline], img.size, 0.7)
        alphas.append(np.asarray(m, float) / 255 * keep)

    hole = Image.fromarray((np.max(alphas, 0) * 255).astype(np.uint8)).point(lambda v: 255 if v > 8 else 0)
    ImageDraw.Draw(hole).polygon([(1115, 780), (1165, 790), (1165, 820), (1115, 815)], fill=255)  # a paw
    ImageDraw.Draw(hole).polygon([(752, 700), (806, 700), (800, 750), (752, 750)], fill=255)  # wet weed
    hole = np.asarray(hole.filter(ImageFilter.MaxFilter(9)))
    away = hole > 0
    x, y = np.meshgrid(np.arange(w), np.arange(h))
    edge = np.interp(np.arange(w), *zip(*EDGE))[None, :]
    # Above the log: the water from farther up. On the log: the wood of its clean right end,
    # there and back again, at the same part of the thickness.
    up = np.roll(photo, 215, 0)
    low = np.interp(np.arange(w), *zip(*WATER))[None, :]
    first, last = 1512, 1880
    from_x = first + np.abs((x - last) % (2 * (last - first)) - (last - first)).astype(int)
    part = np.clip((y - edge) / (low - edge), 0, 1)
    from_y = np.clip(edge[0][from_x] + part * (low - edge)[0][from_x], 0, h - 1)
    y0 = np.floor(from_y).astype(int)
    f = from_y - y0
    wood = photo[y0, from_x] * (1 - f) + photo[np.minimum(y0 + 1, h - 1), from_x] * f
    # The light of the wood that is still to be seen near each place.
    seen = (~away & (y > edge + 4) & (y < low - 6)).astype(float)
    weight = blur(seen, 28) + 1e-3
    light = (blur(photo * seen, 28) + 150e-3) / weight
    own = (blur(wood * seen, 28) + 150e-3) / weight
    wood = wood * np.clip(light / own, 0.55, 1.15)
    on_log = ramp((y - edge) / 7 + 0.5)
    soft = np.maximum(np.asarray(Image.fromarray(hole).filter(ImageFilter.GaussianBlur(2.5)), float) / 255, away)
    clean = photo * (1 - soft) + (up * (1 - on_log) + wood * on_log) * soft

    water = np.interp(np.arange(w), *zip(*WATER))[None, :]
    before = clean.copy()
    mirrors = []
    for (x0, y0, x1, y1), (dx, dy) in MIRROR:
        a = shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], img.size, 9) * ramp((y - water + 4) / 14)
        other = np.roll(photo, (-dy, -dx), (0, 1))
        clean = clean * (1 - a) + other * a
        mirrors.append(a)
    write("pond-log", Image.fromarray(np.asarray(large(clean)) // 2 * 2), [0, 0])
    for i, a in enumerate(alphas):
        layer(f"pond-turtle-{i + 1}", photo, a)
        # A little wider than the place that was filled, so that nothing of the filling shows.
        wide = np.clip(blur(mirrors[i], 3) * 1.6, 0, 1)
        layer(f"pond-mirror-{i + 1}", before, wide)
    head()
    print("wrote pond-log, pond-turtle-1 to -4, pond-mirror-1 to -4, turtle-head")


def head():
    box = (420, 400, 720, 720)
    img = Image.open(SRC / "turtle-head.jpg").convert("L").crop(box).resize((900, 960), Image.Resampling.LANCZOS)
    alpha = np.asarray(Image.open(SRC / "turtle-mask-h.png").convert("L"), float) / 255
    line = np.interp(np.arange(900), (150, 200, 360, 520, 700, 780), (560, 588, 606, 604, 590, 585))[None, :]
    y = np.arange(960)[:, None]
    d = ROOT / "assets/turtle-head"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, name, a in ((3, "mirror", alpha * ramp((y - line + 6) / 12)), (4, "body", alpha * ramp((line - y + 8) / 12))):
        la = Image.merge("LA", (img, Image.fromarray((a * 255).astype(np.uint8))))
        cut = la.getchannel("A").getbbox()
        la.crop(cut).save(d / f"parts/{name}.png", optimize=True)
        pin = [450 - cut[0], 600 - cut[1]]
        parts.append({"name": name, "file": f"parts/{name}.png", "pin": pin, "at": [450, 600], "z": z})
    rig = {"format": "bentfables-rig 1", "name": "turtle-head", "parts": parts}
    (d / "turtle-head.rig.json").write_text(json.dumps(rig, indent=2) + "\n")


if __name__ == "__main__":
    main()
