"""The light of scenes/quiet-school (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/school.py

`school-dark` is the early morning over `bg-schoolroom`, but not on the
windows. `school-sun` (the desks at the left), `school-door-thin` and
`school-door` (a door that opens behind us) are pieces of the same photo,
lighter, with a soft edge. `school-child` is the outline of `slicker-child`
with `basket` in the hand, soft and dark: the long shadow of a child who stands
in that door. Its head is a part of its own. It always writes the same files.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cabin import sheet  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

PHOTO = Image.open(ROOT / "assets/bg-schoolroom/parts/bg.png").convert("L")
W, H = PHOTO.size
# The tops of the desks at the left, from the front to the back.
TOPS = [[(0, 1512), (490, 1508), (345, 1684), (0, 1690)], [(150, 1392), (712, 1402), (598, 1512), (0, 1496)],
        [(412, 1318), (872, 1332), (806, 1402), (300, 1388)], [(578, 1270), (968, 1282), (930, 1326), (530, 1314)]]
AISLE = [(1330, 2200), (2010, 2200), (1760, 1440), (1690, 1130), (1470, 1130), (1480, 1440)]
THIN = [(1560, 2200), (1720, 2200), (1640, 1440), (1600, 1130), (1560, 1130), (1575, 1440)]


def lit(name, shapes, blur, gain, strength, fall):
    page = Image.new("L", (W, H), 0)
    for points in shapes:
        ImageDraw.Draw(page).polygon(points, fill=255)
    a = np.asarray(page.filter(ImageFilter.GaussianBlur(blur)), float) / 255 * fall * strength
    ys, xs = np.nonzero(a > 0.004)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    v = np.asarray(PHOTO.crop(box), float)
    bright = Image.fromarray(np.clip(255 * (1 - np.exp(-v * gain / 255)) + 12, 0, 255).astype(np.uint8))
    write(name, sheet(a[box[1]:box[3], box[0]:box[2]], bright), [-box[0], -box[1]])


def main():
    x, y = np.meshgrid(np.arange(720) * 4 + 2, np.arange(540) * 4 + 2)

    def pane(x0, y0, x1, y1, soft=36):
        return ramp((x - x0) / soft) * ramp((x1 - x) / soft) * ramp((y - y0) / soft) * ramp((y1 - y) / soft)

    windows = np.clip(pane(-60, 390, 180, 1270) + pane(380, 540, 588, 1175) + pane(2450, 530, 2660, 700), 0, 1)
    # The windows are at the left, so that side of the room is lighter.
    left = 0.20 * np.exp(-x / 900) * ramp((y - 200) / 700)
    # A little light on the clock and on the stove, or nobody sees them.
    clock = 0.42 * np.exp(-(((x - 1774) / 130) ** 2 + ((y - 750) / 130) ** 2))
    stove = 0.16 * np.exp(-(((x - 930) / 150) ** 2 + ((y - 1090) / 150) ** 2))
    light = 0.12 + 0.52 * windows + left + clock + stove
    write("school-dark", sheet(1 - np.clip(light, 0, 0.8), 5), [360, 270])

    gx, gy = np.meshgrid(np.arange(W), np.arange(H))
    # Bands of light, as the bars of the windows make them.
    band = 0.35 + 0.65 * ramp((np.sin((gx + 0.55 * gy) / 74) + 0.75) / 0.6)
    lit("school-sun", TOPS, 7, 3.2, 0.95, band)
    away = ramp((gy - 1080) / 420) * (0.75 + 0.25 * ramp((gy - 1300) / 700))
    lit("school-door", [AISLE], 22, 4.2, 0.9, away)
    lit("school-door-thin", [THIN], 14, 4.0, 0.85, away)

    child()


def outline(name, height):
    m = Image.open(ROOT / f"assets/{name}/mask.png").convert("L")
    m = m.crop(m.getbbox())
    return m.resize((round(m.width * height / m.height), height))


def child():
    """The outline lies on the floor: far things are small and soft."""
    body, basket = outline("slicker-child", 1000), outline("basket", 215)
    flat = Image.new("L", (760, 1000), 0)
    left = 380 - body.width // 2
    flat.paste(body, (left, 0))
    hand = (left + round(body.width * 0.93), 588)
    flat.paste(255, (hand[0] - basket.width // 2, hand[1]), basket)
    head = Image.new("L", flat.size, 0)
    ImageDraw.Draw(head).ellipse((left + 110, -40, left + 370, 212), fill=255)
    neck = 196
    src = np.asarray(flat, float)
    parts = {"head": np.minimum(src, np.asarray(head, float)), "body": np.where(np.arange(1000)[:, None] < neck - 14, 0, src)}
    w, h = 700, 790
    t = (np.arange(h) + 0.5) / h  # 0 is the head, far away; 1 is the feet
    wide = 0.80 + 0.20 * t
    row = 1000 * (t / wide) / (1 / 1.0)  # the far part of the floor looks short
    x = np.arange(w) - w / 2
    rig, folder = [], ROOT / "assets/school-child"
    pin = [w // 2 - 6, int(np.searchsorted(row, neck)) + 60]
    for z, name in ((4, "body"), (5, "head")):
        i = np.clip(row, 0, 999).astype(int)[:, None]
        j = np.clip(380 + x[None, :] / (0.60 * wide[:, None]), 0, 759).astype(int)
        page = Image.new("L", (w + 120, h + 120), 0)
        page.paste(Image.fromarray(parts[name][i, j].astype(np.uint8)), (60, 60))
        near, far = (np.asarray(page.filter(ImageFilter.GaussianBlur(q)), float) / 255 for q in (4, 10))
        k = np.linspace(1, 0, h + 120)[:, None]
        (folder / "parts").mkdir(parents=True, exist_ok=True)
        sheet(far * k + near * (1 - k), 7).save(folder / f"parts/{name}.png", optimize=True)
        at = [pin[0] + 60, pin[1]] if name == "head" else [w // 2 + 60, h + 60]
        rig.append({"name": name, "file": f"parts/{name}.png", "pin": at, "at": at, "z": z})
    rig[1]["parent"] = "body"
    data = {"format": "bentfables-rig 1", "name": "school-child", "parts": rig}
    (folder / "school-child.rig.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
    print("wrote school-dark, school-sun, school-door, school-door-thin, school-child")
