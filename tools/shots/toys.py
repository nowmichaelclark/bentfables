"""A child's corner of a room, and its evening, for scenes/quiet-toys (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/toys.py

It reads `room-1856.jpg` in ~/.cache/bentfables/sources ("Interior", about
1856, Art Institute of Chicago 11274, CC0, 3000 x 2354 px). It writes, with
the pin of [0, 0] of the room:

- `toys-room`: the photo without its case, 2880 x 2160. The scratches and the
  stains of the old glass are taken out of the bare wall, with the tone of the
  wall beside them.
- `toys-lamplight`: the same photo, lighter, only near the lamp: a round sheet
  that gets darker to its edge.
- `toys-night`: a dark sheet for the whole view.
- `toys-shade`: a dark sheet with a hole like the sun through a window.
- `toys-leaves`: the shade of small willow leaves, from `willow-twig`.
- `toys-moth` (body and two wings): the shadow of a moth on a wall, from the
  outline of `moth`.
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
# The outlines are in a view of the plate, 1500 wide: x 45 to 1435 is the stage.
X0, Y0, U = 45, 35, 2880 / 1390
PX = 3000 / 495 * 405 / 1500  # pixels of the file for each pixel of that view
LEFT, TOP = 45 * 3000 / 495, 40 * 3000 / 495
WALL = [[(478, 35), (1160, 35), (1330, 120), (1352, 330), (1352, 604), (1266, 604), (1266, 350), (1040, 344), (1034, 566), (1000, 580),
         (1000, 612), (962, 616), (944, 712), (974, 716), (974, 818), (790, 818), (786, 852), (736, 838), (694, 842), (664, 806), (640, 822),
         (634, 612), (604, 604), (584, 552), (470, 552), (452, 500), (452, 400), (520, 366), (562, 300), (562, 160), (478, 82)],
        [(200, 360), (420, 360), (418, 490), (400, 506), (290, 508), (280, 580), (200, 570)],
        [(1160, 35), (1435, 35), (1435, 560), (1352, 600), (1330, 120)]]
LAMP = (434, 486)


def at(points):
    return [((x - X0) * U, (y - Y0) * U) for x, y in points]


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(at(points), fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def main():
    img = Image.open(SRC / "room-1856.jpg").convert("L")
    box = (LEFT + X0 * PX, TOP + Y0 * PX, LEFT + (X0 + 1390) * PX, TOP + (Y0 + 1042.5) * PX)
    img = img.resize((W, H), Image.Resampling.LANCZOS, box=box)
    raw = np.asarray(img, float)
    lo, hi = np.percentile(raw, (0.5, 99.6))
    raw = np.clip((raw - lo) / (hi - lo), 0, 1.1) ** 0.8 * 205 + 10
    tone = grey(raw)
    # White dust: small points that are much lighter than all around them.
    calm = np.asarray(tone.filter(ImageFilter.MedianFilter(15)), float)
    dust = blur(np.asarray(grey((raw - calm > 20) * 255.0).filter(ImageFilter.MaxFilter(5)), float) / 255, 1)
    keep = np.maximum(shape([(610, 800), (1030, 800), (1030, 960), (610, 960)], 6), shape([(400, 410), (610, 410), (610, 620), (400, 620)], 6))
    keep = np.maximum(keep, shape([(340, 90), (560, 90), (560, 360), (340, 360)], 6))
    dust = dust * (1 - keep)
    photo = raw * (1 - dust) + calm * dust

    # The bare wall: only its soft tone, and a little of its own grain.
    page = Image.new("L", (W, H), 0)
    for p in WALL:
        ImageDraw.Draw(page).polygon(at(p), fill=255)
    wall = np.asarray(page.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)), float) / 255
    inner = np.asarray(page.filter(ImageFilter.MinFilter(15)), float) > 0
    near = np.asarray(tone.filter(ImageFilter.MedianFilter(41)), float)
    good = inner & (np.abs(blur(raw, 1) - near) < 7) & (near > 60)
    dots = shape([(620, 460), (830, 460), (830, 780), (620, 780)], 10) > 0.3
    ghost = shape([(1140, 150), (1360, 150), (1360, 400), (1140, 400)], 10) > 0.3
    corner = shape([(1130, 35), (1435, 35), (1435, 260), (1300, 190)], 10) > 0.3
    soft = beside(raw, good & ~dots & ~ghost & ~corner, (22, 60, 160, 420, 700))
    soft = blur(soft, 14)
    grain = (raw - blur(raw, 4))[int(200 * U):int(200 * U) + 260, int(640 * U):int(640 * U) + 400]
    soft += np.tile(np.clip(grain, -6, 6), (9, 8))[:H, :W] * 0.8
    photo = photo * (1 - wall) + soft * wall
    # The hole at the lower right: the carpet from farther left.
    hole = shape([(1322, 975), (1435, 965), (1435, 1078), (1322, 1078)], 14)
    photo = photo * (1 - hole) + np.roll(photo, round(420 * U), 1) * hole
    write("toys-room", grey(photo).point(lambda v: v // 2 * 2), [0, 0])

    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    (lx, ly), = at([LAMP])
    r = np.hypot(x - lx, (y - ly) * 1.05)
    fall = 1 / (1 + (r / 640) ** 1.9) * ramp((2050 - r) / 1100)
    lit = 255 * (np.clip(photo, 0, 235) / 235) ** 0.82
    la = Image.merge("LA", (grey(lit // 3 * 3), grey(fall * 255)))
    write("toys-lamplight", la, [0, 0])
    write("toys-night", Image.new("LA", (40, 30), (6, 255)), [20, 15])

    # The shade of a room with one window: the hole in it is the sun. A quarter of the size.
    page = Image.new("L", (1800, 1350), 255)
    d = ImageDraw.Draw(page)
    for i in range(3):
        for j in range(2):
            x0, y0 = 770 + i * 84 + j * 26, 600 + j * 92 - i * 10
            d.polygon([(x0, y0), (x0 + 74, y0 - 9), (x0 + 97, y0 + 73), (x0 + 23, y0 + 82)], fill=0)
    page = page.filter(ImageFilter.GaussianBlur(3.5))
    write("toys-shade", Image.merge("LA", (Image.new("L", page.size, 8), page)), [915, 690])

    # Leaf shade: small willow leaves, out of focus, in a loose spray.
    twig = Image.open(ROOT / "assets/willow-twig/mask.png").convert("L")
    rng, page = np.random.default_rng(7), Image.new("L", (900, 900), 0)
    for x0, y0, size, turn in ((470, 230, 420, 60), (520, 520, 460, 95), (300, 420, 330, 120), (610, 730, 380, 130), (690, 330, 360, 80)):
        t = twig.resize((size, round(size * twig.height / twig.width))).rotate(turn, expand=True)
        spot = Image.new("L", page.size, 0)
        spot.paste(t, (round(x0 - t.width / 2), round(y0 - t.height / 2)))
        soft_twig = spot.filter(ImageFilter.GaussianBlur(float(rng.uniform(13, 18))))
        page = Image.fromarray(np.maximum(np.asarray(page), np.asarray(soft_twig)))
    write("toys-leaves", Image.merge("LA", (Image.new("L", page.size, 8), page.point(lambda v: v * 9 // 10))), [450, 450])

    # The moth is only its shadow, large and soft: the outline of `moth`, in three parts.
    mask = Image.open(ROOT / "assets/moth/mask.png").convert("L")
    mask = mask.resize((440, round(440 * mask.height / mask.width)), Image.Resampling.LANCZOS)
    pad = Image.new("L", (640, mask.height + 200), 0)
    pad.paste(mask, (100, 100))
    a = np.asarray(pad.filter(ImageFilter.GaussianBlur(27)), float)
    x = np.arange(640)[None, :]
    mid, folder = 318, ROOT / "assets/toys-moth"
    (folder / "parts").mkdir(parents=True, exist_ok=True)
    left, right = ramp((mid - 14 - x) / 50 + 0.5), ramp((x - mid - 14) / 50 + 0.5)
    parts = []
    for z, (name, k, joint) in enumerate((("wing_left", left, mid - 16), ("wing_right", right, mid + 16), ("body", 1 - left - right, mid))):
        la = Image.merge("LA", (Image.new("L", pad.size, 6), grey(a * k)))
        box = la.getchannel("A").getbbox()
        la.crop(box).save(folder / f"parts/{name}.png", optimize=True)
        parts.append({"name": name, "file": f"parts/{name}.png", "pin": [joint - box[0], 170 - box[1]], "at": [joint, 170], "z": z + 1})
    (folder / "toys-moth.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "toys-moth", "parts": parts}, indent=2) + "\n")
    print("lamp", round(lx), round(ly))


if __name__ == "__main__":
    main()
