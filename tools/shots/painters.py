"""The yard, what the wind moves, and the light for scenes/quiet-painters (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/painters.py

It reads `painters.png` in ~/.cache/bentfables/sources ("Courtyard with
Painters", Cleveland Museum of Art 1998.176, CC0, the full file of 5000 x 3695
px in grey). The people stay in the photo as they are. It writes, all with the
pin of [0, 0] of the yard:

- `yard-place`: the whole photo, 2880 x 2160.
- `yard-move-NAME`: pieces of the same photo with a soft edge, to move a
  little over it: umbrellas, washing, awning, vines, plants, hat flowers.
- `yard-sun-1` to `-3`: the light places as white sheets, from left to right.
- `pipe-smoke`: the smoke of `steam-wisp-1`, thin and grey, for a light wall.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
W, H = 2880, 2160
CROP = (36, 0, 4963, 3695)
U = 2880 / 4927 * 5000 / 1400  # the outlines are in the photo at a width of 1400
# name: (outline, softness)
MOVE = {
    "umbrella-left": ([(702, 650), (704, 636), (722, 618), (748, 611), (775, 614), (800, 628), (790, 648), (770, 647), (740, 645)], 1.5),
    "umbrella-right": ([(776, 672), (784, 640), (806, 622), (832, 614), (862, 620), (888, 638), (904, 660), (880, 664), (850, 662), (820, 667)], 1.5),
    "washing-1": ([(655, 700), (690, 690), (705, 712), (700, 740), (680, 765), (650, 762), (645, 730)], 5),
    "washing-2": ([(690, 735), (730, 718), (756, 735), (752, 768), (720, 782), (695, 765)], 5),
    "awning": ([(960, -20), (1190, -20), (1160, 120), (1150, 205), (1060, 250), (988, 285), (975, 150)], 2.5),
    "vine-roof": ([(890, 215), (985, 200), (985, 248), (895, 246)], 5),
    "vine-top": ([(1050, 235), (1142, 200), (1145, 330), (1060, 345)], 8),
    "vine-middle": ([(1046, 335), (1140, 320), (1140, 455), (1100, 470), (1046, 470)], 8),
    "vine-low": ([(1046, 470), (1100, 465), (1105, 590), (1070, 600), (1046, 560)], 8),
    "plant-1": ([(1108, 598), (1160, 585), (1235, 605), (1232, 690), (1128, 690)], 8),
    "plant-2": ([(1126, 690), (1232, 690), (1225, 760), (1130, 755)], 8),
    "plant-3": ([(1090, 780), (1140, 745), (1200, 765), (1200, 850), (1100, 870)], 8),
    "plant-4": ([(1240, 700), (1300, 645), (1360, 650), (1355, 780), (1245, 790)], 8),
    "hat-flowers": ([(394, 724), (402, 714), (414, 712), (426, 718), (429, 728), (412, 730), (398, 731)], 2),
}


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([((x - CROP[0] / 3.5714) * U, y * U) for x, y in points], fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def layer(name, picture, alpha):
    la = Image.merge("LA", (grey(picture // 2 * 2), grey(alpha * 255)))
    box = la.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    write(name, la.crop(box), [-box[0], -box[1]])


def main():
    img = Image.open(SRC / "painters.png").convert("L").crop(CROP).resize((W, H), Image.Resampling.LANCZOS)
    raw = np.asarray(img, float)
    lo, hi = np.percentile(raw, (0.3, 99.5))
    photo = np.clip((raw - lo) * 224 / (hi - lo) + 9, 0, 246)
    # A hair and the dust on the old plate, only in the sky.
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    calm = np.asarray(img.filter(ImageFilter.MedianFilter(31)), float)
    calm = blur(np.clip((calm - lo) * 224 / (hi - lo) + 9, 0, 246), 4)
    sky = ramp((calm - 190) / 15) * (y < 285 * U) * (x > 480 * U) * (x < 960 * U) * (1 - shape(MOVE["vine-roof"][0], 8))
    sky = sky * (1 - shape([(768, 175), (875, 175), (875, 300), (768, 300)], 8))
    sky = sky * ramp((blur((blur(raw, 25) > 175).astype(float), 25) - 0.9) / 0.08)
    photo = photo * (1 - sky) + calm * sky
    # Two white scratches on the dark window at the right.
    mark = shape([(1290, 98), (1362, 98), (1362, 160), (1290, 160)], 5)
    dark = beside(photo, (photo < 70) & (blur(raw, 5) < 95), (12, 40, 90, 200))
    white = np.clip(blur((photo > dark + 34).astype(float), 3) * 2.5, 0, 1) * mark
    photo = photo * (1 - white) + dark * white
    write("yard-place", grey(photo).point(lambda v: v // 3 * 3), [0, 0])
    for name, (points, soft) in MOVE.items():
        layer(f"yard-move-{name}", photo, shape(points, soft))

    light = ramp((blur(photo, 2) - 105) / 130) * (0.4 + 0.6 * ramp((y - 250 * U) / 300))
    cuts = [ramp((x - m) / 800) for m in (650, 1450)]
    for i, k in enumerate((1 - cuts[0], cuts[0] * (1 - cuts[1]), cuts[1])):
        half = grey(light * k * 0.36 * 255).resize((W // 2, H // 2)).point(lambda v: v // 4 * 4)
        box = half.getbbox()
        write(f"yard-sun-{i + 1}", Image.merge("LA", (Image.new("L", half.size, 255), half)).crop(box), [-box[0], -box[1]])

    # Darker than the lit wall behind it, as thin smoke is: a soft grey, a little wider than the steam.
    wisp = Image.open(ROOT / "assets/steam-wisp-1/parts/body.png").convert("LA")
    alpha = np.asarray(wisp.getchannel("A"), float)
    alpha = blur(alpha, 2) / max(blur(alpha, 2).max(), 1)
    write("pipe-smoke", Image.merge("LA", (Image.new("L", wisp.size, 52), grey(alpha**0.75 * 235))), [260, 985])
    print("wrote yard-place and its pieces", round(U, 4))


if __name__ == "__main__":
    main()
