"""The hermit crab that wants a larger house, for scenes/quiet-hermit (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/hermit.py

It reads, in ~/.cache/bentfables/sources/walk, photos from iNaturalist and their masks (`bent cut mask`): `hcrab1.jpg`
(396487492, the crab), `hsoft.jpg` (147177077, a crab without a shell), `hold1.jpg` and `hold2.jpg` (57606738 and
57606751, the old house), `hshell1.jpg` to `hshell4.jpg` (494575256, 494575259, 494575286, 494575395: the big shell from
four sides), `hbeach.jpg` (177965574), `hwave.jpg` (3684923) and
`hwave2.jpg` (460911708, foam). It writes the figures `hermit-*`:

- `old`, `new`, `bare`, `small`: the crab, with parts that turn, in its old house, in the new one, in none, and in its own.
- `beach`, `front-<n>` (a wave with its edge of foam), `rim-<n>` (that edge alone, to lie before feet), `wave` (the water
  behind), `lace` (thin water that runs back), `wet` (dark sand), `shine`.
- `shell-<n>`: the big shell from four sides. `lies-<n>`: it lies a little in the sand. `empty`: the old house.
- `shade`, `touch`, `mark-<n>`: soft shades, and marks of feet.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape  # noqa: E402
from kettle import ROOT, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
# The crab in `hcrab1.jpg`; all points count from the corner OFF of the photo.
OFF = (220, 60)
SIZE = (1400, 1020)
D = 200  # the points below were read from x = 420
PARTS = {
    "body": [(440, 270), (415, 275), (350, 285), (310, 300), (270, 295), (238, 303), (231, 330), (232, 357), (245, 372), (205, 410), (188, 450), (200, 520), (222, 565), (240, 585), (300, 560), (330, 545), (400, 540), (500, 540), (600, 545), (560, 500), (495, 450), (480, 400), (462, 350), (440, 300)],
    "claw": [(300, 552), (340, 530), (400, 514), (470, 508), (540, 513), (590, 533), (606, 548), (560, 570), (500, 600), (430, 625), (400, 650), (393, 690), (402, 757), (340, 735), (285, 700), (255, 650), (253, 612), (275, 585)],
    "leg": [(592, 535), (640, 575), (657, 600), (640, 627), (605, 655), (588, 692), (550, 702), (533, 720), (536, 745), (538, 780), (510, 796), (470, 800), (454, 806), (420, 795), (403, 765), (390, 690), (400, 640), (430, 600), (480, 570), (530, 550)],
    "leg_foot": [(480, 770), (515, 750), (540, 745), (552, 768), (575, 800), (590, 850), (612, 868), (660, 886), (665, 903), (640, 920), (600, 940), (570, 945), (520, 920), (480, 885), (455, 830), (454, 800)],
    "back": [(680, 603), (700, 612), (750, 640), (780, 700), (800, 735), (806, 770), (800, 830), (802, 868), (750, 878), (700, 860), (680, 815), (660, 790), (658, 730), (668, 680)],
    "back_foot": [(790, 745), (830, 728), (880, 745), (930, 775), (950, 805), (940, 845), (915, 875), (870, 885), (820, 880), (800, 866), (806, 830), (815, 800)],
    "eyes": [(400, 415), (380, 390), (345, 345), (300, 305), (262, 296), (238, 302), (231, 330), (233, 360), (262, 378), (270, 395), (272, 425), (290, 440), (320, 436), (345, 446), (380, 442), (397, 430)],
}
# Dark under the crab, between its legs: it joins them.
UNDER = [(250, 575), (330, 545), (600, 540), (700, 600), (785, 648), (770, 720), (700, 770), (600, 735), (520, 715), (430, 725), (340, 700), (280, 650)]
# The shell that this crab wears in its photo.
OWN = [(430, 268), (470, 220), (560, 150), (690, 105), (830, 68), (940, 85), (1040, 150), (1110, 250), (1131, 370), (1110, 500), (1060, 590), (960, 640), (880, 655), (800, 652), (760, 640), (700, 610), (640, 570), (560, 500), (495, 455), (480, 400), (462, 350), (440, 300)]
HORNS = {
    "horn1": ([(-140, 386), (-60, 396), (0, 403), (60, 410), (140, 435), (212, 492)], 5.5),
    "horn2": ([(-10, 526), (70, 513), (150, 495), (240, 500), (292, 517)], 8),
    "horn3": ([(28, 728), (50, 710), (100, 705), (155, 635), (210, 572), (245, 558), (300, 500), (350, 460), (412, 455)], 11),
    "horn4": ([(60, 973), (150, 790), (252, 598)], 5.5),
}


def load(name):
    return np.asarray(Image.open(SRC / f"{name}.jpg").convert("L"), float)


def mask(name):
    pic = Image.open(SRC / f"{name}.jpg")
    return np.asarray(Image.open(SRC / f"{name}-mask.png").convert("L").resize(pic.size, Image.Resampling.BICUBIC), float) / 255


def capsule(points, r, size):
    gy, gx = np.mgrid[0 : size[1], 0 : size[0]].astype(float)
    out = np.zeros(gx.shape)
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        u = np.clip(((gx - ax) * (bx - ax) + (gy - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        out = np.maximum(out, np.clip(r + 0.5 - np.hypot(gx - ax - u * (bx - ax), gy - ay - u * (by - ay)), 0, 1))
    return out


def crab():
    """The parts of the crab: the light of the photo, and a mask for each part."""
    pic = load("hcrab1")[OFF[1] : OFF[1] + SIZE[1], OFF[0] : OFF[0] + SIZE[0]]
    out = {n: shape([(x + D, y) for x, y in p], 1.2, SIZE) for n, p in PARTS.items()}
    out |= {n: capsule([(x + D, y) for x, y in p], r, SIZE) for n, (p, r) in HORNS.items()}
    # A thin horn is darker than the ground behind it, or lighter only at its foot.
    for n in ("horn1", "horn2", "horn4"):
        out[n] = out[n] * np.clip((blur(pic, 12) + 2 - pic) / 10, 0, 1)
    away = np.clip(1 - 7 * blur(shape([(x + D, y) for x, y in OWN], 1, SIZE), 6), 0, 1)  # nothing of its own shell
    for n in ("body", "claw", "leg", "back"):
        out[n] = out[n] * away
    x = np.arange(SIZE[0])[None, :] - D  # the feeler lies before the pale ground up to its knee
    out["horn3"] = out["horn3"] * np.where(x < 215, np.clip((112 - pic) / 16, 0, 1), 1)
    return pic, out


W, H = 2880, 2160


def sand(a, gone, seed, top=None):
    """Fill `gone` (a mask from 0 to 1) in the picture `a` with clean pieces of sand from rows near it. Each piece is laid
    over the last one with a narrow soft edge, and is the one of many that fits best to what lies there."""
    h, w = a.shape
    low = blur(a, 22)
    high = a - low
    dirty = np.maximum(blur((gone > 0.002).astype(float), 5) > 0.004, blur((np.abs(high) > 58).astype(float), 4) > 0.10)
    dirty = dirty | (np.abs(low - blur(a, 90)) > 15)
    dirty[: h // 2 - 40 if top is None else top] = True
    count = np.pad(dirty.astype(float).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    rng = np.random.default_rng(seed)
    q, step, edge = 84, 62, 18
    side = np.clip(np.minimum(np.arange(q), np.arange(q)[::-1]) / edge, 0, 1)
    win = np.minimum.outer(side, side)
    fill, laid = np.zeros((h, w)), np.zeros((h, w))
    used = []  # no piece twice
    rows, cols = np.nonzero(gone > 0.002)
    for y in range(rows.min() - 20, rows.max() + 1, step):
        for x in range(cols.min() - 20, cols.max() + 1, step):
            y0, x0 = min(max(y, 0), h - q), min(max(x, 0), w - q)
            if not (gone[y0 : y0 + q, x0 : x0 + q] > 0.002).any():
                continue
            best, score = None, 1e9
            for near in (30, 70, 140, 260):
                yy, xx = np.clip(y0 + rng.integers(-near, near + 1, 900), 0, h - q), rng.integers(0, w - q, 900)
                ok = count[yy + q, xx + q] - count[yy, xx + q] - count[yy + q, xx] + count[yy, xx] < 1
                for v, u in list(zip(yy[ok], xx[ok]))[:30]:
                    piece, there = high[v : v + q, u : u + q], laid[y0 : y0 + q, x0 : x0 + q]
                    e = (there * (piece - fill[y0 : y0 + q, x0 : x0 + q]) ** 2).sum() / (there.sum() + 1) + abs(v - y0) * 1.2
                    e += sum(900 * np.exp(-np.hypot(v - c, u - d) / 45) for c, d in used)
                    if e < score:
                        best, score, spot = piece, e, (v, u)
                if best is not None and near > 30:
                    break
            used.append(spot)
            m = np.where(laid[y0 : y0 + q, x0 : x0 + q] < 0.5, np.maximum(win, 0.02), win)
            m = m / np.maximum(m + laid[y0 : y0 + q, x0 : x0 + q] * (1 - m), 1e-6)
            fill[y0 : y0 + q, x0 : x0 + q] = fill[y0 : y0 + q, x0 : x0 + q] * (1 - m) + best * m
            laid[y0 : y0 + q, x0 : x0 + q] = np.maximum(laid[y0 : y0 + q, x0 : x0 + q], win)
    # The slow light runs from the left side of the hole to the right side.
    slow = blur(a, 30)
    want = slow.copy()
    for y in range(rows.min(), rows.max() + 1):
        on = np.nonzero(gone[y] > 0.002)[0]
        if len(on):
            x0, x1 = max(on[0] - 34, 0), min(on[-1] + 34, w - 1)
            u = np.clip((np.arange(w) - x0) / (x1 - x0), 0, 1)
            want[y] = slow[y, x0] * (1 - u) + slow[y, x1] * u
    want = blur(want, 16)
    return a * (1 - gone) + (want + fill) * gone


def beach():
    """The beach, level, without the man o' war that lay on it. Its place is filled with other parts of the same photo."""
    pic = Image.open(SRC / "hbeach.jpg").convert("L").rotate(2.3, Image.Resampling.BICUBIC)
    a = np.asarray(pic, float)[45:-45, 60:-62]
    h, w = a.shape
    # Its upper half stands before the wet edge of the sea: a piece from further right, along the line of the shore.
    top = shape([(915, 370), (1262, 370), (1262, 640), (1262, 705), (905, 705), (905, 620)], 7, (w, h))
    gy, gx = np.mgrid[0:h, 0:w]
    lift = np.where(gy < 430, 34, 41)
    piece = a[np.clip(gy - lift, 0, h - 1), np.clip(gx + 345, 0, w - 1)]
    tone = blur(a, 25)[:, [900]] * 0.5 + blur(a, 25)[:, [1275]] * 0.5
    piece = piece + (tone - blur(piece, 60)) * 0.35
    a = a * (1 - top) + piece * top
    low = shape([(455, 735), (800, 735), (850, 668), (1262, 668), (1275, 830), (1280, 1010), (1240, 1075), (1110, 1130), (940, 1190), (760, 1212), (640, 1155), (560, 1120), (430, 1050), (435, 930), (500, 850)], 8, (w, h))
    a = sand(a, low, 4)
    k = W / w
    a = np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, round(h * k)), Image.Resampling.LANCZOS), float)
    return a[-H:]


