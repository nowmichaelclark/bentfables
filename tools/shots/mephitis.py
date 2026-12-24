"""One real striped skunk that lies and gazes, and the fallen leaves round her (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/mephitis.py

It reads in ~/.cache/bentfables/sources/mephitis:
- skunk.jpg: iNaturalist photo 73624749 (CC BY), and skunk-mask.png, its mask
  by BiRefNet-lite (MIT).
- ground.jpg: iNaturalist photo 477092482 (CC0), leaves on the ground.

The figures, all in the pixels of their photo, with the pin of [0, 0] there:
- `mephitis-0` to `mephitis-6`: she breathes in. One photo, bent (stretch.py).
  Her head stays where it is. The straws of the photo in front of her are gone:
  her own fur from beside them covers them.
- `mephitis-lids`: her own fur from above the eyes, to close them.
- `mephitis-nose-1`, `mephitis-nose-2`: the nose, moved a little.
- `mephitis-shade`: the soft shade under her.
- `mephitis-ground`: the leaves behind and under her, with a soft edge.
- `mephitis-front`: the lower part of the same leaves, cut along the leaves,
  to lie before her feet. `mephitis-leaf-1` to `-4`: single leaves of it.
  `mephitis-hem`: only the leaves of it close to her.
  `mephitis-far`: the leaves farther off. `mephitis-touch` and
  `mephitis-under-1` to `-4`: the shade where leaves touch her.
  `mephitis-near-3` and `-4`: single leaves near the eye, dark and not sharp.
Her mouth is shut in the photo, and nothing here can open it.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp  # noqa: E402
from stretch import bend  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/mephitis").expanduser()
EYES = ((613, 769, 15, 14), (725, 776, 15, 13))  # x, y and the half sizes

# leaves of ground.jpg: the edge of the ones in front, and four single ones
LIP = [(0, 1008), (68, 1005), (130, 1029), (168, 1042), (226, 1027), (240, 1042), (257, 995), (274, 971), (329, 974), (349, 1022), (363, 1056), (401, 1012), (433, 1046), (438, 1070), (437, 1001), (455, 933), (479, 905), (575, 877), (572, 953), (688, 977), (740, 971), (788, 1001), (808, 988), (849, 1001), (856, 1056), (952, 1066), (1075, 977), (1110, 1029), (1158, 1053), (1205, 1022), (1236, 995), (1281, 989), (1267, 1036), (1322, 1036), (1363, 1063), (1384, 1049), (1452, 1036), (1449, 998), (1473, 953), (1497, 905), (1548, 892), (1610, 947), (1637, 1005), (1705, 977), (1712, 1001), (1733, 1008), (1877, 971), (1870, 1001), (1932, 1036), (1955, 1029), (2048, 1056), (2048, 1100), (2048, 1536), (0, 1536)]
LEAVES = [[(1449, 998), (1473, 953), (1474, 916), (1497, 905), (1548, 892), (1582, 926), (1610, 947), (1582, 981), (1572, 1005), (1541, 1029), (1514, 1022), (1479, 998)], [(1144, 1125), (1164, 1087), (1205, 1036), (1202, 1022), (1236, 995), (1281, 989), (1274, 1022), (1264, 1049), (1205, 1087)], [(1733, 1008), (1788, 1003), (1877, 971), (1866, 1005), (1849, 1036), (1825, 1077), (1774, 1042), (1743, 1025)], [(688, 977), (740, 971), (788, 1001), (764, 1039), (733, 1063), (712, 1036), (699, 1012)]]


def arr(img):
    return np.asarray(img, float)


def img8(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def blur(a, r):
    return arr(img8(a * 255).filter(ImageFilter.GaussianBlur(r))) / 255


def shape(size, points, r):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def oval(size, x, y, a, b, r):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).ellipse((x - a, y - b, x + a, y + b), fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def rig(name, picture, alpha):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    la = Image.merge("LA", (img8(picture), img8(alpha * 255)))
    seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
    la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
    box = seen.getbbox()
    la.crop(box).save(d / "parts/body.png", optimize=True)
    part = {"name": "body", "file": "parts/body.png", "pin": [-box[0], -box[1]], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")


def cover(p, hole, fur):
    """Each run of the hole in a column gets the fur above and below it, mirrored."""
    out, h = p.copy(), p.shape[0]
    for x in np.nonzero(hole.any(axis=0))[0]:
        good = np.nonzero(fur[:, x])[0]
        ys = np.nonzero(hole[:, x])[0]
        for run in np.split(ys, np.nonzero(np.diff(ys) > 1)[0] + 1):
            up, down = good[good < run[0]], good[good > run[-1]]
            if not len(up) and not len(down):
                continue
            n = np.arange(len(run))
            u = p[up[np.maximum(len(up) - 1 - n - 3, 0)], x] if len(up) else None
            d = p[down[np.minimum(n[::-1] + 3, len(down) - 1)], x] if len(down) > 12 else None
            t = ramp(((n + 1) / (len(run) + 1) - 0.25) / 0.5)
            out[run, x] = d if u is None else u if d is None else u * (1 - t) + d * t
    return out


def main():
    p = arr(Image.open(SRC / "skunk.jpg").convert("L"))
    m = arr(Image.open(SRC / "skunk-mask.png").convert("L")) / 255
    size = (p.shape[1], p.shape[0])
    hard = img8((m > 0.5) * 255.0)
    # the straws lie in the gaps of the mask: close them inside her body and her tail
    whole = arr(hard.filter(ImageFilter.MaxFilter(47)).filter(ImageFilter.MinFilter(47))) / 255
    body = shape(size, [(575, 640), (1000, 640), (1260, 780), (1330, 900), (1220, 960), (1215, 1100), (1090, 1140), (600, 1085), (575, 1000)], 0)
    tail = shape(size, [(1230, 760), (1500, 660), (1690, 720), (1900, 830), (1900, 900), (1400, 900), (1330, 960)], 0)
    whole = np.maximum(whole, body * (arr(hard.filter(ImageFilter.MaxFilter(61)).filter(ImageFilter.MinFilter(61))) / 255))
    rows = np.arange(size[1])[:, None]
    cols = np.arange(size[0])[None, :]
    room = ((body > 0.5) & (rows > 850)) | ((tail > 0.5) & (rows > 725) & (rows < 890) & (((cols > 1582) & (cols < 1608)) | ((cols > 1622) & (cols < 1662)) | ((cols > 1672) & (cols < 1712))))
    gap = (whole > 0.5) & (m < 0.93) & room
    inner = arr(img8(whole * 255).filter(ImageFilter.MinFilter(9))) > 128
    gap = arr(img8((gap & inner) * 255.0).filter(ImageFilter.MaxFilter(9))) > 128
    side = gap & (np.arange(size[0]) > 1400)
    fur = m > 0.93
    p = cover(p, gap & ~side, fur)
    p = cover(p.T, side.T, fur.T).T
    m = m * (1 - shape(size, [(1420, 925), (1600, 925), (1600, 1020), (1420, 1020)], 3))
    alpha = np.where(gap | inner & (body > 0.5), 1, m)
    # the light of the forest: soft and grey
    v = p / 255
    # her black is deep and wet, and the stripe is the lightest thing in the picture
    p = 6 + 236 * np.clip((v - 0.03) / 0.93, 0, 1) ** 0.92
    # the eyes and the nose: only the light that the photo has there, raised
    for x, y, w, h, gain, power in ((613, 769, 25, 22, 1.5, 0.80), (725, 776, 25, 21, 2.3, 0.85), (663, 846, 40, 28, 1.25, 0.90)):
        o = oval(size, x, y, w, h, 7)
        p = p * (1 - o) + o * np.clip(4 + 238 * gain * np.clip((v - 0.03) / 0.93, 0, 1) ** (1 / power), 0, 250)
    # no light straw in the soft edge
    solid = (alpha > 0.95).astype(float)
    near = blur(solid, 4)
    p = np.where((alpha < 0.95) & (near > 0.03), np.minimum(p, blur(p / 255 * solid, 4) * 255 / np.maximum(near, 0.02)), p)
    # ---- the breath: the flank and the back rise, the head and the feet stay
    still = [(560, 700), (560, 780), (600, 860), (660, 880), (720, 860), (790, 720), (760, 650), (680, 640), (613, 769), (725, 776), (580, 960), (600, 1080), (760, 1130), (1000, 1160), (1200, 1110), (1500, 660), (1700, 720), (1500, 900), (1900, 850), (1400, 960), (0, 0), (2047, 0), (0, 1365), (2047, 1365), (1024, 0), (1024, 1365)]
    moves = [((880, 632), (0, -7)), ((1000, 660), (2, -8)), ((1120, 720), (4, -6)), ((950, 780), (0, -5)), ((1100, 900), (4, -3)), ((900, 950), (-1, 1)), ((1210, 990), (6, 0)), ((840, 860), (-2, -2)), ((1250, 800), (2, -1))]
    frm = np.array(still + [q for q, _ in moves], float)
    for i in range(7):
        s = i / 6
        to = np.array(still + [(x + dx * s, y + dy * s) for (x, y), (dx, dy) in moves], float)
        rig(f"mephitis-{i}", p if i == 0 else bend(p, to, frm), alpha if i == 0 else bend(alpha, to, frm))
    # ---- the lids: the fur from above each eye
    a, q = np.zeros_like(p), p.copy()
    for x, y, w, h in EYES:
        up = np.roll(p, 27, axis=0)
        o = oval(size, x, y, w, h, 2.2)
        q = np.where(o > 0, up * 0.9, q)
        a = np.maximum(a, o)
    rig("mephitis-lids", q, a)
    # ---- the nose
    nose = [(640, 838), (662, 832), (686, 838), (640, 855), (662, 862), (688, 852)]
    ring = [(600, 820), (600, 880), (660, 800), (720, 820), (725, 880), (660, 886), (630, 884), (700, 884), (613, 769), (725, 776), (0, 0), (2047, 0), (0, 1365), (2047, 1365)]
    for i, (dx, dy, wide) in enumerate(((-1.5, -3.5, 1.04), (1.5, -2, 0.95)), 1):
        to = np.array(ring + [(664 + (x - 664) * wide + dx, y + dy) for x, y in nose], float)
        rig(f"mephitis-nose-{i}", bend(p, to, np.array(ring + nose, float)), oval(size, 663, 846, 50, 36, 6))
    # ---- the shade
    rig("mephitis-shade", np.full_like(p, 14.0), 0.8 * oval(size, 900, 1105, 330, 40, 26) + 0.18 * oval(size, 940, 1090, 480, 80, 50))
    # ---- the leaves
    g = arr(Image.open(SRC / "ground.jpg").convert("L"))
    h, w = g.shape
    far = blur(g / 255, 150) * 255
    g = np.clip(80 + (g - far) * 1.0 + (far - far.mean()) * 0.10, 8, 190)
    x, y = np.arange(w)[None, :], np.arange(h)[:, None]
    # the edge is not a line: it follows light and dark leaves, and it is round
    out = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    clump = blur(np.clip((g - 60) / 80, 0, 1), 16)
    wave = 0.07 * np.sin(3 * np.arctan2(y - h / 2, x - w / 2) + 1) + 0.05 * np.sin(7 * np.arctan2(y - h / 2, x - w / 2))
    edge = ramp((1.10 + wave + 0.5 * (clump - 0.5) - out) / 0.34) * ramp(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 120)
    rig("mephitis-ground", g, edge)
    lip = shape((w, h), LIP, 1.6)
    rig("mephitis-front", g, lip * edge)
    # only the leaves close to her, for the view from far away
    rig("mephitis-hem", g, lip * oval((w, h), 960, 985, 400, 62, 40))
    # the same leaves farther off: not so sharp
    far = blur(g / 255, 3.2) * 255
    rig("mephitis-far", 96 + (far - 80) * 0.8, edge)
    # the shade where the leaves touch her
    rig("mephitis-touch", np.full_like(g, 5.0), 0.85 * np.roll(blur(lip, 11), -9, axis=0) * oval((w, h), 960, 985, 430, 90, 30))
    for i, leaf in enumerate(LEAVES, 1):
        s = shape((w, h), leaf, 1.2)
        rig(f"mephitis-leaf-{i}", g, s)
        rig(f"mephitis-under-{i}", np.full_like(g, 5.0), 0.75 * blur(s, 9))
    # single leaves very near the eye: dark and not sharp
    for i in (3, 4):
        s = blur(shape((w, h), LEAVES[i - 1], 1.2), 5)
        rig(f"mephitis-near-{i}", blur(g / 255, 4) * 255 * 0.62, s)


if __name__ == "__main__":
    main()
