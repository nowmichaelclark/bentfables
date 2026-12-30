"""The hedgehog and its bed, for scenes/quiet-hedgehog (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/hedgehog.py

It reads, in ~/.cache/bentfables/sources/walk, photos from iNaturalist and their masks (`bent cut mask`): `hog1.jpg`,
`hog5.jpg` and `hog6.jpg` (391055502, 391055476, 391055494: one hedgehog), `curl1.jpg` (746010250, one rolled up),
`root62.jpg` (614318251, the hollow) and `beechleaf.jpg` (478472855). The other leaves and the straw are figures of the
library. That a hedgehog carries leaves in its mouth is `[unverified]`. It writes the figures `hedgehog-*`:

- `place`, `front` (the litter in front), `near` (litter out of focus, for the face), `behind` (the ground round the face).
- `right`, `left`, `face`: the hedgehog, with parts that turn. `body1` and `body2` are its spines in the wind.
- `lie-<leaf>`, `air-<leaf>-<n>`, `bed-<leaf>-<n>`, `soft-<leaf>-<n>`: leaves on the ground, in the air, in the heap, and
  near us. `tug-<wind>-<n>`: the leaf in its mouth. `tug-bit`, `tug-gone-<n>`: the two pieces when it tears.
- `straw-<n>`: straws that bend from the left to the right. `curl`, `flake`, `shade`.
"""

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160


def load(name):
    return np.asarray(Image.open(SRC / f"{name}.jpg").convert("L"), float)


def mask(name):
    pic = Image.open(SRC / f"{name}.jpg")
    return np.asarray(Image.open(SRC / f"{name}-mask.png").convert("L").resize(pic.size, Image.Resampling.BICUBIC), float) / 255


def place():
    """The hollow under the trunk (`root62.jpg`) without the vole that sat in it: the ground from its right side goes on there."""
    a = load("root62")
    h, w = a.shape
    vole = [(700, 700), (770, 660), (900, 640), (980, 622), (1020, 640), (1100, 690), (1170, 760), (1206, 810), (1200, 850), (1130, 880), (1090, 920), (1100, 960), (1000, 985), (960, 1035), (850, 1055), (780, 1040), (700, 980), (680, 850)]
    gone = shape(vole, 9, (w, h))
    gone = np.clip(gone * 1.5, 0, 1)
    gy, gx = np.mgrid[0:h, 0:w]
    # Two pieces, joined along an uneven line: litter from the right, and the dark foot of the trunk from the left.
    right = a[np.clip(gy + 6, 0, h - 1), np.clip(gx + 500, 0, w - 1)]
    left = a[np.clip(gy + 14, 0, h - 1), np.clip(gx - 330, 0, w - 1)]
    s = np.clip((gx - 860 + 40 * np.sin(gy / 23.0) + 22 * np.sin(gy / 7.0)) / 60 + 0.5, 0, 1)
    fill = left * (1 - s) + right * s
    return a * (1 - gone) + fill * gone


HOGS = {  # the pin (the ground under it) in the photo
    "side": ("hog5", (1010, 925)), "step": ("hog4", (800, 990)), "walk": ("hog2", (900, 860)), "left": ("hog1", (1260, 900)),
    "face": ("hog6", (1120, 1390)), "low": ("hog3", (1030, 1090)),
}


def hog(name):
    """One pose, light only: the fur keeps its photo, a little lighter in the dark so that it stands off from the hollow."""
    src, pin = HOGS[name]
    a, m = load(src), mask(src)
    a = 255 * (np.clip(a, 0, 255) / 255) ** 0.84
    return a, np.clip((m - 0.06) / 0.86, 0, 1), pin


def small(a, m, pin, k):
    size = (round(a.shape[1] * k), round(a.shape[0] * k))
    q = np.maximum(m, 1e-3)
    ink, m = (np.asarray(Image.fromarray(v.astype(np.float32)).resize(size, Image.Resampling.LANCZOS), float) for v in (a * m, m))
    return np.clip(ink / np.maximum(m, 0.02), 0, 255), np.clip(m, 0, 1), (pin[0] * k, pin[1] * k)


