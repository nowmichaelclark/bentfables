"""The light of scenes/quiet-school (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/school.py

`school-dark` is the early morning over `bg-schoolroom`, but not on the
windows. `school-sun` (the desks at the left), `school-door-thin` and
`school-door` (a door that opens behind us) are pieces of the same photo,
lighter, with a soft edge. `school-child` is the outline of `curtsy-girl`,
soft and dark: the shadow of a child who stands in that door. It always
writes the same files.
"""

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

    who = Image.open(ROOT / "assets/curtsy-girl/mask.png").convert("L")
    who = who.resize((round(who.width * 1000 / who.height), 1000))
    page = Image.new("L", (who.width + 160, 1160), 0)
    page.paste(who, (80, 80))
    # The head is far from the door that makes the shadow, so it is softer.
    near, far = (np.asarray(page.filter(ImageFilter.GaussianBlur(b)), float) / 255 for b in (7, 17))
    t = np.linspace(1, 0, 1160)[:, None]
    write("school-child", sheet((far * t + near * (1 - t)) * 0.82, 7), [page.width // 2, 1080])


if __name__ == "__main__":
    main()
    print("wrote school-dark, school-sun, school-door, school-door-thin, school-child")
