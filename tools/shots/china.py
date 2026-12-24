"""China on four shelves, for scenes/quiet-china (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/china.py

It reads `china.jpg` in ~/.cache/bentfables/sources ("Articles of China",
William Henry Fox Talbot, 1843-44, Art Institute of Chicago 227552, public
domain, 3000 x 2469 px). It writes, with the pin of [0, 0] of the stage:

- `china-shelves`: the shelves without the china. Behind each piece stands the
  dark from beside it, with the grain of the print.
- `china-pieces`: each cup, saucer, lid and vase as one part. The joint is the
  middle of its foot.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/china.jpg").expanduser()
W, H = 2880, 2160
CX, CY, WIDE, TILT = 1500, 1228, 2400, 0.95  # the middle of the stage in the photo, its width, and how the photo leans
U = W / WIDE
# Read from the photo: left, top, right, foot. A cup stands after its saucer, a lid after its bowl.
PIECES = {
    "vase_1": (555, 415, 780, 708), "saucer_1": (817, 652, 1063, 713), "cup_1": (840, 563, 1005, 668), "beaker_1": (1142, 555, 1235, 717),
    "boat": (1298, 529, 1746, 728), "beaker_2": (1814, 551, 1921, 734), "saucer_2": (1999, 670, 2231, 738), "cup_2": (2049, 590, 2207, 683),
    "vase_2": (2272, 430, 2503, 746), "caster": (477, 842, 625, 1151), "saucer_3": (670, 1101, 909, 1157), "cup_3": (723, 1013, 897, 1115),
    "cooler": (948, 983, 1206, 1158), "figure_1": (1237, 933, 1370, 1177), "urn": (1388, 890, 1660, 1180), "figure_2": (1712, 948, 1852, 1186),
    "bowl_1": (1890, 1064, 2086, 1189), "lid_1": (1890, 989, 2086, 1072), "saucer_4": (2119, 1126, 2373, 1195), "cup_4": (2177, 1045, 2350, 1144),
    "holder": (2422, 952, 2551, 1198), "beaker_3": (505, 1333, 614, 1546), "figure_3": (688, 1288, 954, 1555), "saucer_5": (1043, 1485, 1292, 1559),
    "cup_5": (1080, 1393, 1232, 1512), "basket": (1293, 1373, 1817, 1570), "saucer_6": (1843, 1500, 2090, 1572), "cup_6": (1898, 1418, 2082, 1526),
    "figure_4": (2163, 1326, 2402, 1582), "beaker_4": (2473, 1370, 2582, 1582), "bowl_2": (353, 1832, 747, 1984), "lid_2": (405, 1718, 672, 1846),
    "vase_3": (778, 1743, 1012, 1994), "saucer_7": (1083, 1900, 1394, 2012), "cup_7": (1143, 1798, 1312, 1970), "vase_4": (1478, 1693, 1727, 2018),
    "saucer_8": (1803, 1925, 2104, 2020), "cup_8": (1848, 1818, 2062, 1976), "jug": (2128, 1803, 2347, 2024), "bowl_3": (2356, 1882, 2677, 2027),
    "lid_3": (2408, 1773, 2642, 1896)}


CUP = [(1154, 1802), (1230, 1797), (1307, 1802), (1311, 1822), (1302, 1862), (1304, 1940), (1294, 1956), (1262, 1966), (1230, 1968), (1192, 1966),
       (1163, 1955), (1153, 1940), (1156, 1862), (1149, 1822)]  # the outline of the cup that creeps


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def turn():
    """For the straightened stage: the place in the photo of each stage pixel."""
    c, s = np.cos(np.radians(TILT)) / U, np.sin(np.radians(TILT)) / U
    return (c, -s, CX - c * W / 2 + s * H / 2, s, c, CY - s * W / 2 - c * H / 2)


def to_stage(x, y):
    a, b, c, d, e, f = turn()
    n = a * e - b * d
    return (e * (x - c) - b * (y - f)) / n, (a * (y - f) - d * (x - c)) / n


def whole(m):
    """A mask without holes: what cannot be reached from the edge belongs to it."""
    img = grey(m * 255.0)
    page = Image.new("L", (img.width + 4, img.height + 4), 0)
    page.paste(img, (2, 2))
    ImageDraw.floodfill(page, (0, 0), 128)
    return (np.asarray(page) != 128)[2:-2, 2:-2].astype(float)


def main():
    photo = Image.open(SRC).convert("L")
    raw = np.asarray(photo.transform((W, H), Image.Transform.AFFINE, turn(), Image.Resampling.BICUBIC), float)
    lo, hi = np.percentile(raw, (1, 99.8))
    print("tones", lo, hi)
    pic = np.clip((raw - lo) / (hi - lo), 0, 1.02) ** 1.12 * 218 + 9
    soft = blur(pic, 1.5)
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    masks, feet = {}, {}
    every = np.zeros((H, W))
    for name, (x0, y0, x1, y1) in PIECES.items():
        box = [to_stage(a, b) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        side, up = (4, 4) if name == "cup_7" else (16, 14)
        u0, u1 = int(min(p[0] for p in box)) - side, int(max(p[0] for p in box)) + side
        v0, foot = int(box[0][1]) - up, int((box[2][1] + box[3][1]) / 2) + 2
        m = np.zeros((H, W))
        # The ground is even and dark, so each piece takes a wide dark margin with it: no edge can show.
        cut = (soft[v0:foot, u0:u1] > (92 if name == "cup_7" else 68)).astype(float)
        cut = whole(np.asarray(grey(cut * 255).filter(ImageFilter.MaxFilter(9)), float) > 127)
        cut = np.asarray(grey(cut * 255).filter(ImageFilter.MinFilter(5) if name == "cup_7" else ImageFilter.MaxFilter(11)), float) / 255
        m[v0:foot, u0:u1] = cut
        m = np.clip(blur(m, 1.2 if name == "cup_7" else 3), 0, 1) * ramp((foot + 1 - y) / 3)
        cols = np.nonzero(m[max(0, foot - 14) : foot].max(0) > 0.5)[0]
        feet[name] = ((cols[0] + cols[-1]) / 2 if len(cols) else (u0 + u1) / 2, foot - 2)
        masks[name] = m
        every = np.maximum(every, m)

    # The shelves without the china.
    hide = np.asarray(grey(every * 255).resize((W // 2, H // 2)).filter(ImageFilter.MaxFilter(5)).resize((W, H)), float) / 255
    dark = (hide < 0.02) & (soft < 75)
    calm = beside(pic, dark, (14, 40, 110, 300))
    rng = np.random.default_rng(1843)
    sample = (pic - blur(pic, 6))[60:260, 1000:1700].clip(-20, 20)
    print("grain", sample.std())
    grain = np.tile(sample, (H // 200 + 1, W // 700 + 1))[:H, :W]
    grain = np.roll(grain, int(rng.integers(700)), 1)
    write("china-shelves", grey((pic * (1 - hide) + (calm + grain) * hide) // 3 * 3), [0, 0])

    # The cup that creeps: the saucer goes on behind it, with what stands left of the cup.
    look = {name: pic for name in masks}
    cup, plate, dish = masks["cup_7"], pic.copy(), masks["saucer_7"].copy()
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([to_stage(*q) for q in CUP], fill=255)
    cup = np.asarray(page.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    masks["cup_7"] = cup
    left = int(np.nonzero(cup.max(0) > 0.5)[0][0])
    behind = np.asarray(page.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(2.5)), float) / 255
    # What the cup hides of the saucer: its back rim goes on, and inside it has the tone of its visible part.
    beside_it = slice(left - 22, left - 8)
    rim = float(np.mean([np.nonzero(dish[:, u] > 0.5)[0][0] for u in range(left - 22, left - 8)])) + 6
    inner = pic[int(rim) + 8 : int(rim) + 24, beside_it].mean()
    print("rim", rim, "inner tone", inner)
    grit = blur(rng.normal(size=(H, W)), 1.3)  # grain as strong as on the bright china
    grit = grit / grit.std() * 13
    back = rim - 5 * np.clip((x - left) / 90, 0, 1)
    dish = dish * (1 - behind) + ramp((y - back) / 3 + 0.5) * behind
    plate = plate * (1 - behind) + (inner + grit) * behind
    dish = dish * np.where(np.abs(x - left - 90) < 135, ramp((y - rim + 9) / 4), 1)  # no trace of the old edge of the cup
    look["saucer_7"], masks["saucer_7"] = plate, dish

    d = ROOT / "assets/china-pieces"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (name, m) in enumerate(masks.items()):
        la = Image.merge("LA", (grey(look[name] // 3 * 3), grey(m * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 3 else 0)
        box = seen.getbbox()
        Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box).save(d / f"parts/{name}.png", optimize=True)
        at = [round(v) for v in feet[name]]
        parts.append({"name": name, "file": f"parts/{name}.png", "pin": [at[0] - box[0], at[1] - box[1]], "at": at, "z": z + 1})
    (d / "china-pieces.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "china-pieces", "parts": parts}, indent=2) + "\n")
    print("wrote the shelves and", len(parts), "pieces")


if __name__ == "__main__":
    main()
