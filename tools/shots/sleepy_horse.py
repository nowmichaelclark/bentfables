"""A horse dozes off under its rider, for scenes/quiet-sleepy-horse (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/sleepy_horse.py

It reads, in ~/.cache/bentfables/sources/walk, `doze.jpg` (Raja Deen Dayal,
about 1882-87, Cleveland Museum of Art 2023.121.16.2, CC0, 2310 x 3400 px) and
`doze-mask.png` (rider and horse, by `bent cut mask`). The rider is not cut and not
changed. All parts have their joint at the foot of the neck (JOINT), so one turn moves them together:

- `doze-place`: the photo without the head and the neck. The wall, the leaves and the post
  go on there, from the same column of the photo.
- `doze-neck-00` to `-12`: the neck, bent in steps of two thirds of a degree. Near the shoulder it stays, near
  the head it goes with the head. The reins that lie over it bend with it.
- `doze-head`: the head with the bridle and the reins up to the neck, without the ears.
- `doze-ear-left`, `doze-ear-right`: the ears. Their joint is their own foot.
- `doze-lid-1` to `-6`: the eye, each time closed a little more, with the fur of its own lid.
- `doze-nose-1` to `-6`: the nostril, each time a little wider.
- `doze-chest-1` to `-9`, `doze-side-1` to `-9`: the breath, at the chest and at the belly behind the dress.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 60, 985, 1990  # the stage in pixels of the photo
U = W / WIDE
JOINT = (800, 1790)
STEP = 2 / 3


def near(points):
    """Outlines are in a view of the head: 1.343 times the photo, from (260, 1330)."""
    return [(260 + x / 1.343, 1330 + y / 1.343) for x, y in points]


FIXED = near([(800, 390), (640, 873)])  # right of this line the neck does not move
FREE = near([(456, 170), (452, 560)])  # left of this line all goes with the head
EAR_L = near([(236, 34), (246, 36), (262, 74), (285, 108), (302, 136), (300, 152), (285, 160), (258, 172), (246, 156), (236, 110), (233, 60)])
EAR_R = near([(405, 34), (424, 46), (438, 70), (445, 108), (442, 140), (432, 164), (416, 186), (400, 200), (388, 190), (378, 166), (374, 140), (380, 108), (394, 68)])
FOOT_L, FOOT_R = near([(276, 150)])[0], near([(405, 176)])[0]
CROWN = near([(225, 190), (250, 163), (278, 150), (305, 137), (345, 128), (374, 134), (440, 166), (440, 230), (225, 230)])  # the head without ears
BIT = near([(160, 560), (225, 535), (262, 580), (300, 640), (345, 645), (347, 672), (262, 672), (262, 746), (168, 748)])
REINS = [([(300, 652), (400, 668), (480, 673), (520, 668)], 15), ([(245, 729), (330, 725), (420, 717), (505, 700)], 15), ([(235, 751), (330, 757), (420, 748), (505, 716)], 9)]
SLIT = [(462, 1573, 1575), (474, 1566, 1581), (487, 1563, 1586), (499, 1567, 1585), (510, 1574, 1577)]  # the open eye: x, upper edge, lower edge


def side(line, x, y):
    (ax, ay), (bx, by) = line
    return ((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / np.hypot(bx - ax, by - ay)


def main():
    raw = np.asarray(Image.open(SRC / "doze.jpg").convert("L"), float)
    mask = np.asarray(Image.open(SRC / "doze-mask.png").convert("L"), float) / 255
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[Y0 : Y0 + 1492, X0 : X0 + WIDE], (0.3, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.06 * 218 + 9

    def stage(a):
        box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    def cut(name, alpha, joint, pic, q=4):
        one(name, tone(stage(pic)) // q * q, np.clip(stage(alpha), 0, 1), ((joint[0] - X0) * U, (joint[1] - Y0) * U))

    x, y = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
    a, b = side(FIXED, x, y), side(FREE, x, y)
    if side(FIXED, *FREE[0]) < 0:
        a, b = -a, -b
    part = np.clip(a / np.maximum(a - b, 1e-6), 0, 1)
    go = np.where(a <= 0, 0, np.where(b >= 0, 1, part * part * (3 - 2 * part))) * ramp((1980 - y) / 90)  # how much a point goes with the head

    # What moves: the head and neck of the mask, the bit and the reins.
    line = Image.new("L", size, 0)
    for points, wide in REINS:
        ImageDraw.Draw(line).line(near(points), fill=255, width=round(wide / 1.343), joint="curve")
    reins = np.asarray(line.filter(ImageFilter.GaussianBlur(1.3)), float) / 255
    ears = np.maximum(shape(EAR_L, 1, size), shape(EAR_R, 1, size))
    horse = np.clip(mask * 1.5 - 0.3, 0, 1) * (x < 880) * (y < 2034)
    crown = shape(CROWN, 1.2, size)
    alone = horse * np.where(y < 1452, np.where(x < 590, crown, 1), 1)
    whole = np.maximum(np.maximum(horse, shape(BIT, 1.5, size)), reins)
    alone = np.maximum(np.maximum(alone, shape(BIT, 1.5, size)), reins)

    # The place: each column goes on into the gap from above, and from below if the wall is there.
    gone = np.asarray(grey(whole * (go > 0.01) * 255).filter(ImageFilter.MaxFilter(9)), float) > 20
    room = raw.copy()
    for c in range(250, 890):
        rows = np.flatnonzero(gone[:, c])
        for run in np.split(rows, np.flatnonzero(np.diff(rows) > 1) + 1):
            if not len(run):
                continue
            t, e = run[0], run[-1]
            up = raw[np.clip(2 * t - run - 1, 1200, h - 1), c]
            up = np.where(gone[np.clip(2 * t - run - 1, 0, h - 1), c], raw[t - 1, c], up)
            down = raw[np.clip(2 * e - run + 1, 0, h - 1), c]
            down = np.where(gone[np.clip(2 * e - run + 1, 0, h - 1), c], raw[e + 1, c], down)
            free = mask[min(e + 6, h - 1), c] < 0.1
            s = np.clip((run - t) / max(e - t, 1), 0, 1) if free else 0
            room[run, c] = up * (1 - s) + down * s
    smooth = np.asarray(grey(room).filter(ImageFilter.GaussianBlur(1.4)), float)  # the columns must not show as lines
    m = blur(gone.astype(float), 2)
    room = room * (1 - m) + (smooth + (raw[1300:1700, 700:850].std() * 0.2) * np.random.default_rng(7).normal(size=raw.shape)) * m
    write("doze-place", grey(tone(stage(room)) // 6 * 6), [0, 0])

    # The head, with fur where the ears were.
    face = raw.copy()
    e = np.clip(blur(shape(EAR_R, 1, size), 1.5) * 2.5, 0, 1) * crown
    box = (slice(1400, 1540), slice(480, 660))
    face[box] = raw[box] * (1 - e[box]) + beside(raw[box], (e[box] < 0.02) & (raw[box] > 150), (6, 16, 40)) * e[box]
    cut("doze-head", alone * ramp((b + 16) / 14), JOINT, face)
    cut("doze-ear-left", shape(EAR_L, 1, size) * np.maximum(np.clip(mask * 1.6 - 0.3, 0, 1), crown), FOOT_L, raw)
    low = near([(0, 200)])[0][1]
    cut("doze-ear-right", shape(EAR_R, 1, size) * np.maximum(np.clip(mask * 1.6 - 0.3, 0, 1), crown) * ramp((low - y) / 12), FOOT_R, raw)

    # The neck, bent.
    strip = (slice(1400, 2040), slice(480, 900))
    gx, gy, near_head = x[strip], y[strip], b[strip]
    for k in range(13):
        full = np.radians(-STEP * k)
        px, py = gx, gy
        for _ in range(4):  # from where does this point come
            turn = -full * take(go, px, py)
            dx, dy = gx - JOINT[0], gy - JOINT[1]
            px, py = JOINT[0] + dx * np.cos(turn) - dy * np.sin(turn), JOINT[1] + dx * np.sin(turn) + dy * np.cos(turn)
        pic, alpha = raw.copy(), np.zeros((h, w))
        pic[strip] = take(face, px, py)
        alpha[strip] = take(np.maximum(alone, reins), px, py) * ramp((60 - take(b, px, py)) / 20) * ramp((take(a, px, py) + 30) / 12)
        cut(f"doze-neck-{k:02d}", alpha, JOINT, pic, 6)

    # The lid: the fur above the eye comes down over it. The dark line of the lashes stays.
    a1, b1, c1, d1 = 440, 1520, 535, 1615
    gx, gy = x[b1:d1, a1:c1], y[b1:d1, a1:c1]
    xs, top, bottom = zip(*SLIT)
    t, l = np.interp(gx, xs, top), np.interp(gx, xs, bottom)
    inside = ramp((gx - 456) / 10) * ramp((517 - gx) / 10)
    soft = np.minimum.reduce([ramp((gx - a1) / 9), ramp((c1 - 1 - gx) / 9), ramp((gy - b1) / 9), ramp((d1 - 1 - gy) / 9)])
    for k in range(1, 7):
        edge = t + (l + 1 - t) * k / 6 * inside
        start = t - 24
        src = np.where(gy < start, gy, np.where(gy < edge, start + (gy - start) * (t - 3 - start) / np.maximum(edge - start, 1), gy))
        shut, alpha = raw.copy(), np.zeros((h, w))
        new = take(raw, gx, src)
        lash = np.exp(-(((gy - edge) / 1.8) ** 2)) * inside * 0.85
        shut[b1:d1, a1:c1] = new * (1 - lash) + np.minimum(new, 74) * lash
        alpha[b1:d1, a1:c1] = soft
        cut(f"doze-lid-{k}", alpha, JOINT, shut)

    a1, b1, c1, d1 = 285, 1730, 395, 1840
    gx, gy = x[b1:d1, a1:c1], y[b1:d1, a1:c1]
    hill = np.exp(-(((gx - 338) / 24) ** 2 + ((gy - 1784) / 26) ** 2))
    soft = np.minimum.reduce([ramp((gx - a1) / 9), ramp((c1 - 1 - gx) / 9), ramp((gy - b1) / 9), ramp((d1 - 1 - gy) / 9)]) * alone[b1:d1, a1:c1]
    for k in range(1, 7):
        pic, alpha = raw.copy(), np.zeros((h, w))
        pic[b1:d1, a1:c1] = take(raw, gx - 0.055 * k * hill * (gx - 338), gy - 0.035 * k * hill * (gy - 1784))
        alpha[b1:d1, a1:c1] = soft
        cut(f"doze-nose-{k}", alpha, JOINT, pic)

    for name, (a1, b1, c1, d1), (cx, cy, ex, ey), (mx, my) in (("chest", (600, 1960, 800, 2190), (705, 2070, 50, 62), (-0.95, 0.1)), ("side", (1452, 1900, 1640, 2260), (1490, 2120, 62, 85), (0.0, 1.3))):
        gx, gy = x[b1:d1, a1:c1], y[b1:d1, a1:c1]
        hill = np.exp(-(((gx - cx) / ex) ** 2 + ((gy - cy) / ey) ** 2))
        left = ramp((gx - a1) / 10) if name == "chest" else ramp((gx - a1) / 2)
        soft = np.minimum.reduce([left, ramp((c1 - 1 - gx) / 10), ramp((gy - b1) / 10), ramp((d1 - 1 - gy) / 10)])
        for k in range(1, 10):
            pic, alpha = raw.copy(), np.zeros((h, w))
            pic[b1:d1, a1:c1] = take(raw, gx - mx * k * hill, gy - my * k * hill)
            alpha[b1:d1, a1:c1] = soft
            cut(f"doze-{name}-{k}", alpha, (a1, b1), pic)


if __name__ == "__main__":
    main()
