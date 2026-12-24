"""One gray treefrog that calls at night, from two photos of the same frog (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/treefrog.py

It reads full.jpg (photo 642275143, the throat full of air) and flat.jpg
(photo 642275146, the throat nearly flat) in
~/.cache/bentfables/sources/treefrog (iNaturalist observation 351920021,
CC BY), and their masks full-mask.png and flat-mask.png, made by
BiRefNet-lite (MIT). All figures have the pin of [0, 0] of the place:

- `treefrog-place`: the wet trunk and the leaves without the frog. Its far
  hand is there: it holds the trunk behind the throat.
- `treefrog-0` to `treefrog-10`: the frog. 0 is the flat photo and 10 is the
  full one. Between them both photos are stretched to the same shape and laid
  over each other. Nothing is made up. Show one at a time.
- `treefrog-wet`: the light on the wet trunk, as it lies in flat.jpg.
- `treefrog-drop`: the drop at the tip of the leaf, alone.

The points below are pixels: a point in full.jpg, and the same point of the
frog in flat.jpg after `SAME` has laid it over full.jpg.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/treefrog").expanduser()
W, H = 2880, 2160
K = 2880 / 1365  # stage pixels for one pixel of full.jpg
TOP = 520  # the first row of full.jpg on the stage
# how full the throat is in each figure: small steps for the breath, and for the trembling of a call
STEPS = (0, 0.05, 0.1, 0.2, 0.32, 0.45, 0.58, 0.7, 0.82, 0.91, 1)
# flat.jpg on full.jpg: scale, turn part, x, y. Once by the frog, once by the trunk.
SAME = (1.0559, -0.0022, -52.45, -35.77)
TRUNK = (1.058, -0.016, -73.65, -28.10)
FAR_HAND = [(425, 740), (460, 740), (515, 812), (561, 832), (566, 864), (577, 886), (584, 894), (566, 925), (510, 912), (470, 900), (440, 850)]
DROP = (1285, 1218)  # the tip of the big leaf in full.jpg
THROAT = [
    (680, 688, 678, 750), (640, 645, 655, 757), (570, 633, 622, 756), (485, 665, 585, 770), (445, 730, 565, 798),
    (438, 795, 560, 828), (453, 865, 565, 862), (495, 918, 575, 883), (548, 948, 595, 895), (608, 805, 625, 815),
    (530, 730, 595, 795), (520, 830, 590, 840), (590, 720, 630, 785), (670, 770, 678, 800), (570, 890, 615, 875),
    (640, 825, 655, 840),
]
# the edge of the throat in full.jpg, and of the small one in flat.jpg
BIG = [(680, 688), (640, 645), (570, 633), (485, 665), (445, 730), (438, 795), (453, 865), (495, 918), (548, 948), (570, 918), (615, 892), (662, 862), (694, 800), (696, 740)]
SMALL = [(678, 750), (655, 757), (622, 756), (585, 770), (565, 798), (560, 828), (565, 862), (575, 883), (592, 893), (615, 890), (645, 885), (672, 862), (690, 815), (686, 775)]
# the rim of the big throat, which must not stay behind
RIM = [(692, 676), (668, 651), (645, 635), (607, 625), (570, 622), (522, 632), (479, 656), (452, 687), (435, 725), (427, 795), (433, 838), (443, 870), (462, 900), (489, 927), (518, 945), (546, 959), (552, 924), (530, 912), (508, 898), (488, 877), (474, 853), (467, 829), (462, 796), (466, 742), (477, 712), (498, 685), (532, 666), (570, 657), (600, 659), (630, 667), (649, 680), (667, 701)]
BY_HAND = [
    (823, 750, 820, 755), (810, 860, 815, 865), (813, 1000, 817, 1000), (810, 1100, 815, 1100), (780, 1200, 800, 1200),
    (740, 1290, 748, 1300), (555, 1040, 518, 1050), (533, 1100, 512, 1100), (533, 1160, 525, 1170), (560, 1220, 550, 1225),
    (435, 883, 440, 879),
]
MATCHED = [
    (547, 1267, 550, 1265), (471, 1238, 474, 1235), (718, 1178, 760, 1198), (580, 1326, 580, 1326), (586, 1408, 585, 1408),
    (621, 1338, 622, 1340), (596, 1377, 595, 1377), (603, 1446, 601, 1446), (581, 1069, 574, 1088), (584, 1291, 586, 1291),
    (548, 1302, 550, 1300), (361, 956, 356, 952), (789, 832, 789, 830), (431, 1240, 434, 1236), (396, 901, 396, 891),
    (388, 1293, 391, 1288), (468, 1300, 470, 1297), (368, 1202, 371, 1197), (727, 732, 726, 733), (382, 922, 376, 917),
    (722, 867, 726, 870), (603, 1034, 605, 1051), (602, 1258, 606, 1259), (480, 1017, 481, 1008), (528, 1021, 528, 1012),
    (752, 1159, 792, 1174), (795, 772, 794, 770), (508, 1301, 510, 1298), (489, 978, 490, 968), (767, 810, 767, 808),
    (731, 684, 729, 686), (754, 733, 754, 733), (805, 809, 805, 807), (647, 1401, 646, 1404), (670, 1224, 702, 1252),
    (761, 862, 763, 861), (347, 933, 343, 927), (698, 732, 697, 734), (668, 1158, 701, 1182), (641, 1223, 665, 1252),
    (630, 1457, 628, 1458), (727, 838, 727, 840), (657, 1377, 657, 1380), (654, 934, 684, 956), (446, 1275, 448, 1272),
    (733, 812, 733, 813), (562, 1408, 561, 1406), (617, 1285, 621, 1287), (571, 1361, 571, 1360), (485, 1276, 488, 1273),
    (660, 855, 675, 879), (670, 1192, 702, 1218), (597, 1125, 601, 1147), (639, 1312, 644, 1316), (448, 941, 449, 932),
    (620, 1390, 619, 1392), (421, 1268, 424, 1264), (576, 1111, 569, 1132), (399, 1237, 403, 1232), (409, 940, 403, 932),
    (544, 1352, 545, 1350), (742, 708, 740, 710), (632, 1118, 655, 1140), (560, 1020, 559, 1011), (706, 1149, 747, 1169),
    (612, 1114, 625, 1136), (726, 771, 725, 772), (642, 888, 666, 912), (692, 1214, 729, 1240), (710, 796, 709, 797),
    (784, 716, 784, 720), (638, 1163, 663, 1187), (647, 1431, 646, 1434), (730, 1207, 770, 1226), (522, 1328, 523, 1325),
    (757, 835, 757, 834), (425, 1295, 427, 1291), (507, 1237, 509, 1235), (757, 1082, 795, 1094), (767, 759, 767, 757),
    (543, 977, 543, 969), (414, 982, 412, 973), (693, 699, 692, 701), (506, 1000, 507, 992), (560, 1226, 566, 1225),
    (572, 965, 577, 958), (388, 956, 382, 950), (708, 756, 707, 756), (636, 1191, 658, 1217), (624, 1362, 624, 1364),
    (604, 1310, 605, 1312), (386, 868, 388, 857), (628, 1003, 646, 1023), (739, 1133, 780, 1148), (595, 1345, 595, 1345),
    (682, 1353, 687, 1354), (803, 735, 802, 739), (689, 1159, 727, 1181), (435, 991, 437, 981), (570, 1133, 562, 1155),
    (719, 1115, 760, 1132), (687, 1242, 722, 1270), (572, 1264, 576, 1264), (584, 1236, 588, 1236), (602, 1099, 608, 1120),
    (663, 1135, 696, 1157), (470, 995, 470, 986), (679, 1378, 681, 1380), (610, 962, 615, 960), (469, 954, 470, 945),
    (784, 856, 787, 856), (516, 965, 517, 956), (488, 1315, 490, 1311), (602, 1068, 603, 1088), (395, 1212, 399, 1208),
    (515, 1260, 517, 1258), (661, 985, 694, 1005), (661, 1314, 670, 1325), (698, 1190, 739, 1213), (651, 1341, 652, 1344),
    (753, 1112, 792, 1126), (689, 846, 697, 862), (659, 1454, 657, 1456), (621, 1161, 639, 1185), (753, 786, 752, 784),
    (709, 1088, 751, 1106), (442, 911, 445, 904), (683, 923, 714, 939), (620, 1419, 618, 1420), (569, 994, 568, 986),
    (761, 1034, 798, 1044), (426, 928, 426, 919), (446, 968, 447, 959), (626, 1254, 634, 1259),
]


def arr(img):
    return np.asarray(img, float)


def grey(a):
    # steps of 3: the files are much smaller, and nobody sees it
    a = np.where(a < 252, np.round(np.asarray(a) / 3) * 3, a)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def soft(a, r):
    return arr(grey(a * 255).filter(ImageFilter.GaussianBlur(r))) / 255


def grow(a, n):
    small = grey(a * 255).resize((W // 4, H // 4))
    return arr(small.filter(ImageFilter.MaxFilter(n // 4 * 2 + 1)).resize((W, H))) / 255


def lay(img, a=1.0, b=0.0, x=0.0, y=0.0):
    """A photo on the stage. a, b: scale and turn. x, y: where its corner lies on full.jpg."""
    n = a * a + b * b
    c, s = a / n / K, b / n / K
    ox, oy = -x, TOP - y
    m = (c, s, (a * ox + b * oy) / n, -s, c, (-b * ox + a * oy) / n)
    return arr(img.transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BICUBIC, fillcolor=0))


def shape(points, r):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([(x * K, (y - TOP) * K) for x, y in points], fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def bend(a, to, frm):
    """The picture a, stretched so that the points `frm` come to `to` (a thin plate spline)."""

    def rise(d2):
        return d2 * np.log(np.maximum(d2, 1e-9)) / 2

    size = 1000.0
    p, q = to / size, frm / size
    n = len(p)
    k = rise(((p[:, None] - p[None]) ** 2).sum(-1)) + 2e-4 * np.eye(n)
    one = np.hstack([np.ones((n, 1)), p])
    big = np.vstack([np.hstack([k, one]), np.hstack([one.T, np.zeros((3, 3))])])
    w = np.linalg.solve(big, np.vstack([q, np.zeros((3, 2))]))
    gx, gy = np.meshgrid(np.arange(0, W + 8, 8), np.arange(0, H + 8, 8))
    g = np.stack([gx.ravel(), gy.ravel()], 1) / size
    out = rise(((g[:, None] - p[None]) ** 2).sum(-1)) @ w[:n] + np.hstack([np.ones((len(g), 1)), g]) @ w[n:]
    maps = []
    for c in range(2):
        m = Image.fromarray((out[:, c] * size).reshape(gx.shape).astype(np.float32))
        # grid point i lies at stage pixel 8 i
        maps.append(np.asarray(m.transform((W, H), Image.Transform.AFFINE, (1 / 8, 0, 0.5 - 1 / 16, 0, 1 / 8, 0.5 - 1 / 16), Image.Resampling.BILINEAR)))
    x, y = np.clip(maps[0], 0, W - 1.001), np.clip(maps[1], 0, H - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def rig(name, picture, alpha):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    if alpha is None:
        img, at = grey(picture), (0, 0)
    else:
        la = Image.merge("LA", (grey(picture), grey(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
        la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
        at = seen.getbbox()
        img = la.crop(at)
    img.save(d / "parts/body.png", optimize=True)
    part = {"name": "body", "file": "parts/body.png", "pin": [-at[0], -at[1]], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")


def main():
    full, flat = (Image.open(SRC / f"{n}.jpg").convert("L") for n in ("full", "flat"))
    mfull, mflat = (Image.open(SRC / f"{n}-mask.png").convert("L") for n in ("full", "flat"))
    a, ma = lay(full), lay(mfull) / 255
    b, mb = lay(flat, *SAME), lay(mflat, *SAME) / 255
    hand = shape(FAR_HAND, 2)
    # ---- the place
    t, mt = lay(flat, *TRUNK), lay(mflat, *TRUNK) / 255
    # each pixel from a photo in which the frog is not there, close up to its edge
    out_a = soft(1 - grow((ma > 0.08).astype(float), 8), 3)
    out_b = soft(1 - grow((mt > 0.08).astype(float), 8), 3)
    other = b * soft(ma, 1.5) + a * (1 - soft(ma, 1.5))
    behind = t * out_b + other * (1 - out_b)
    place = a * out_a + behind * (1 - out_a)
    far = hand * mb
    place = b * far + place * (1 - far)
    wood = shape([(-60, 460), (385, 460), (430, 700), (520, 960), (560, 1200), (640, 1480), (680, 1600), (-60, 1600)], 20)
    rig("treefrog-wet", t, np.clip((t - 150) / 70, 0, 1) * wood * out_b * out_a)
    # ---- the drop at the tip of the leaf
    tip = [(DROP[0] + dx, DROP[1] + dy) for dx, dy in ((-13, -34), (13, -34), (17, 0), (13, 26), (0, 34), (-13, 26), (-17, 0))]
    drop = shape(tip, 4) * ramp((a - 34) / 50)
    rig("treefrog-drop", a, drop)
    rig("treefrog-place", place, None)
    # ---- the frog
    mb = mb * (1 - hand)
    shift = np.array([0, TOP])
    # the corners stay
    fix = np.array([(0, 0), (W, 0), (0, H), (W, H), (W / 2, 0), (W / 2, H), (0, H / 2), (W, H / 2)], float)

    def pairs(*lists):
        p = np.array(sum(lists, []), float)
        return np.vstack([(p[:, :2] - shift) * K, fix]), np.vstack([(p[:, 2:] - shift) * K, fix])

    def between(pa, pb, la, lb, s):
        """Both pictures in the shape between them, laid over each other."""
        to = pb * (1 - s) + pa * s
        x, mx = (a, la) if s == 1 else (bend(a, to, pa), bend(la, to, pa))
        y, my = (b, lb) if s == 0 else (bend(b, to, pb), bend(lb, to, pb))
        # where only one of them has the frog, take that one
        ka, kb = s * (0.004 + mx), (1 - s) * (0.004 + my)
        return (x * ka + y * kb) / np.maximum(ka + kb, 1e-6), mx, my

    big, small = shape(BIG, 5), shape(SMALL, 5)
    # the body goes on a little under the edge of the throat
    under_a, under_b = 1 - np.clip(soft(big, 9) * 2.4 - 1.3, 0, 1), 1 - np.clip(soft(small, 9) * 2.4 - 1.3, 0, 1)
    under_a = under_a * (1 - shape(RIM, 2))
    body, throat = pairs(BY_HAND, MATCHED), pairs(THROAT, [m for m in MATCHED if m[0] > 690 and m[1] < 900])
    for i, s in enumerate(STEPS):
        p, mx, my = between(*body, ma * under_a, mb * under_b, s)
        m = ramp((np.maximum(mx * s + my * (1 - s), np.minimum(1, np.minimum(mx + my, 1) * (np.abs(mx - my) > 0.5) * (soft(big, 30) > 0.02))) - 0.12) / 0.76)
        q, nx, ny = between(*throat, ma * big, mb * small, s)
        n = ramp((nx * s + ny * (1 - s) - 0.12) / 0.76)
        whole = n + m * (1 - n)
        rig(f"treefrog-{i}", (q * n + p * m * (1 - n)) / np.maximum(whole, 1e-6), whole)


if __name__ == "__main__":
    main()
