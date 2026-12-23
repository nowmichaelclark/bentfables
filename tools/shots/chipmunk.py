"""The picture of assets/chipmunk: one animal out of two CC0 photos (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/chipmunk.py

In iNaturalist photo 99715362 a dry leaf hides the hind foot, grass hides the
tail and a twig lies on the fur. The foot and the tail come from photo
383789605 (`assets/chipmunk-nut`), which has the same scale. The fur next to
the twig covers it. Nothing is drawn (D39). It reads `chipmunk-body.png` (the
first photo) and `chipmunk-body-mask.png` (its mask by `bent cut mask`) in
~/.cache/bentfables/sources, and writes `puppets/chipmunk.png` and its mask there.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SRC = Path("~/.cache/bentfables/sources").expanduser()
SIZE = (2700, 1400)
# The middle of the tail from its root to its tip: in the photo, and here.
TAIL = [(1350, 1072), (1404, 1095), (1490, 1130), (1568, 1190), (1590, 1251), (1560, 1311), (1473, 1350),
        (1369, 1372), (1239, 1394), (1110, 1433), (1030, 1465)]
LAID = [(1570, 1062), (1700, 1112), (1850, 1140), (2000, 1130), (2150, 1086), (2300, 1015), (2430, 930)]
TWIG = [(1120, 1046), (1230, 994), (1330, 948), (1462, 884)]
# What stays of the first photo: no tail, and no torn edge at the leaf.
KEEP = [(0, 0), (1640, 0), (1668, 1010), (1652, 1090), (1610, 1165), (1540, 1198), (1440, 1204),
        (1340, 1190), (1260, 1130), (1208, 1062), (1180, 1020), (1120, 1042), (1100, 1200), (0, 1200)]


def region(points, size, blur):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return page.filter(ImageFilter.GaussianBlur(blur))


def times(a, b):
    return Image.fromarray((np.asarray(a, float) * np.asarray(b, float) / 255).astype(np.uint8))


def without_twig(img, mask):
    line = Image.new("L", img.size, 0)
    ImageDraw.Draw(line).line(TWIG, fill=255, width=34, joint="curve")
    soft = line.filter(ImageFilter.GaussianBlur(4))
    # The fur above goes over the upper half, the fur below over the lower half.
    a = np.asarray(img, float)
    up, down = np.roll(a, (40, 17), (0, 1)), np.roll(a, (-40, -17), (0, 1))
    x, y = np.meshgrid(np.arange(img.width), np.arange(img.height))
    path = np.interp(x, [p[0] for p in TWIG], [p[1] for p in TWIG])
    t = np.clip((y - path) / 24 + 0.5, 0, 1)
    k = np.asarray(soft, float) / 255
    out = a * (1 - k) + (up * (1 - t) + down * t) * k
    inner = Image.new("L", img.size, 0)
    ImageDraw.Draw(inner).line([(1185, 1015), *TWIG[1:]], fill=255, width=26, joint="curve")
    whole = Image.fromarray(np.maximum(np.asarray(mask), np.asarray(inner)))
    return Image.fromarray(out.astype(np.uint8)), whole


def curve(points, n=400):
    """`n` even steps along a smooth line through the points, and its normals."""
    p = np.array(points, float)
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    at = np.linspace(0, far[-1], n)
    q = np.stack([np.interp(at, far, p[:, i]) for i in (0, 1)], 1)
    ends = np.r_[np.repeat(q[:1], 40, 0), q, np.repeat(q[-1:], 40, 0)]
    w = np.hanning(61) / np.hanning(61).sum()
    smooth = np.stack([np.convolve(ends[:, i], w, "same") for i in (0, 1)], 1)[40:-40]
    d = np.gradient(smooth, axis=0)
    d /= np.hypot(*d.T)[:, None]
    return smooth, np.stack([d[:, 1], -d[:, 0]], 1)


def laid(layers):
    """The tail along the curve LAID: each hair keeps its place on the tail."""
    old, old_n = curve(TAIL)
    new, new_n = curve(LAID)
    x0, y0, x1, y1 = 1500, 700, SIZE[0], SIZE[1]
    x, y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    best, near = np.full(x.shape, 1e18), np.zeros(x.shape, int)
    for i in range(0, len(new), 2):
        far = (x - new[i, 0]) ** 2 + (y - new[i, 1]) ** 2
        near[far < best] = i
        best = np.minimum(best, far)
    d = np.stack([x, y], -1) - new[near]
    across = (d * new_n[near]).sum(-1)
    along = np.stack([-new_n[..., 1], new_n[..., 0]], -1)
    rest = (d * along[near]).sum(-1)  # past the tip, and between two steps
    old_along = np.stack([-old_n[..., 1], old_n[..., 0]], -1)
    src = old[near] + across[..., None] * old_n[near] + rest[..., None] * old_along[near]
    # On the inner side of the old bend the hairs would come twice.
    ok = np.clip((across + 88) / 14, 0, 1) * (across < 135)
    out = []
    for layer in layers:
        a = np.asarray(layer, float)
        fx, fy = np.clip(src[..., 0], 0, a.shape[1] - 2), np.clip(src[..., 1], 0, a.shape[0] - 2)
        i, j = fx.astype(int), fy.astype(int)
        u, v = fx - i, fy - j
        val = (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v
        full = Image.new("L", SIZE, 0)
        full.paste(Image.fromarray((val * ok).astype(np.uint8)), (x0, y0))
        out.append(full)
    return out


def main():
    body = Image.open(SRC / "chipmunk-body.png").convert("L")
    body, mask = without_twig(body, Image.open(SRC / "chipmunk-body-mask.png").convert("L"))
    mask = times(mask, region(KEEP, body.size, 2.5))

    other = Image.open(SRC / "puppets/chipmunk-nut.png").convert("L")
    cut = Image.open(ROOT / "assets/chipmunk-nut/mask.png").convert("L")
    foot = times(cut, region([(880, 1030), (1290, 1030), (1290, 1230), (880, 1230)], other.size, 10))
    tail = times(cut, region([(1330, 1005), (1420, 990), (1700, 1060), (1700, 1536), (1000, 1536),
                              (1000, 1270), (1440, 1230), (1330, 1130)], other.size, 6))

    page = Image.new("LA", SIZE, (0, 0))

    def put(img, alpha, pin, at, scale, turn, lift=1.0):
        """Turn and scale round `pin`, then lay it with its pin on `at`."""
        c, s = np.cos(np.radians(turn)) / scale, np.sin(np.radians(turn)) / scale
        m = (c, -s, pin[0] - c * at[0] + s * at[1], s, c, pin[1] - s * at[0] - c * at[1])
        turned = [i.transform(SIZE, Image.Transform.AFFINE, m, Image.Resampling.BICUBIC) for i in (img, alpha)]
        light = turned[0].point(lambda v: min(255, int(v * lift)))
        top = Image.merge("LA", (light, turned[1])).convert("RGBA")
        return Image.alpha_composite(page.convert("RGBA"), top).convert("LA")

    light, alpha = laid([other, tail])
    page = Image.merge("LA", (light.point(lambda v: min(255, int(v * 1.15))), alpha))
    page = put(other, foot, (1175, 1130), (1455, 1180), 1.1, 0, 1.1)
    page = put(body, mask, (0, 0), (0, 0), 1.0, 0)
    light, alpha = page.crop((250, 0, *SIZE)).split()
    # The fur goes on past its edge, so that no other tone mixes in there.
    a = np.asarray(alpha, float) / 255
    v = np.asarray(light, float) * a
    for blur in (3, 12, 60):
        k = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), float) / 255
        near = np.asarray(Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), float)
        fill = np.where(k > 0.02, near / np.maximum(k, 0.02), 0)
        v, a = v + (1 - a) * fill * (k > 0.02), np.maximum(a, k > 0.02)
    Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).save(SRC / "puppets/chipmunk.png")
    alpha.save(SRC / "puppets/chipmunk-mask.png")


if __name__ == "__main__":
    main()
