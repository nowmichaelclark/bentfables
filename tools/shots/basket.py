"""A man makes a basket in an open shed, and the draught moves rods and straw, for scenes/quiet-basket (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/basket.py

It reads `basket.jpg` in ~/.cache/bentfables/sources ("The Basket-Maker
(Norfolk)", Peter Henry Emerson, Art Institute of Chicago 124623, CC0, 3000
x 2509 px). It writes, with the pin of [0, 0] of the place:

- `basket-place`: the photo without the stalks that move. Behind each stalk
  stand the pixels from beside it.
- `basket-stalks`: the long rod and the loose stalks, one part for each, with
  the joint at the foot.
- `basket-straw`: soft patches of the straw on the ground, and the loose ends
  of the bundle of rods. They cover the same place in the photo.
- `basket-sun-1` to `-12`: the sun on the ground, the man, his hands and the basket, in
  twelve slanting bands from left to right. A scene can let the edge of the light pass over the
  picture. White sheets of half size. Their alpha is the photo's own light, so the dark places stay dark.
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
W, H = 2880, 2160
BOX = (112.5, 240, 2887.5, 2321.25)  # of the photo: without the edge of the print
U = W / (BOX[2] - BOX[0])
# name: corner and scale of the view that I read it in, points from foot to tip, width in the photo
SUNS = 12
STALKS = {
    "rod": ((380, 1450, 5 / 3), [(650, 178), (560, 158), (415, 130), (250, 98), (130, 72), (15, 47)], 17),
    "arch": ((90, 1750, 5 / 3), [(30, 195), (65, 165), (120, 125), (180, 90), (245, 65), (310, 53), (370, 57), (400, 68)], 17),
    "stem": ((90, 1750, 5 / 3), [(148, 285), (141, 235), (135, 180), (132, 95)], 17),
    "reed": ((2300, 1150, 1), [(412, 435), (418, 340), (421, 250), (432, 130)], 40),
    "blade": ((2300, 1150, 1), [(457, 700), (460, 600), (464, 565), (506, 455)], 19),
    "bent": ((2300, 1150, 1), [(440, 605), (400, 530), (348, 442)], 17),
    "twig": ((90, 400, 1), [(22, 365), (50, 280), (78, 220), (110, 163)], 17),
    "hanger": ((90, 400, 1), [(133, 552), (170, 620), (247, 715)], 15),
    "leaf": ((2300, 1150, 1), [(216, 622), (182, 660), (158, 698)], 62),
    "awn": ((1300, 2050, 1.25), [(275, 175), (240, 130), (209, 84)], 13),
}
# Patches of straw, in the photo at a width of 1200: middle, half width, half height.
STRAW = [(75, 790, 42, 60), (130, 800, 60, 55), (215, 800, 62, 50), (75, 850, 40, 40), (170, 838, 60, 34), (250, 830, 45, 40),
         (460, 900, 60, 32), (560, 905, 60, 30), (1030, 720, 50, 60), (1090, 690, 52, 70), (1130, 760, 40, 70), (1060, 790, 60, 60),
         (1110, 860, 55, 60), (1030, 870, 45, 50)]
ENDS = [(245, 640, 34, 58), (290, 650, 34, 50)]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def stage(x, y):
    return (x - BOX[0]) * U, (y - BOX[1]) * U


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, la, joint) in enumerate(layers):
        seen = la.getchannel("A").point(lambda v: 255 if v > 3 else 0)
        box = seen.getbbox()
        Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box).save(d / f"parts/{part}.png", optimize=True)
        joint = [round(v) for v in joint]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def ridge(pic, points, reach=22):
    """My points are rough. This finds the bright middle line of the stalk near them."""
    p = np.array(points, float)
    way = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    at = np.arange(0, way[-1] + 1, 8)
    q = np.c_[np.interp(at, way, p[:, 0]), np.interp(at, way, p[:, 1])]
    d = np.gradient(q, axis=0)
    n = np.c_[-d[:, 1], d[:, 0]] / np.hypot(*d.T)[:, None]
    n = np.array([np.convolve(np.pad(c, 6, mode="edge"), np.ones(13) / 13, "valid") for c in n.T]).T
    off = np.arange(-reach, reach + 1)
    u = np.clip(q[:, None, 0] + off * n[:, None, 0], 0, W - 1).astype(int)
    v = np.clip(q[:, None, 1] + off * n[:, None, 1], 0, H - 1).astype(int)
    gain = (blur(pic, 2.5) - blur(pic, 14))[v, u] - 0.012 * off**2
    best, back = gain[0].copy(), []
    step = -1.2 * (off[:, None] - off[None, :]) ** 2.0  # from one point to the next it turns little
    for g in gain[1:]:
        k = (best + step).argmax(1)
        back.append(k)
        best = (best + step)[np.arange(len(off)), k] + g
    k = int(best.argmax())
    path = [k]
    for b in reversed(back):
        path.append(int(b[path[-1]]))
    o = np.convolve(np.pad(off[path[::-1]].astype(float), 3, mode="edge"), np.ones(7) / 7, "valid")
    return [tuple(c) for c in q + o[:, None] * n]


def main():
    img = Image.open(SRC / "basket.jpg").convert("L").resize((W, H), Image.Resampling.LANCZOS, box=BOX)
    raw = np.asarray(img, float)
    lo, hi = np.percentile(raw, (0.3, 99.9))
    pic = np.clip((raw - lo) / (hi - lo), 0, 1.02) ** 1.12 * 222 + 8
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]

    lines = {}
    for name, ((cx, cy, k), points, width) in STALKS.items():
        at = ridge(pic, [stage(cx + u * k, cy + v * k) for u, v in points])
        page = Image.new("L", (W, H), 0)
        ImageDraw.Draw(page).line(at, fill=255, width=round(width * U), joint="curve")
        lines[name] = (at, page)
    every = np.max([np.asarray(p.filter(ImageFilter.MaxFilter(5))) for _, p in lines.values()], 0) > 0
    near = beside(pic, ~every, (5, 12, 30))
    place, layers = pic.copy(), []
    for name, (at, page) in lines.items():
        # Behind it: the tone from both sides, with the grain and the straw from a little farther.
        (x0, y0), (x1, y1) = at[0], at[-1]
        n = np.array([-(y1 - y0), x1 - x0]) / np.hypot(x1 - x0, y1 - y0)
        hide = np.asarray(page.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3)), float) / 255
        fine, done = np.zeros((H, W)), np.zeros((H, W))
        for far in (26, -26, 44, -44):
            to = (round(n[1] * far), round(n[0] * far))
            free = np.roll(~every, to, (0, 1)).astype(float) * (1 - done)
            fine, done = fine + np.roll(pic - near, to, (0, 1)) * free, done + free
        place = place * (1 - hide) + (near + fine) * hide
        above = blur(pic, 1.2) - near
        alpha = np.asarray(page.filter(ImageFilter.GaussianBlur(3)), float) / 255 * ramp((above - 3) / 16)
        if name == "rod":
            alpha = alpha * ramp((at[0][0] + 5 - x) / 60)
        layers.append((name, Image.merge("LA", (grey(pic // 3 * 3), grey(alpha * 255 // 5 * 5))), at[0]))
    write("basket-place", grey(place // 5 * 5), [0, 0])
    rig("basket-stalks", layers)

    soft = []
    for kind, patches in (("s", STRAW), ("e", ENDS)):
        for i, (u, v, a, b) in enumerate(patches):
            cx, cy = stage(u * 2.5, v * 2.5)
            alpha = ramp((1 - np.hypot((x - cx) / (a * 2.5 * U), (y - cy) / (b * 2.5 * U))) / 0.6)
            foot = (cx, cy + b * 2.5 * U) if kind == "s" else (cx + 40, cy - 2.4 * b * 2.5 * U)
            soft.append((f"{kind}{i + 1}", Image.merge("LA", (grey(place // 8 * 8), grey(alpha * 255 // 8 * 8))), foot))
    rig("basket-straw", soft)

    def spot(u, v, a, b, edge=0.7):
        cx, cy = stage(u * 2.5, v * 2.5)
        return ramp((1 - np.hypot((x - cx) / (a * 2.5 * U), (y - cy) / (b * 2.5 * U))) / edge)

    light = np.clip((blur(place, 1) - 30) / 150, 0, 1) ** 1.1
    man = np.maximum(spot(540, 480, 260, 330), 0.7 * spot(310, 450, 160, 330)) * (1 - 0.6 * spot(578, 400, 75, 85))  # his face keeps its tones
    sun = np.maximum.reduce([spot(150, 850, 420, 170), spot(520, 900, 420, 130), spot(870, 780, 300, 260), spot(1080, 820, 200, 220),
                             0.7 * man, spot(745, 585, 170, 130, 0.9), 0.75 * spot(560, 700, 330, 190)])
    across = (x - 0.35 * (y - 1080) + 250) / (W + 500) * SUNS  # the edge of the light leans, like light that falls through a gap
    for i in range(SUNS):
        a = np.clip(1 - np.abs(across - i - 0.5), 0, 1)  # each band goes over softly into the next
        if i in (0, SUNS - 1):
            a = np.where((across < 0.5) if i == 0 else (across > SUNS - 0.5), 1, a)
        sheet = grey(a * sun * light * 240).resize((W // 2, H // 2), Image.Resampling.BOX).point(lambda v: v // 4 * 4)
        write(f"basket-sun-{i + 1}", Image.merge("LA", (Image.new("L", sheet.size, 250).point(lambda v: v), sheet)), [0, 0])
    print("wrote the place,", len(layers), "stalks,", len(soft), "patches and the sun")


if __name__ == "__main__":
    main()
