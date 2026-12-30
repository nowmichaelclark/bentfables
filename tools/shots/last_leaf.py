"""The last leaf on a twig, for scenes/quiet-last-leaf (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/last_leaf.py

It reads, in ~/.cache/bentfables/sources/walk, photos from iNaturalist and their masks (`bent cut mask`):
`beechleaf.jpg` (478472855, our leaf, and the shut bud over it), `beechsmall.jpg` (254028419, the small leaf),
`beechtwig.jpg` (109720514, the twig), `beechbud.jpg` (277000104, a bud that opens), `ladywalk.jpg` (181545528) and
`ladyfly.jpg` (375875537, a ladybird), and for the seasons behind them `mistwood.jpg` (500466647), `snowwood.jpg`
(477758590) and `springwood.jpg` (206152134).

A leaf is a thin sheet in space with the photo on both sides. `Sheet.draw` bows it along its midrib, rolls its two
halves, turns it round its stem and lights it. `story()` moves the big leaf through the whole scene: a small
simulation of wind, weight and its own stubbornness. It writes, all as `last-leaf-*`:

- `big-<n>`: our leaf in the frame n of the scene, when it looks different from the picture before.
- `small-<n>`: the small leaf in one gust, `drop-<n>`: the small leaf turning in the air, `fall-<n>`: our leaf in the air.
- `twig`, `spur`: the bare twig and its short side branch, which gives on its own. `mist`, `rain`, `frost`, `spring`: the seasons.
- `hang`, `bud`, `buds`, `lady`, `lady-fly-1`, `lady-fly-2`.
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

    def draw(self, canvas=(1500, 1500), pin=(750, 260), wet=0.0, frost=0.0, day=0.0, guest=0.0, **pose):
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
        if guest:  # a shade in the curl that one can overlook
            g = np.exp(-(((self.b[:, None] - 585) / 62) ** 4) - (((self.a[None, :] + 40) / 48) ** 4))
            base = base * (1 - 0.8 * guest * g * ~back)
        base = base * (1 - 0.30 * wet)
        light = light + day * (0.16 + 0.30 * np.clip(-lit, 0, 1))  # in spring the light comes through the leaf
        ink = base * light * (1 - 0.35 * deep) + shine * (1 + 2.6 * wet)
        if frost:
            white = np.clip(frost * (0.12 + 1.9 * self.rime + 0.10 * np.clip(self.h, 0, 4)) * self.skin, 0, 0.97)
            ink = 0.82 * ink * (1 - white) + (196 + 52 * np.clip(lit, 0, 1)) * white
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
        page, cover = page.reshape(h, w), cover.reshape(h, w)
        self.stem(page, cover, k, pin, x, y, z)
        o = self.over
        page, cover = (v[: h // o * o, : w // o * o].reshape(h // o, o, w // o, o).mean((1, 3)) for v in (page * cover, cover))
        return page / np.maximum(cover, 1e-3), cover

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
SHOW, SIZE = 1.8, 0.711  # a scene shows the pictures of the big leaf this much larger than they are; its size against the photo
CUTS = {"mist": 0.0, "two": 13.0, "rain": 29.0, "storm": 40.5, "frost": 53.0, "spring": 61.0, "last": 77.0}
LETGO, LENGTH, STEP = 79.6, 90.0, 1 / 30
CRACK, DROP, FLIES = 48.4, 36.4, 74.4  # the stem gives; the drop falls; the ladybird leaves and pushes the leaf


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
            goal = {"mist": 0.42 + 0.22 * abs(w), "two": 0.42, "rain": 0.40 - 0.16 * load_, "storm": 0.48 + 0.2 * abs(w), "frost": 1.02, "spring": 0.92 - 0.34 * float(ramp((u - 70.5) / 4)), "last": 0.58}[name]
            if name == "storm" and u > 48.8:
                goal = 1.02
            q["roll"] += (goal - q["roll"]) * 2.0 * d
            q["vm"] += (90 * (0.55 * w - q["main"]) - 3.0 * q["vm"]) * d
            q["main"] += q["vm"] * d
            q["vp"] += (150 * (-3.2 * w + 7.0 * load_ - q["spur"]) - 3.4 * q["vp"]) * d
            q["spur"] += q["vp"] * d
        w = wind(t)
        load_ = float(ramp((t - 30.5) / (DROP - 30.5))) if 29 <= t < DROP else 0.0
        stir = sum(puff(t, a, 0.15, b, 0.5) for a, b in ((64.8, 0.5), (67.0, 0.7), (69.0, 1.0)))
        out.append(dict(
            pose=dict(turn=q["turn"], bend=q["bow"], tip=14 + 6 * abs(w) - 24 * load_, wave=3 + 26 * abs(w), phase=q["phase"], roll=(q["roll"] * 0.9, q["roll"] * 1.08), twist=10 + 0.08 * q["vt"]),
            look=dict(wet=1.0 if name == "rain" else 0.0, frost=1.0 if name == "frost" else 0.0, day=1.0 if name in ("spring", "last") else 0.0, guest=1.0 if name in ("storm", "frost") and t > 48 else 0.0),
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
        if far > 1.25 and (not out or i - out[-1] > 1 or last["name"] != f["name"]):
            out.append(i)
            last = f
    return out


def picture(job):
    kind, name, pose, look = job
    global SHEETS
    if "SHEETS" not in globals():
        SHEETS = {}
    if kind not in SHEETS:
        SHEETS[kind] = Sheet(kind, size=SIZE if kind == "beechleaf" else 0.5)
    sheet = SHEETS[kind]
    ink, m = sheet.draw(canvas=(1900, 1900), pin=(950, 700), **pose, **look)
    one(f"last-leaf-{name}", np.where(m < 0.03, 0, ink // 8 * 8), m, (950 * sheet.size, 700 * sheet.size))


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
    one("last-leaf-buds", ink // 4 * 4, np.clip((q - 0.15) / 0.8, 0, 1), (44 * 0.6, 492 * 0.6))

    # The ladybird: from the side on its way (its legs are drawn), and with open wings.
    pic, m = load("ladywalk")
    part = np.s_[600:1130, 590:1190]
    ink, q = np.clip(255 * (np.clip(pic[part] - 24, 0, 231) / 231) ** 0.62, 6, 238), np.clip((blur(m[part], 1) - 0.4) / 0.4, 0, 1)
    gy, gx = np.mgrid[600:1130, 590:1190]
    legs = np.zeros(ink.shape)
    for x0, x1, x2 in ((760, 725, 700), (860, 852, 836), (985, 1010, 1030)):
        for (px, py), (qx, qy) in (((x0, 1010), (x1, 1062)), ((x1, 1062), (x2, 1092))):
            u = np.clip(((gx - px) * (qx - px) + (gy - py) * (qy - py)) / ((qx - px) ** 2 + (qy - py) ** 2), 0, 1)
            legs = np.maximum(legs, np.clip(9.5 - np.hypot(gx - px - u * (qx - px), gy - py - u * (qy - py)), 0, 1))
    ink, q = ink * q + 14 * (1 - q), np.maximum(q, legs)
    small = (420, 371)
    ink, q = (np.asarray(Image.fromarray(v.astype(np.float32)).resize(small, Image.Resampling.LANCZOS), float) for v in (ink, q))
    one("last-leaf-lady", ink // 4 * 4, np.clip(q, 0, 1), (203, 344))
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
    jobs += [("beechsmall", f"small-{i:02d}", p, still) for i, p in enumerate(small_poses()) if i % 2 == 0]
    jobs += [("beechsmall", f"drop-{k:02d}", in_air(k, 28, 0.3), still) for k in range(28)]
    jobs += [("beechleaf", f"fall-{k:02d}", in_air(k, 40, 0.56), dict(still, day=1.0)) for k in range(40)]
    print(len(jobs), "pictures of leaves", flush=True)
    with Pool(4) as pool:
        pool.map(picture, jobs, chunksize=4)


if __name__ == "__main__":
    main()
