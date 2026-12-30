"""The hedgehog and its bed, for scenes/quiet-hedgehog (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/hedgehog.py

It reads, in ~/.cache/bentfables/sources/walk, photos from iNaturalist and their masks (`bent cut mask`): `hog1.jpg` to
`hog6.jpg` (391055502, 391055474, 391055458, 391055478, 391055476, 391055494: one hedgehog), `root62.jpg` (614318251, the
hollow) and `beechleaf.jpg` (478472855). The other leaves are figures of the library. It writes the figures `hedgehog-*`.
"""

import sys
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
}


def leaf(kind, spin=0.0, tilt=0.0, side=0.0, turn=0.0, bow=0.0, roll=0.0, over=2, room=1000):
    """A dry leaf as a thin sheet in space. Its blade hangs down from the foot at the pin. Angles in degrees: tilt back,
    side round its midrib, spin on the ground before it is tilted, turn in the picture (clockwise); bow over its length, roll of its edges."""
    import json

    fig, k, foot, tip = LEAVES[kind]
    if fig == "beechleaf":
        ink, m = load(fig), mask(fig) * 255
    else:
        d = ROOT / "assets" / fig
        part = json.loads((d / f"{fig}.rig.json").read_text())["parts"][0]
        pic = Image.open(d / part["file"]).convert("LA")
        ink, m = (np.asarray(pic.getchannel(c), float) for c in "LA")
    h, w = ink.shape
    f, t = np.array(foot) * (w, h), np.array(tip) * (w, h)
    down = (t - f) / np.hypot(*(t - f))
    across = np.array([-down[1], down[0]])
    n = 0.45 / k
    reach = np.hypot(w, h)
    b, a = np.arange(-reach * 0.55, reach * 0.95, n), np.arange(-reach * 0.6, reach * 0.6, n)
    px, py = f[0] + a[None, :] * across[0] + b[:, None] * down[0], f[1] + a[None, :] * across[1] + b[:, None] * down[1]
    inside = (px > 0) & (py > 0) & (px < w - 1) & (py < h - 1)
    tone = take(ink, px.clip(0, w - 1), py.clip(0, h - 1))
    alpha = take(m / 255, px.clip(0, w - 1), py.clip(0, h - 1)) * inside
    even = blur(tone * alpha, 40) / np.maximum(blur(alpha, 40), 0.05)
    tone = 140 + 0.62 * np.clip(tone - even, -70, 60) + 0.25 * (even - 140)
    size = float(np.hypot(*(t - f)))
    s, e = np.clip(b / size, -0.6, 1.1), a / (0.5 * w)
    lean = np.radians(bow) * s
    y, z0 = np.cumsum(np.cos(lean)) * n, -np.cumsum(np.sin(lean)) * n
    zero = np.argmin(np.abs(b))
    y, z0 = y - y[zero], z0 - z0[zero]
    ang = np.radians(roll) * np.abs(e) ** 1.4 * np.clip(0.4 + s, 0.1, 1.2)[:, None]
    c = len(a) // 2
    lat, up = np.zeros(ang.shape), np.zeros(ang.shape)
    lat[:, c:], up[:, c:] = np.cumsum(np.cos(ang[:, c:]), 1) * n, np.cumsum(np.sin(ang[:, c:]), 1) * n
    lat[:, :c], up[:, :c] = -np.cumsum(np.cos(ang[:, :c][:, ::-1]), 1)[:, ::-1] * n, np.cumsum(np.sin(ang[:, :c][:, ::-1]), 1)[:, ::-1] * n
    up = up + 5 * np.sin(b[:, None] / 60 + 2 * np.sign(a)[None, :]) * np.abs(e) ** 1.5 + blur(tone - blur(tone, 6), 1.5) * 0.12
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
    ink = np.where(back, 160 + 0.6 * (tone - 148), tone) * (0.62 + 0.72 * np.clip(lit, 0, 1))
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


def main():
    a = place()
    k = W / a.shape[1]
    a = np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, round(a.shape[0] * k)), Image.Resampling.LANCZOS), float)[:H]
    a = 96 + 0.80 * (a - 96)  # middle tones, so that the animal stands out
    write("hedgehog-place", grey(a // 3 * 3), [0, 0])
    far = blur(np.pad(a, 60, "reflect"), 13)[60:-60, 60:-60]  # behind the face, out of focus
    far = far + np.random.default_rng(2).normal(0, 1.6, far.shape)
    write("hedgehog-soft", grey(np.asarray(Image.fromarray(far.astype(np.float32)).resize((W // 2, H // 2), Image.Resampling.BICUBIC)) // 2 * 2), [0, 0])
    # The litter in front, for the feet: it is the same photo, with an uneven upper edge along its twigs.
    rng = np.random.default_rng(7)
    line = sum(s * (lambda v: v / v.std())(np.convolve(rng.normal(0, 1, W + 400), np.hanning(g), "same")[200:-200]) for g, s in ((190, 20), (70, 10), (26, 5)))
    gy = np.arange(H)[:, None]
    m = np.clip((gy - 1452 - line[None, :]) / 3 + 0.5, 0, 1) 
    one("hedgehog-front", np.where(m < 0.03, 0, a // 3 * 3), m, (0, 0))
    for name, size in (("side", 0.80), ("step", 0.80), ("walk", 0.80), ("left", 0.80), ("face", 1.0), ("low", 1.0)):
        b, m, pin = hog(name)
        if name in ("face", "low"):  # its flanks are out of focus in the photo, so their edge is soft too
            gy, gx = np.mgrid[0 : m.shape[0], 0 : m.shape[1]]
            mid = {"face": (980, 1050), "low": (1130, 900)}[name]
            wide = np.clip((np.hypot((gx - mid[0]) / 1.0, (gy - mid[1]) / 1.15) - 300) / 260, 0, 1)
            thin = np.clip((blur(m, 14) - 0.42) / 0.55, 0, 1)
            m = m * (1 - wide) + thin * wide
        b, m, pin = small(b, m, pin, size)
        one(f"hedgehog-{name}", np.where(m < 0.03, 0, b // 3 * 3), m, pin)
    # The snout alone, to lie over a leaf in its mouth.
    b, m, pin = hog("face")
    snout = shape([(925, 1120), (1040, 1120), (1080, 1210), (1078, 1290), (1040, 1322), (920, 1322), (890, 1290), (890, 1210)], 9, (b.shape[1], b.shape[0]))
    one("hedgehog-snout", b // 3 * 3, m * snout, pin)
    for kind, pose in LIE.items():
        b, m, pin = leaf(kind, **pose)
        one(f"hedgehog-lie-{kind}", np.where(m < 0.03, 0, b // 4 * 4), m, pin)
    b, m, pin = leaf("oak", tilt=16, turn=-64, side=-18, roll=26, bow=22, room=1400)
    one("hedgehog-held", np.where(m < 0.03, 0, b // 4 * 4), m, pin)
    gy, gx = np.mgrid[0:200, 0:800]
    m = 0.85 * np.clip(1.2 - np.hypot((gx - 400) / 330, (gy - 100) / 70), 0, 1) ** 1.3
    one("hedgehog-shade", np.zeros(m.shape), np.where(m < 0.03, 0, m), (400, 100))


if __name__ == "__main__":
    main()
