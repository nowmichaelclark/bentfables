"""The pieces of a walk through a bare autumn wood, for scenes/quiet-mephitis-walk (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/mephitis_walk.py [NAME ...]

It reads photos of iNaturalist in ~/.cache/bentfables/sources/walk (fwN.jpg,
anN.jpg, see THIRD-PARTY-NOTICES.md) and the masks of the ants, anN-mask.png,
by `bent cut mask`. The scene puts the pieces at their distances from the eye.
Without a NAME it writes all of them:

- `walk-wood-1`, `-2`, `-3`: three places of one wood, as far as the eye sees.
  The big tree of 2 and 3 is taken out: other parts of the wood stand there.
- `walk-tree-NAME`: trunks that the walk passes. Above the photo the bark goes on
  with itself, upside down. The pin is the middle of the foot.
- `walk-floor-near-N`, `-down-N`: the floor of leaves in strips that lie flat, for the
  look ahead and the look down. Eight strips are TILE metres deep.
- `walk-heap`: a heap of oak leaves from the side, with its own upper edge.
- `walk-ant-1`, `-2`: two ants, with legs that move.
- `walk-twig`: a wet twig.
- `walk-falls`, `walk-stream`: the bright water of `bg-georgia-woods`.
- `walk-leaf-1` to `-5`: single leaves of the library, wet.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from kettle import ROOT, ramp  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
TILE = 1.75  # metres that the photo of the floor shows
# photo: the row that comes to the horizon, and the tree to take out, with how far to the side its filling is
WOODS = {1: ("fw175", 1500, None), 2: ("fw25", 1433, "fw25"), 3: ("fw168", 1530, "fw168")}
TREES = {
    "fw158": [(330, 0), (370, 350), (410, 640), (455, 900), (495, 1150), (505, 1450), (490, 1600), (420, 1750), (330, 1850), (400, 1965),
              (560, 1960), (680, 1850), (880, 1830), (960, 1860), (1100, 1830), (1200, 1790), (1390, 1670), (1270, 1560), (1170, 1430),
              (1110, 1250), (1060, 1000), (1020, 700), (985, 400), (960, 100), (955, 0)],
    "fw262": [(500, 0), (480, 400), (465, 800), (440, 1050), (390, 1230), (330, 1400), (290, 1530), (380, 1590), (600, 1555), (800, 1560),
              (1000, 1555), (1240, 1555), (1170, 1420), (1080, 1250), (1000, 1050), (930, 850), (905, 500), (900, 0)],
    "fw467": [(605, 0), (600, 500), (598, 1000), (600, 1400), (590, 1750), (588, 1990), (985, 1990), (965, 1700), (960, 1300), (955, 900),
              (935, 500), (925, 0)],
    "fw440": [(345, 0), (340, 500), (325, 1000), (310, 1500), (290, 2048), (1230, 2048), (1190, 1500), (1175, 1000), (1185, 400), (1165, 0)],
    "fw25": [(688, 900), (676, 1150), (664, 1300), (655, 1550), (645, 1700), (625, 1780), (596, 1860), (640, 1895), (690, 1890), (715, 1950),
             (735, 1890), (790, 1870), (806, 1840), (790, 1760), (774, 1700), (765, 1300), (768, 1100), (771, 900)],
    "fw168": [(800, 1000), (780, 1200), (755, 1400), (735, 1520), (715, 1620), (690, 1690), (650, 1750), (600, 1800), (640, 1820), (700, 1840),
              (672, 1915), (735, 1925), (775, 1850), (830, 1850), (885, 1895), (945, 1905), (925, 1830), (1010, 1835), (985, 1780), (940, 1700),
              (915, 1600), (903, 1450), (907, 1000)],
}
FLARE = {"fw158": 1150, "fw262": 800, "fw467": 1700, "fw440": 2000, "fw25": 1600, "fw168": 1400}  # above this row the trunk is straight
HEAP = [(-20, 1000), (30, 975), (62, 950), (150, 935), (62, 806), (110, 800), (165, 835), (215, 830), (240, 880), (290, 900), (350, 890),
        (365, 840), (420, 765), (470, 742), (520, 760), (600, 752), (640, 785), (690, 770), (702, 732), (745, 712), (765, 700), (708, 672),
        (745, 660), (800, 620), (830, 580), (840, 480), (865, 452), (885, 500), (880, 540), (930, 470), (950, 415), (965, 430), (975, 470),
        (962, 540), (990, 560), (1000, 440), (1010, 372), (1033, 385), (1028, 480), (1070, 482), (1100, 457), (1130, 470), (1092, 520),
        (1085, 560), (1122, 582), (1120, 545), (1140, 490), (1180, 457), (1210, 462), (1225, 520), (1275, 530), (1240, 570), (1250, 600),
        (1240, 660), (1230, 730), (1255, 740), (1280, 690), (1290, 612), (1315, 592), (1330, 640), (1400, 627), (1370, 668), (1415, 690),
        (1370, 710), (1332, 740), (1380, 757), (1450, 772), (1500, 800), (1556, 838), (1556, 2100), (-20, 2100)]
# The ants, in a view 440 wide: legs as (name, joint, outline). The body has all the rest.
ANTS = {
    1: ("an2", [("a", (815, 432), [(818, 420), (740, 535), (725, 530), (795, 425), (812, 408)]),
                ("b", (850, 440), [(840, 440), (858, 440), (846, 540), (828, 540)]),
                ("c", (900, 438), [(890, 440), (915, 436), (925, 535), (900, 535)])], (705, 0)),
    2: ("an0", [("a", (512, 428), [(510, 418), (525, 418), (655, 470), (650, 484), (590, 476), (505, 436)]),
                ("b", (445, 435), [(438, 440), (460, 436), (485, 540), (462, 540)]),
                ("c", (388, 430), [(378, 434), (398, 438), (384, 505), (368, 500)])], (253, 0)),
}


def photo(name):
    return Image.open(SRC / f"{name}.jpg").convert("L")


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shape(size, points, soft):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def save(name, layers, step=6):
    """layers: part, grey picture, alpha 0-1, joint. The figure's [0, 0] is the first joint."""
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    zero, parts = layers[0][3], []
    for z, (part, pic, alpha, joint) in enumerate(layers):
        if alpha is None:
            box, img = (0, 0), grey(pic // step * step)
        else:
            la = Image.merge("LA", (grey(pic // step * step), grey(alpha * 255 // 5 * 5)))
            seen = la.getchannel("A").point(lambda v: 255 if v > 4 else 0)
            box = seen.getbbox()
            img = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box)
        joint, zero = [float(v) for v in joint], [float(v) for v in zero]
        img.save(d / f"parts/{part}.png", optimize=True)
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [round(joint[0] - box[0], 1), round(joint[1] - box[1], 1)],
                      "at": [round(joint[0] - zero[0], 1), round(joint[1] - zero[1], 1)], "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def tone(a, lo, hi, dark, light, bend=1.0):
    return np.clip((a - lo) / (hi - lo), 0, 1.02) ** bend * (light - dark) + dark


def wood(n):
    name, line, tree = WOODS[n]
    a = np.asarray(photo(name), float)
    if tree:
        hide = shape((a.shape[1], a.shape[0]), [(x + (-26 if x < (720 if n == 2 else 830) else 26), y) for x, y in TREES[tree]], 9)
        hide[:920] = hide[920]
        s1, s2 = (232, -232) if n == 2 else (-330, 330)
        free = np.roll(hide, s1, 1)
        fill = np.roll(a, s1, 1) * (1 - free) + np.roll(a, s2, 1) * free
        a = a * (1 - hide) + fill * hide
    top = line - 480  # the horizon comes to 900 of 2160
    a = a[top : top + 1152]
    lo, hi = np.percentile(a, (0.5, 99))
    a = tone(a, lo, hi, 22, 196, 0.95)
    y = np.arange(a.shape[0])[:, None]
    # late, wet air: the far trunks near the horizon are paler, the sky is not white
    mist = np.exp(-(((y - 430) / 150.0) ** 2)) * 0.30
    a = a * (1 - mist) + 150 * mist
    big = grey(a).resize((1920, round(a.shape[0] * 1.25)), Image.Resampling.LANCZOS)
    save(f"walk-wood-{n}", [("wood", np.asarray(big, float), None, (960, 600))], 5)


def trunk(name):
    img = photo(name)
    a, m = np.asarray(img, float), shape(img.size, TREES[name], 2.5)
    y0, cut = (900 if name == "fw25" else 1000 if name == "fw168" else 0), FLARE[name]
    a, m, cut = a[y0:].copy(), m[y0:].copy(), cut - y0
    m[:12] = m[12]
    wide = m[:cut] > 0.5  # a trunk that leans stands straight, or it goes in a zigzag above
    middle = (wide.argmax(1) + wide.shape[1] - 1 - wide[:, ::-1].argmax(1)) / 2
    for row, c in enumerate(np.polyval(np.polyfit(np.arange(cut), middle, 1), np.arange(cut))):
        by = round(middle[-1] - c)
        a[row], m[row] = np.roll(a[row], by), np.roll(m[row], by)
    for _ in range(2 if name in ("fw158", "fw262", "fw467", "fw440") else 3):  # the bark goes on upward
        a, m = np.vstack([a[: cut][::-1], a]), np.vstack([m[: cut][::-1], m])
    lo, hi = np.percentile(a[m > 0.9], (1, 99))
    a = tone(a, lo, hi, 16, 150, 1.1)
    xs = np.nonzero(m.max(0) > 0.5)[0]
    foot = np.nonzero(m.max(1) > 0.5)[0][-1]
    a = a * (1 - 0.45 * np.exp(-(((np.arange(a.shape[0])[:, None] - foot) / 90.0) ** 2)))
    k = 1 if name in ("fw25", "fw168") else 0.62
    size = (round(a.shape[1] * k), round(a.shape[0] * k))
    a, m = (np.asarray(grey(v).resize(size, Image.Resampling.LANCZOS), float) for v in (a, m * 255))
    save(f"walk-tree-{name[2:]}", [("tree", a, m / 255, ((xs[0] + xs[-1]) / 2 * k, (foot - 45) * k))], 8)


def floor(kind):
    across, deep, count = {"near": (800, 250, 8), "down": (1100, 900, 8)}[kind]
    a = np.asarray(photo("fw108"), float)
    a = a - blur(a, 260) + 118  # the same light everywhere
    # Wider than the photo: the same floor again, turned. The seams are soft, and each tile meets itself above and below.
    n, soft = a.shape[0], 150
    tiles = [a, np.rot90(a), a[::-1, ::-1]][: 3 if kind == "near" else 2]
    wide = np.zeros((n, len(tiles) * (n - soft) + soft))
    for i, t in enumerate(tiles):
        x0 = i * (n - soft)
        w = np.ones(n)
        if i:
            w[:soft] = ramp(np.arange(soft) / soft)
        wide[:, x0 : x0 + n] = wide[:, x0 : x0 + n] * (1 - w) + t * w
    w = ramp(np.arange(soft) / soft)[:, None]
    wide[:soft] = wide[:soft] * w + np.roll(wide[::-1], 0, 0)[:soft] * (1 - w)
    size = (round(TILE * across * wide.shape[1] / n), round(TILE * deep))
    small = np.asarray(grey(wide).resize(size, Image.Resampling.LANCZOS), float)
    small = tone(small, 30, 225, 30, 158, 1.05)
    h, w = small.shape
    step, over = h / count, max(4, round(0.09 * deep))
    rng = np.random.default_rng(108)
    lumps = np.asarray(grey(rng.random((6, max(8, w // 28))) * 255).resize((w, 6), Image.Resampling.BICUBIC), float)[3] / 255
    for i in range(count):
        # the strip goes from its far edge (torn, along the leaves) to its near edge, and on under the next strip
        rows = np.arange(round(i * step) - over, round((i + 1) * step) + over)
        piece = small[rows % h]
        v = np.arange(len(rows))[:, None]
        edge = over * (0.7 + 0.8 * lumps[None, :]) - (piece - 95) / 60 * over * 0.25
        alpha = ramp((v - edge) / (over * 0.55) + 0.5)
        save(f"walk-floor-{kind}-{i + 1}", [("floor", piece, np.broadcast_to(alpha, piece.shape), (w / 2, over))], 8)


def heap():
    img = photo("fw114")
    a, m = np.asarray(img, float)[:1700], shape(img.size, HEAP, 1.6)[:1700]
    lo, hi = np.percentile(a[m > 0.9], (1, 99.5))
    save("walk-heap", [("heap", tone(a, lo, hi, 18, 176, 1.15), m, (768, 1000))], 7)


def ant(n):
    name, legs, (left, _) = ANTS[n]
    img, mask = photo(name), Image.open(SRC / f"{name}-mask.png").convert("L")
    k = 440 / 2048
    size = (880, round(img.height * 880 / 2048))
    a, m = np.asarray(img.resize(size), float), np.asarray(mask.resize(size), float) / 255
    top = {1: 305, 2: 305}[n]  # the views stood at these corners of one sheet
    corner = {1: 670, 2: 226}[n]

    def at(p):
        return ((p[0] - corner) * 2, (p[1] - top) * 2)

    a = tone(a, 5, 200, 8, 150)
    layers, rest = [], np.ones(m.shape)
    for part, joint, line in legs:
        s = shape(size, [at(p) for p in line], 1.0)
        near = np.hypot(np.arange(size[0])[None, :] - at(joint)[0], np.arange(size[1])[:, None] - at(joint)[1])
        layers.append((part, a, m * s, at(joint)))
        rest = np.minimum(rest, 1 - s * ramp((near - 6) / 8))
    body = {1: (850, 420), 2: (425, 420)}[n]
    save(f"walk-ant-{n}", [("body", a, m * rest, at(body))] + layers, 5)


def twig():
    img = photo("fw233")
    a = np.asarray(img, float)
    y, x = np.arange(a.shape[0])[:, None], np.arange(a.shape[1])[None, :]
    m = ramp((92 - blur(a, 1.0)) / 26) * (y < 1690) * (y > 150) * (x > 290) * (x < 1010) * ((y < 1250) | (x > 700)) * ((y < 1440) | (x < 860))
    save("walk-twig", [("twig", tone(a, 20, 130, 10, 120), m, (820, 1680))], 5)


def water():
    """The bright water of assets/bg-georgia-woods, in its pixels: it moves inside an opening that stands still."""
    a = np.asarray(Image.open(ROOT / "assets/bg-georgia-woods/parts/bg.png").convert("L"), float)
    y, x = np.arange(a.shape[0])[:, None], np.arange(a.shape[1])[None, :]
    for name, (x0, y0, x1, y1), dark in (("falls", (800, 850, 1860, 1460), 95), ("stream", (0, 1480, 2100, 2160), 62)):
        inside = ramp((x - x0) / 60) * ramp((x1 - x) / 60) * ramp((y - y0) / 60) * ramp((y1 - y) / 40)
        save(f"walk-{name}", [("water", a, ramp((blur(a, 2) - dark) / 60) * inside, (0, 0))], 8)


def loose():
    """Single leaves of the library, wet: smaller and darker. The pin is the middle."""
    for n, (rig, part) in enumerate((("leaves-scarlet-oak", 0), ("leaves-scarlet-oak", 1), ("leaves-scarlet-oak", 2), ("leaves-tulip-poplar", 0), ("leaves-maple", 0))):
        d = ROOT / "assets" / rig
        img = Image.open(d / json.loads((d / f"{rig}.rig.json").read_text())["parts"][part]["file"]).convert("LA")
        img.thumbnail((420, 420), Image.Resampling.LANCZOS)
        a, m = (np.asarray(c, float) for c in img.split())
        save(f"walk-leaf-{n + 1}", [("leaf", tone(a, 0, 235, 14, 150, 1.1), m / 255, (img.width / 2, img.height / 2))], 7)


def main():
    jobs = {"water": water, "loose": loose, "wood-1": lambda: wood(1), "wood-2": lambda: wood(2), "wood-3": lambda: wood(3), "heap": heap, "twig": twig,
            "ant-1": lambda: ant(1), "ant-2": lambda: ant(2)}
    for t in TREES:
        jobs["tree-" + t[2:]] = lambda t=t: trunk(t)
    for k in ("near", "down"):
        jobs["floor-" + k] = lambda k=k: floor(k)
    for name in sys.argv[1:] or jobs:
        jobs[name]()
        print("wrote", name)


if __name__ == "__main__":
    main()
