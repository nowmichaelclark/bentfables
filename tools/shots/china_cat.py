"""A tabby walks behind the china, for scenes/quiet-china-cat (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/china_cat.py

It reads four photos of one cat on one walk, and their masks (`bent cut mask`), in
~/.cache/bentfables/sources/walk: tabby-<id>.jpg and tabby-<id>-mask.png (iNaturalist observation
414443797 by Sofia Whatsername, CC0, 2048 x 1365 px each). The walk is one photo with four jointed legs. It writes,
all with the pin at the left end of the cat's box on the shelf:

- `china-cat-body-00` to `-19`: head, body and tail in one stride. The shoulders and the hip rise in turn.
- `china-cat-far-00` to `-59`, `china-cat-near-00` to `-59`: the legs behind the body and before it.
- `china-cat-nose-01` to `-12`: the body where it stops, with the head lower and lower. `-up-1` to `-5`: higher.
- `china-cat-ear-1` to `-4`: the near ear turns ahead. `china-cat-low-1` to `-10`: after the fall the ears go back and then the head goes down.
- `china-cat-breath-<where>-1` to `-4`: the flank alone, a little fuller each time, for each place where the cat stands.
- `china-cat-gather-1` to `-9`: the far legs, when the far forepaw comes up beside the near one.
- `china-cat-look-1` to `-3`: the cat stands and looks at us (photo 762952503), its head lower each time.
- `china-cat-cup`, `china-cat-saucer`: the small cup of quiet-china alone, and its saucer without the cup.
- `china-cat-patch`: a piece of the dark wall for the place that the cup of quiet-china always hid.
- `china-cat-moth-0` to `-6`: the moth of quiet-violin (`bow-moth-*`), brighter, its wings shut to open. `-moth-fly-1` to `-3`.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, take  # noqa: E402
from kettle import ROOT, ramp  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
# The four poses: a full step, a forepaw lifted, the legs pass, it stands and looks at us.
ID = {"step": "762952484", "lift": "762952505", "pass": "762952490", "look": "762952503"}
BOX = {"step": (430, 430, 1650, 960)}


def load(pose, box):
    """The fur in the tones of the old shelves, and how much of each pixel is cat."""
    a, b, c, d = box
    pic = np.asarray(Image.open(SRC / f"tabby-{ID[pose]}.jpg").convert("L"), float)
    m = np.asarray(Image.open(SRC / f"tabby-{ID[pose]}-mask.png").convert("L").resize((pic.shape[1], pic.shape[0]), Image.Resampling.BICUBIC), float) / 255
    core = np.clip((blur(m, 1.5) - 0.45) / 0.5, 0, 1)  # inside the edge, so that no light ground stays on it
    sure = np.clip((blur(m, 5) - 0.93) / 0.07, 0, 1)
    # The outermost hairs take their tone from the fur beside them, not from the bright road.
    fur = blur(pic * sure, 7) / np.maximum(blur(sure, 7), 0.02)
    edge = np.clip(1 - blur(sure, 1), 0, 1) * (blur(sure, 7) > 0.05)
    pic = np.where(edge > 0, pic * (1 - edge) + np.minimum(pic, fur * 1.12) * edge, pic)
    return pic[b:d, a:c], core[b:d, a:c]


def tone(a):
    return np.clip((a - 38) / 195, 0, 1.05) ** 1.15 * 192 + 9


def turn(gx, gy, pivot, degrees, weight):
    """Where each point comes from when `weight` of the turn round `pivot` works on it."""
    t = np.radians(degrees) * weight
    x, y = gx - pivot[0], gy - pivot[1]
    return pivot[0] + x * np.cos(t) - y * np.sin(t), pivot[1] + x * np.sin(t) + y * np.cos(t)


def neck(pic, alpha, down):
    """The head of the pose `step` goes down by `down` degrees: the neck bends, then the head nods a little more."""
    h, w = pic.shape
    gx, gy = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
    # The weight of a point depends on where it came from, so it is found in a few rounds.
    sx, sy = gx, gy
    for _ in range(12):
        along = (400 - sx) + 0.35 * (sy - 215)  # from the shoulder to the nose
        bend = ramp(along / 190)
        nod = ramp((along - 175) / 90)
        nx, ny = turn(gx, gy, (385, 215), down * 1.0, bend)
        nx, ny = turn(nx, ny, (238, 190), down * 0.12, nod)
        sx, sy = 0.5 * sx + 0.5 * nx, 0.5 * sy + 0.5 * ny
    return take(pic, sx, sy), take(alpha, sx, sy)


# Everything below is in pixels of the pose `step`, from the corner of its box. The cat looks to the left.
GROUND = 494
# The joints of each leg in the photo: shoulder or hip, elbow or knee, wrist or hock, toes. And its outline.
LEGS = {
    "near_fore": ([(385, 200), (497, 292), (518, 450), (488, 490)], [(395, 235), (460, 215), (500, 245), (522, 292), (534, 330), (542, 508), (460, 508), (460, 478), (492, 440), (478, 380), (450, 334), (415, 325), (395, 300)]),
    "far_fore": ([(345, 215), (262, 318), (128, 452), (72, 484)], [(205, 262), (225, 250), (330, 285), (320, 345), (245, 402), (172, 455), (150, 482), (110, 508), (42, 508), (42, 452), (128, 380), (176, 312)]),
    "near_hind": ([(872, 178), (835, 325), (990, 350), (1012, 474)], [(800, 190), (766, 275), (796, 345), (850, 362), (945, 370), (962, 400), (985, 496), (1045, 496), (1040, 420), (1004, 310), (962, 278), (912, 236), (885, 170)]),
    "far_hind": ([(850, 185), (742, 322), (838, 385), (718, 482)], [(690, 285), (870, 270), (862, 392), (805, 452), (762, 500), (690, 500), (696, 452), (745, 420), (758, 392), (728, 350)]),
}
BODY = [(60, 60), (60, 240), (96, 254), (130, 266), (165, 268), (206, 272), (262, 307), (300, 320), (400, 318), (450, 320), (530, 306), (560, 322), (700, 328), (760, 330), (800, 338), (850, 318), (890, 275), (908, 238), (945, 268), (1000, 302), (1060, 330), (1180, 320), (1180, 60)]
STRIDE = 585.0  # how far the cat goes with one full stride
DOWN = 0.65  # the part of a stride in which a paw stands
FIRST = {"near_hind": 0.0, "near_fore": 0.20, "far_hind": 0.5, "far_fore": 0.70}  # when each paw comes down
FRONT = {"near_hind": 682.0, "far_hind": 690.0, "near_fore": 140.0, "far_fore": 118.0}  # where its toes come down


def outline(points, soft, shape_):
    from flax import shape
    return shape(points, soft, (shape_[1], shape_[0]))


def direction(degrees):
    """0 is to the left (ahead), 90 is down."""
    t = np.radians(degrees)
    return np.array([-np.cos(t), np.sin(t)])


def curve(phase, points):
    """A smooth line through (phase, value) that closes after 1."""
    p = np.array(points, float)
    xs, ys = np.concatenate([p[:, 0] - 1, p[:, 0], p[:, 0] + 1]), np.tile(p[:, 1], 3)
    i = np.searchsorted(xs, phase, "right") - 1
    u = (phase - xs[i]) / (xs[i + 1] - xs[i])
    slope = [(ys[j + 1] - ys[j - 1]) / (xs[j + 1] - xs[j - 1]) for j in (i, i + 1)]
    d = xs[i + 1] - xs[i]
    return (1 + 2 * u) * (1 - u) ** 2 * ys[i] + u * (1 - u) ** 2 * d * slope[0] + u * u * (3 - 2 * u) * ys[i + 1] + u * u * (u - 1) * d * slope[1]


def leg_pose(leg, phase):
    """Where the four joints are when the leg is at `phase` of its own stride (0: the paw comes down)."""
    src = np.array(LEGS[leg][0], float)
    long = [np.hypot(*(src[i + 1] - src[i])) for i in range(3)]
    fore = "fore" in leg
    travel = STRIDE * DOWN
    if phase < DOWN:
        x, y = FRONT[leg] + STRIDE * phase, 0.0
    else:
        u = (phase - DOWN) / (1 - DOWN)
        x = FRONT[leg] + travel * (1 - (u * u * (3 - 2 * u) * 0.75 + u * 0.25))
        y = (52 if fore else 40) * np.sin(np.pi * u**0.85) ** 1.3
    toe = np.array([x, GROUND - 8 - y])
    if fore:  # the paw: flat, then it rolls off, hangs back, and reaches
        paw = curve(phase, [(0, 24), (0.10, 42), (0.40, 55), (0.58, 78), (0.66, 105), (0.76, 150), (0.86, 95), (0.95, 32)])
    else:
        paw = curve(phase, [(0, 42), (0.12, 46), (0.40, 62), (0.58, 88), (0.66, 102), (0.76, 92), (0.88, 58), (0.96, 42)])
    wrist = toe - direction(paw) * long[2]
    root = src[0].copy()
    middle = FRONT[leg] + travel / 2
    root[0] += (0.26 if fore else 0.10) * (x - middle) + (-20 if leg == "near_fore" else 0)
    gap = wrist - root
    d = np.hypot(*gap)
    most = (long[0] + long[1]) * 0.995
    if d > most:
        root = wrist - gap / d * most
        gap, d = wrist - root, most
    c = np.clip((long[0] ** 2 + d**2 - long[1] ** 2) / (2 * long[0] * d), -1, 1)
    base, spread = np.arctan2(gap[1], gap[0]), np.arccos(c)
    angle = base + (-spread if fore else spread)  # elbows point back, knees point ahead
    joint = root + long[0] * np.array([np.cos(angle), np.sin(angle)])
    return np.array([root, joint, wrist, toe])


def reach(pose, toe):
    """The far forepaw stands at `toe`; the paw keeps its slope of `pose`, and shoulder and elbow follow."""
    src = np.array(LEGS["far_fore"][0], float)
    long = [np.hypot(*(src[i + 1] - src[i])) for i in range(3)]
    wrist = toe - (pose[3] - pose[2])
    root = src[0] + np.array([0.26 * (toe[0] - 308), 0])
    gap = wrist - root
    d = np.hypot(*gap)
    if d > (long[0] + long[1]) * 0.995:
        root, d = wrist - gap / d * (long[0] + long[1]) * 0.995, (long[0] + long[1]) * 0.995
        gap = wrist - root
    angle = np.arctan2(gap[1], gap[0]) - np.arccos(np.clip((long[0] ** 2 + d**2 - long[1] ** 2) / (2 * long[0] * d), -1, 1))
    return np.array([root, root + long[0] * np.array([np.cos(angle), np.sin(angle)]), wrist, toe])


NET = 4  # the bending is found on a net of this many pixels


def bend(pic, alpha, src, dst):
    """A leg from the joints `src` to the joints `dst`: each bone turns, and the fur between two bones shares both turns."""
    src, dst = np.array(src, float), np.array(dst, float)
    h, w = pic.shape
    a, b = (int(max(0, v - 130) // NET * NET) for v in dst.min(0))
    c, d = min(w, int(dst[:, 0].max()) + 130), min(h, int(dst[:, 1].max()) + 60)
    fine_x, fine_y = np.arange(c - a)[None, :] / NET * np.ones((d - b, 1)), np.arange(d - b)[:, None] / NET * np.ones((1, c - a))
    tx, ty = np.meshgrid(np.arange(a, c + NET, NET, dtype=float), np.arange(b, d + NET, NET, dtype=float))
    turns, unit = [], []
    for i in range(3):
        s, t = src[i + 1] - src[i], dst[i + 1] - dst[i]
        turns.append(np.arctan2(t[1], t[0]) - np.arctan2(s[1], s[0]))
        unit.append(s / np.hypot(*s))

    def forward(x, y):
        w = [np.ones_like(x), np.zeros_like(x), np.zeros_like(x)]
        for i, r in ((1, 34.0), (2, 17.0)):
            way = unit[i - 1] + unit[i]
            way = way / np.hypot(*way)
            g = ramp((((x - src[i][0]) * way[0] + (y - src[i][1]) * way[1]) / r + 1) / 2)
            for j in range(i):
                w[j] = w[j] * (1 - g)
            w[i] = g
        ox, oy = 0, 0
        for i in range(3):
            co, si = np.cos(turns[i]), np.sin(turns[i])
            px, py = x - src[i][0], y - src[i][1]
            ox = ox + w[i] * (dst[i][0] + px * co - py * si)
            oy = oy + w[i] * (dst[i][1] + px * si + py * co)
        return ox, oy

    best, ink = np.zeros((d - b, c - a)), np.zeros((d - b, c - a))
    for i in range(3):
        co, si = np.cos(-turns[i]), np.sin(-turns[i])
        px, py = tx - dst[i][0], ty - dst[i][1]
        x, y = src[i][0] + px * co - py * si, src[i][1] + px * si + py * co
        for _ in range(9):
            fx, fy = forward(x, y)
            ex, ey = tx - fx, ty - fy
            x, y = x + 0.85 * (ex * co - ey * si), y + 0.85 * (ex * si + ey * co)
        fx, fy = forward(x, y)
        good = take(ramp((4 - np.hypot(tx - fx, ty - fy)) / 3), fine_x, fine_y)
        x, y = take(x, fine_x, fine_y), take(y, fine_x, fine_y)
        far = np.full(x.shape, 1e9)  # only fur near a bone belongs to the leg
        for j in range(3):
            px, py = x - src[j][0], y - src[j][1]
            long = np.hypot(*(src[j + 1] - src[j]))
            u = np.clip((px * unit[j][0] + py * unit[j][1]) / long, 0, 1.25) * long
            far = np.minimum(far, np.hypot(px - u * unit[j][0], py - u * unit[j][1]))
        m = take(alpha, x, y) * good * ramp((100 - far) / 12)
        more = m > best
        best, ink = np.where(more, m, best), np.where(more, take(pic, x, y), ink)
    full, cover = np.zeros((h, w)), np.zeros((h, w))
    full[b:d, a:c], cover[b:d, a:c] = ink, best
    return full, cover


# Each whisker as three points along it in the photo.
WHISKERS = [[(128, 266), (137, 308), (144, 349)], [(131, 268), (142, 303), (152, 334)], [(135, 270), (158, 318), (184, 361)],
            [(140, 270), (170, 297), (200, 320)], [(143, 270), (164, 287), (191, 313)], [(106, 262), (103, 276), (101, 288)]]
LOOK_WHISKERS = [[(970, 698), (945, 728), (912, 754)], [(974, 701), (955, 736), (935, 769)], [(1038, 700), (1056, 732), (1079, 760)], [(1035, 702), (1051, 734), (1067, 757)]]


def whiskers(pic, lines, pad=0):
    """How much of each pixel is whisker. The way is read from the photo, and a whisker gets thin at its end."""
    out = np.zeros(pic.shape)
    for p0, p1, p2 in np.array(lines, float) + pad:
        mid = 2 * p1 - (p0 + p2) / 2
        for u in np.linspace(0, 1, 260):
            x, y = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * mid + u * u * p2
            i, j = int(x), int(y)
            yy, xx = np.mgrid[j - 2 : j + 4, i - 2 : i + 4]
            out[j - 2 : j + 4, i - 2 : i + 4] = np.maximum(out[j - 2 : j + 4, i - 2 : i + 4], np.clip(1.25 - 0.5 * u - np.hypot(xx - x, yy - y), 0, 1) * (0.75 - 0.5 * u))
    return out


class Cat:
    """The cat in layers. `draw` gives one picture of it."""

    def __init__(self):
        pic, alpha = load("step", BOX["step"])
        pad = 90  # room for the paws behind and ahead, and for the ears
        self.pad = pad
        pic, alpha = np.pad(pic, pad, "edge"), np.pad(alpha, pad)
        self.pic, self.alpha, self.shape = pic, alpha, pic.shape
        y = np.arange(pic.shape[0])[:, None] - pad
        self.masks = {}
        for leg, (_, line) in LEGS.items():
            hard = outline([(px + pad, py + pad) for px, py in line], 2, pic.shape)
            if leg == "near_fore":
                soft = outline([(px + pad, py + pad) for px, py in line], 16, pic.shape)
                t = ramp((y - 285) / 40)
                hard = soft * (1 - t) * ramp((y - 215) / 70) + hard * t
            if leg == "near_hind":
                soft = outline([(px + pad, py + pad) for px, py in line], 20, pic.shape)
                x = np.arange(pic.shape[1])[None, :] - pad
                t = np.maximum(ramp((y - 335) / 25), ramp((x - 940) / 30))
                hard = soft * (1 - t) + hard * t
            if leg == "far_hind":
                soft = outline([(px + pad, py + pad) for px, py in line], 14, pic.shape)
                t = ramp((y - 340) / 50)
                hard = soft * (1 - t) + hard * t
            self.masks[leg] = hard * alpha
        self.body = outline([(px + pad, py + pad) for px, py in BODY], 5, pic.shape) * alpha
        hair = whiskers(pic, WHISKERS, pad)
        self.pic = pic * (1 - hair) + 225 * hair
        self.body = np.maximum(self.body, hair)

    def legs(self, names, phase, other=None):
        """other: joints for a leg that does not follow the stride."""
        other = other or {}
        page, cover = np.zeros(self.shape), np.zeros(self.shape)
        if "far_fore" in names:  # the soft shade under all four paws
            h, w = self.shape
            gx, gy = np.arange(w)[None, :], np.arange(h)[:, None]
            for name in LEGS:
                x, y = other.get(name, leg_pose(name, (phase - FIRST[name]) % 1))[3] + self.pad
                near = np.clip(1 - (GROUND - 8 + self.pad - y) / 45, 0, 1)
                cover = np.maximum(cover, 0.6 * near * np.exp(-(((gx - x - 14) / 52) ** 2) - (((gy - GROUND - self.pad - 3) / 7) ** 2)))
        for name in names:
            dst = other.get(name, leg_pose(name, (phase - FIRST[name]) % 1)) + self.pad
            ink, m = bend(self.pic, self.masks[name], np.array(LEGS[name][0], float) + self.pad, dst)
            m = np.clip(m, 0, 1)
            page, cover = page * (1 - m) + ink * {"far_hind": 0.80, "far_fore": 0.86}.get(name, 1.0) * m, cover * (1 - m) + m
        return page / np.maximum(cover, 1e-3), cover

    def trunk(self, phase, down=0.0, ear=0.0, breath=0.0):
        """Head, body and tail. A shoulder blade stands highest when its paw carries the weight."""
        h, w = self.shape
        gx, gy = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
        x, y = gx - self.pad, gy - self.pad
        turn_ = 2 * np.pi * phase
        blade = 9.0 * np.cos(turn_ - 2 * np.pi * 0.50) * np.exp(-(((x - 395) / 85) ** 2) - (((y - 110) / 120) ** 2))
        hip = 6.0 * np.cos(turn_ - 2 * np.pi * 0.33) * np.exp(-(((x - 830) / 130) ** 2) - (((y - 120) / 130) ** 2))
        head = 2.5 * np.cos(2 * turn_ - 0.6) * ramp((330 - x) / 200)
        tail = ramp((x - 930) / 240)
        up = blade + hip + head + 13 * tail**1.4 * np.sin(turn_ - 0.8) + 2.0 * np.cos(2 * turn_)
        if breath:  # the flank gets fuller: down at the belly, a little to both sides
            g = np.exp(-(((x - 640) / 105) ** 2) - (((y - 235) / 85) ** 2))
            gx, gy = gx - breath * 0.5 * g * (x - 640) / 105, gy - breath * g * (0.35 + 0.65 * ramp((y - 170) / 120))
        pic, m = take(self.pic, gx, gy + up), take(self.body, gx, gy + up)
        if ear:  # the near ear turns round its foot, ahead (+) or back (-), and gets narrower
            fx, fy = 189 + self.pad, 172 + self.pad
            gx, gy = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
            sx, sy = gx, gy
            for _ in range(10):
                g = ramp((fy - 4 - sy) / 26) * ramp((sx - fx + 38) / 14) * ramp((fx + 38 - sx) / 14)
                a = np.radians(ear) * g
                x, y = gx - fx, gy - fy
                nx, ny = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
                nx, ny = fx + nx * (1 + 0.010 * abs(ear) * g), fy + ny * (1 + (0.008 * -ear if ear < 0 else 0) * g)
                sx, sy = 0.5 * sx + 0.5 * nx, 0.5 * sy + 0.5 * ny
            # Behind the ear the nape stands still.
            nape = m * ramp((np.arange(w)[None, :] - fx - 20) / 9)
            ink, n = take(pic, sx, sy), take(m, sx, sy)
            both = n + nape * (1 - n)
            pic, m = (ink * n + pic * nape * (1 - n)) / np.maximum(both, 1e-3), both
        if down:
            big = np.s_[self.pad :, self.pad :]
            q, n = pic.copy(), m.copy()
            q[big], n[big] = neck(pic[big], m[big], down)
            pic, m = q, n
        return pic, m


SCALE = 540 / STRIDE  # stage pixels for one pixel of the photo: 9 px for each of the 60 pictures of a stride
FRAMES, TRUNKS, NODS, STOP, NOD = 60, 20, 12, 0.5, 19.0
AFTER = 0.2  # where in the stride the quick step ends


def main():
    cat = Cat()
    h, w = cat.shape
    size = (round(w * SCALE), round(h * SCALE))
    rng = np.random.default_rng(1844)
    grain = blur(rng.normal(0, 1, (size[1], size[0])), 1)
    grain = grain / grain.std() * 5.0  # like the grain of the old print
    pin = (round(cat.pad * SCALE), round((cat.pad + GROUND) * SCALE))

    def save(name, ink, m):
        ink = tone(ink)
        ink = np.asarray(Image.fromarray(ink.astype(np.float32)).resize(size, Image.Resampling.BICUBIC), float) + grain
        m = np.clip(np.asarray(Image.fromarray(m.astype(np.float32)).resize(size, Image.Resampling.BICUBIC), float), 0, 1)
        clear = m < 0.03
        la = Image.merge("LA", (grey(np.where(clear, 0, ink // 5 * 5)), grey(np.where(clear, 0, m * 255 // 5 * 5))))
        box = la.getchannel("A").getbbox()
        d = ROOT / "assets" / f"china-cat-{name}"
        (d / "parts").mkdir(parents=True, exist_ok=True)
        la.crop(box).save(d / "parts/body.png", optimize=True)
        at = [pin[0] - box[0], pin[1] - box[1]]
        part = {"name": "body", "file": "parts/body.png", "pin": at, "at": at, "z": 1}
        (d / f"china-cat-{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": f"china-cat-{name}", "parts": [part]}, indent=2) + "\n")

    for i in range(TRUNKS):
        save(f"body-{i:02d}", *cat.trunk(i / TRUNKS))
    for i in range(1, NODS + 1):
        save(f"nose-{i:02d}", *cat.trunk(STOP, NOD * i / NODS))
    for i in range(1, 6):
        save(f"up-{i}", *cat.trunk(STOP, -2.4 * i))
    for i in range(1, 5):
        save(f"ear-{i}", *cat.trunk(STOP, 0, 5.5 * i))
    for i in range(1, 11):  # the ears are back after 3 pictures, then the head goes down
        save(f"low-{i}", *cat.trunk(AFTER, 13.0 * float(ramp((i - 3) / 7)), -9.0 * min(i, 3)))
    x, y = np.arange(w)[None, :] - cat.pad, np.arange(h)[:, None] - cat.pad
    window = ramp((x - 470) / 60) * ramp((790 - x) / 60) * ramp((y - 125) / 50)
    for where, phase in (("cup", STOP), ("after", AFTER)):
        for i in range(1, 5):
            ink, m = cat.trunk(phase, breath=1.5 * i)
            save(f"breath-{where}-{i}", ink, m * window)
    foot = leg_pose("far_fore", (AFTER - FIRST["far_fore"]) % 1)
    for i in range(1, 10):
        u = i / 9
        g = u * u * (3 - 2 * u)
        pose = leg_pose("far_fore", DOWN + (1 - DOWN) * min(u, 0.999) * 0.98 if i < 9 else 0.05)
        toe = foot[3] * (1 - g) + np.array([172.0, GROUND - 8]) * g - np.array([0, 34 * np.sin(np.pi * u) ** 1.2])
        save(f"gather-{i}", *cat.legs(("far_hind", "far_fore"), AFTER, {"far_fore": reach(pose, toe)}))
    for i in range(FRAMES):
        save(f"far-{i:02d}", *cat.legs(("far_hind", "far_fore"), i / FRAMES))
        save(f"near-{i:02d}", *cat.legs(("near_hind", "near_fore"), i / FRAMES))

    # It looks at us. This photo was taken from nearer, so it is made smaller, and the head goes under the upper shelf.
    a, b, c, d = 860, 440, 1800, 1070
    pic, m = load("look", (a, b, c, d))
    hair = whiskers(np.zeros((1365, 2048)), LOOK_WHISKERS)[b:d, a:c]
    pic, m = pic * (1 - hair) + 225 * hair, np.maximum(m, hair)
    gx, gy = np.arange(c - a)[None, :] * np.ones((d - b, 1)), np.arange(d - b)[:, None] * np.ones((1, c - a))
    for i in range(1, 4):
        go = 34 + 9 * i
        sy = gy
        for _ in range(8):
            sy = gy - go * (1 - ramp((gx - 230) / 210)) * (1 - ramp((sy - 235) / 210))
        k = 0.84
        s = (round((c - a) * k), round((d - b) * k))
        ink, q = (Image.fromarray(v.astype(np.float32)).resize(s, Image.Resampling.LANCZOS) for v in (tone(take(pic, gx, sy)), take(m, gx, sy)))
        ink, q = np.asarray(ink, float) + grain[: s[1], : s[0]], np.clip(np.asarray(q, float), 0, 1)
        one(f"china-cat-look-{i}", np.where(q < 0.03, 0, ink // 5 * 5), q, (70 * k, 608 * k))

    # Its flank in the look, on the last picture of it.
    go = 34 + 9 * 3
    sy = gy
    for _ in range(8):
        sy = gy - go * (1 - ramp((gx - 230) / 210)) * (1 - ramp((sy - 235) / 210))
    for i in range(1, 4):
        g = np.exp(-(((gx - 500) / 100) ** 2) - (((gy - 285) / 85) ** 2))
        px, py = gx - 0.8 * i * g * (gx - 500) / 100, sy - 1.6 * i * g
        window = ramp((gx - 340) / 60) * ramp((670 - gx) / 60) * ramp((gy - 175) / 50)
        ink, q = (Image.fromarray(v.astype(np.float32)).resize(s, Image.Resampling.LANCZOS) for v in (tone(take(pic, px, py)), take(m, px, py) * window))
        ink, q = np.asarray(ink, float) + grain[: s[1], : s[0]], np.clip(np.asarray(q, float), 0, 1)
        one(f"china-cat-breath-look-{i}", np.where(q < 0.03, 0, ink // 5 * 5), q, (70 * k, 608 * k))

    # The cup alone, and the saucer without it: the far side of the bowl goes on between its two ends.
    rig = {p["name"]: p for p in json.loads((ROOT / "assets/china-pieces/china-pieces.rig.json").read_text())["parts"]}
    for name in ("cup", "saucer"):
        p = rig[f"{name}_5"]
        la = Image.open(ROOT / "assets/china-pieces" / p["file"]).convert("LA")
        ink, q = (np.asarray(la.getchannel(i), float).copy() for i in (0, 1))
        if name == "saucer":
            h, w = ink.shape
            x0, y0 = p["at"][0] - p["pin"][0], p["at"][1] - p["pin"][1]
            x, y = np.arange(w)[None, :] + x0, np.arange(h)[:, None] + y0
            u = np.clip((x - 1047) / 142.0, -1, 1)
            back, front = 1405 - 2.5 * np.sqrt(1 - u**2), 1406 + 18 * np.sqrt(1 - u**2)
            hole = ramp((x - 948) / 14) * ramp((1128 - x) / 14)
            inner = ramp((y - back) / 3 + 0.5) * ramp((front - y) / 3 + 0.5) * hole
            deep = np.clip((y - back) / (front - back), 0, 1)
            noise = np.random.default_rng(5).normal(0, 1, ink.shape)
            fill = 112 + 46 * deep + 13 * blur(noise, 1) / blur(noise, 1).std()
            ink = ink * (1 - inner) + fill * inner
            above = ramp((back - y) / 3 + 0.5) * hole
            q = np.maximum(q * (1 - above), 255 * inner)
        else:  # its foot is round, and nothing of the saucer goes with it
            h, w = ink.shape
            x, y = np.arange(w)[None, :] + p["at"][0] - p["pin"][0], np.arange(h)[:, None] + p["at"][1] - p["pin"][1]
            u = np.clip((x - 1032) / 82.0, -1, 1)
            foot = 1410 + 15 * np.sqrt(1 - u**2)
            low = ramp((y - 1394) / 4)
            side = ramp((x - 950) / 4) * ramp((1114 - x) / 4)
            q = q * (1 - low * (1 - side)) * ramp((foot - y) / 3 + 0.5)
        one(f"china-cat-{name}", ink, q / 255, p["pin"])

    wall = np.asarray(Image.open(ROOT / "assets/china-shelves/parts/body.png").convert("L"), float)
    gx, gy = np.arange(150)[None, :], np.arange(90)[:, None]
    soft = np.minimum.reduce([ramp((gx + 0 * gy) / 20), ramp((149 - gx + 0 * gy) / 20), ramp((gy + 0 * gx) / 20), ramp((89 - gy + 0 * gx) / 20)])
    one("china-cat-patch", wall[1240:1330, 1110:1260], soft, (0, 0))

    def moth(name):
        la = Image.open(ROOT / f"assets/bow-moth-{name}/parts/body.png").convert("LA")
        ink, q = np.asarray(la.getchannel(0), float), np.asarray(la.getchannel(1), float) / 255
        return np.clip(ink * 1.16 + 10, 0, 232), q

    size = 360
    gx, gy = np.arange(size)[None, :] * np.ones((size, 1)), np.arange(size)[:, None] * np.ones((1, size))
    joint = np.array([200 + 31, 300 - 103], float)  # where the wings grow, when the feet stand at (200, 300)
    for i in range(7):
        o = i / 6
        page, cover = np.zeros((size, size)), np.zeros((size, size))
        for name, pivot, at, turn_, sx, sy in (("wing-far", (154, 106), joint, 5 + 22 * o, 0.95, 0.97), ("body", (105, 206), (200, 300), 0, 1, 1), ("wing", (154, 106), joint, -16 * o, 0.97, 0.95 - 0.33 * o)):
            ink, q = moth(name)
            ink, q = np.pad(ink, 3, "edge"), np.pad(q, 3)
            co, si = np.cos(np.radians(-turn_)), np.sin(np.radians(-turn_))
            x, y = gx - at[0], gy - at[1]
            px, py = (x * co - y * si) / sx + pivot[0] + 3, (x * si + y * co) / sy + pivot[1] + 3
            q = take(q, px, py)
            page, cover = page * (1 - q) + take(ink, px, py) * q, cover * (1 - q) + q
        one(f"china-cat-moth-{i}", page / np.maximum(cover, 1e-3), cover, (200, 300))
    for i, at in ((1, (166, 114)), (2, (150, 162)), (3, (136, 166))):
        ink, q = moth(f"fly-{i}")
        one(f"china-cat-moth-fly-{i}", ink, np.clip(q * 1.25, 0, 1), at)


if __name__ == "__main__":
    main()