LEAVES = {  # figure of the library, its size here, the foot of its blade and the tip in its picture, as parts of its size
    "oak": ("leaves-scarlet-oak", 0.42, (0.44, 0.75), (0.45, 0.0)),
    "maple": ("leaves-maple", 0.34, (0.52, 0.49), (0.55, 0.98)),
    "beech": ("beechleaf", 0.30, (0.508, 0.328), (0.646, 0.807)),
    "poplar": ("leaves-tulip-poplar", 0.135, (0.58, 0.61), (0.42, 0.03)),
    "gum": ("leaves-sweetgum", 0.135, (0.39, 0.41), (0.54, 0.98)),
}


def leaf(kind, spin=0.0, tilt=0.0, side=0.0, turn=0.0, bow=0.0, roll=0.0, over=2, room=1000, grow=1.0, wave=0.0, phase=0.0, piece=None, stalk=1.0, long=1.0):
    """A dry leaf as a thin sheet in space. Its blade hangs down from the foot at the pin. Angles in degrees: tilt back,
    side round its midrib, spin on the ground before it is tilted, turn in the picture (clockwise); bow over its length, roll of its edges.
    wave, phase: a flutter that runs down the blade. piece: only the piece at the foot ("bit") or all but it ("rest").
    stalk: how much of the stalk is there. long: a pull that stretches it."""
    fig, k, foot, tip = LEAVES[kind]
    if fig == "beechleaf":
        ink, m = load(fig), mask(fig) * 255
    else:
        d = ROOT / "assets" / fig
        part = json.loads((d / f"{fig}.rig.json").read_text())["parts"][0]
        pic = Image.open(d / part["file"]).convert("LA")
        ink, m = (np.asarray(pic.getchannel(c), float) for c in "LA")
    h, w = ink.shape
    k = k * grow
    f, t = np.array(foot) * (w, h), np.array(tip) * (w, h)
    down = (t - f) / np.hypot(*(t - f))
    across = np.array([-down[1], down[0]])
    n = 0.55 / max(k, 0.1)
    reach = np.hypot(w, h)
    b, a = np.arange(-reach * 0.55, reach * 0.95, n), np.arange(-reach * 0.6, reach * 0.6, n)
    px, py = f[0] + a[None, :] * across[0] + b[:, None] * down[0], f[1] + a[None, :] * across[1] + b[:, None] * down[1]
    inside = (px > 0) & (py > 0) & (px < w - 1) & (py < h - 1)
    tone = take(ink, px.clip(0, w - 1), py.clip(0, h - 1))
    alpha = take(m / 255, px.clip(0, w - 1), py.clip(0, h - 1)) * inside
    if stalk < 1:
        alpha = alpha * (b[:, None] > -0.30 * stalk * np.hypot(*(t - f)))
    if piece:
        torn = 0.17 + 0.03 * np.sin(a / 9 / 0.42 * LEAVES[kind][1]) + 0.05 * np.sin(a / 31 / 0.42 * LEAVES[kind][1] + 1)
        near_ = b[:, None] < torn[None, :] * np.hypot(*(t - f))
        alpha = alpha * (near_ if piece == "bit" else (~near_ & (b[:, None] > 0)))
    even = blur(tone * alpha, 40) / np.maximum(blur(alpha, 40), 0.05)
    tone = 140 + 0.62 * np.clip(tone - even, -70, 60) + 0.25 * (even - 140)
    tone = np.where(alpha > 0.5, tone, 140 + 0.25 * (even - 140))  # nothing of the photo's ground at its edge
    rim = np.clip(1 - (blur((alpha > 0.5).astype(float), 5 / max(k, 0.2) * 0.42 / 0.55) - 0.5) / 0.4, 0, 1)
    size = float(np.hypot(*(t - f)))
    s, e = np.clip(b / size, -0.6, 1.1), a / (0.5 * w)
    lean = np.radians(bow) * s + np.radians(wave) * np.clip(s, 0, 1) ** 1.7 * np.sin(2 * np.pi * (0.9 * s - phase))
    y, z0 = np.cumsum(np.cos(lean)) * n * long, -np.cumsum(np.sin(lean)) * n
    zero = np.argmin(np.abs(b))
    y, z0 = y - y[zero], z0 - z0[zero]
    ang = np.radians(roll) * np.abs(e) ** 1.4 * np.clip(0.4 + s, 0.1, 1.2)[:, None]
    c = len(a) // 2
    lat, up = np.zeros(ang.shape), np.zeros(ang.shape)
    lat[:, c:], up[:, c:] = (np.cumsum(np.cos(ang[:, c:]), 1) - 1) * n, np.cumsum(np.sin(ang[:, c:]), 1) * n
    lat[:, :c], up[:, :c] = -np.cumsum(np.cos(ang[:, :c][:, ::-1]), 1)[:, ::-1] * n, np.cumsum(np.sin(ang[:, :c][:, ::-1]), 1)[:, ::-1] * n
    up = up + 5 * np.sin(b[:, None] / 60 + 2 * np.sign(a)[None, :]) * np.abs(e) ** 1.5 + blur(tone - blur(tone, 6), 2.5) * 0.025
    x, yy, z = lat, y[:, None] + up * np.sin(lean)[:, None], z0[:, None] + up * np.cos(lean)[:, None]
    q = np.radians(side)
    x, z = x * np.cos(q) + z * np.sin(q), -x * np.sin(q) + z * np.cos(q)
    q = np.radians(spin)
    x, yy = x * np.cos(q) - yy * np.sin(q), x * np.sin(q) + yy * np.cos(q)
    q = np.radians(tilt)
    yy, z = yy * np.cos(q) - z * np.sin(q), yy * np.sin(q) + z * np.cos(q)
    q = np.radians(turn)
    x, yy = x * np.cos(q) - yy * np.sin(q), x * np.sin(q) + yy * np.cos(q)
    (xb, xa), (yb, ya), (zb, za) = ((np.gradient(v, axis=0), np.gradient(v, axis=1)) for v in (x, yy, z))
    nx, ny, nz = ya * zb - za * yb, za * xb - xa * zb, xa * yb - ya * xb
    long = np.sqrt(nx**2 + ny**2 + nz**2) + 1e-9
    nx, ny, nz = nx / long, ny / long, nz / long
    back = nz < 0
    lit = (-0.42 * nx - 0.62 * ny + 0.66 * nz) * np.where(back, -1, 1)
    ink = np.where(back, 160 + 0.6 * (tone - 148), tone) * (0.74 + 0.40 * np.clip(lit, 0, 1)) * (1 + 0.16 * rim)
    big = room * over
    near = 2400 / (2400 - z * k)
    ix, iy = np.round((x * k * near + room / 2) * over).astype(int), np.round((yy * k * near + room / 2) * over).astype(int)
    ok = (alpha > 0.5) & (ix >= 0) & (iy >= 0) & (ix < big) & (iy < big)
    order = np.argsort(z[ok], kind="stable")
    at = (iy * big + ix)[ok][order]
    page, cover = np.zeros(big * big), np.zeros(big * big)
    page[at], cover[at] = ink[ok][order], 1.0
    page, cover = page.reshape(big, big), cover.reshape(big, big)
    for _ in range(2):  # close the pinholes between the points
        near8 = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
        n8 = sum(np.roll(cover, v, (0, 1)) for v in near8)
        hole = (cover == 0) & (n8 >= 5)
        page = np.where(hole, sum(np.roll(page * cover, v, (0, 1)) for v in near8) / np.maximum(n8, 1), page)
        cover = np.where(hole, 1.0, cover)
    page, cover = (v.reshape(room, over, room, over).mean((1, 3)) for v in (page, cover))
    return np.clip(page / np.maximum(cover, 1e-3), 0, 238), cover, (room / 2, room / 2)


