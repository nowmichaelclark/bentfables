"""The last leaf on a twig, for scenes/quiet-last-leaf (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/last_leaf.py

It reads, in ~/.cache/bentfables/sources/walk, photos from iNaturalist and their masks (`bent cut mask`):
`beechleaf.jpg` (478472855, our leaf, and the shut bud over it), `beechsmall.jpg` (254028419, the small leaf),
`beechtwig.jpg` (109720514, the twig), `beechbud.jpg` (277000104, a bud that opens), `ladytop.jpg` (484473227) and
`ladyfly.jpg` (375875537, a ladybird), and for the seasons behind them `mistwood.jpg` (500466647), `snowwood.jpg`
(477758590) and `springwood.jpg` (206152134).

A leaf is a thin sheet in space with the photo on both sides. `Sheet.draw` bows it along its midrib, rolls its two
halves, turns it round its stem and lights it. `story()` moves the big leaf through the whole scene: a small
simulation of wind, weight and its own stubbornness. It writes, all as `last-leaf-*`:

- `big-<n>`: our leaf in the frame n of the scene, when it looks different from the picture before.
- `small-<n>`: the small leaf in one gust, `drop-<n>`: the small leaf turning in the air, `fall-<n>`: our leaf in the air.
- `lip-<n>`: the right rolled edge of `big-<n>` alone, to lie over the ladybird. `stem-<n>`: its stem, sharp, for a near view.
- `fibre-1`, `fibre-2`: the torn stem. `streak`: a line of rain.
- `twig`, `spur`: the bare twig and its short side branch, which gives on its own. `mist`, `rain`, `frost`, `spring`: the seasons.
- `peek-<n>`: the front half of `walk-<n>`.
- `hang`, `bud`, `buds-<n>` (it opens a little), `walk-<n>` (the ladybird, one step), `walk-shade`, `lady-fly-1`, `lady-fly-2`.
"""

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, take  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
# The midrib in the photo of each leaf, from the stem to the tip, and how wide a half can be.
RIBS = {
    "beechleaf": np.array([(474, 645), (474, 672), (480, 780), (495, 910), (510, 1030), (525, 1140), (545, 1240), (562, 1360), (572, 1460), (590, 1560), (603, 1652)], float),
    "beechsmall": np.array([(637, 540), (636, 567), (631, 697), (629, 847), (623, 997), (616, 1147), (606, 1297), (591, 1427), (576, 1542)], float),
}
HALVES = {"beechleaf": 370, "beechsmall": 420}
STEM = 95  # the length of the stem
LIGHT = np.array([-0.50, -0.55, 0.67])


def load(name):
    pic = np.asarray(Image.open(SRC / f"{name}.jpg").convert("L"), float)
    m = np.asarray(Image.open(SRC / f"{name}-mask.png").convert("L").resize((pic.shape[1], pic.shape[0]), Image.Resampling.BICUBIC), float) / 255
    return pic, m


