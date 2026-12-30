"""The last leaf on a twig, for scenes/quiet-last-leaf (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/last_leaf.py

It reads, in ~/.cache/bentfables/sources/walk, two photos from iNaturalist: `beechleaf.jpg` with
`beechleaf-mask.png` (478472855, one beech leaf from the front) and `beechtwig.jpg` (109720514, curled beech
leaves on a twig before the dark).

It writes `last-leaf-twig` (the bare twig before the dark) and `last-leaf-wind-000` and on (the leaf in the wind).

The leaf is a thin sheet in space with the photo on both sides. `Sheet.draw` bends it along its midrib, rolls its
two halves, turns it round its stem and lights it. The scene shows one picture after the other.
"""

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
# The midrib in the photo of the leaf, from the stem to the tip.
RIB = np.array([(474, 645), (474, 672), (480, 780), (495, 910), (510, 1030), (525, 1140), (545, 1240), (562, 1360), (572, 1460), (590, 1560), (603, 1652)], float)
HALF = 370  # the leaf is not wider than this on each side of its midrib, in pixels of the photo
STEM = 95  # the length of the stem
LIGHT = np.array([-0.50, -0.55, 0.67])


class Sheet:
    def __init__(self, size=0.75, over=2):
        self.size, self.over = size, over
        pic = np.asarray(Image.open(SRC / "beechleaf.jpg").convert("L"), float)
        m = np.asarray(Image.open(SRC / "beechleaf-mask.png").convert("L").resize((pic.shape[1], pic.shape[0]), Image.Resampling.BICUBIC), float) / 255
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
        flat = 156 + 1.55 * (near - even) + 2.2 * (pic - near)
        self.tone = np.clip(take(flat, sx, sy), 24, 238)
        # The veins lie deep and the fields between them stand up: read from the light and dark of the photo.
        soft = blur(pic, 7) - blur(pic, 34)
        self.h = take(blur(np.clip(soft, -26, 18), 2), sx, sy) * 0.30 + take(blur(pic, 1) - blur(pic, 5), sx, sy) * 0.10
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

    def draw(self, canvas=(1500, 1500), pin=(750, 260), **pose):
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
        ink = base * light * (1 - 0.35 * deep) + shine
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
FRAME = (330, 120, 1480)  # left, top and width of the stage in the photo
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
    """The photo without its sharp leaves: the dark behind them, soft, and the bare twig with its bud."""
    pic = np.asarray(Image.open(SRC / "beechtwig.jpg").convert("L"), float)
    h, w = pic.shape
    # The dark: only what is dim and out of focus, made soft.
    dim = np.minimum(pic, 34)
    dark = blur(dim, 40) * 0.8
    m = np.maximum.reduce([near_line((h, w), MAIN, (13, 11)), near_line((h, w), SPUR, (12, 11)), near_line((h, w), UP, (12, 11))])
    bud = near_line((h, w), [(222, 922), (236, 952), (254, 990)], (15, 3))
    m = np.maximum(m, bud)
    page = dark * (1 - m) + pic * m
    # Over the place where the leaves hide it the twig goes on: a piece of itself from lower down, turned.
    a0, a1 = np.array((420, 614)) * VIEW, np.array((590, 392)) * VIEW
    b0, b1 = np.array((616, 250)) * VIEW, np.array((655, -30)) * VIEW
    va, vb = a1 - a0, b1 - b0
    turn_ = np.arctan2(vb[1], vb[0]) - np.arctan2(va[1], va[0])
    gx, gy = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
    x, y = gx - b0[0], gy - b0[1]
    sx, sy = a0[0] + x * np.cos(-turn_) - y * np.sin(-turn_), a0[1] + x * np.sin(-turn_) + y * np.cos(-turn_)
    more = near_line((h, w), [(616, 246), (636, 110), (655, -30)], (11, 9))
    return page * (1 - more) + take(pic, sx, sy) * more


SHOW = 1.55  # a scene shows the pictures of the leaf this much larger
LENGTH, STEP = 13.0, 1 / 30