LIE = {  # how each leaf lies on the ground: the small numbers make them different
    "oak": dict(spin=-72, tilt=52, roll=38, bow=16),
    "maple": dict(spin=40, tilt=46, roll=30, bow=14),
    "beech": dict(spin=128, tilt=48, roll=50, bow=10),
}


def fur(src):
    a, m = load(src), mask(src)
    return 255 * (np.clip(a, 0, 255) / 255) ** 0.84, np.clip((m - 0.06) / 0.86, 0, 1)


def ruffle(a, m, k, floor):
    """The spines in the wind: they lean a little, each patch in its own way. Above the row `floor` only."""
    rng = np.random.default_rng(40 + k)
    h, w = a.shape
    move = blur(rng.normal(0, 1, (h // 4, w // 4)), 7)
    move = np.asarray(Image.fromarray((move / move.std()).astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC), float)
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    high = np.clip((floor - gy) / 260, 0, 1)
    sx = np.clip(gx + (7 + 5 * move) * high, 0, w - 1)
    return take(a, sx, gy), take(m, sx, gy)


def rig(name, parts, size, pin):
    """parts: name, parent, light, mask, joint in the photo, z. All in the pixels of one photo; `size` makes them smaller."""
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    out, boxes = [], {}
    for n, up, ink, q, at, z in parts:
        ink, q, joint = small(ink, q, at, size)
        q = np.where(q < 0.03, 0, q)
        la = Image.merge("LA", (grey(np.where(q > 0, ink // 3 * 3, 0)), grey(q * 255)))
        boxes[n] = box = la.getchannel("A").getbbox()
        la.crop(box).save(d / f"parts/{n}.png", optimize=True)
        part = {"name": n, "file": f"parts/{n}.png", "pin": [int(joint[0] - box[0]), int(joint[1] - box[1])], "z": z}
        if up:
            part |= {"parent": up, "at": [int(joint[0] - boxes[up][0]), int(joint[1] - boxes[up][1])]}
        else:
            part["at"] = part["pin"]
        out.append(part)
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": out}, indent=2) + "\n")
    first = boxes[parts[0][0]]
    print(name, "stands on", [int(pin[0] * size - first[0]), int(pin[1] * size - first[1])])


def in_mouth(size, at, kind, grow, **pose):
    """A leaf on a page like the photo, its foot at the mouth."""
    b, m, pin = leaf(kind, room=1000, grow=grow, **pose)
    page, q = np.zeros(size[::-1]), np.zeros(size[::-1])
    x, y = round(at[0] - pin[0]), round(at[1] - pin[1])
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + 1000, size[0]), min(y + 1000, size[1])
    page[y0:y1, x0:x1], q[y0:y1, x0:x1] = b[y0 - y : y1 - y, x0 - x : x1 - x], m[y0 - y : y1 - y, x0 - x : x1 - x]
    return page, q


def sides():
    """The hedgehog from the side, to the right (it can carry each of the three leaves) and to the left."""
    look = {
        "right": dict(src="hog5", pin=(1010, 925), ear=(1110, 640), mouth=(1452, 912), carry=True,
            head=[(1130, 330), (1230, 270), (1420, 270), (1560, 420), (1600, 1000), (1330, 1000), (1180, 860), (1090, 760), (1070, 600), (1090, 420)],
            legs={"leg_back": ([(370, 780), (520, 830), (660, 850), (670, 1010), (330, 1010), (330, 860)], (500, 830)), "leg_front": ([(890, 860), (1010, 855), (1120, 870), (1130, 1010), (870, 1010)], (960, 860))}),
        "left": dict(src="hog1", pin=(1260, 900), ear=(1130, 520), mouth=(735, 795), carry=False,
            head=[(1080, 180), (960, 150), (720, 200), (560, 500), (560, 900), (900, 900), (1040, 800), (1130, 680), (1160, 520), (1130, 330)],
            legs={"leg_front": ([(1020, 790), (1130, 790), (1130, 940), (1000, 940)], (1070, 800)), "leg_back": ([(1270, 790), (1400, 800), (1410, 940), (1260, 940)], (1330, 800))}),
    }
    for name, v in look.items():
        a, m = fur(v["src"])
        size = (a.shape[1], a.shape[0])
        head = shape(v["head"], 34, size)
        core = shape(v["head"], 3, size) * np.clip((blur(shape(v["head"], 1, size), 45) - 0.80) / 0.1, 0, 1)
        legs = {n: shape(p, 4, size) for n, (p, _) in v["legs"].items()}
        trunk = m * (1 - core)
        for q in legs.values():
            trunk = trunk * (1 - q)
        parts = [["base", None, np.full(a.shape, 30.0), trunk * 0.98, (v["pin"][0], v["pin"][1] - 200), 0]]
        for k in range(3):
            b, q = (a, trunk) if k == 0 else ruffle(a, trunk, k, 560)
            parts.append([f"body{k}", "base", b, q, (v["pin"][0], v["pin"][1] - 200), 3])
        for n, (_, at) in v["legs"].items():
            parts.append([n, "base", a, m * legs[n], at, 1])
        parts.append(["head", "base", a, m * head, v["ear"], 6])
        if v["carry"]:
            for kind, pose in {"beech": dict(turn=-62, tilt=20, roll=40, side=20, bow=14), "maple": dict(turn=-48, tilt=24, roll=30, side=-16, bow=12), "oak": dict(turn=-58, tilt=18, roll=32, side=18, bow=16)}.items():
                parts.append([kind, "head", *in_mouth(size, v["mouth"], kind, 1.7, **pose), v["mouth"], 5])
            parts.append(["bit", "head", *in_mouth(size, v["mouth"], "oak", 1.7, turn=-58, tilt=18, roll=20, piece="bit"), v["mouth"], 5])
        rig(f"hedgehog-{name}", parts, 0.80, v["pin"])


def face():
    """The face from near, not cut out: the photo with its own soft ground lies round it. What moves is the animal with a
    wide soft border; behind it stays the same photo, out of focus."""
    a = 255 * (np.clip(load("hog6"), 0, 255) / 255) ** 0.84
    m = mask("hog6")
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    away = np.clip((np.hypot((gx - 985) / 430, (gy - 900) / 560) - 0.72) / 0.50, 0, 1)
    a = a * (1 - 0.30 * away)
    a = a + 90 * np.exp(-(((gx - 824) ** 2 + (gy - 965) ** 2) / 25) ** 1.5)  # a light in the eye that lies in the shade
    still = np.pad(a, 90, "reflect")
    write("hedgehog-behind", grey(blur(still, 16)[90:-90, 90:-90] // 2 * 2), [1120, 1390])
    soft = np.clip(blur(np.maximum(m, blur(m, 20) > 0.05), 34) * 1.7 - 0.35, 0, 1)
    parts = [["base", None, a, soft, (985, 1000), 0]]
    rng = np.random.default_rng(41)
    for k in (1, 2):  # the hair of the cheeks in the wind; eyes and snout stay
        move = blur(rng.normal(0, 1, (h // 4, w // 4)), 6)
        move = np.asarray(Image.fromarray((move / move.std()).astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC), float)
        there = np.clip((np.abs(gx - 985) - 215) / 130, 0, 1) * np.clip((1150 - gy) / 120, 0, 1)
        q = soft * np.clip(there * 3, 0, 1)
        parts.append([f"body{k}", "base", take(a, np.clip(gx + (5 + 5 * move) * there, 0, w - 1), gy), q, (985, 1000), 3])
    for n, (x, y), rx, ry in (("lid_l", (826, 962), 46, 34), ("lid_r", (1128, 962), 46, 36)):
        skin = 0.80 * a[np.clip(gy - 78, 0, h - 1).astype(int), gx.astype(int)]
        parts.append([n, "base", skin, np.clip(1.5 - 1.5 * np.hypot((gx - x) / rx, (gy - y) / ry), 0, 1), (x, y - ry), 4])
    rig("hedgehog-face", parts, 1.0, (1120, 1390))
    snout = shape([(900, 1000), (1075, 1000), (1092, 1215), (1086, 1285), (1048, 1326), (925, 1328), (893, 1290), (893, 1210)], 7, (w, h))
    one("hedgehog-snout", a // 3 * 3, m * snout, (985, 1000))


def straw():
    """A dry straw at the trunk that bends with the wind, in 21 steps from the left to the right."""
    part = json.loads((ROOT / "assets/neststraw/neststraw.rig.json").read_text())["parts"][0]
    pic = np.asarray(Image.open(ROOT / "assets/neststraw" / part["file"]).convert("LA").getchannel(0), float)
    h, w = 900, 1300
    for k in range(21):
        bend = (k - 10) / 10
        gy, gx = np.mgrid[0:h, 0:w].astype(float)
        page, cover = np.zeros((h, w)), np.zeros((h, w))
        for long, lean, wide, twig in ((800, 0.10, 8.5, 0), (430, -0.34, 6.0, 1), (300, 0.42, 4.5, 2)):
            s = np.linspace(0, 1, 500)
            ang = lean + (1.25 + 0.3 * twig) * bend * s**1.4 + 0.10 * np.sin(3 * s + twig)
            x, y = 650 + np.cumsum(np.sin(ang)) * long / 500, 880 - np.cumsum(np.cos(ang)) * long / 500
            for i in range(0, 500, 1):
                r_ = wide * (1 - 0.72 * s[i])
                x0, x1, y0, y1 = int(x[i] - r_ - 3), int(x[i] + r_ + 4), int(y[i] - r_ - 3), int(y[i] + r_ + 4)
                if x0 < 0 or y0 < 0 or x1 >= w or y1 >= h:
                    continue
                d = np.hypot(gx[y0:y1, x0:x1] - x[i], gy[y0:y1, x0:x1] - y[i])
                q = np.clip(r_ + 0.5 - d, 0, 1)
                side = np.clip((gx[y0:y1, x0:x1] - x[i]) / max(r_, 1), -1, 1)
                ink = pic[np.clip(int(60 + 900 * s[i]), 0, pic.shape[0] - 1), 60] * 0.92 * (1.04 - 0.34 * side)
                page[y0:y1, x0:x1] = page[y0:y1, x0:x1] * (1 - q) + ink * q
                cover[y0:y1, x0:x1] = np.maximum(cover[y0:y1, x0:x1], q)
        one(f"hedgehog-straw-{k:02d}", np.where(cover < 0.03, 0, page // 4 * 4), cover, (650, 880))


AIR, LIES = 14, 6
KINDS = ("oak", "maple", "beech", "poplar", "gum")


def picture(job):
    name, kind, soft, pose = job
    b, m, pin = leaf(kind, **pose)
    if name[:3] == "tug":
        b = b * 0.84
    if name[:3] in ("air", "bed"):  # dry leaves are not all as light as each other
        b = b * {"oak": 0.98, "maple": 1.14, "beech": 1.08, "poplar": 1.20, "gum": 0.80}[kind]
    if name[:3] == "bed":  # each one lays a soft shade on what lies under it
        b = b * (1.12, 0.94, 1.24, 0.84, 1.04, 1.30)[int(name[-1])]
        b = np.minimum(b, 172 + 0.3 * (b - 172))  # none of them glares
        under = 0.62 * np.roll(blur(m, 15), (12, 5), (0, 1))
        full = np.maximum(m, under)
        b, m = b * m / np.maximum(full, 1e-3), full
    if soft:  # near us, out of focus: small pictures, shown larger
        b, m = blur(b * m, soft) / np.maximum(blur(m, soft), 0.02), blur(m, soft)
        b, m, pin = small(b, m, pin, 0.4)
    one(f"hedgehog-{name}", np.where(m < 0.03, 0, b // 5 * 5), m, pin)


def leaves():
    jobs = []
    for kind, pose in LIE.items():
        jobs.append((f"lie-{kind}", kind, 0, dict(pose, grow=1.35)))
    for j, kind in enumerate(KINDS):
        for k in range(AIR):
            a = 2 * np.pi * k / AIR
            jobs.append((f"air-{kind}-{k:02d}", kind, 0, dict(spin=40 * j + 25 * np.sin(a), tilt=360 * k / AIR, side=34 * np.sin(a + j), roll=30 + 16 * np.cos(a), bow=20 * np.sin(2 * a), grow=1.35)))
        for k in range(LIES):
            jobs.append((f"bed-{kind}-{k}", kind, 0, dict(spin=61 * k + 23 * j, tilt=44 + 5 * ((k * 3 + j) % 5), side=(-22, 14, 28, -10, 20, -30)[k], roll=24 + 6 * ((k + 2 * j) % 5), bow=8 + 4 * (k % 4), grow=1.35)))
    for kind in ("oak", "maple", "poplar"):
        for k in range(8):
            jobs.append((f"soft-{kind}-{k}", kind, 9, dict(spin=30, tilt=45 * k, side=30 * np.sin(k), roll=34, grow=1.7)))
    # The leaf in its mouth from near: hanging, and in a wind that pulls it to the left, in eight steps of a flutter.
    for w in range(4):
        for k in range(8):
            p = w / 3
            jobs.append((f"tug-{w}-{k}", "oak", 0, dict(turn=-16 + 96 * p, tilt=14 + 8 * p, side=-14 + 14 * p, roll=30 - 16 * p, bow=20 - 18 * p, wave=6 + 44 * p, phase=k / 8, grow=1.9, room=1500, stalk=(0.05, 0.05, 0.5, 0.8)[w], long=1 + 0.07 * p)))
    jobs.append(("tug-bit", "oak", 0, dict(turn=0, tilt=16, roll=26, grow=1.9, stalk=0.05, piece="bit")))
    for k in range(6):
        jobs.append((f"tug-gone-{k}", "oak", 0, dict(turn=76 + 24 * k, tilt=30 + 40 * k, side=20, roll=34, wave=30, phase=k / 6, grow=1.9, piece="rest", room=1500)))
    jobs.append(("lie-bit", "oak", 0, dict(spin=30, tilt=52, roll=26, grow=1.35, piece="bit")))
    with Pool(4) as pool:
        pool.map(picture, jobs, chunksize=4)
    print(len(jobs), "leaves")


def main():
    a = place()
    k = W / a.shape[1]
    a = np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, round(a.shape[0] * k)), Image.Resampling.LANCZOS), float)[:H]
    a = 96 + 0.80 * (a - 96)  # middle tones, so that the animal stands out
    write("hedgehog-place", grey(a // 3 * 3), [0, 0])
    # The litter in front, for the feet: it is the same photo, with an uneven upper edge along its twigs.
    rng = np.random.default_rng(7)
    line = sum(s * (lambda v: v / v.std())(np.convolve(rng.normal(0, 1, W + 400), np.hanning(g), "same")[200:-200]) for g, s in ((190, 20), (70, 10), (26, 5)))
    gy = np.arange(H)[:, None]
    m = np.clip((gy - 1452 - line[None, :]) / 3 + 0.5, 0, 1) 
    one("hedgehog-front", np.where(m < 0.03, 0, a // 3 * 3), m, (0, 0))
    # The ground in the near views: the same litter, larger and out of focus, with a soft upper edge.
    b = np.asarray(Image.fromarray(a[1430:1970, 300:1740].astype(np.float32)).resize((1440, 540), Image.Resampling.BICUBIC), float)
    b = blur(np.pad(b, 40, "reflect"), 15)[40:-40, 40:-40]
    up = np.convolve(rng.normal(0, 1, 1840), np.hanning(170), "same")[200:-200]
    m = np.clip((np.arange(540)[:, None] - 90 - 34 * (up / up.std())[None, :]) / 150 + 0.5, 0, 1)
    one("hedgehog-near", np.where(m < 0.03, 0, 0.86 * b // 2 * 2), m, (720, 90))
    sides()
    face()
    straw()
    leaves()
    # Rolled up: another hedgehog, its darker spines made as light as ours.
    b, m = load("curl1"), mask("curl1")
    m = np.clip((m - 0.1) / 0.8, 0, 1) * shape([(-10, 380), (1540, 380), (1540, 1330), (-10, 1330)], 3, (1536, 2048))
    b = 16 + 168 * (blur(np.clip(b, 0, 235), 0.8) / 235) ** 0.92
    b, m, pin = small(b, m, (740, 1230), 0.72)
    one("hedgehog-curl", np.where(m < 0.03, 0, b // 3 * 3), m, pin)
    gy, gx = np.mgrid[0:40, 0:40]
    m = np.clip(1.35 - np.hypot(gx - 20, gy - 20) / 11, 0, 1)
    one("hedgehog-flake", np.full(m.shape, 226.0), np.where(m < 0.03, 0, m), (20, 20))
    gy, gx = np.mgrid[0:200, 0:800]
    m = 0.85 * np.clip(1.2 - np.hypot((gx - 400) / 330, (gy - 100) / 70), 0, 1) ** 1.3
    one("hedgehog-shade", np.zeros(m.shape), np.where(m < 0.03, 0, m), (400, 100))


if __name__ == "__main__":
    main()
