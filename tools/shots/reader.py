"""A fly on the page of a reader, for scenes/quiet-reader (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/reader.py

It reads two files in ~/.cache/bentfables/sources/walk: `reader.jpg` ("Untitled
(Portrait of a Man Reading with Smoking Coat and Pipe)", 1865, Art Institute of
Chicago 249955, public domain) and `fly328.jpg` (iNaturalist photo 127600411,
CC BY). The person is not cut and not changed. It writes:

- `reader-place`: the photo. The gold frame in the corners gives way to the soft
  tone of the wall beside it. The picture goes on below the stage.
- `page-fly-body`, `page-fly-leg-1` to `-6`: the fly from above, on white, so the
  dark of the photo is the alpha. Each leg lies along the x axis from its hip, so
  that a scene can put its foot on one spot of the page: turn it, then stretch it.
- `page-fly-air`: the fly in the air, drawn out along its way, for one picture or two.
- `page-fly-shade`: a small soft shade in the shape of the fly.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
X0, Y0, WIDE, TALL, U = 392, 705, 1440, 1290, 2  # the place in pixels of the photo; U: stage pixels for each
OVAL = (1117, 1530, 735, 1000)  # the opening of the frame, a little inside its edge

K = 0.11  # pixels of the fly's figure for each pixel of its photo
AXIS = 8.0  # how far the fly's body is turned in its photo, in degrees
MID = (1000, 685)  # the middle of its chest: the joint of the body
# Each leg: a line round it in the photo, its hip, its foot. Front, middle, hind; first the fly's left side.
LEGS = [
    ([(1195, 640), (1240, 575), (1480, 575), (1640, 515), (1690, 560), (1650, 590), (1480, 625), (1290, 625)], (1226, 622), (1650, 555)),
    ([(985, 535), (1000, 440), (1130, 435), (1200, 355), (1270, 385), (1160, 490), (1070, 490), (1052, 535)], (1030, 520), (1236, 382)),
    ([(846, 453), (795, 426), (740, 408), (690, 385), (620, 250), (645, 215), (690, 250), (720, 320), (800, 385), (858, 446)], (840, 452), (648, 246)),
    ([(1295, 822), (1330, 800), (1480, 815), (1610, 855), (1670, 850), (1665, 910), (1590, 890), (1480, 850), (1330, 855)], (1312, 822), (1642, 880)),
    ([(935, 862), (985, 855), (1040, 950), (1025, 1080), (1050, 1110), (1010, 1140), (970, 1110), (985, 960), (930, 900)], (963, 866), (1010, 1115)),
    ([(865, 880), (905, 880), (860, 930), (800, 950), (740, 1070), (735, 1115), (675, 1085), (720, 1050), (780, 920)], (884, 881), (710, 1082)),
]
# The body is not clear like the wings: this part of it hides the page.
CORE = [(612, 632), (640, 600), (720, 560), (900, 545), (1040, 565), (1150, 590), (1215, 625), (1260, 605), (1330, 612), (1352, 680),
        (1375, 710), (1360, 770), (1320, 810), (1290, 850), (1230, 845), (1205, 805), (1080, 815), (960, 820), (880, 780), (760, 745), (640, 680)]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def region(size, points, soft):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def place():
    raw = np.asarray(Image.open(SRC / "reader.jpg").convert("L"), float)[Y0 : Y0 + TALL, X0 : X0 + WIDE]
    y, x = np.arange(TALL)[:, None] + Y0, np.arange(WIDE)[None, :] + X0
    cx, cy, rx, ry = OVAL
    far = np.hypot((x - cx) / rx, (y - cy) / ry)
    frame = far > 1
    # Only the wall beside the frame gives its tone, not the paper or the coat.
    wall = (~frame) & (far > 0.8) & (raw < np.percentile(raw, 72))
    tone = beside(raw, wall, (20, 60, 160))
    fine = raw - blur(raw, 2)
    grain = np.random.default_rng(1865).permutation(fine[60:160, 60 + 250 : 460].ravel())
    rng = np.random.default_rng(249955)
    tone = tone + blur(rng.choice(grain, size=raw.shape), 0.6) * 1.6
    w = np.clip((far - 0.985) / 0.02, 0, 1)
    pic = raw * (1 - w) + tone * w
    lo, hi = np.percentile(raw[~frame], (0.5, 99.7))
    pic = np.clip((pic - lo) / (hi - lo), 0, 1.03) ** 0.95 * 212 + 9
    pic = pic * (1 - 0.35 * np.clip((far - 0.8) / 0.5, 0, 1))  # the corners go a little darker, as in an old plate
    big = grey(pic).resize((WIDE * U, TALL * U), Image.Resampling.BICUBIC)
    write("reader-place", grey(np.asarray(big, float) // 3 * 3), [0, 0])


def turned(img, middle, angle, size, joint):
    """The photo turned round `middle`, made small, with `middle` at `joint`."""
    c, s = math.cos(math.radians(angle)) / K, math.sin(math.radians(angle)) / K
    q = 4  # four samples each way, so that thin veins stay calm
    c, s = c / q, s / q
    m = (c, -s, middle[0] - c * joint[0] * q + s * joint[1] * q, s, c, middle[1] - s * joint[0] * q - c * joint[1] * q)
    big = img.transform((size[0] * q, size[1] * q), Image.Transform.AFFINE, m, Image.Resampling.BILINEAR)
    return np.asarray(big.resize(size, Image.Resampling.BOX), float)


def fly():
    raw = Image.open(SRC / "fly328.jpg").convert("L")
    v = np.asarray(raw, float)
    # The legs are thin: a little wider than in the photo, so that they do not break up at this size.
    dark = np.clip((214 - v) / (214 - 60), 0, 1)
    legs = [region(raw.size, p, 2) for p, _, _ in LEGS]
    body = dark * np.prod([1 - m for m in legs], axis=0)
    near = region(raw.size, [(380, 380), (640, 370), (1060, 490), (1420, 590), (1440, 860), (1260, 880), (1000, 880), (800, 910), (380, 900)], 4)
    wings = np.clip(near * 1.0 - 0.0, 0, 1)
    body = np.maximum(body * wings, region(raw.size, CORE, 5))
    ink = 34 + 104 * np.clip((v - 25) / 215, 0, 1) ** 1.15  # the greys of the plate: soft blacks, no white

    def save(name, alpha, middle, angle, size, joint, soft=1.1):
        a = turned(grey(alpha * 255), middle, angle, size, joint)
        g = turned(grey(ink * alpha + 50 * (1 - alpha)), middle, angle, size, joint)
        a, g = grey(a).filter(ImageFilter.GaussianBlur(soft)), grey(g).filter(ImageFilter.GaussianBlur(soft))
        write(name, Image.merge("LA", (g, a)), list(joint))
        return a

    a = save("page-fly-body", np.clip(body, 0, 1) * 0.95, MID, AXIS, (132, 70), (75, 35))
    pad = np.pad(np.asarray(a, float), 10)
    write("page-fly-shade", Image.merge("LA", (Image.new("L", pad.shape[::-1], 18), grey(blur(pad, 3) * 0.62))), [85, 45])
    wide = np.pad(np.asarray(a, float), ((10, 10), (80, 80)))
    streak = np.mean([np.roll(wide, d, 1) for d in range(-55, 56)], axis=0)
    write("page-fly-air", Image.merge("LA", (Image.new("L", wide.shape[::-1], 34), grey(blur(streak, 2)))), [155, 45])
    turn = math.radians(-AXIS)
    for i, ((_, hip, foot), m) in enumerate(zip(LEGS, legs), 1):
        dx, dy = foot[0] - hip[0], foot[1] - hip[1]
        long = math.hypot(dx, dy)
        save(f"page-fly-leg-{i}", np.clip(blur(dark * m, 4) * 2.1, 0, 1), hip, math.degrees(math.atan2(dy, dx)), (round(long * K) + 12, 28), (6, 14), 0.85)
        put = [(p[0] - MID[0], p[1] - MID[1]) for p in (hip, foot)]
        put = [(round(K * (px * math.cos(turn) - py * math.sin(turn)), 1), round(K * (px * math.sin(turn) + py * math.cos(turn)), 1)) for px, py in put]
        print(i, "hip and foot from the joint of the body:", *put)


if __name__ == "__main__":
    place()
    fly()
