"""A leaf falls before a white dog, for scenes/quiet-white-dog (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/white_dog.py

It reads, in ~/.cache/bentfables/sources/walk, `bulldog.jpg` (Raja Deen Dayal,
1887, Cleveland Museum of Art 2016.266.12, CC0, 3400 px wide). The
person is not cut and not changed. It writes:

- `white-dog-place`: the photo without one leaf of the bush and one ear of the
  dog. The dark of the bush beside them stands there.
- `white-dog-breath-01` to `-13`: the dog's chest, each time a little wider.
- `white-dog-ear`: the ear. Its joint is on the fold.
- `white-dog-leaf-held`, `white-dog-leaf`: the leaf in the shade of the bush, as in the
  photo, and in the sun. The joint is its middle.
- `white-dog-shade`: a soft shade for the leaf on the ground.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 230, 150, 2760  # the stage in pixels of the photo
U = W / WIDE
LEAF = [(757, 588), (741, 618), (731, 652), (727, 688), (733, 718), (748, 742), (755, 768), (762, 744), (778, 728), (796, 700), (806, 672), (808, 640),
        (798, 612), (780, 594)]
EAR = [(1064, 1329), (1100, 1316), (1140, 1300), (1190, 1303), (1200, 1307), (1186, 1316), (1168, 1338), (1148, 1368), (1132, 1388), (1108, 1398), (1093, 1409),
       (1085, 1402), (1075, 1365)]
CHEEK = [(1190, 1306), (1240, 1300), (1300, 1440), (1140, 1440), (1141, 1412), (1130, 1396), (1146, 1370), (1168, 1338)]  # the head behind the fold of the ear


def main():
    raw = np.asarray(Image.open(SRC / "bulldog.jpg").convert("L"), float)
    h, w = raw.shape
    size = (w, h)
    x, y = np.arange(w)[None, :], np.arange(h)[:, None]
    lo, hi = np.percentile(raw[Y0 : Y0 + 2070, X0 : X0 + WIDE], (0.3, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) * 222 + 9

    def stage(a):
        box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    def cut(name, alpha, joint, pic):
        one(name, tone(stage(pic)) // 2 * 2, np.clip(stage(alpha), 0, 1), ((joint[0] - X0) * U, (joint[1] - Y0) * U))

    leaf, ear, cheek = shape(LEAF, 1.2, size), shape(EAR, 1.2, size), shape(CHEEK, 1, size)
    room = raw.copy()
    for piece, box in ((leaf, (640, 520, 900, 840)), (ear, (980, 1220, 1260, 1480))):
        a, b, c, d = box
        part = raw[b:d, a:c]
        m = np.clip(blur(piece[b:d, a:c], 3) * 2.2, 0, 1)
        dark = (m < 0.02) & (part < 95)
        grain = raw[1000 : 1000 + d - b, 700 : 700 + c - a]  # the grain of the dark bush
        fill = beside(part, dark, (8, 20, 50)) + (grain - blur(grain, 4)).clip(-14, 14)
        m = m * (1 - cheek[b:d, a:c])
        room[b:d, a:c] = part * (1 - m) + fill * m
    write("white-dog-place", grey(tone(stage(room)) // 3 * 3), [0, 0])

    fold = np.clip(((x - 1132) * 0.77 + (y - 1388) * 0.64) / 1, -60, 60)  # soft towards the fold, where it grows out of the head
    cut("white-dog-ear", ear * ramp((22 - fold) / 26), (1166, 1340), raw)
    a, b, c, d = 690, 550, 850, 800
    # The leaf hangs in the shade of the bush. When it falls it comes into the sun.
    lit = raw.copy()
    part = raw[b:d, a:c]
    lit[b:d, a:c] = 78 + (blur(part, 0.8) - np.percentile(part[leaf[b:d, a:c] > 0.9], 5)).clip(0) * 1.5
    cut("white-dog-leaf", leaf, (767, 678), lit)
    cut("white-dog-leaf-held", leaf, (767, 678), raw)
    yy, xx = np.arange(120)[:, None] - 59.5, np.arange(260)[None, :] - 129.5
    one("white-dog-shade", np.full((120, 260), 22.0), 0.6 * np.exp(-(((xx / 88) ** 2 + (yy / 28) ** 2) ** 1.3)), (130, 60))

    # The breath: the photo itself, bent a little more each time. The shoulder goes out to the left and the
    # chest rises. The collar, the chain and the paws stay where they are.
    a, b, c, d = 900, 1560, 1420, 1980
    gx, gy = np.arange(a, c)[None, :] * np.ones((d - b, 1)), np.arange(b, d)[:, None] * np.ones((1, c - a))
    tall = ramp((gy - 1600) / 120) * ramp((1950 - gy) / 210)
    out = np.where(gx < 1000, ramp((gx - 915) / 85), ramp((1290 - gx) / 290))
    rise = ramp((gx - 1010) / 130) * ramp((1390 - gx) / 130) * ramp((gy - 1655) / 90) * ramp((1900 - gy) / 160)
    soft = ramp((gx - a) / 14) * ramp((c - gx) / 14) * ramp((gy - b) / 14) * ramp((d - gy) / 14)
    for k in range(1, 14):
        pic, alpha = raw.copy(), np.zeros((h, w))
        pic[b:d, a:c] = take(raw, gx + k * out * tall, gy + 0.45 * k * rise)
        alpha[b:d, a:c] = soft
        cut(f"white-dog-breath-{k:02d}", alpha, (a, b), pic)


if __name__ == "__main__":
    main()
