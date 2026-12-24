"""One doe at the edge of her woods, from seven photos of one minute (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/doe.py line   # first: lay the photos over each other
    ~/.cache/bentfables/venv/bin/python tools/shots/doe.py        # then, with the masks: the figures

It reads 1.jpg to 6.jpg in ~/.cache/bentfables/sources/doe (iNaturalist
observation 156132878, CC BY). `line` fits a shift, a turn and a size for each
photo to photo 6, from many small blocks, and writes line-1.png to line-6.png
at the size of the stage. The masks mask-N.png come from `bent cut mask`, each
of the box BOX of line-N.png. The figures all have the pin of [0, 0] of the
place: with `at` [0, 0] and scale 1 each one stands where she stood.

- `doe-woods`: the place without her. No made-up pixels but one small patch:
  photo 5 shows what she hides in photo 6.
- `doe-body`: body (and the tail as its own part), without the neck.
- `doe-head-look`, `doe-head-look-2`, `doe-head-side`, `doe-head-away`: head
  and neck in four positions. Show one at a time. `-look` and `-away` have
  the ears as parts.
- `doe-lids`: both eyes shut, to lie over `doe-head-look` for a moment.
- `doe-leaps`, `doe-gone`: she jumps away with her tail up, then the last of
  her between the trees.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/doe").expanduser()
FIRST = {1: (-120, 24), 2: (-67, 7), 3: (-24, -6), 4: (-10, -8), 5: (-49, 318), 6: (0, 0)}
K = 2880 / 2048


def shift(a, b):
    """How far b must move (down, right) to lie on a, to a part of a pixel."""
    w = np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1])[None]
    x = np.fft.rfft2((a - a.mean()) * w) * np.fft.rfft2((b - b.mean()) * w).conj()
    r = np.fft.irfft2(x / np.maximum(np.abs(x), 1e-6), a.shape)
    i, j = np.unravel_index(r.argmax(), r.shape)

    def part(lo, mid, hi):
        d = lo - 2 * mid + hi
        return 0.0 if abs(d) < 1e-9 else float(np.clip(0.5 * (lo - hi) / d, -0.5, 0.5))

    n, m = r.shape
    di = i + part(r[i - 1, j], r[i, j], r[(i + 1) % n, j])
    dj = j + part(r[i, j - 1], r[i, j], r[i, (j + 1) % m])
    return di - n * (di > n / 2), dj - m * (dj > m / 2), r.max()


def line():
    photos = {i: Image.open(SRC / f"{i}.jpg").convert("L") for i in FIRST}
    ref = np.asarray(photos[6], float)
    h, w = ref.shape
    for i, img in photos.items():
        # (x, y) of the photo = M * (x, y, 1) of photo 6
        dy, dx = FIRST[i]
        m = np.array([[1, 0, -dx], [0, 1, -dy]], float)
        for _ in range(3 if i != 6 else 0):
            now = np.asarray(img.transform((w, h), Image.Transform.AFFINE, m.ravel(), Image.Resampling.BICUBIC), float)
            at, move = [], []
            for y in range(20, h - 220, 90):
                for x in range(20, w - 280, 120):
                    a, b = ref[y:y + 200, x:x + 260], now[y:y + 200, x:x + 260]
                    if (b < 1).mean() > 0.02:
                        continue
                    sy, sx, q = shift(a, b)
                    if q > 0.09 and abs(sy) < 24 and abs(sx) < 24:
                        at.append((x + 130, y + 100))
                        move.append((x + 130 - sx, y + 100 - sy))
            at, move = np.array(at, float), np.array(move, float)
            keep = np.ones(len(at), bool)
            for _ in range(6):
                one = np.c_[at, np.ones(len(at))]
                fit = np.linalg.lstsq(one[keep], move[keep], rcond=None)[0].T
                off = np.hypot(*(one @ fit.T - move).T)
                keep = off < max(1.0, 2.2 * np.median(off[keep]))
            m = m @ np.vstack([fit, [0, 0, 1]])
        if i != 6:
            print(i, "blocks", keep.sum(), "of", len(keep), "off by", round(float(off[keep].mean()), 2), "px; size", round(float(np.hypot(m[0, 0], m[1, 0])), 4))
        # Straight to the stage: 2048 x 1536 px of photo 6, from the row 3.
        big = np.array([[m[0, 0] / K, m[0, 1] / K, m[0, 2] + m[0, 1] * 3], [m[1, 0] / K, m[1, 1] / K, m[1, 2] + m[1, 1] * 3]])
        img.transform((2880, 2160), Image.Transform.AFFINE, big.ravel(), Image.Resampling.BICUBIC).save(SRC / f"line-{i}.png")


BOX = (820, 420, 2300, 1840)
SEAM = [(1290, 840), (1228, 1262)]  # from the withers to the chest
# The ear that is turned back, which the masks leave out.
BACK_EAR = {3: [(967, 535), (974, 523), (995, 517), (1018, 523), (1036, 550), (1049, 595), (1048, 625), (969, 625), (964, 580)],
            2: [(985, 543), (1000, 526), (1020, 519), (1042, 531), (1061, 565), (1067, 605), (993, 622), (981, 580)]}
EAR_L = [(958, 500), (1040, 500), (1056, 588), (1050, 603), (1010, 607), (962, 622)]
EAR_R = [(1100, 595), (1180, 490), (1225, 490), (1225, 590), (1180, 660), (1148, 650), (1130, 612)]
AWAY_L = [(1070, 560), (1190, 560), (1190, 690), (1168, 722), (1120, 728), (1070, 700)]
AWAY_R = [(1190, 640), (1320, 530), (1330, 640), (1300, 722), (1220, 726), (1192, 690)]
TAIL = [(2046, 905), (2084, 892), (2120, 960), (2136, 1100), (2150, 1235), (2122, 1262), (2080, 1200), (2058, 1040)]
EYES = [(1010, 717, 21, 16), (1124, 717, 21, 16)]


def shape(points, soft):
    page = Image.new("L", (2880, 2160), 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def mask(i):
    page = Image.new("L", (2880, 2160), 0)
    page.paste(Image.open(SRC / f"mask-{i}.png").convert("L"), BOX[:2])
    a = np.asarray(page, float) / 255
    return np.maximum(a, shape(BACK_EAR[i], 2)) if i in BACK_EAR else a


def rig(name, layers):
    """layers: (part, picture, alpha, joint), from the back to the front."""
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, picture, alpha, joint) in enumerate(layers):
        la = Image.merge("LA", (grey(picture // 2 * 2), grey(alpha * 255)))
        box = la.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
        la = Image.composite(la, Image.new("LA", la.size, (0, 0)), la.getchannel("A").point(lambda v: 255 if v > 2 else 0))
        la.crop(box).save(d / f"parts/{part}.png", optimize=True)
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def main():
    pic = {i: np.asarray(Image.open(SRC / f"line-{i}.png"), float) for i in FIRST}
    m = {i: mask(i) for i in FIRST}
    y, x = np.arange(2160)[:, None], np.arange(2880)[None, :]

    # The place: photo 6, with photo 5 where she jumps, and one patch where she is in both.
    wide = {i: blur((np.asarray(grey(m[i] * 255).filter(ImageFilter.MaxFilter(41)), float) > 30).astype(float), 5) for i in (5, 6)}
    same = blur(pic[6], 60) / np.maximum(blur(pic[5], 60), 1)
    other = pic[5] * np.clip(same * (1 - wide[6]) + wide[6], 0.9, 1.1)
    patch = np.roll(pic[6], (-130, -450), (0, 1))
    under = other * (1 - wide[5]) + patch * wide[5]
    write("doe-woods", grey(pic[6] * (1 - wide[6]) + under * wide[6]).point(lambda v: v // 4 * 4), [0, 0])

    # How far to the right of the seam: 0 is head and neck, 1 is body.
    (x0, y0), (x1, y1) = SEAM
    away = ((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / np.hypot(x1 - x0, y1 - y0)
    right = ramp(away / 60 + 0.5)
    tail = shape(TAIL, 3)
    # Under the tail: the dark hair beside it.
    rump = pic[3] * (1 - tail) + np.roll(pic[3], 105, 1) * tail
    body = m[3] * ramp(away / 60 + 1.4)
    rig("doe-body", [("body", rump, body, [0, 0]), ("tail", pic[3], m[3] * tail, [2068, 912])])

    def neck(i):
        return m[i] * (1 - right)

    left_ear, right_ear = shape(EAR_L, 2), shape(EAR_R, 2)
    head = neck(3)
    rig("doe-head-look", [("ear_left", pic[3], head * left_ear, [1010, 622]), ("ear_right", pic[3], head * right_ear, [1140, 632]),
                          ("head", pic[3], head * (1 - np.maximum(left_ear, right_ear)), [1130, 900])])
    rig("doe-head-look-2", [("head", pic[2], neck(2), [1130, 900])])
    rig("doe-head-side", [("head", pic[1], neck(1), [1130, 900])])
    left_ear, right_ear = shape(AWAY_L, 2), shape(AWAY_R, 2)
    head = neck(4)
    rig("doe-head-away", [("ear_left", pic[4], head * left_ear, [1130, 712]), ("ear_right", pic[4], head * right_ear, [1205, 700]),
                          ("head", pic[4], head * (1 - np.maximum(left_ear, right_ear)), [1130, 900])])

    # Lids: her own short hair from the forehead, and the dark line of the lashes.
    lids, alpha = np.zeros((2160, 2880)), np.zeros((2160, 2880))
    for ex, ey, rx, ry in EYES:
        r = np.hypot((x - ex) / rx, (y - ey) / ry)
        a = ramp((1.12 - r) / 0.25)
        fur = np.roll(pic[3], (ey - 660, ex - 1066), (0, 1))
        curve = ey + ry * 0.55 * (1 - ((x - ex) / rx) ** 2)
        lash = np.exp(-(((y - curve) / 2.2) ** 2)) * (np.abs(x - ex) < rx)
        lids += (fur * (1 - 0.75 * lash)) * (a > 0)
        alpha = np.maximum(alpha, a)
    rig("doe-lids", [("lids", lids, alpha, [1130, 900])])
    rig("doe-leaps", [("body", pic[6], m[6], [0, 0])])
    rig("doe-gone", [("body", pic[5], m[5], [0, 0])])
    print("wrote doe-woods, doe-body, four heads, doe-lids, doe-leaps, doe-gone")


if __name__ == "__main__":
    line() if sys.argv[1:] == ["line"] else main()
