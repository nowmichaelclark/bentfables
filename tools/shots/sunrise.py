"""The field, the horses, the bush and the light for scenes/quiet-sunrise (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/sunrise.py

It reads `winter-sunrise.png` in ~/.cache/bentfables/sources ("A Winter's
Sunrise", Cleveland Museum of Art 2025.17, CC0, the full file of 7032 x 4136
px in grey). It writes, all with the pin of [0, 0] of the field:

- `sunrise-field`: the photo, 2160 px high and wider than the stage, without
  the horses and the bush. The mist beside them fills their places (D6, D39).
  A soft light lies over the sun, which is black in the old print.
- `sunrise-horse` (body, and head with its joint), `sunrise-horse-low`, `sunrise-bush` (three
  parts): what is darker than the mist, as dark sheets.
- `sunrise-grass-1` to `-8`: tufts of grass, to move a little in the wind.
- `sunrise-frost-1` to `-3`: the brightest points of the frost.
- `sunrise-light`: the light places of the ground, as a white sheet.
- `low-sun`: a round glow, light only.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402
from own_place import fill  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
CROP = (490, 450, 6550, 3708)
K = 2160 / (CROP[3] - CROP[1])
SIZE = (round((CROP[2] - CROP[0]) * K), 2160)
V = 7032 / 1400  # the outlines below are in the photo at a width of 1400
BUSH = [(553, 400), (545, 345), (640, 302), (668, 302), (716, 342), (724, 424), (704, 452), (640, 462), (596, 462), (574, 440)]
HORSE = [(964, 370), (1012, 370), (1028, 412), (1026, 444), (964, 444)]
LOW = [(846, 398), (886, 398), (902, 436), (846, 439)]
HEAD = [(1003, 250), (1045, 225), (1125, 330), (1115, 495), (1006, 495), (1015, 400), (1000, 320)]  # in the box of the horses
TREES = [[(200, 340), (290, 340), (290, 410), (200, 410)], [(470, 306), (512, 306), (512, 372), (470, 372)],
         [(740, 306), (812, 306), (812, 424), (740, 424)], [(1030, 330), (1310, 330), (1310, 416), (1030, 416)]]
FENCE = [(185, 445), (185, 425), (420, 355), (552, 355), (590, 455), (185, 455)]
REED = [(1112, 415), (1128, 412), (1165, 470), (1100, 470)]
# Tufts of grass and reed, each with the foot in the middle of its last two points.
GRASS = [[(1112, 414), (1130, 412), (1166, 480), (1108, 480)], [(955, 440), (1030, 440), (1040, 545), (960, 545)],
         [(730, 432), (822, 440), (822, 560), (740, 560)], [(1195, 446), (1290, 452), (1290, 556), (1205, 556)],
         [(292, 600), (372, 640), (372, 738), (300, 738)], [(150, 530), (250, 520), (250, 715), (160, 715)],
         [(400, 630), (505, 660), (505, 742), (410, 742)], [(780, 520), (850, 520), (860, 640), (780, 640)]]
SUN = (1002, 248)


def at(points):
    return [((x * V - CROP[0]) * K, (y * V - CROP[1]) * K) for x, y in points]


def near(points):
    """The same for a point in the box (4100, 1750), 1400 px for 1300."""
    return [((x / 1.077 + 4100 - CROP[0]) * K, (y / 1.077 + 1750 - CROP[1]) * K) for x, y in points]


def shape(points, soft):
    page = Image.new("L", SIZE, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cut(la):
    box = la.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    return la.crop(box), [-box[0], -box[1]]


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for i, (part, alpha, joint) in enumerate(layers):
        la, pin = cut(Image.merge("LA", (Image.new("L", SIZE, 16), grey(alpha * 255))))
        la.save(d / f"parts/{part}.png", optimize=True)
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [pin[0] + joint[0], pin[1] + joint[1]], "at": joint, "z": i + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def main():
    full = Image.open(SRC / "winter-sunrise.png").convert("L").crop(CROP)
    raw = np.asarray(full.resize(SIZE, Image.Resampling.LANCZOS), float)
    lo, hi = np.percentile(raw, (0.3, 99.7))
    raw = np.clip((raw - lo) * 222 / (hi - lo) + 14, 0, 255)
    h, w = raw.shape
    y, x = np.arange(h)[:, None], np.arange(w)[None, :]
    fine = raw * 0.4 + blur(raw, 1) * 0.6

    # The mist has only the grain of the paper: make it smooth, but not the dark things in it.
    ground = np.interp(np.arange(w), *zip(*at([(94, 440), (200, 436), (330, 440), (560, 440), (740, 424), (960, 430), (1310, 440)])))[None, :]
    calm, tree = blur(raw, 9), blur(raw, 3)
    trees = np.maximum.reduce([shape(at(p), 22) for p in TREES])
    calm = calm * (1 - trees) + tree * trees
    solid = np.asarray(grey(ramp((blur(raw, 30) - blur(raw, 2) - 22) / 14) * 255).filter(ImageFilter.MaxFilter(7)), float) / 255
    keep = np.maximum(blur(solid, 2) * shape(at(FENCE), 2), shape(at(REED), 14))
    k = (1 - ramp((y - ground + 26) / 40)) * (1 - np.clip(keep, 0, 1))
    photo = fine * (1 - k) + calm * k

    holes = [shape(at(p), 1) > 0.5 for p in (BUSH, HORSE, LOW)]
    near_dark = np.asarray(grey(ramp((blur(raw, 40) - blur(raw, 2) - 8) / 10) * 255).filter(ImageFilter.MaxFilter(13)), float) > 60
    hole = holes[1] | holes[2] | holes[0]
    stile = shape(at([(400, 355), (552, 355), (585, 455), (400, 455)]), 1) > 0.5
    see = ~hole & ~stile & ~near_dark & (y < ground - 6)
    behind = beside(raw, see, (30, 80, 200, 500))
    soft = np.maximum.reduce([shape(at(p), 7) for p in (BUSH, HORSE, LOW)])
    foot = [ramp((v * V - CROP[1]) * K / 14 - y / 14 + 0.5) for v in (440, 437, 432)]
    under = foot[0] * holes[0] + foot[1] * holes[1] + foot[2] * holes[2]
    a = np.clip(blur(under, 3), 0, 1) * np.maximum(soft, hole)
    # Below the far edge of the meadow, each row goes on from beside the hole.
    full = photo.copy()
    top, end = (int((v * V - CROP[1]) * K) for v in (419, 442))
    wide = blur((a > 0.02).astype(float), 4) > 0.02
    for row in range(top, end):
        xs = np.nonzero(wide[row])[0]
        for run in np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1):
            if not len(run):
                continue
            got = fill(photo[row], run)
            if run[0] < 2100:  # the bush: on its left is the dark ditch, so take the meadow on its right
                near_by = photo[row, 2060:2250]
                got = near_by.mean() + np.resize(np.r_[near_by, near_by[::-1]] - near_by.mean(), len(run))
            if got is not None:
                full[row, run] = got
    low = ramp((y - top) / 22)
    behind = behind * (1 - low) + full * low
    field = photo * (1 - a) + behind * a

    # The black sun of the old print gets its light back.
    (sx, sy), = at([SUN])
    r = np.hypot(x - sx, y - sy)
    glow = 1 - ramp((r - 20) / 44)
    field = field * (1 - glow) + 246 * glow
    write("sunrise-field", grey(np.asarray(grey(field)) // 3 * 3), [0, 0])

    for i, p in enumerate(GRASS):
        la, pin = cut(Image.merge("LA", (grey(photo // 3 * 3), grey(shape(at(p), 9) * 255))))
        write(f"sunrise-grass-{i + 1}", la, pin)

    sheets = []
    for p, f in zip((BUSH, HORSE, LOW), foot):
        v = blur(raw, 1)
        d = np.clip((behind - v) / np.maximum(behind - 16, 1), 0, 1)
        sheets.append(np.clip(ramp((d - 0.07) / 0.18) * d, 0, 0.98) * shape(at(p), 4) * f)
    bush, horse, low = sheets
    xs = [p[0] for p in at([(602, 0), (655, 0)])]
    left, right = ramp((xs[0] - x) / 90 + 0.5), ramp((x - xs[1]) / 90 + 0.5)
    rig("sunrise-bush", [(n, 1 - (1 - bush) ** t, [1773, 1215]) for n, t in (("left", left), ("middle", (1 - left) * (1 - right)), ("right", right))])
    head = shape(near(HEAD), 4)
    rig("sunrise-horse", [("body", 1 - (1 - horse) ** (1 - head), [0, 0]), ("head", 1 - (1 - horse) ** head, [3015, 1023])])
    rig("sunrise-horse-low", [("body", low, [0, 0])])

    # The frost: small points that are much lighter than the grass around them.
    rng = np.random.default_rng(1895)
    peak = fine - blur(fine, 9)
    top = np.asarray(grey(np.clip(peak * 2, 0, 255)).filter(ImageFilter.MaxFilter(15)), float)
    points = np.argwhere((np.clip(peak * 2, 0, 255) >= top) & (peak > 58) & (y > ground + 30))
    points = points[rng.permutation(len(points))[:660]]
    star = [(0, 0, 255)] + [(s * d, 0, 200 - 60 * d) for d in (1, 2, 3) for s in (-1, 1)] + [(0, s * d, 200 - 60 * d) for d in (1, 2, 3) for s in (-1, 1)]
    for i in range(3):
        page = np.zeros((h, w))
        for py, px in points[i::3]:
            for dx, dy, v in star:
                yy, xx = min(max(py + dy, 0), h - 1), min(max(px + dx, 0), w - 1)
                page[yy, xx] = max(page[yy, xx], v)
        page = np.clip(blur(page, 1) * 2.2 + page * 0.4, 0, 255)
        la, pin = cut(Image.merge("LA", (Image.new("L", SIZE, 255), grey(page))))
        write(f"sunrise-frost-{i + 1}", la, pin)

    light = ramp((blur(fine, 2) - 80) / 130) * ramp((y - ground) / 120 + 0.3) * np.exp(-(((x - sx) / 1500) ** 2))
    half = grey(light * 0.55 * 255).resize((SIZE[0] // 2, SIZE[1] // 2)).point(lambda v: v // 4 * 4)
    la, pin = cut(Image.merge("LA", (Image.new("L", half.size, 255), half)))
    write("sunrise-light", la, pin)
    v, u = np.mgrid[-1:1:500j, -1:1:500j]
    r = np.hypot(u, v)
    a = 0.75 * np.exp(-((r / 0.16) ** 2)) + 0.5 * np.exp(-((r / 0.42) ** 2))
    a = a * ramp((1 - r) / 0.4)
    write("low-sun", Image.merge("LA", (Image.new("L", (500, 500), 255), grey(np.clip(a, 0, 1) * 255))), [250, 250])
    print("wrote the field and its parts", SIZE, "sun", round(sx), round(sy), "horse", near([(1010, 262)]), "grass", [tuple(round(v) for v in at([((q[2][0] + q[3][0]) / 2, q[2][1])])[0]) for q in GRASS], "bush", at([(600, 450), (630, 455), (665, 450)]), len(points))


if __name__ == "__main__":
    main()