def wave():
    """The sheet of water with its edge of foam: its light, and its mask. Its edge lies at the bottom."""
    a = load("hwave")
    h, w = a.shape
    # The edge of the foam in the photo, read by eye, then by the step from light foam to dark sand near it.
    eye = np.array([(0, 498), (180, 500), (400, 478), (560, 452), (640, 432), (760, 440), (900, 445), (1100, 432), (1260, 430), (1310, 418), (1330, 400), (1500, 392), (1700, 382), (1800, 366), (2047, 345)], float)
    y0 = np.interp(np.arange(w), eye[:, 0], eye[:, 1])
    s = blur(a, 2)
    line = np.zeros(w)
    for x in range(w):
        lo, hi = int(y0[x]) - 26, int(y0[x]) + 30
        d = s[lo : hi - 6, x] - s[lo + 6 : hi, x]
        line[x] = lo + 3 + np.argmax(d - 0.25 * np.abs(np.arange(len(d)) - 26))
    pad = np.pad(line, 20, "edge")
    line = np.median(np.stack([pad[i : i + w] for i in range(41)]), 0)
    pad = np.pad(line, 6, "edge")
    line = np.mean(np.stack([pad[i : i + w] for i in range(13)]), 0)
    gy = np.arange(h)[:, None]
    m = np.clip((line[None, :] + 1 - gy) / 3 + 0.5, 0, 1)
    return a[:540], m[:540], line