class Sheet:
    def __init__(self, kind="beechleaf", size=0.75, over=2):
        self.size, self.over = size, over
        pic, m = load(kind)
        RIB, HALF = RIBS[kind], HALVES[kind]
        if kind == "beechsmall":  # its tip points up in the photo
            pic, m = pic[::-1, ::-1].copy(), m[::-1, ::-1].copy()
        step = 1 / (size * over) * 0.72
        self.b = np.arange(0, RIB[-1, 1] - RIB[1, 1] + 6, step)
        self.a = np.arange(-HALF, HALF + step, step)
        y = self.b + RIB[1, 1]
        x = np.interp(y, RIB[:, 1], RIB[:, 0])
        sx, sy = x[:, None] + self.a[None, :], y[:, None] * np.ones((1, len(self.a)))
        self.step = step
        self.alpha = np.clip((take(blur(m, 1), sx, sy) - 0.5) / 0.35, 0, 1)
        even = blur(pic * m, 60) / np.maximum(blur(m, 60), 0.05)  # without the light of that day
        near = blur(pic * m, 3) / np.maximum(blur(m, 3), 0.05)
        flat = 156 + 1.55 * (near - even) + (0.9 if kind == "beechsmall" else 2.0) * (pic - near)
        self.tone = np.clip(take(flat, sx, sy), 24, 238)
        # The veins lie deep and the fields between them stand up: read from the light and dark of the photo.
        soft = blur(pic, 7) - blur(pic, 34)
        self.h = take(blur(np.clip(soft, -26, 18), 2), sx, sy) * 0.30 + take(blur(pic, 1) - blur(pic, 5), sx, sy) * 0.10
        if kind == "beechsmall":  # a tear at its right side, so that one knows it again
            deep = np.clip(self.a[None, :] - 120, 0, None)
            line_ = self.b[:, None] - 560 - 0.28 * (self.a[None, :] - 120) - 9 * np.sin(self.a[None, :] / 17)
            self.alpha = self.alpha * np.clip((np.abs(line_) - 0.13 * deep + 2) / 3, 0, 1)
        # For the frost: how near a point is to the edge, and a rough skin.
        rng = np.random.default_rng(12)
        rough = rng.normal(0, 1, self.alpha.shape)
        self.rime = np.clip(1 - (blur(self.alpha, 26) - 0.5) / 0.5, 0, 1) ** 0.8
        self.skin = np.clip(0.55 + 0.32 * blur(rough, 2) / blur(rough, 2).std() + 0.22 * blur(rough, 9) / blur(rough, 9).std(), 0, 1.3)
        # How wide the leaf is on each side at each height.
        w = self.alpha > 0.5
        c = len(self.a) // 2
        self.wide = np.maximum(np.stack([w[:, :c].sum(1), w[:, c:].sum(1)], 1) * step, 12)

    def shape(self, swing=0.0, turn=0.0, bend=0.0, tip=0.0, roll=(0.6, 0.6), twist=0.0, wave=0.0, phase=0.0):
        """The place of each point of the leaf. Angles in degrees.

        swing: the stem and the leaf to the right. turn: round the stem. bend, tip: the leaf bows back over its whole
        length, and more at its tip. roll: how far the left and the right half roll in, 1 is about a half tube.
        twist: the tip turns against the stem. wave, phase: a flutter that runs down the leaf.
        """
        n, da = len(self.b), self.step
        s = self.b / self.b[-1]
        # The midrib: a small turn at each step.
        lean = np.radians(bend) * s + np.radians(tip) * s**3 + np.radians(wave) * s * np.sin(2 * np.pi * (1.1 * s - phase))
        spin = np.radians(turn) + np.radians(twist) * s**1.3
        # In the frame of the leaf: down along the stem is y, the face looks to z.
        ty, tz = np.cos(lean), -np.sin(lean)  # bows back, away from its face
        py = STEM + np.cumsum(ty) * da
        pz = np.cumsum(tz) * da
        # The halves: the angle against the flat leaf grows toward the edge and toward the tip.
        side = np.where(self.a < 0, 0, 1)
        edge = np.abs(self.a)[None, :] / self.wide[:, side].clip(120)
        more = (0.55 + 0.9 * np.sin(np.pi * np.clip(s * 0.86 + 0.12, 0, 1)))[:, None]
        rolls = np.array(roll)[side][None, :]
        ang = np.radians(205) * rolls * more * np.clip(edge, 0, 1.2) ** 1.5 * self.wide[:, side] / 330
        ang = ang + 0.16 * (rolls + 0.25) * np.sin(self.b[:, None] / 46.0 + side * 2.0 + 0.4) * np.clip(edge, 0, 1) ** 2.2
        ang = ang * (0.25 + 0.75 * ramp(s / 0.13))[:, None]  # at its foot the stem holds it open
        c = len(self.a) // 2
        ca, sa = np.cos(ang) * da, np.sin(ang) * da
        lat, up = np.zeros_like(ang), np.zeros_like(ang)
        lat[:, c:], up[:, c:] = np.cumsum(ca[:, c:], 1), np.cumsum(sa[:, c:], 1)
        lat[:, :c], up[:, :c] = -np.cumsum(ca[:, :c][:, ::-1], 1)[:, ::-1], np.cumsum(sa[:, :c][:, ::-1], 1)[:, ::-1]
        up = up + self.h
        # Side veins run ahead to the tip, so a rolled leaf winds a little like a screw.
        x = lat
        y = py[:, None] + up * (-tz[:, None]) * 1.0
        z = pz[:, None] + up * ty[:, None]
        # Round the stem, then the swing.
        co, si = np.cos(spin)[:, None], np.sin(spin)[:, None]
        x, z = x * co + z * si, -x * si + z * co
        t = np.radians(swing)
        return x * np.cos(t) + y * np.sin(t), -x * np.sin(t) + y * np.cos(t), z

    def draw(self, canvas=(1500, 1500), pin=(750, 260), wet=0.0, frost=0.0, day=0.0, guest=0.0, foot=0.0, lips=False, **pose):
        """The tone and the alpha of the leaf in this pose; `pin` is where the stem grows from the twig."""
        k = self.size * self.over
        x, y, z = self.shape(**pose)

        def slope(v):
            return np.gradient(v, axis=0), np.gradient(v, axis=1)

        (xb, xa), (yb, ya), (zb, za) = slope(x), slope(y), slope(z)
        nx, ny, nz = ya * zb - za * yb, za * xb - xa * zb, xa * yb - ya * xb
        long = np.sqrt(nx**2 + ny**2 + nz**2) + 1e-9
        nx, ny, nz = nx / long, ny / long, nz / long
        back = nz < 0  # we see the other side of the leaf
        flip = np.where(back, -1.0, 1.0)
        lit = (nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) * flip
        light = 0.33 + 1.22 * np.clip(lit, 0, 1) ** 1.15 + 0.10 * np.clip(-lit, 0, 1)
        half = np.array([LIGHT[0], LIGHT[1], LIGHT[2] + 1])
        half = half / np.linalg.norm(half)
        shine = np.clip((nx * half[0] + ny * half[1] + nz * half[2]) * flip, 0, 1) ** 22 * 18
        base = np.where(back, 150 + 0.62 * (self.tone - 146), self.tone)  # its back is paler
        deep = ramp((z.max() - z) / 420)  # what lies far behind gets less light
        base = base * (1 - 0.30 * wet)
        # Its back in the shade still gets light from round about; without it this is a flat dark rim.
        light = light + np.where(back, 0.26 + 0.34 * np.clip(-lit, 0, 1), 0) * np.clip(1 - 1.6 * lit, 0, 1)
        light = light + day * (0.16 + 0.30 * np.clip(-lit, 0, 1))  # in spring the light comes through the leaf
        if foot:  # near the twig one must see the inside of the leaf before the dark
            light = np.maximum(light, foot * (0.40 + 0.5 * np.clip(np.abs(lit), 0, 1)) * (1 - ramp((self.b[:, None] - 60) / 200)) + light * 0.45)
        ink = base * light * (1 - 0.35 * deep) + shine * (1 + 2.6 * wet)
        if frost:
            white = np.clip(frost * (0.12 + 1.9 * self.rime + 0.10 * np.clip(self.h, 0, 4)) * self.skin, 0, 0.97)
            ink = 0.82 * ink * (1 - white) + (196 + 52 * np.clip(lit, 0, 1)) * white
        if guest:  # something small, dark and round deep in the curl, that one can overlook
            u, v = (self.b[:, None] - GUEST[0]) / 52, (self.a[None, :] - GUEST[1]) / 44
            q = np.sqrt(u * u + v * v)
            g = np.clip((1.04 - q) / 0.10, 0, 1) * ~back
            dot = np.clip((0.17 - np.hypot(u + 0.30, v + 0.25)) / 0.08, 0, 1)
            ink = ink * (1 - guest * g) + guest * g * (13 + 26 * np.clip(1 - q, 0, 1) + 70 * dot)
        w, h = round(canvas[0] * k), round(canvas[1] * k)
        far = 2600.0
        near = far / (far - z)
        px = np.round((x * near + pin[0]) * k).astype(int)
        py = np.round((y * near + pin[1]) * k).astype(int)
        ok = (self.alpha > 0.5) & (px >= 0) & (py >= 0) & (px < w) & (py < h)
        i, depth, v = (py * w + px)[ok], z[ok], ink[ok]
        order = np.argsort(depth, kind="stable")
        page, cover = np.zeros(w * h), np.zeros(w * h)
        page[i[order]], cover[i[order]] = v[order], 1.0
        side = np.zeros(w * h)  # 1 where the right half has rolled over to us, 2 the left half
        side[i[order]] = np.where(back, np.where(self.a[None, :] > 0, 1, 2), 0)[ok][order]
        page, cover, side = page.reshape(h, w), cover.reshape(h, w), side.reshape(h, w)
        for _ in range(2):  # close the pinholes between the points
            near8 = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
            n = sum(np.roll(cover, d, (0, 1)) for d in near8)
            hole = (cover == 0) & (n >= 5)
            mean = sum(np.roll(page * cover, d, (0, 1)) for d in near8) / np.maximum(n, 1)
            page, cover = np.where(hole, mean, page), np.where(hole, 1.0, cover)
        self.stem(page, cover, k, pin, x, y, z)
        o = self.over
        page, cover, right, left = (v[: h // o * o, : w // o * o].reshape(h // o, o, w // o, o).mean((1, 3)) for v in (page * cover, cover, (side == 1) * 1.0, (side == 2) * 1.0))
        page = page / np.maximum(cover, 1e-3)
        return (page, cover, right, left) if lips else (page, cover)

    def stem(self, page, cover, k, pin, x, y, z):
        """The stem from the twig to the foot of the leaf, a little bowed."""
        c = len(self.a) // 2
        foot = np.array([x[0, c], y[0, c]])
        ahead = np.array([x[40, c] - x[0, c], y[40, c] - y[0, c]])
        ahead = ahead / (np.hypot(*ahead) + 1e-9)
        for u in np.linspace(0, 1, 400):
            p = (1 - u) ** 2 * np.array([0, 0]) + 2 * u * (1 - u) * (foot - ahead * STEM * 0.5) + u * u * foot
            r = (6.0 - 2.2 * u) * k
            cx, cy = (p[0] + pin[0]) * k, (p[1] + pin[1]) * k
            i, j = int(cx), int(cy)
            q = int(r) + 2
            gy, gx = np.mgrid[max(0, j - q) : j + q, max(0, i - q) : i + q]
            d = np.hypot(gx - cx, gy - cy) / r
            on = d < 1
            tone = 92 - 46 * np.clip((gx - cx) * 0.7 + (gy - cy) * 0.4, -r, r) / r
            page[gy[on], gx[on]], cover[gy[on], gx[on]] = tone[on], 1.0


# ---- the twig. Outlines are in a view of 1500 px for 1900 px of the photo.
VIEW = 1900 / 1500
FRAME = (330, 200, 1480)  # left, top and width of the stage in the photo
W, H = 2880, 2160
MAIN = [(-20, 1130), (60, 1052), (140, 978), (215, 915), (240, 868), (285, 790), (325, 733), (400, 640), (470, 548), (540, 458), (598, 382)]
SPUR = [(598, 382), (640, 396), (690, 397), (735, 388)]
UP = [(598, 382), (606, 330), (613, 270), (617, 236)]
NODE = (742, 384)  # here our leaf grows


def way(points, n=500):
    p = np.array(points, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1) * VIEW


def near_line(shape_, points, wide):
    """1 near a line, 0 away from it; `wide` in pixels of the photo at its start and end."""
    out = np.zeros(shape_)
    p = way(points)
    for i, (x, y) in enumerate(p):
        r = wide[0] + (wide[1] - wide[0]) * i / len(p)
        q = int(r) + 4
        a, b = int(x), int(y)
        y0, y1, x0, x1 = max(0, b - q), min(shape_[0], b + q), max(0, a - q), min(shape_[1], a + q)
        if y1 <= y0 or x1 <= x0:
            continue
        gy, gx = np.mgrid[y0:y1, x0:x1]
        out[y0:y1, x0:x1] = np.maximum(out[y0:y1, x0:x1], np.clip(r + 0.5 - np.hypot(gx - x, gy - y), 0, 1))
    return out


def twig():
    """The photo of the twig, and masks: the main twig with a small bud, and the spur."""
    pic = np.asarray(Image.open(SRC / "beechtwig.jpg").convert("L"), float)
    h, w = pic.shape
    main_ = np.maximum(near_line((h, w), MAIN, (13, 11)), near_line((h, w), UP, (12, 11)))
    main_ = np.maximum(main_, near_line((h, w), [(222, 922), (236, 952), (254, 990)], (15, 3)))
    spur = near_line((h, w), SPUR, (13, 11))
    # Where the leaves hide it the twig goes on: a piece of itself from lower down, turned.
    a0, a1 = np.array((420, 614)) * VIEW, np.array((590, 392)) * VIEW
    b0, b1 = np.array((616, 250)) * VIEW, np.array((655, -30)) * VIEW
    va, vb = a1 - a0, b1 - b0
    turn_ = np.arctan2(vb[1], vb[0]) - np.arctan2(va[1], va[0])
    gx, gy = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
    x, y = gx - b0[0], gy - b0[1]
    sx, sy = a0[0] + x * np.cos(-turn_) - y * np.sin(-turn_), a0[1] + x * np.sin(-turn_) + y * np.cos(-turn_)
    more = near_line((h, w), [(616, 246), (636, 110), (655, -30)], (11, 9))
    return pic * (1 - more) + take(pic, sx, sy) * more, np.maximum(main_, more), spur


ZOOM = W / FRAME[2]


def on_stage(point):
    return np.array([(point[0] * VIEW - FRAME[0]) * ZOOM, (point[1] * VIEW - FRAME[1]) * ZOOM])


# ---- the story of the big leaf, in seconds
SHOW, SIZE = 1.88, 0.68  # a scene shows the pictures of the big leaf this much larger than they are; its size against the photo
CUTS = {"mist": 0.0, "two": 13.0, "rain": 29.0, "storm": 40.5, "frost": 53.0, "spring": 59.0, "last": 79.0}
LETGO, LENGTH, STEP = 80.4, 89.0, 1 / 30
BUDS, FALLS = 14, 50  # pictures of the bud that opens, and of one turn of our leaf in the air
GUEST = (600, -6)  # where it sits, along the midrib and across, in the photo
LIPS = (59.0, 71.0)  # when the rolled edge must hide the ladybird
STIRS = ((62.0, 0.5), (63.7, 0.7), (65.3, 0.9))  # the leaf moves, and there is no wind
CRACK, DROP, FLIES = 47.9, 36.4, 74.6  # the stem gives; the drop falls; the ladybird leaves and pushes the leaf


def puff(t, a, up, hold, down):
    return float(ramp((t - a) / up) * (1 - ramp((t - a - up - hold) / down)))


def wind(t):
    """From the left, or from the right when it is below 0."""
    rough = 1 + 0.38 * (0.55 * np.sin(5.3 * t) + 0.4 * np.sin(8.9 * t + 1) + 0.3 * np.sin(13.7 * t + 2))
    if t < 13:
        w = 0.08 + 0.05 * np.sin(1.1 * t) + 0.65 * puff(t, 1.9, 0.5, 0.6, 1.1) + 1.0 * puff(t, 5.4, 0.5, 1.8, 1.2) + 0.5 * puff(t, 9.5, 0.5, 0.5, 1.2)
    elif t < 29:
        w = 0.03 + 0.03 * np.sin(1.3 * t) + 0.34 * puff(t, 16.4, 0.7, 0.5, 1.2)
    elif 40.5 <= t < 53:
        w = -0.15 - 0.95 * puff(t, 41.0, 0.7, 6.9, 1.6)
    else:
        w = 0.0
    return w * rough


def story():
    """For each frame of the scene the pose of the big leaf, its swing, and how far twig and spur give."""
    out, sub = [], 30
    names, starts = list(CUTS), list(CUTS.values())
    now, state = None, None
    for i in range(round(LENGTH / STEP)):
        t = i * STEP
        name = names[max(j for j, s in enumerate(starts) if t >= s - 1e-6)]
        if name != now and not (now, name) in (("spring", "last"),):
            curl = {"mist": 0.42, "two": 0.42, "rain": 0.40, "storm": 0.48, "frost": 1.02, "spring": 0.92}[name]
            state = dict(swing=0.0, vs=0.0, turn=-24.0, vt=0.0, bow=16.0, vb=0.0, roll=curl, phase=0.0, main=0.0, vm=0.0, spur=0.0, vp=0.0)
        now = name
        q = state
        for j in range(sub):
            u, d = t + j * STEP / sub, STEP / sub
            w = wind(u)
            load_ = float(ramp((u - 30.5) / (DROP - 30.5))) if 29 <= u < DROP else 0.0
            lean = puff(u, 22.3, 1.3, 0.5, 0.35)
            face = abs(np.cos(np.radians(q["turn"])))
            push = 62 * w * (0.55 + 0.45 * face) - 21 * lean - 15 * puff(u, FLIES, 0.06, 0.08, 0.3)
            q["vs"] += (26 * (push - q["swing"]) - 2.6 * q["vs"]) * d
            q["swing"] += q["vs"] * d
            hold = min(1, abs(w)) ** 0.8
            spin = 720 * float(ramp((u - 42.6) / 4.6)) if name == "storm" else 0.0
            rest = -24 + (-58 * hold if w >= 0 else 104 * hold) + 46 * lean + spin
            q["vt"] += (30 * (rest - q["turn"]) - 3.0 * q["vt"] + 500 * w * np.sin(7.1 * u)) * d
            q["turn"] += q["vt"] * d
            q["vb"] += (60 * (16 + 24 * abs(w) - 15 * load_ - q["bow"]) - 5.0 * q["vb"]) * d
            q["bow"] += q["vb"] * d
            q["phase"] += (0.9 + 2.6 * abs(w)) * d
            goal = {"mist": 0.42 + 0.22 * abs(w), "two": 0.42, "rain": 0.40 - 0.16 * load_, "storm": 0.48 + 0.2 * abs(w), "frost": 1.02, "spring": 0.92 - 0.13 * float(ramp((u - 65.5) / 3)) - 0.46 * float(ramp((u - 75.4) / 3.4)), "last": 0.33}[name]
            if name == "storm" and u > 48.5:
                goal = 1.02
            q["roll"] += (goal - q["roll"]) * 2.0 * d
            q["vm"] += (90 * (0.55 * w - q["main"]) - 3.0 * q["vm"]) * d
            q["main"] += q["vm"] * d
            q["vp"] += (150 * (-3.2 * w + 7.0 * load_ - q["spur"]) - 3.4 * q["vp"]) * d
            q["spur"] += q["vp"] * d
        w = wind(t)
        load_ = float(ramp((t - 30.5) / (DROP - 30.5))) if 29 <= t < DROP else 0.0
        stir = sum(puff(t, a, 0.15, b, 0.5) for a, b in STIRS)
        out.append(dict(
            pose=dict(turn=q["turn"], bend=q["bow"], tip=14 + 6 * abs(w) - 24 * load_, wave=3 + 26 * abs(w), phase=q["phase"], roll=(q["roll"] * 0.9, q["roll"] * 1.08), twist=10 + 0.08 * q["vt"]),
            look=dict(wet=1.0 if name == "rain" else 0.0, frost=1.0 if name == "frost" else 0.0, day=1.0 if name in ("spring", "last") else 0.0, guest=1.0 if name in ("storm", "frost") and t > 48 else 0.0, foot=1.0 if CRACK - 0.75 <= t < CRACK + 1.08 else 0.0),
            swing=q["swing"], main=q["main"], spur=q["spur"], wind=w, stir=stir, name=name))
    return out


def chosen():
    """The frames of the story that need a picture of their own."""
    last, out = None, []
    for i, f in enumerate(story()):
        if i * STEP >= LETGO + 0.02:
            break
        p = f["pose"]
        far = 99
        if last is not None and last["look"] == f["look"]:
            o = last["pose"]
            far = max(abs(p["turn"] - o["turn"]) / 3.6, abs(p["bend"] - o["bend"]) / 2.6, abs(p["tip"] - o["tip"]) / 3, abs(p["roll"][0] - o["roll"][0]) / 0.022, 26 * abs(p["phase"] - o["phase"]) * min(1, p["wave"] / 12) / 5)
        if far > (1.45 if abs(f["wind"]) > 0.4 else 1.25) and (not out or i - out[-1] > 1 or last["name"] != f["name"]):
            out.append(i)
            last = f
    return out


def tear(t):
    """How far the leaf hangs below the twig, on the stage: half torn, then on one fibre."""
    a, b = float(ramp((t - CRACK) / 0.07)), float(ramp((t - CRACK - 0.55) / 0.10))
    return np.array([3.0, 11.0]) * a + np.array([5.0, 25.0]) * b


def picture(job):
    kind, name, pose, look = job
    global SHEETS
    if "SHEETS" not in globals():
        SHEETS = {}
    if kind not in SHEETS:
        SHEETS[kind] = Sheet(kind, size=SIZE if kind == "beechleaf" else 0.5)
    sheet = SHEETS[kind]
    ink, m, right, _ = sheet.draw(canvas=(1900, 1900), pin=(950, 700), lips=True, **pose, **look)
    if kind == "beechleaf" and name[:4] == "big-" and LIPS[0] <= int(name[4:]) * STEP < LIPS[1]:
        q = right / np.maximum(m, 1e-3) * m
        one(f"last-leaf-lip-{name[4:]}", np.where(q < 0.03, 0, ink // 10 * 10), q, (950 * sheet.size, 700 * sheet.size))
    one(f"last-leaf-{name}", np.where(m < 0.03, 0, ink // 10 * 10), m, (950 * sheet.size, 700 * sheet.size))


def small_blow(t):
    """The small leaf in one gust that begins at 0.4 s and is over at 3.2 s."""
    w = 0.05 + 0.9 * puff(t, 0.4, 0.5, 0.9, 1.4) * (1 + 0.3 * np.sin(7.3 * t))
    return w


def small_poses():
    turn_, vt, bow, vb, ph, out = 12.0, 0.0, 12.0, 0.0, 0.0, []
    for i in range(96):
        for j in range(20):
            u, d = i / 30 + j / 600, 1 / 600
            w = small_blow(u)
            vt += (34 * (12 - 80 * min(1, w) ** 0.8 - turn_) - 3.2 * vt + 420 * w * np.sin(8.3 * u)) * d
            turn_ += vt * d
            vb += (70 * (12 + 26 * w - bow) - 5 * vb) * d
            bow += vb * d
            ph += (1.0 + 3.0 * w) * d
        w = small_blow(i / 30)
        out.append(dict(turn=turn_, bend=bow, tip=10 + 8 * w, wave=2 + 24 * w, phase=ph, roll=(0.22 + 0.2 * w, 0.30 + 0.2 * w), twist=6 + 0.08 * vt))
    return out


def stem_near(name, pose, torn):
    """The stem of the big leaf alone, three pixels for one of the stage; the leaf hangs from the pin."""
    sheet = Sheet("beechleaf", size=0.2, over=1)
    x, y, _ = sheet.shape(**pose)
    c, k = len(sheet.a) // 2, SIZE * SHOW * 3
    foot, on = np.array([x[0, c], y[0, c]]), np.array([x[14, c] - x[0, c], y[14, c] - y[0, c]])
    on = on / (np.hypot(*on) + 1e-9)
    w, h, pin = 560, 640, (280, 90)
    gy, gx = np.mgrid[0:h, 0:w]
    page, cover = np.zeros((h, w)), np.zeros((h, w))
    grain = blur(np.random.default_rng(3).normal(0, 1, (h, w)), 1.5)
    grain = grain / grain.std()
    for u in np.linspace(0, 0.98, 240):
        v = min(u, 1)
        p = 2 * v * (1 - v) * (foot - on * STEM * 0.5) + v * v * foot + on * STEM * (u - v)
        r_ = (6.4 - 2.2 * v) * k * (1 + 0.18 * np.exp(-((u / 0.09) ** 2)))
        d = np.hypot(gx - p[0] * k - pin[0], gy - p[1] * k - pin[1]) / r_
        a = np.clip((1 - d) * r_ + 0.5, 0, 1)
        tone = 92 - 46 * np.clip(((gx - p[0] * k - pin[0]) * 0.7 + (gy - p[1] * k - pin[1]) * 0.4) / r_, -1, 1) + 5 * grain
        page, cover = np.where(a > 0, page * (1 - a) + tone * a, page), np.maximum(cover, a)
    if torn:  # it ends in splinters
        rough = np.interp(np.arange(w), np.arange(0, w, 5), np.random.default_rng(8).uniform(-14, 12, len(range(0, w, 5))))
        cover = cover * np.clip(gy - pin[1] - rough, 0, 1)
        page = page + 14 * np.clip(1 - (gy - pin[1] - rough) / 16, 0, 1)
    one(f"last-leaf-{name}", page // 4 * 4, cover, pin)


def fibres():
    """The torn stem between the twig and the leaf: first half of it holds, then one fibre. Six pixels for one of the stage."""
    for n, end, strands in ((1, tear(CRACK + 0.3), ((-3.2, 3.0), (-1.4, 3.2), (0.3, 2.6))), (2, tear(CRACK + 2), ((-2.0, 2.3),))):
        s, w, h, pin = 6, 240, 330, (120, 60)
        gy, gx = np.mgrid[0:h, 0:w]
        page, cover = np.full((h, w), 0.0), np.zeros((h, w))

        def line(points, r0, r1, tone):
            nonlocal page, cover
            q = np.array(points, float) * s + pin
            for u in np.linspace(0, 1, 160):
                p = (1 - u) ** 2 * q[0] + 2 * u * (1 - u) * q[1] + u * u * q[2]
                r_ = (r0 + (r1 - r0) * u) * s
                a = np.clip(r_ + 0.5 - np.hypot(gx - p[0], gy - p[1]), 0, 1)
                ink = tone - 0.32 * tone * np.clip((gx - p[0]) / max(r_, 1), -1, 1)
                page, cover = page * (1 - a) + ink * a, np.maximum(cover, a)

        line([(0, -2), (0, 1), (0.5, 3)], 5.6, 3.6, 74)  # what stays at the twig
        for x, long in ((-3.1, 0), (-2.4, 2), (-1.2, 1), (-0.5, 4), (0.9, 0), (1.6, 1), (2.7, 3)):  # its torn end
            line([(x, 0), (x, 2), (x * 0.8 - 0.3, 2.6 + long * 0.8)], 1.1, 0.2, 70 + 6 * (long % 4))
        for x, r_ in strands:
            line([(x, 2), (x - 5, end[1] * 0.55), (end[0] + x * 0.5, end[1] + 3)], r_ * 0.42, r_ * 0.30, 104)
        for x, long in ((3.0, 1), (2.2, 3), (0.9, 0), (-0.4, 2), (-1.1, 0), (-2.8, 1)):  # and the end of the stem
            line([(end[0] + x, end[1] + 3), (end[0] + x, end[1]), (end[0] + x, end[1] - long * 0.8)], 1.1, 0.2, 76 + 6 * (long % 4))
        one(f"last-leaf-fibre-{n}", page // 4 * 4, cover, pin)


def ladybird():
    """The ladybird from above in eight pictures of one step. Its legs are cut from the photo; the photo shows those of one
    side, so the other side has them mirrored, and the middle leg is a second front leg."""
    from flax import shape
    pic = np.asarray(Image.open(SRC / "ladytop.jpg").convert("L").crop((0, 330, 1363, 1693)), float)
    h, w = pic.shape
    line_ = [(565, 158), (640, 153), (760, 158), (830, 187), (905, 232), (960, 282), (1010, 337), (1068, 395), (1106, 480), (1136, 580), (1152, 700), (1150, 830), (1130, 958), (1086, 1056), (1028, 1136), (950, 1201), (860, 1249), (770, 1268), (700, 1264), (622, 1226), (544, 1162), (474, 1088), (424, 1018), (384, 930), (356, 830), (344, 700), (346, 590), (364, 470), (394, 392), (444, 334), (492, 292), (484, 262), (532, 222), (572, 197)]
    body = shape(line_, 3, (w, h))
    dark = np.clip((165 - blur(pic, 1)) / 60, 0, 1)
    mid = 748.0

    def limb(points, r_):
        out = np.zeros((h, w))
        gy, gx = np.mgrid[0:h, 0:w]
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            u = np.clip(((gx - ax) * (bx - ax) + (gy - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
            out = np.maximum(out, np.clip(r_ - np.hypot(gx - ax - u * (bx - ax), gy - ay - u * (by - ay)), 0, 1))
        return np.maximum(out * dark, 0)

    front = limb([(420, 385), (330, 425), (205, 510), (70, 455)], 27)
    hind = limb([(335, 745), (330, 860), (405, 1050), (300, 1095), (212, 1105)], 27)
    horn = limb([(465, 65), (530, 110), (610, 160)], 13)
    pad = 170
    size = (w + 2 * pad, h + 2 * pad)

    def put(m, hip, to, deg, mirror):
        """A limb, turned round its hip and set down with the hip at `to`."""
        gy, gx = np.mgrid[0 : size[1], 0 : size[0]].astype(float)
        x, y = gx - pad, gy - pad
        if mirror:
            x = 2 * mid - x
        a = np.radians(deg)
        x, y = x - to[0], y - to[1]
        sx, sy = x * np.cos(a) + y * np.sin(a) + hip[0], -x * np.sin(a) + y * np.cos(a) + hip[1]
        inside = (sx > 0) & (sy > 0) & (sx < w - 1) & (sy < h - 1)
        return take(m, sx.clip(0, w - 1), sy.clip(0, h - 1)) * inside

    top, pic_ = np.pad(body, pad), np.pad(pic, pad)
    lift = np.clip(14 + 240 * (np.clip(pic_ - 14, 0, 241) / 241) ** 0.95, 0, 242)
    small = (round(size[0] * 0.25), round(size[1] * 0.25))
    for k in range(8):
        s_ = np.sin(2 * np.pi * k / 8)
        legs = np.zeros(size[::-1])
        for mirror, sign in ((False, 1), (True, -1)):
            v = sign * s_ * 15
            legs = np.maximum(legs, put(front, (420, 385), (440, 370), 22 + v, mirror))
            legs = np.maximum(legs, put(front, (420, 385), (375, 660), -12 - v, mirror))
            legs = np.maximum(legs, put(hind, (335, 745), (350, 745), v, mirror))
            legs = np.maximum(legs, put(horn, (610, 160), (610, 160), 4 * s_, mirror))
        m = np.maximum(top, legs)
        ink = 26 * (1 - top) + lift * top
        ink, m = (np.asarray(Image.fromarray(v.astype(np.float32)).resize(small, Image.Resampling.LANCZOS), float) for v in (ink, m))
        pin = ((mid + pad) * 0.25, (720 + pad) * 0.25)
        one(f"last-leaf-walk-{k}", ink // 4 * 4, np.clip(m, 0, 1), pin)
        # Its front half, for the time when the rolled edge lies over the rest.
        front_ = np.clip((pin[1] - 4 - np.arange(small[1])[:, None]) / 3, 0, 1)
        one(f"last-leaf-peek-{k}", np.where(front_ > 0, ink // 4 * 4, 0), np.clip(m, 0, 1) * front_, pin)
    gy, gx = np.mgrid[0:300, 0:260]
    m = blur((((gx - 130) / 78) ** 2 + ((gy - 150) / 104) ** 2 < 1).astype(float), 13)
    one("last-leaf-walk-shade", np.zeros(m.shape), 0.62 * m, (130, 150))


def in_air(k, n, roll):
    """A leaf in the air: once round its long axis in n pictures, and it bows as it goes."""
    a = 2 * np.pi * k / n
    return dict(turn=-24 + 360 * k / n, bend=16 + 14 * np.sin(a), tip=12 + 10 * np.cos(a + 1), wave=5, phase=2 * k / n, roll=(roll + 0.06 * np.sin(a), roll + 0.08 * np.cos(a)), twist=12 * np.sin(a))


def season(name, photo, box, soft, dark, light, seed):
    pic = np.asarray(Image.open(SRC / f"{photo}.jpg").convert("L").crop(box).resize((720, 540), Image.Resampling.LANCZOS), float)
    wide = np.pad(pic, 90, "reflect")
    pic = blur(wide, soft)[90:-90, 90:-90]
    lo, hi = np.percentile(pic, (2, 98))
    pic = dark + (light - dark) * np.clip((pic - lo) / (hi - lo), 0, 1)
    pic = np.asarray(Image.fromarray(pic.astype(np.float32)).resize((W // 2, H // 2), Image.Resampling.BICUBIC), float)
    noise = blur(np.random.default_rng(seed).normal(0, 1, pic.shape), 1)
    write(f"last-leaf-{name}", grey((pic + noise / noise.std() * 2.6) // 2 * 2), [0, 0])


def main():
    season("mist", "mistwood", (0, 0, 2048, 1536), 7, 26, 84, 1)
    season("rain", "mistwood", (900, 100, 2048, 961), 22, 12, 44, 2)
    season("frost", "snowwood", (0, 300, 1536, 1452), 9, 58, 136, 3)
    season("spring", "springwood", (700, 0, 2048, 1011), 24, 92, 178, 4)

    # The twig goes on outside the stage, so that it can bend.
    pic, main_, spur = twig()
    a, b, c, d = FRAME[0] - 180, 0, FRAME[0] + FRAME[2] + 20, 1538
    pic, main_, spur = (np.pad(v, ((0, 0), (0, 0)))[b:d, max(a, 0) : c] for v in (pic, main_, spur))
    big = (round(pic.shape[1] * ZOOM), round(pic.shape[0] * ZOOM))
    pic, main_, spur = (np.asarray(Image.fromarray(v.astype(np.float32)).resize(big, Image.Resampling.BICUBIC), float) for v in (pic, main_, spur))
    off = np.array([(max(a, 0) - FRAME[0]) * ZOOM, (b - FRAME[1]) * ZOOM])
    ink = np.clip(18 + pic * 1.02, 0, 235)
    for name, m, joint in (("twig", main_, on_stage(MAIN[1])), ("spur", spur, on_stage(SPUR[0]))):
        one(f"last-leaf-{name}", np.where(m < 0.03, 0, ink // 4 * 4), np.clip(m, 0, 1), joint - off)

    # The shut bud over our leaf in its photo, and the open one.
    pic, _ = load("beechleaf")
    box = (430, 400, 575, 680)
    line_ = [(458, 662), (460, 625), (482, 560), (505, 490), (540, 425), (556, 402), (560, 430), (552, 500), (535, 570), (512, 625), (492, 668), (476, 676)]
    from flax import shape
    m = shape(line_, 1.5, (pic.shape[1], pic.shape[0]))
    part = tuple(np.s_[box[1] : box[3], box[0] : box[2]])
    one("last-leaf-bud", np.clip(pic[part] * 0.9, 0, 235) // 4 * 4, m[part], (474 - box[0], 668 - box[1]))
    pic, m = load("beechbud")
    catkin = shape([(1010, 1300), (1010, 905), (1085, 860), (1130, 800), (1165, 745), (1200, 770), (1225, 850), (1330, 960), (1330, 1300)], 2, (pic.shape[1], pic.shape[0]))
    left = shape([(-50, -50), (725, -50), (725, 1500), (-50, 1500)], 2, (pic.shape[1], pic.shape[0]))
    m = m * (1 - catkin) * (1 - left)
    part = np.s_[180:930, 700:1830]
    half = (1130 * 6 // 10, 750 * 6 // 10)
    ink, q = (np.asarray(Image.fromarray(v[part].astype(np.float32)).resize(half, Image.Resampling.LANCZOS), float) for v in (np.clip(10 + pic * 1.05, 0, 238), m))
    q = np.clip((q - 0.15) / 0.8, 0, 1)
    base = (44 * 0.6, 492 * 0.6)
    room = 60
    ink, q = np.pad(ink, ((room, room), (0, room))), np.pad(q, ((room, room), (0, room)))
    gy, gx = np.mgrid[0 : q.shape[0], 0 : q.shape[1]].astype(float)
    x, y = gx - base[0], gy - base[1] - room
    far, ang, axis = np.hypot(x, y), np.arctan2(y, x), np.radians(-14)
    for k in range(BUDS):
        more = 0.20 * k / (BUDS - 1) * ramp((far - 60) / 420)  # each small leaf turns away from the middle, most at its tip
        a = axis + (ang - axis) / (1 + more)
        sx, sy = base[0] + far * np.cos(a), base[1] + room + far * np.sin(a)
        ok = (sx > 0) & (sy > 0) & (sx < q.shape[1] - 1) & (sy < q.shape[0] - 1) & (np.abs(ang) < 2)
        sx, sy = np.where(ok, sx, gx), np.where(ok, sy, gy)
        one(f"last-leaf-buds-{k:02d}", take(ink, sx, sy) // 4 * 4, take(q, sx, sy), (base[0], base[1] + room))

    ladybird()
    fibres()
    gy, gx = np.mgrid[0:420, 0:20]
    m = np.exp(-(((gx - 10) / 2.6) ** 2)) * np.clip(gy / 330, 0, 1) ** 1.2 * np.clip((420 - gy) / 60, 0, 1)
    one("last-leaf-streak", np.full(m.shape, 226.0), np.where(m < 0.01, 0, m), (10, 210))

    pic, m = load("ladyfly")
    part = np.s_[300:1160, 130:1900]
    gy, gx = np.mgrid[300:1160, 130:1900]
    body = np.clip(blur((((gx - 1052) / 160) ** 2 + ((gy - 660) / 300) ** 2 < 1).astype(float), 6), 0, 1)
    shell = np.clip(blur((gy < 640 + 0.0 * gx).astype(float) * ((gx > 590) & (gx < 1530)), 6), 0, 1)
    solid = np.maximum(body, shell)
    small = (620, 301)
    for k, thin in ((1, 0.62), (2, 0.34)):
        q = m[part] * (solid + (1 - solid) * thin)
        ink, q = (np.asarray(Image.fromarray(v.astype(np.float32)).resize(small, Image.Resampling.LANCZOS), float) for v in (np.clip((pic[part] - 20) * 1.1, 6, 238), q))
        one(f"last-leaf-lady-fly-{k}", ink // 4 * 4, np.clip(q, 0, 1), (323, 127))

    # The hanging drop of `rainhang`, brighter.
    drop = np.asarray(Image.open(ROOT / "assets/rainhang/parts/body.png").convert("LA"), float)
    one("last-leaf-hang", np.clip(96 + drop[..., 0] * 0.85, 0, 246) // 4 * 4, drop[..., 1] / 255, (154, 6))

    still = dict(wet=0.0, frost=0.0, day=0.0, guest=0.0)
    beats = story()
    jobs = [("beechleaf", f"big-{i:04d}", beats[i]["pose"], beats[i]["look"]) for i in chosen()]
    jobs += [("beechsmall", f"small-{i:02d}", p, still) for i, p in enumerate(small_poses()) if i % 3 == 0]
    jobs += [("beechsmall", f"drop-{k:02d}", in_air(k, 28, 0.3), still) for k in range(28)]
    jobs += [("beechleaf", f"fall-{k:02d}", in_air(k, FALLS, 0.33), dict(still, day=1.0)) for k in range(FALLS)]
    for i in chosen():
        if CRACK - 1.2 <= i * STEP < CRACK + 1.2:
            stem_near(f"stem-{i:04d}", beats[i]["pose"], i * STEP >= CRACK)
    print(len(jobs), "pictures of leaves", flush=True)
    with Pool(4) as pool:
        pool.map(picture, jobs, chunksize=4)


if __name__ == "__main__":
    main()