def gusts(t):
    """The wind, from the left. Below 0 it comes from the right."""
    def puff(a, up, hold, down):
        return float(ramp((t - a) / up) * (1 - ramp((t - a - up - hold) / down)))
    w = 0.10 + 0.05 * np.sin(1.1 * t)
    w += 0.45 * puff(1.6, 0.7, 0.5, 1.2) + 1.0 * puff(4.4, 0.5, 2.6, 1.1) + 0.35 * puff(8.6, 0.6, 0.3, 1.3)
    rough = 0.55 * np.sin(5.3 * t) + 0.4 * np.sin(8.9 * t + 1) + 0.3 * np.sin(13.7 * t + 2)
    return w * (1 + 0.38 * rough)


def blow():
    """Swing, turn, bow and flutter of the leaf for each frame. Each follows the wind at its own pace."""
    sub = 40
    swing, turn_, bow, roll = 0.0, -24.0, 16.0, 0.42
    v_swing, v_turn, v_bow, phase = 0.0, 0.0, 0.0, 0.0
    out = []
    for i in range(round(LENGTH / STEP)):
        t = i * STEP
        for j in range(sub):
            d = STEP / sub
            w = gusts(t + j * d)
            face = np.cos(np.radians(turn_))  # the wind has more hold on the open face
            push = 62 * w * (0.55 + 0.45 * abs(face)) - 0.004 * v_swing
            v_swing += (26 * (push - swing) - 2.6 * v_swing) * d
            swing += v_swing * d
            rest = -24 - 58 * min(1, max(0, w)) ** 0.8  # in strong wind it turns its edge to it
            v_turn += (30 * (rest - turn_) - 2.2 * v_turn + 900 * w * np.sin(7.1 * (t + j * d)) * 0.55) * d
            turn_ += v_turn * d
            v_bow += (60 * (16 + 24 * w - bow) - 5.0 * v_bow) * d
            bow += v_bow * d
            phase += (0.9 + 2.6 * abs(w)) * d
            roll += (0.42 + 0.22 * w - roll) * 2.0 * d
        out.append(dict(swing=float(swing), turn=float(turn_), bend=float(bow), tip=float(14 + 6 * gusts(t)), wave=float(3 + 26 * abs(gusts(t))), phase=float(phase), roll=(float(roll) * 0.9, float(roll) * 1.08), twist=float(10 + 0.10 * v_turn)))
    return out


def picture(job):
    i, pose = job
    global SHEET
    if "SHEET" not in globals():
        SHEET = Sheet(size=0.62)
    pose = dict(pose, swing=0)  # the scene swings it, so that a picture can stay for two frames
    ink, m = SHEET.draw(canvas=(1700, 1700), pin=(850, 620), **pose)
    one(f"last-leaf-wind-{i:03d}", np.where(m < 0.03, 0, ink // 7 * 7), m, (850 * SHEET.size, 620 * SHEET.size))
    return i


def main():
    x, y, wide = FRAME
    pic = Image.fromarray(twig().astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=(x, y, x + wide, y + wide * 0.75))
    pic = np.asarray(pic, float)
    noise = blur(np.random.default_rng(7).normal(0, 1, (H // 2, W // 2)), 1)
    noise = np.asarray(Image.fromarray((noise / noise.std() * 2.2).astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC), float)
    write("last-leaf-twig", grey((9 + pic * 1.1 + noise) // 2 * 2), [0, 0])  # the grain hides the steps in the soft dark
    poses, jobs = blow(), []
    last = None
    for i, p in enumerate(poses):
        far = 99 if last is None else max(abs(p["turn"] - last["turn"]), abs(p["bend"] - last["bend"]), 26 * abs(p["phase"] - last["phase"]) * min(1, p["wave"] / 12))
        if far > 2.4:
            jobs.append((i, p))
            last = p
    with Pool(4) as pool:
        done = pool.map(picture, jobs, chunksize=4)
    print(len(done), "pictures of the leaf")


if __name__ == "__main__":
    main()
