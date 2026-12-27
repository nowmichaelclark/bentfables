"""Bird's nest mushrooms in the rain: small cups with eggs, one egg that can leave (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/nestcups.py

It reads 0.jpg and 2.jpg in ~/.cache/bentfables/sources/cyathus (iNaturalist
observation 178460177, photos 310541718 and 310541295, CC BY).

- `nestcups`: the first photo, with less glare. Below the egg EGG lies one more egg
  (another egg of the same cup, small and dark), and the egg next to it is made complete.
- `nestegg`: the egg EGG. On its place in `nestcups` it gives the photo again.
- `nestcup-left`: the left cup alone, without that egg, so that it can shake.
- `nestwet-1` to `-3`: wet places on the wood: the same photo, darker, in a spot.
- `neststraw`, `neststraw-shade`: the long straw of the second photo, made straight.
- `nestthread`: the fine hair on the cup of the second photo. Its way is that of the
  photo. The hair is dark there, so the tone is turned round for a dark ground.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ratsnake import bilinear  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = Path("~/.cache/bentfables/sources/cyathus").expanduser()
EGG = [(268, 672), (276, 643), (301, 614), (334, 603), (368, 608), (390, 627), (401, 652), (399, 681), (384, 706), (355, 723), (326, 729), (299, 720), (278, 700)]
CUP = [(118, 470), (180, 420), (250, 385), (330, 368), (420, 375), (500, 400), (560, 440), (610, 500), (640, 560), (655, 640), (650, 720), (630, 790), (590, 860), (530, 910), (460, 945), (380, 958), (300, 945), (220, 910), (150, 870), (95, 800), (60, 720), (45, 640), (60, 560)]
WET = {1: (1560, 1300, 150, 52), 2: (1300, 700, 120, 95), 3: (1140, 1170, 105, 62)}  # x, y and the half sizes


def save(name, img, pin):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    img.save(d / "parts/body.png", optimize=True)
    p = {"name": "body", "file": "parts/body.png", "pin": [round(float(v), 1) for v in pin], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [p]}, indent=2) + "\n")
    print(name, img.size)


def la(g, a):
    return Image.merge("LA", tuple(Image.fromarray((np.clip(v, 0, 255)).astype("uint8")) for v in (g, a)))


def curve(pts, n=16):
    """A smooth closed line through the points."""
    p, out = np.array(pts, float), []
    for i in range(len(p)):
        a, b, c, d = (p[(i + k) % len(p)] for k in (-1, 0, 1, 2))
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return out


def mask(shape, pts, blur):
    k = 2
    m = Image.new("L", (shape[1] * k, shape[0] * k), 0)
    ImageDraw.Draw(m).polygon([(float(x) * k, float(y) * k) for x, y in curve(pts)], fill=255)
    return np.asarray(m.resize((shape[1], shape[0]), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(blur)), float) / 255


def tone(g):
    """Less glare: what is nearly white in the photo becomes light grey. And a wet, dull day."""
    g = np.where(g > 140, 140 + 62 * (1 - np.exp(-(g - 140) / 62)), g)
    v = np.clip(g / 202, 0, 1)
    return 3 + 226 * (0.45 * v**1.25 + 0.55 * v * v * (3 - 2 * v)) ** 1.12


def oval(gx, gy, x, y, rx, ry, turn):
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    u, v = ((gx - x) * c + (gy - y) * s) / rx, (-(gx - x) * s + (gy - y) * c) / ry
    return u, v, np.hypot(u, v)


def cups(a):
    raw = tone(a)
    gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
    raw *= 1 - 0.16 * np.clip(1.25 - np.hypot((gx - 845) / 200, (gy - 950) / 200), 0, 0.6) / 0.6  # the closed cup is white: keep it behind the open one
    burnt = np.asarray(Image.fromarray((np.clip((a - 236) / 14, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(9)), float) / 255
    burnt *= np.hypot((gx - 845) / 220, (gy - 950) / 220) < 1
    skin = bilinear(raw, 850 + (gx - 845) * 0.55, 1030 + (gy - 800) * 0.55)
    low = np.asarray(Image.fromarray(np.clip(skin, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(14)), float)
    ball = 1 - 0.20 * np.clip(np.hypot((gx - 800) / 220, (gy - 900) / 220), 0, 1) ** 2
    raw = raw * (1 - burnt) + (raw * ball + (skin - low) * 0.5) * burnt
    egg = mask(a.shape, EGG, 0.8)
    save("nestegg", la(raw[596:738, 260:410], egg[596:738, 260:410] * 255), (335 - 260, 666 - 596))
    # the hole: dark, and one more egg low in it (the lower egg of the photo, turned)
    hole = 26 + 8 * np.clip((gy - 640) / 80, 0, 1)
    u, v, far = oval(gx, gy, 338, 668, 66, 56, 118)
    low = bilinear(raw, 361 + u * 70, 836 + v * 48)
    low = low * 0.80 * (1 - 0.7 * np.clip(far, 0, 1) ** 3) * np.clip(0.55 + (gy - 610) / 130, 0.4, 1)
    e = np.clip((1 - far) / 0.05, 0, 1)
    hole = hole * (1 - e) + low * e
    # the egg at the left below it, made complete
    u, v, far = oval(gx, gy, 314, 762, 66, 58, 8)
    own = bilinear(raw, gx, 748 + (748 - gy) * 0.55) * (1 - 0.6 * np.clip((far - 0.70) / 0.30, 0, 1) ** 1.6)
    e = np.clip((1 - far) / 0.05, 0, 1)
    hole = hole * (1 - e) + own * e
    m = np.clip(mask(a.shape, EGG, 1.6) * 2, 0, 1)
    wide = mask(a.shape, EGG, 7)  # at the wall of the cup the light fades into the hole
    m = np.maximum(m, np.clip(wide * 1.9, 0, 1) * np.clip((650 - gy + (330 - gx) * 0.8) / 40, 0, 1))
    m = np.maximum(m, np.clip((mask(a.shape, EGG, 14) - 0.06) * 6, 0, 1) * e * np.clip((gy - 690) / 15, 0, 1) * np.clip((392 - gx) / 20, 0, 1))
    out = raw * (1 - m) + hole * m
    save("nestcups", Image.fromarray(np.clip(out, 0, 255).astype("uint8")), (a.shape[1] / 2, a.shape[0] / 2))
    c = mask(a.shape, CUP, 5)
    save("nestcup-left", la(out[350:975, 25:675], c[350:975, 25:675] * 255), (345 - 25, 760 - 350))
    rng = np.random.default_rng(5)
    for n, (x, y, rx, ry) in WET.items():
        x0, y0, x1, y1 = x - rx * 2, y - ry * 2, x + rx * 2, y + ry * 2
        q = Image.fromarray(rng.uniform(0, 255, (9, 9)).astype("uint8")).resize((x1 - x0, y1 - y0), Image.Resampling.BICUBIC)
        far = np.hypot((gx - x) / rx, (gy - y) / ry)[y0:y1, x0:x1] + (np.asarray(q, float) / 255 - 0.5) * 0.7
        g = raw[y0:y1, x0:x1]
        save(f"nestwet-{n}", la(g * 0.50 + 60 * np.clip((g - 120) / 80, 0, 1), 255 * np.clip((1.15 - far) / 0.22, 0, 1)), ((x1 - x0) / 2, (y1 - y0) / 2))


def straw(b):
    p = np.array([(739, 1389), (876, 1282), (1002, 1184), (1128, 1084), (1255, 976), (1381, 877), (1486, 798), (1613, 721), (1686, 679)], float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = 1110
    s = np.arange(int(d[-1]))
    x, y = (np.polyval(np.polyfit(d / 1000, p[:, i], 5), s / 1000) for i in (0, 1))
    tx, ty = np.gradient(x), np.gradient(y)
    ln = np.hypot(tx, ty)
    v = np.arange(-60, 60)[:, None]
    g = bilinear(b, x - v * ty / ln, y + v * tx / ln)[:, :n]
    up = np.interp(s[:n], [0, 100, 150, 250, 333, 400, 700, 760, 830, 875, 950, 1050, 1110], [55, 43, 36, 30, 24, 21, 20, 19, 18, 20, 24, 28, 30])
    lo = np.interp(s[:n], [0, 100, 150, 250, 333, 400, 500, 600, 700, 800, 1110], [92, 91, 88, 82, 76, 73, 71, 71, 75, 76, 75])
    r = np.arange(120)[:, None] + 0.0
    a = np.clip(np.minimum(r - up - 1, lo - 1 - r) / 1.6, 0, 1)
    w = (r - (up + lo) / 2) / ((lo - up) / 2)  # -1 to 1 over the straw: it is round
    g = tone(g) * 0.80 * (1 - 0.45 * np.clip(np.abs(w + 0.25), 0, 1) ** 2.2)
    g, a = np.rot90(g), np.rot90(a)  # the thick lower end is down
    save("neststraw", la(g, a * 255), (60, n))
    sh = np.asarray(Image.fromarray((np.pad(a, 60) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(13)), float)
    small = Image.fromarray(sh.astype("uint8")).resize((sh.shape[1] // 4, sh.shape[0] // 4), Image.Resampling.BOX)
    save("neststraw-shade", Image.merge("LA", (Image.new("L", small.size, 0), small)), (30, small.height - 15))


def thread(b):
    q = [(278, 140), (262, 185), (250, 235), (235, 290), (215, 340), (190, 390), (195, 430), (220, 460), (250, 478), (275, 500), (292, 525), (293, 565)]
    p = np.array([(230 + x / 2.8, 600 + y / 2.8) for x, y in q])
    k, x0, y0 = 4, 285, 640
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s = np.linspace(0, d[-1], 200)
    way = np.stack([np.convolve(np.pad(np.interp(s, d, p[:, i]), 8, mode="edge"), np.ones(17) / 17, "valid") for i in (0, 1)], 1)
    m = Image.new("L", (60 * k * 2, 172 * k * 2), 0)
    ImageDraw.Draw(m).line([((x - x0) * k * 2, (y - y0) * k * 2) for x, y in way], fill=255, width=11, joint="curve")
    m = np.asarray(m.resize((60 * k, 172 * k), Image.Resampling.BOX), float)
    gy, gx = np.mgrid[0 : 172 * k, 0 : 60 * k] / k
    g = bilinear(b, gx + x0, gy + y0)
    top = (way[0] - (x0, y0)) * k
    print("thread: from", top.round(), "to", ((way[-1] - (x0, y0)) * k).round())
    save("nestthread", la(215 - 0.45 * g, m), top)


if __name__ == "__main__":
    one, two = (np.asarray(Image.open(SRC / f"{n}.jpg").convert("L"), float) for n in (0, 2))
    cups(one)
    straw(two)
    thread(two)
