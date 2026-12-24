"""The river, the sails, the trees and the light for scenes/quiet-sails (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/sails.py

It reads `wherries.png` in ~/.cache/bentfables/sources ("Cantley: Wherries
Waiting for the Turn of the Tide", Cleveland Museum of Art 1986.190, CC0, the
full file of 6245 x 4110 px in grey). It writes, all with the pin of [0, 0] of
the river:

- `sails-river`: the photo, 2160 px high and wider than the stage, without
  the three sails and the trees. The sky beside them fills their places
  (D6, D39). The boats and the men on them stay as they are.
- `sails-sail-1` to `-3` and `sails-trees` (seven parts): what is darker than
  the sky, as dark sheets, to move in the wind.
- `sails-mirror`: the mirror images on the river, as a dark sheet in strips.
- `sails-sky`: the clouds above the trees, a little wider than the photo.
- `sails-grass-1` to `-5`: grass of the bank.
- `sails-light`: the light places of the water and the sky, as a white sheet.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
U = 2160 / 4110 * 6245 / 1400  # the outlines are in the photo at a width of 1400
SIZE = (round(1400 * U), 2160)
SAILS = [[(258, 462), (283, 266), (292, 266), (293, 440), (290, 462)],
         [(312, 456), (312, 288), (332, 296), (341, 440), (337, 458), (326, 452)],
         [(378, 449), (396, 330), (402, 194), (409, 194), (431, 226), (447, 415), (446, 432), (433, 440), (432, 455)]]
TREES = [[(612, 448), (612, 352), (640, 348), (692, 368), (694, 240), (735, 232), (800, 184), (838, 190), (874, 250), (868, 330),
          (850, 350), (862, 378), (905, 362), (932, 388), (936, 400), (958, 370), (982, 392), (980, 410), (1010, 408), (985, 380),
          (990, 300), (1070, 246), (1112, 262), (1104, 230), (1150, 170), (1240, 165), (1300, 230), (1345, 190), (1400, 230), (1400, 448)]]
SPLIT = [(655, 440), (742, 445), (812, 445), (900, 432), (1050, 435), (1185, 450), (1330, 455)]
STRIPS = 44
BANK = [(474, 770), (500, 748), (520, 752), (545, 800), (590, 835), (630, 872), (690, 897), (740, 893), (780, 850), (830, 815), (921, 795)]
DUST = [(2078, 739), (2297, 469), (2200, 925), (2419, 632)]
GRASS = [[(792, 780), (870, 755), (905, 921), (800, 921)], [(860, 720), (935, 720), (950, 905), (870, 905)],
         [(935, 790), (1035, 790), (1035, 921), (945, 921)], [(1040, 760), (1140, 760), (1140, 921), (1045, 921)],
         [(1140, 800), (1228, 800), (1228, 921), (1145, 921)]]


def shape(points, soft):
    page = Image.new("L", SIZE, 0)
    ImageDraw.Draw(page).polygon([(x * U, y * U) for x, y in points], fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cut(la):
    box = la.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    return la.crop(box), [-box[0], -box[1]]


def dark(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for i, (part, alpha, joint) in enumerate(layers):
        la, pin = cut(Image.merge("LA", (Image.new("L", SIZE, 12), grey(alpha * 255))))
        la.save(d / f"parts/{part}.png", optimize=True)
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [pin[0] + joint[0], pin[1] + joint[1]], "at": joint, "z": i + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def main():
    raw = np.asarray(Image.open(SRC / "wherries.png").convert("L").resize(SIZE, Image.Resampling.LANCZOS), float)
    lo, hi = np.percentile(raw, (0.5, 99.7))
    raw = np.clip((raw - lo) / (hi - lo), 0, 1.02) ** 0.78 * 232 + 9
    h, w = raw.shape
    y, x = np.arange(h)[:, None], np.arange(w)[None, :]
    fine = raw * 0.45 + blur(raw, 1) * 0.55
    # The sky and the open water have only the grain of the paper: smooth, where nothing dark is near.
    calm = blur(raw, 5)
    thing = np.asarray(grey(ramp((blur(raw, 30) - blur(raw, 2) - 16) / 14) * 255).filter(ImageFilter.MaxFilter(9)), float) / 255
    flat = (1 - blur(thing, 3)) * ramp((blur(raw, 6) - 85) / 40)
    flat *= np.maximum(ramp((430 * U - y) / 20), ramp((y - 500 * U) / 30) * ramp((700 * U - x) / 60 + 1))
    photo = fine * (1 - flat) + calm * flat

    holes = [shape(p, 1) for p in SAILS + TREES]
    hole = np.maximum.reduce(holes) > 0.4
    black = np.asarray(grey((blur(raw, 2) < 105) * 255.0).filter(ImageFilter.MaxFilter(15)), float) > 0
    see = ~hole & ~black & (y < 434 * U)
    sky = beside(photo, see, (16, 45, 130, 400))
    sky += np.tile(photo[250 * 2:250 * 2 + 200, 20:420] - blur(photo[500:700, 20:420], 12), (12, 9))[:h, :w]
    # The far trees, the hulls and the feet of the near trees stay.
    foot = 1 - ramp((y - np.where(x > 612 * U, 420, 440) * U) / 24)
    a = np.clip(blur(hole.astype(float), 3) * 1.3, 0, 1) * foot
    for px, py in DUST:
        a = np.maximum(a, 1 - ramp((np.hypot(x - px, y - py) - 12) / 8))
    river = photo * (1 - a) + sky * a
    # The river without its mirror images. They come back as a dark sheet in soft strips.
    bank = np.interp(np.arange(h) / U, *zip(*BANK))[:, None] * U
    water = ramp((bank - 2 - x) / 10) * ramp((y - 487 * U) / 14)
    inner = (x < bank - 14) & (y > 494 * U)
    tone = blur(raw, 2)
    bright = beside(photo, inner & (np.asarray(grey((tone < 150) * 255.0).filter(ImageFilter.MaxFilter(21)), float) == 0), (40, 120, 350, 900))
    veil = np.clip((bright - blur(raw, 1)) / np.maximum(bright - 12, 1), 0, 1)
    veil = np.clip(ramp((veil - 0.10) / 0.2) * veil, 0, 0.985) * water * ramp((x - 222 * U) / (22 * U)) * ramp((800 * U - y) / 20)
    gone = np.asarray(grey((veil > 0.03) * 255.0).filter(ImageFilter.MaxFilter(9)), float) / 255
    # At the bank and under the hulls the photo stays, or a pale line would show.
    gone = np.maximum(blur(gone, 3), veil) * ramp((bank - 22 - x) / 26) * ramp((y - 496 * U) / 18) * ramp((x - 236 * U) / (14 * U))
    river = river * (1 - gone) + bright * gone
    d = ROOT / "assets/sails-mirror"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts, first, last, over = [], 487 * U, 800 * U, 22
    cuts = [first + (last - first) * (i / STRIPS) ** 1.2 for i in range(STRIPS + 1)]
    for i, (a0, b0) in enumerate(zip(cuts, cuts[1:])):
        up = 1.0 if i == 0 else np.clip((y - a0 + over / 2) / over, 0, 1)
        down = np.clip((b0 + over / 2 - y) / over, 0, 1)
        la, pin = cut(Image.merge("LA", (Image.new("L", SIZE, 14), grey((1 - (1 - veil) ** (up * down)) * 255))))
        la.save(d / f"parts/strip{i + 1}.png", optimize=True)
        parts.append({"name": f"strip{i + 1}", "file": f"parts/strip{i + 1}.png", "pin": pin, "at": [0, 0], "z": i + 1})
    (d / "sails-mirror.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "sails-mirror", "parts": parts}, indent=2) + "\n")
    write("sails-river", grey(river).point(lambda v: v // 4 * 4), [0, 0])

    deep = np.clip((sky - blur(raw, 1)) / np.maximum(sky - 12, 1), 0, 1)
    deep = np.clip(ramp((deep - 0.12) / 0.3) * np.maximum(deep, ramp((deep - 0.5) / 0.3)), 0, 0.985)
    for i, (jx, jy) in enumerate(((291, 456), (332, 455), (431, 455))):
        dark(f"sails-sail-{i + 1}", [("sail", np.minimum(ramp((blur(deep, 1) - 0.2) / 0.25), 0.985) * shape(SAILS[i], 1.5) * (1 - ramp((y - 452 * U) / 16)), [round(jx * U), round(jy * U)])])
    trees = deep * shape(TREES[0], 2) * (1 - ramp((y - 424 * U) / 26))
    edges = [(p[0] + q[0]) / 2 * U for p, q in zip(SPLIT, SPLIT[1:])]
    edges[0], edges[2], edges[3], edges[4] = 692 * U, 866 * U, 984 * U, 1112 * U
    steps = [np.ones((1, w))] + [ramp((x - e) / 40 + 0.5) for e in edges] + [np.zeros((1, w))]
    dark("sails-trees", [(f"tree{i + 1}", 1 - (1 - trees) ** (steps[i] * (1 - steps[i + 1])), [round(jx * U), round(jy * U)])
                         for i, (jx, jy) in enumerate(SPLIT)])

    # The clouds: from the top to a little above the trees.
    top = 1 - ramp((y - 95 * U) / (62 * U))
    la = Image.merge("LA", (grey(blur(river, 1) // 2 * 2), grey(top * np.ones((1, w)) * 255)))
    write("sails-sky", la.resize((w + 240, h)).crop((0, 0, w + 240, round(160 * U))), [0, 0])

    for i, p in enumerate(GRASS):
        la, pin = cut(Image.merge("LA", (grey(photo // 3 * 3), grey(shape(p, 9) * 255))))
        write(f"sails-grass-{i + 1}", la, pin)

    light = ramp((blur(river, 3) - 95) / 120) * (0.45 + 0.55 * ramp((y - 455 * U) / 60))
    half = grey(light * 0.42 * 255).resize((w // 2, h // 2)).point(lambda v: v // 4 * 4)
    la, pin = cut(Image.merge("LA", (Image.new("L", half.size, 255), half)))
    write("sails-light", la, pin)
    print("wrote sails-river and its parts", SIZE)


if __name__ == "__main__":
    main()
