"""A tabby walks behind the china, for scenes/quiet-china-cat (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/china_cat.py

It reads four photos of one cat on one walk, and their masks (`bent cut mask`), in
~/.cache/bentfables/sources/walk: tabby-<id>.jpg and tabby-<id>-mask.png (iNaturalist observation
414443797 by Sofia Whatsername, CC0, 2048 x 1365 px each). The walk is one photo with four jointed legs. It writes,
all with the pin at the left end of the cat's box on the shelf:

- `china-cat-body-00` to `-19`: head, body and tail in one stride. The shoulders and the hip rise in turn.
- `china-cat-far-00` to `-59`, `china-cat-near-00` to `-59`: the legs behind the body and before it.
- `china-cat-nose-01` to `-12`: the body where it stops, with the head lower and lower.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, take  # noqa: E402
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
            self.masks[leg] = hard * alpha
        self.body = outline([(px + pad, py + pad) for px, py in BODY], 5, pic.shape) * alpha

    def legs(self, names, phase):
        page, cover = np.zeros(self.shape), np.zeros(self.shape)
        for name in names:
            dst = leg_pose(name, (phase - FIRST[name]) % 1) + self.pad
            ink, m = bend(self.pic, self.masks[name], np.array(LEGS[name][0], float) + self.pad, dst)
            m = np.clip(m, 0, 1)
            page, cover = page * (1 - m) + ink * {"far_hind": 0.80, "far_fore": 0.86}.get(name, 1.0) * m, cover * (1 - m) + m
        return page / np.maximum(cover, 1e-3), cover

    def trunk(self, phase, down=0.0):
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
        pic, m = take(self.pic, gx, gy + up), take(self.body, gx, gy + up)
        if down:
            big = np.s_[self.pad :, self.pad :]
            q, n = pic.copy(), m.copy()
            q[big], n[big] = neck(pic[big], m[big], down)
            pic, m = q, n
        return pic, m

    def draw(self, phase=None, joints=None, down=0.0, bob=0.0):
        """joints: the four joints of each leg, else they come from the phase of the stride."""
        h, w = self.shape
        page, cover = np.zeros((h, w)), np.zeros((h, w))

        def lay(ink, m, light=1.0):
            nonlocal page, cover
            page = page * (1 - m) + ink * light * m
            cover = cover * (1 - m) + m

        def leg(name):
            dst = joints[name] if joints else leg_pose(name, (phase - FIRST[name]) % 1)
            dst = np.array(dst, float) + self.pad
            src = np.array(LEGS[name][0], float) + self.pad
            return bend(self.pic, self.masks[name], src, dst)

        lay(*leg("far_hind"), 0.80)
        lay(*leg("far_fore"), 0.86)
        pic, m = self.pic, self.body
        if down:
            big = np.s_[self.pad :, self.pad :]
            q, n = pic.copy(), m.copy()
            q[big], n[big] = neck(pic[big], m[big], down)
            pic, m = q, n
        if bob:
            gx, gy = np.arange(w)[None, :] * np.ones((h, 1)), np.arange(h)[:, None] * np.ones((1, w))
            pic, m = take(pic, gx, gy - bob), take(m, gx, gy - bob)
        lay(pic, m)
        lay(*leg("near_hind"))
        lay(*leg("near_fore"))
        return page / np.maximum(cover, 1e-3), cover


SCALE = 540 / STRIDE  # stage pixels for one pixel of the photo: 9 px for each of the 60 pictures of a stride
FRAMES, TRUNKS, NODS, STOP, NOD = 60, 20, 12, 0.5, 19.0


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
    for i in range(FRAMES):
        save(f"far-{i:02d}", *cat.legs(("far_hind", "far_fore"), i / FRAMES))
        save(f"near-{i:02d}", *cat.legs(("near_hind", "near_fore"), i / FRAMES))


if __name__ == "__main__":
    main()
