"""A miner's cap lamp whose flame nearly goes out, for scenes/quiet-cap-lamp (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/cap_lamp.py

It reads two files in ~/.cache/bentfables/sources/walk: `miner.jpg` ("Follow the
Gleam", Lewis Wickes Hine, 1910, Art Institute of Chicago 23331, public domain,
3000 px wide) and `miner-mask.png` (the person, by `bent cut mask`). The person is
not cut and not changed. It writes, with the pin of [0, 0] of the stage:

- `lamp-place`: the photo without the flame. The mouth of the lamp goes on with
  its own metal.
- `lamp-flame-1` to `-5`: the photo's own flame, and four shapes that it takes
  when the air bends it. The joint is the mouth of the lamp.
- `lamp-halo`: the light close round the flame.
- `lamp-glow`: the light on the rock. Its alpha is the photo's own light there.
- `lamp-rock-shade`: a dark sheet for the rock, open where the person stands.
- `lamp-dust-1`, `-2`: small soft specks, computed.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 152, 122, 2736  # the stage in pixels of the photo
U = W / WIDE
MOUTH = (1928, 322)  # where the flame leaves the lamp


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def st(x, y):
    return (x - X0) * U, (y - Y0) * U


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([st(*p) for p in points], fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def one(name, picture, alpha, joint):
    """A figure of one part with its own joint."""
    la = Image.merge("LA", (grey(picture), grey(alpha * 255)))
    box = la.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    la.crop(box).save(d / "parts/body.png", optimize=True)
    pin = [round(joint[0] - box[0]), round(joint[1] - box[1])]
    part = {"name": "body", "file": "parts/body.png", "pin": pin, "at": pin, "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")


def main():
    box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
    raw = np.asarray(Image.open(SRC / "miner.jpg").convert("L").resize((W, H), Image.Resampling.LANCZOS, box=box), float)
    person = np.asarray(Image.open(SRC / "miner-mask.png").convert("L").resize((W, H), Image.Resampling.LANCZOS, box=box), float) / 255
    lo, hi = np.percentile(raw, (0.3, 99.9))
    pic = np.clip((raw - lo) / (hi - lo), 0, 1.02) ** 1.1 * 226 + 7
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]

    # The flame: all that is brighter than the rock round it, above the mouth of the lamp.
    near = shape([(1770, 125), (2030, 125), (2030, 345), (1960, 350), (1930, 338), (1880, 345), (1770, 380)], 5)
    dark = beside(pic, near < 0.02, (30, 90))
    rock = pic[int(st(0, 200)[1]) : int(st(0, 330)[1]), int(st(1650, 0)[0]) : int(st(1740, 0)[0])].mean()
    rng = np.random.default_rng(1910)
    grain = blur(rng.normal(size=(H, W)), 1)
    grain = grain / grain.std() * 3
    wide = np.clip(blur(near, 12) * 2.2, 0, 1)
    wide = np.where(y > st(0, 336)[1], near, np.maximum(wide, near))
    place = pic * (1 - wide) + (dark + grain) * wide
    # The mouth of the lamp: its metal from a little lower, along the pipe.
    pipe = shape([(1884, 350), (1893, 304), (1948, 304), (1938, 350)], 2)
    metal = np.roll(pic, (round(-62 * U), round(17 * U)), (0, 1))
    place = place * (1 - pipe) + metal * pipe
    write("lamp-place", grey(place // 4 * 4), [0, 0])

    fire = np.clip((blur(pic, 0.8) - rock - 44) / (180 - rock), 0, 1) ** 0.85 * near  # only the flame, not the glow in the air round it
    fire = fire * ramp((st(0, 352)[1] - y) / 14)
    mx, my = st(*MOUTH)
    u0, v0, size = int(mx - 330), int(my - 330), 480  # a window round the flame
    small = fire[max(0, v0) : v0 + size, u0 : u0 + size]
    if v0 < 0:
        small = np.vstack([np.zeros((-v0, size)), small])
    gy, gx = np.mgrid[0:size, 0:size]
    high = np.clip((330 - gy) / 190, 0, 1.4)  # 0 at the mouth, 1 at the tip
    for n, (lean, tall, wave, phase) in enumerate(((0, 1, 0, 0), (26, 1.10, 9, 0.6), (-16, 0.93, 11, 2.4), (40, 1.22, 8, 4.0), (8, 1.05, 14, 5.2))):
        sy = 330 + (gy - 330) / tall
        sx = gx - lean * high**1.5 - wave * high * np.sin(high * 4.2 + phase)
        img = Image.fromarray(small.astype(np.float32))
        iy, ix = np.clip(sy, 0, size - 2), np.clip(sx, 0, size - 2)
        a = np.asarray(img, float)
        y1, x1 = iy.astype(int), ix.astype(int)
        fy, fx = iy - y1, ix - x1
        a = (a[y1, x1] * (1 - fx) + a[y1, x1 + 1] * fx) * (1 - fy) + (a[y1 + 1, x1] * (1 - fx) + a[y1 + 1, x1 + 1] * fx) * fy
        one(f"lamp-flame-{n + 1}", np.full(a.shape, 246.0), np.clip(a, 0, 1), (330, 330))

    v, u = np.mgrid[-1:1:200j, -1:1:200j]
    r = np.hypot(u, v)
    one("lamp-halo", np.full(r.shape, 238.0), np.clip(np.exp(-((r / 0.33) ** 2)) * 0.30 + np.exp(-((r / 0.6) ** 2)) * 0.10, 0, 1) * ramp((1 - r) / 0.3), (100, 100))

    # The light on the rock, and its dark. Both leave the person alone.
    # The mask holds the flame too: there the rock stands free, but for the mouth of the lamp.
    flame_there = shape([(1700, 100), (2060, 100), (2060, 345), (1962, 345), (1946, 304), (1893, 304), (1882, 345), (1700, 420)], 2)
    person = person * (1 - flame_there)
    free = 1 - np.asarray(grey(person * 255).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5)), float) / 255
    fx, fy = st(1890, 260)
    away = np.hypot((x - fx) / 1.25, y - fy)
    light = np.clip((blur(place, 2) - 26) / 120, 0, 1) ** 0.9 * (0.45 + 0.55 * np.exp(-((away / 1500) ** 2)))
    half = (W // 2, H // 2)
    glow = grey(light * free * 235).resize(half, Image.Resampling.BOX).point(lambda q: q // 4 * 4)
    write("lamp-glow", Image.merge("LA", (Image.new("L", half, 244), glow)), [0, 0])
    shade = grey(free * 255).resize(half, Image.Resampling.BOX)
    write("lamp-rock-shade", Image.merge("LA", (Image.new("L", half, 4), shade)), [0, 0])

    for n in range(2):
        sheet = np.zeros((900, 1200))
        for _ in range(26):
            a, b = rng.uniform(20, 1180), rng.uniform(20, 880)
            q = rng.uniform(1.3, 2.7)
            gy, gx = np.mgrid[-9:10, -9:10]
            i, j = int(b), int(a)
            spot = np.exp(-((np.hypot(gx, gy) / q) ** 2)) * rng.uniform(0.25, 0.7)
            sheet[i - 9 : i + 10, j - 9 : j + 10] = np.maximum(sheet[i - 9 : i + 10, j - 9 : j + 10], spot)
        write(f"lamp-dust-{n + 1}", Image.merge("LA", (Image.new("L", (1200, 900), 225), grey(sheet * 255))), [0, 0])
    print("wrote the place, five flames, the halo, the light, the shade and the dust; mouth at", round(mx), round(my), "rock", round(rock))


if __name__ == "__main__":
    main()