FOOT = (640, 925)  # the ground under the crab
AIR = 500  # room round the photo for a house


def set_down(pic, m, pin, at, k, turn, size):
    """A picture and its mask, `k` times as large and turned clockwise, with its point `pin` at the point `at` of a page."""
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    ox, oy = 0.5 - at[0], 0.5 - at[1]
    move = (c / k, s / k, (c * ox + s * oy) / k + pin[0], -s / k, c / k, (-s * ox + c * oy) / k + pin[1])
    if k < 0.8:
        pic, m = blur(pic * m, 0.45 / k) / np.maximum(blur(m, 0.45 / k), 0.02), blur(m, 0.45 / k)
    lay = (np.asarray(Image.fromarray(v.astype(np.float32)).transform(size, Image.Transform.AFFINE, move, Image.Resampling.BICUBIC), float) for v in (pic * m, m))
    ink, m = lay
    return np.clip(ink / np.maximum(m, 0.02), 0, 255), np.clip(m, 0, 1)


def rig(name, house=None, neck=False, soft=False, hollow=None):
    """The crab as one figure with parts; `house` is a picture and a mask on the page with AIR round it."""
    pic, m = crab()
    pic = pic * 0.93
    off = np.array([D + AIR, AIR])
    size = (SIZE[0] + 2 * AIR, SIZE[1] + 2 * AIR)
    gy, gx = np.mgrid[0 : SIZE[1], 0 : SIZE[0]]
    # The eyes stand out before the head: the head under them ends where they begin.
    base = m["body"] * (1 - m["eyes"] * (gx - D < 322))
    under = shape([(x + D, y) for x, y in UNDER], 7, SIZE)
    rough = blur(np.random.default_rng(3).normal(0, 1, pic.shape), 5)
    dark = 40 + 4 * rough / rough.std()
    dark = dark * (1 - m["claw"]) + 0.52 * pic * m["claw"]  # behind the claw one sees the other claw, in the shade
    body, whole = np.where(base > 0.02, pic * base + dark * (1 - base), dark), np.maximum(base, under)
    paged = lambda v: np.pad(v, AIR)  # noqa: E731
    parts = [["body", None, paged(body), paged(whole), (480, 420), 4]]
    if neck:  # its back, longer than the photo shows: the speckled skin behind the eyes, mirrored again and again
        edge = np.interp(np.arange(SIZE[1]), [268, 300, 350, 400, 450, 560], [440, 440, 462, 480, 495, 520]) + D
        d = np.clip(gx - edge[:, None], 0, None)
        s = 62 - np.abs(62 - d % 124)
        skin = pic[gy, np.clip(edge[:, None] - 8 - s, 0, SIZE[0] - 1).astype(int)]
        skin = skin * np.clip(1.02 - d / 260, 0.3, 1) * np.clip(1.1 - np.abs(gy - 390) / 330, 0.4, 1)
        q = shape([(x + D, y) for x, y in ((428, 276), (500, 286), (580, 318), (650, 400), (720, 560), (690, 610), (600, 552), (480, 470), (450, 380))], 3, SIZE)
        parts.append(["neck", "body", paged(skin), paged(q), (480, 420), 3])
    if soft:  # the soft back of another crab
        a = Image.fromarray(load("hsoft").astype(np.uint8)).filter(ImageFilter.MedianFilter(9))  # without the grains of sand on it
        a = np.asarray(a, float)
        a = 84 + 0.62 * (blur(a, 1.5) - 84)
        q = shape([(1030, 1010), (1100, 985), (1240, 960), (1290, 985), (1345, 935), (1380, 960), (1395, 1010), (1412, 1060), (1445, 1130), (1445, 1220), (1400, 1310), (1320, 1340), (1230, 1325), (1160, 1240), (1080, 1175), (1020, 1160)], 4, a.shape[::-1]) * mask("hsoft")
        parts.append(["soft", "body", *set_down(np.clip(a * 1.08 + 12, 0, 160), q, (1070, 1080), off + (520, 440), 0.98, -12, size), (560, 450), 3])
    far = {"leg_far": ("leg", (-88, -26), (600, 570)), "back_far": ("back", (-60, -34), (715, 630))}
    for n, (of, by, joint) in far.items():
        both = np.maximum(m[of], m[of + "_foot"])
        parts.append([n, "body", *set_down(pic * 0.45, both, (0, 0), off - (D, 0) + by, 1, 0, size), (joint[0] + by[0], joint[1] + by[1]), 1])
    joints = {"back": ((715, 630), "body", 6), "back_foot": ((806, 800), "back", 7), "leg": ((600, 570), "body", 9), "leg_foot": ((497, 785), "leg", 8), "claw": ((560, 545), "body", 10), "eyes": ((392, 424), "body", 11), "horn1": ((212, 492), "body", 2), "horn2": ((292, 517), "body", 2), "horn3": ((412, 455), "body", 12), "horn4": ((252, 598), "body", 2)}
    parts += [[n, up, paged(pic), paged(m[n]), at, z] for n, (at, up, z) in joints.items()]
    if house:
        if hollow is not None:  # one looks a little into its opening, behind the crab
            ink, q = house
            parts.append(["hollow", "body", ink, q * hollow, (610, 470), 0])
            house = ink, q * (1 - hollow)
        parts.append(["house", "body", *house, (610, 470), 14])
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    out, boxes = [], {}
    for n, up, ink, q, at, z in parts:
        la = Image.merge("LA", (grey(np.where(q < 0.03, 0, ink // 4 * 4)), grey(np.where(q < 0.03, 0, q) * 255)))
        boxes[n] = box = la.getchannel("A").getbbox()
        la.crop(box).save(d / f"parts/{n}.png", optimize=True)
        x, y = np.array(at) + off
        part = {"name": n, "file": f"parts/{n}.png", "pin": [int(x - box[0]), int(y - box[1])], "z": z}
        if up:
            part |= {"parent": up, "at": [int(x - boxes[up][0]), int(y - boxes[up][1])]}
        else:
            part["at"] = part["pin"]
        out.append(part)
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": out}, indent=2) + "\n")
    print(name, "stands on", [int(FOOT[0] + off[0] - boxes["body"][0]), int(FOOT[1] + off[1] - boxes["body"][1])])


def houses():
    size = (SIZE[0] + 2 * AIR, SIZE[1] + 2 * AIR)
    at = np.array([D + AIR, AIR])
    old = set_down(load("hold2") * 0.92, mask("hold2"), (900, 1000), at + (690, 474), 0.42, 14, size)
    lay = (622, 887), at + (416, 262), 1.0, 56, size
    new = set_down(load("hshell3"), mask("hshell3"), *lay)
    inside = shape([(612, 892), (700, 864), (812, 834), (930, 816), (1004, 816), (1012, 850), (1022, 1010), (850, 1010), (630, 930)], 2, (2048, 1536))
    hollow = set_down(inside, np.ones(inside.shape), *lay)[0]
    pic, _ = crab()
    own = shape([(x + D, y) for x, y in OWN], 1.5, SIZE)
    return {"hermit-old": dict(house=old, neck=True), "hermit-new": dict(house=new, hollow=hollow), "hermit-bare": dict(soft=True, neck=True), "hermit-small": dict(house=(np.pad(pic * 0.93, AIR), np.pad(own, AIR)))}


# The big shell from four sides: its middle in the photo, and how much larger it must be drawn to be the same shell.
SIDES = {1: ((1007, 755), 1.36), 2: ((1012, 697), 1.0), 3: ((1010, 730), 1.18), 4: ((1005, 755), 1.27)}


def swash(lobes, seed):
    """One long front of a wave on the sand. Its edge is a row of round lobes (middle, half width, depth, how far it runs);
    along it lies the lip of foam of `hwave2.jpg`, behind it that foam, and then the water of `hwave.jpg`, out of focus."""
    from flax import take
    a = load("hwave2")[950:1536, :1700]
    low = np.array([(580, 398), (750, 374), (960, 345), (1200, 317), (1380, 290)], float)
    w, h, most = 3400, 900, 770
    rng = np.random.default_rng(seed)
    x = np.arange(w).astype(float)
    wild = blur(rng.normal(0, 1, (60, w)), 9)[30]
    slow = blur(rng.normal(0, 1, (200, w)), 60)[100]
    bent = x + 50 * slow / slow.std()
    each = np.stack([most - far - deep * np.abs((bent - mid) / half) ** 2.2 for mid, half, deep, far in lobes])
    edge = np.log(np.exp((each - most) / 20.0).sum(0)) * 20.0 + most  # the lobes flow into each other
    edge = np.maximum(edge, most - 330) + 2.2 * wild / wild.std()
    slope = np.gradient(blur(np.tile(edge, (40, 1)), 6)[20])
    gy, _ = np.mgrid[0:h, 0:w]
    up = edge[None, :] - gy  # how far a point lies behind the edge
    # Along the lip the photo runs to and fro, so that it has no seam.
    run = 780.0
    sx = 590 + run - np.abs(run - (x * 0.93 + 40 * slow / slow.std()) % (2 * run))
    sx = np.clip(sx, 590, 1375)
    lip = 1 / np.sqrt(1 + slope**2)  # where the edge runs away from us the lip looks narrower
    sy = np.interp(sx, low[:, 0], low[:, 1])[None, :] - np.minimum(up / lip[None, :], 118 + 0.10 * np.maximum(up, 0))
    foam = take(a, sx[None, :] * np.ones(gy.shape), np.clip(sy, 118, 580))
    b = load("hwave")[:540]
    water = blur(b, 6) + 0.35 * (b - blur(b, 6))
    calm = np.pad(edge, 500, "edge")  # further out the water does not follow the lobes
    calm = np.convolve(calm, np.hanning(901) / np.hanning(901).sum(), "same")[500:-500]
    k = np.clip(up / 160, 0, 1)
    out = up * (1 - k) + (calm[None, :] - gy) * k
    far_ = take(water, (x[None, :] * 0.6) * np.ones(gy.shape), np.clip(430 - out * 0.52, 0, 539))
    s = np.clip((up - 60) / 190, 0, 1)
    patch = blur(rng.normal(0, 1, (h // 4, w // 4)), 9)
    patch = np.asarray(Image.fromarray((patch / patch.std()).astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC), float)
    s = np.clip(s + 0.20 * patch * (s > 0) * (up > 50), 0, 1)
    ink = foam * 1.06 * (1 - s) + (far_ * 1.04 + 8) * s
    m = np.clip(up / 4 + 0.5, 0, 1) * np.clip(gy / 260, 0, 1)
    return np.clip(ink, 0, 246), m, up


def sheets():
    """The wave: tongues of foam in front, the sheet of water behind them, the thin water that runs back, and the wet sand."""
    a, m, line = wave()
    gy, gx = np.mgrid[0:540, 0:2048]
    m = m * np.clip(gy / 200, 0, 1)
    pin = (1024, 470)
    rng = np.random.default_rng(21)

    def noise(size, *grain):
        v = sum(k * (lambda q: q / q.std())(blur(rng.normal(0, 1, size), g)) for g, k in grain)
        return v

    even = blur(a, 5)
    a = even + 0.45 * (a - even)  # a little out of focus
    # Toward its edge the water gets thin, and breaks into lace.
    deep = np.clip((line[None, :] - gy) / 95, 0, 1)
    lacy = np.clip((even - blur(even, 30)) / 16 + 0.55, 0, 1)
    sheet = m * np.clip(deep * 1.5 - 0.75 * (1 - lacy), 0, 1)
    one("hermit-wave", np.where(sheet < 0.03, 0, np.clip(a * 1.06, 0, 246) // 4 * 4), sheet, pin)
    lace = m * np.clip(0.30 + (blur(a, 1) - blur(a, 40) - 4) / 26, 0.16, 0.92) * np.clip(deep * 2.2, 0, 1)
    one("hermit-lace", np.where(lace < 0.03, 0, a // 4 * 4), lace, pin)
    # Wet sand: its edge is uneven and soft. After the water has gone it shines a little.
    away = line[None, :] + 26 * noise((540, 2048), (60, 0.9), (22, 0.5), (6, 0.25)) - gy
    soft = np.clip(away / 58 + 0.45, 0, 1) ** 1.3 * np.clip(gy / 90, 0, 1)
    one("hermit-wet", np.where(soft < 0.04, 0, 26.0), 0.40 * soft, pin)
    streak = noise((540, 2048), (1.2, 0.6), (3, 0.5))
    streak = np.asarray(Image.fromarray(streak[:, ::8].astype(np.float32)).resize((2048, 540), Image.Resampling.BICUBIC), float)
    shine = soft * np.clip(0.10 + 0.05 * streak, 0, 0.24)
    one("hermit-shine", np.where(shine < 0.03, 0, 214.0), shine, pin)

    rows = {
        1: ([(260, 620, 150, 40), (1560, 860, 170, 0), (2900, 760, 160, 26)], 5),
        2: ([(-60, 700, 160, 10), (1120, 640, 150, 52), (2160, 660, 150, 8), (3350, 700, 160, 60)], 6),
    }
    for k, (lobes, seed) in rows.items():
        ink, m, up = swash(lobes, seed)
        one(f"hermit-front-{k}", np.where(m < 0.03, 0, ink // 4 * 4), m, (1700, 770))
        rim = m * np.clip((118 - up) / 62, 0, 1)
        one(f"hermit-rim-{k}", np.where(rim < 0.03, 0, ink // 4 * 4), rim, (1700, 770))


def small_things():
    gy, gx = np.mgrid[0:200, 0:800]
    m = 0.75 * np.exp(-1.8 * (((gx - 400) / 250) ** 2 + ((gy - 100) / 55) ** 2))
    one("hermit-shade", np.zeros(m.shape), np.where(m < 0.03, 0, m), (400, 100))
    m = 0.92 * np.clip(1.25 - np.hypot((gx - 400) / 300, (gy - 100) / 60), 0, 1) ** 1.3
    one("hermit-touch", np.zeros(m.shape), np.where(m < 0.03, 0, m), (400, 100))
    # A mark of a foot: a small dent, dark at its near side, with a light far edge of pushed sand.
    rng = np.random.default_rng(9)
    for k in (1, 2, 3):
        gy, gx = np.mgrid[0:60, 0:110]
        rough = blur(rng.normal(0, 1, gy.shape), 2)
        rough = rough / rough.std()
        d = np.hypot((gx - 55) / 38, (gy - 28) / 12) + 0.10 * rough
        dent, edge = np.clip(1.15 - d, 0, 1), np.clip(1 - np.abs(np.hypot((gx - 55) / 40, (gy - 34) / 14) + 0.1 * rough - 1.05) * 4, 0, 1) * (gy > 34)
        q = np.maximum(0.86 * dent, 0.24 * edge)
        one(f"hermit-mark-{k}", np.where(edge * 0.24 > 0.86 * dent, 170, 34.0), np.where(q < 0.04, 0, q), (55, 28))
    # The empty shell.
    rough = blur(np.random.default_rng(6).normal(0, 1, (1536, 2048)), 3)
    rough = rough / rough.std()
    gy = np.arange(1536)[:, None]
    for k, (pin, _) in SIDES.items():
        a, m = load(f"hshell{k}"), mask(f"hshell{k}")
        one(f"hermit-shell-{k}", a // 4 * 4, m, pin)
        if k in (2, 3):  # it lies a little in the sand
            low = np.nonzero((m > 0.5).any(1))[0][-1]
            one(f"hermit-lies-{k}", a // 4 * 4, m * np.clip((low - 22 + 6 * rough - gy) / 4 + 0.5, 0, 1), pin)
    # The old house, empty: in the photo it is shut by its lid, here one looks into the dark.
    a, m = load("hold1") * 0.92, mask("hold1")
    k = 2048 / 500
    dark = shape([(x * k, y * k) for x, y in ((92, 283), (130, 268), (230, 252), (330, 257), (398, 292), (414, 328), (380, 348), (300, 335), (200, 310), (120, 292))], 12, a.shape[::-1])
    one("hermit-empty", a * (1 - 0.86 * dark) // 4 * 4, m, (970, 770))


def main():
    a = beach()
    gy = np.arange(H)[:, None]
    # Early light: the sky is not yet bright, most light lies low over the sea.
    glow = np.interp(gy, [0, 300, 415, 520, 1000, 2160], [0.62, 0.86, 1.0, 1.0, 0.98, 0.84])
    write("hermit-beach", grey(a * glow // 3 * 3), [0, 0])
    sheets()
    small_things()
    for name, k in houses().items():
        rig(name, **k)


if __name__ == "__main__":
    main()
