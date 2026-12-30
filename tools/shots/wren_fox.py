"""The wren and the fox (B-053): one fox from nine photos, one wren from four, an oak without its own fox.

    ~/.cache/bentfables/venv/bin/python tools/shots/wren_fox.py

It reads the photos in ~/.cache/bentfables/sources/wrenfox (iNaturalist, see
THIRD-PARTY-NOTICES.md) and their masks by BiRefNet-lite (MIT), NAME-mask.png.
A name after the script makes one group only: foxes, wrens, oak, nest, tuft, leaves.
"""

import sys

import numpy as np
import rabbit_owl as kit
from PIL import Image
from rabbit_owl import ROOT, area, biggest, photo, save, soft, take

kit.SRC = kit.Path("~/.cache/bentfables/sources/wrenfox").expanduser()

# this fox has a bare sore beside one eye: (outline, from where the fur comes)
BARE = {
    "358": [([(1345, 690), (1400, 655), (1470, 605), (1530, 595), (1565, 640), (1500, 695), (1440, 745), (1425, 795), (1390, 850), (1355, 950), (1290, 950), (1255, 895), (1250, 855), (1305, 825), (1300, 795), (1350, 765)], (-110, -210))],
    "451": [([(1345, 640), (1400, 595), (1450, 555), (1505, 535), (1535, 570), (1510, 640), (1555, 700), (1500, 765), (1400, 865), (1330, 865), (1268, 805), (1258, 765), (1320, 700)], (-130, -150))],
    "418": [([(1432, 568), (1478, 566), (1484, 616), (1440, 614)], (-75, -60))],
    "374": [([(1000, 372), (1055, 325), (1125, 255), (1165, 210), (1235, 205), (1250, 300), (1195, 362), (1135, 445), (1080, 530), (940, 530)], (-235, 25)), ([(940, 520), (1090, 500), (1070, 560), (1055, 645), (1015, 765), (930, 755), (878, 695), (868, 655), (925, 600)], (-130, -235))],
}


def heal(a, m, patches):
    """Fur over a bare place: its fine part comes from the fur beside it, its tone from all round the place."""
    a = a.copy()
    gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
    holes = [area(a.shape, p, 7) for p, _ in patches]
    free = (m > 0.6) * (np.max(holes, 0) < 0.02)
    low = soft(a * free, 22) / np.maximum(soft(free.astype(float), 22), 1e-3)
    for f, (_, (dx, dy)) in zip(holes, patches):
        src = take(a, gy + dy, gx + dx)
        fine = src - soft(src, 22)
        near = free * (soft((f > 0.02).astype(float), 40) > 0.02)
        tone = soft(low * near, 60) / np.maximum(soft(near.astype(float), 60), 1e-3)
        a = a * (1 - f) + (np.minimum(tone, np.percentile(a[near > 0], 60)) + fine) * f
    return a


# name: photo, the place on the ground
FOXES = {"asleep": ("358", (1000, 1080)), "deep": ("451", (1000, 1080)), "up": ("418", (1000, 1130)), "blink": ("476", (1000, 1010)), "shake": ("558", (1000, 1000)), "sits": ("531", (1000, 1180)), "eye": ("374", (715, 1072)), "looks": ("507", (1000, 1535))}
EAR = [(912, 232), (1005, 268), (1100, 338), (1172, 420), (1196, 450), (1162, 540), (1130, 592), (1060, 592), (985, 562), (956, 450), (905, 280)]
EYES = [((728, 668), 100, 40, -10), ((440, 492), 34, 60, -28)]  # of "eye": middle, half sizes, how it leans


def foxes():
    for name, (n, pin) in FOXES.items():
        a, m = photo(f"fox-{n}")
        m = biggest(m)
        a = heal(a, m, BARE[n]) if n in BARE else a
        if name in ("asleep", "deep", "looks", "up", "blink"):  # the neck is black in the shade of the hedge: some of the fur comes back
            gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
            shade = np.clip((52 - soft(a, 9)) / 30, 0, 1) * np.clip((gx - {'looks': 1500, 'up': 1400}.get(name, 1330)) / 60, 0, 1) * np.clip((gy - (700 if name == 'looks' else 420)) / 60, 0, 1)
            fur = take(a, gy - 60, gx - 800)
            a = a * (1 - shade) + np.clip(50 + 0.62 * (fur - soft(fur, 22)), 8, 200) * shade
            m = m * (1 - np.clip(soft(shade * (m > 0.5) + (m < 0.5) * (gx > 1330) * (gy > 420), 34) * 2.1 - 0.75, 0, 1) * np.clip((gx - 1330) / 60, 0, 1) * (soft(a, 6) < 95))
        g = np.clip((a - 8) * 1.0, 0, 245)
        if name == "eye":
            m = np.ones(a.shape)
            gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
            for i, shut in enumerate((0.45, 1.0), 1):  # the fur over the eye comes down
                tone, seen = g.copy(), np.zeros(a.shape)
                for (x, y), rx, ry, lean in EYES:
                    c, s = np.cos(np.radians(lean)), np.sin(np.radians(lean))
                    u, v = ((gx - x) * c + (gy - y) * s) / rx, (-(gx - x) * s + (gy - y) * c) / ry
                    edge = -0.8 + 1.5 * shut  # the lower end of the lid
                    in_ = np.clip((1 - np.hypot(u, v * 0.9)) / 0.16, 0, 1) * np.clip((edge - v) / 0.12, 0, 1)
                    fur = take(g, gy - 1.9 * ry * c, gx + 1.9 * ry * s)
                    line = np.exp(-(((v - edge + 0.12) / 0.10) ** 2)) * np.clip((1 - abs(u)) / 0.3, 0, 1)
                    tone = tone * (1 - in_) + fur * (1 - 0.8 * line) * in_
                    seen = np.maximum(seen, in_)
                save(f"wrenfox-eye-lid-{i}", tone, seen, pin)
        if name == "asleep":  # the ear that stands up is a sheet of its own
            ear = area(a.shape, EAR, 2)
            save("wrenfox-asleep-ear", g, m * ear, (1080, 575))
            gy = np.mgrid[0 : a.shape[0], 0 : a.shape[1]][0]
            m = m * (1 - area(a.shape, [(x, y - 26) for x, y in EAR], 3) * np.clip((560 - gy) / 24, 0, 1))
        save(f"wrenfox-{name}", g, m, pin)


# name: photo, the feet, the tail (outline, where it turns), the eye (middle, half sizes)
WRENS = {
    "stands": ("117", (1120, 1035), [(1425, 440), (1560, 235), (1680, 95), (1890, 80), (1890, 190), (1700, 335), (1570, 470), (1525, 520), (1440, 490)], (1470, 500), (915, 382, 50, 42)),
    "low": ("118", (1050, 1120), [(1305, 540), (1450, 435), (1700, 245), (1860, 240), (1860, 335), (1600, 485), (1470, 580), (1400, 600), (1310, 575)], (1370, 590), (838, 638, 48, 42)),
    "picks": ("102", (900, 1430), [(1255, 930), (1400, 795), (1700, 505), (1840, 490), (1830, 565), (1600, 765), (1490, 960), (1400, 985)], (1350, 985), (545, 1215, 42, 38)),
    "bold": ("109", (960, 1105), [(1335, 545), (1440, 325), (1560, 125), (1700, 100), (1700, 185), (1595, 405), (1525, 560), (1480, 610), (1350, 575)], (1430, 620), (647, 537, 36, 32)),
}


def wrens():
    for name, (n, pin, tail, turn, (x, y, rx, ry)) in WRENS.items():
        a, m = photo(f"wren-{n}")
        m = biggest(m, 4)
        g = np.clip(a * 1.22 + 4, 0, 245) if name in ("stands", "low") else np.clip(a * 0.92, 0, 235)
        gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
        far = np.hypot((gx - x) / rx, (gy - y) / ry)
        save(f"wrenfox-wren-{name}-lid", take(g, gy + 1.7 * ry, gx + rx * 0.5) * (1 - 0.6 * np.exp(-(((gy - y - 0.45 * ry) / 4) ** 2))), np.clip((1.05 - far) / 0.2, 0, 1), pin)
        t = area(a.shape, tail, 3)
        save(f"wrenfox-wren-{name}-tail", g, m * t, turn)
        save(f"wrenfox-wren-{name}", g, m * (1 - area(a.shape, [(turn[0] + (u - turn[0]) * 1.06 + 14, turn[1] + (v - turn[1]) * 1.06 - 14) for u, v in tail], 3)), pin)


FORK = [(1470, 862), (1484, 795), (1497, 735), (1522, 688), (1568, 648), (1603, 618), (1638, 578), (1688, 534), (1738, 509), (1758, 519), (1747, 541), (1705, 566), (1700, 574), (1762, 550), (1843, 531), (1868, 545), (1842, 567), (1784, 584), (1724, 599), (1655, 638), (1613, 668), (1566, 702), (1550, 732), (1537, 780), (1531, 830), (1528, 868)]
BEAM = [(1528, 838), (1550, 856), (1600, 860), (1700, 829), (1800, 790), (1900, 768), (2048, 757), (2048, 797), (1900, 803), (1800, 828), (1700, 863), (1600, 897), (1500, 893)]
STICK = [[(-20, 1210), (45, 1150), (100, 1064), (200, 934), (300, 802), (400, 709), (500, 656), (600, 640), (650, 636), (800, 647), (845, 640), (900, 608)], [(650, 636), (643, 480), (640, 385)], [(500, 656), (517, 560), (532, 495)], [(500, 656), (512, 730)], [(372, 670), (395, 705), (440, 722)]]


def near_line(shape, lines, w):
    """1 near these lines, 0 from w pixels away."""
    gy, gx = np.mgrid[0 : shape[0], 0 : shape[1]].astype(float)
    best = np.full(shape, 1e9)
    for pts in lines:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            u = np.clip(((gx - x0) * (x1 - x0) + (gy - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
            best = np.minimum(best, np.hypot(gx - x0 - u * (x1 - x0), gy - y0 - u * (y1 - y0)))
    return np.clip((w - best) / 3, 0, 1)


def hollow(gx, gy, bark):
    """The mouth of the hollow. Its edge follows the bark: where the bark stands out it goes in."""
    return np.clip((1.05 - np.hypot((gx - 1430) / 78, (gy - 505) / 92) - (soft(bark, 5) - 48) / 105) / 0.30, 0, 1)


def oak():
    """The foot of the tree. The grey fox that lay there is gone: bark from above it, dead leaves from before it.
    The forked twig and the pale bent stick are sheets of their own, so that they can give way under the wren."""
    a, m = photo("oak-304")
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    f = np.clip(soft((m > 0.2).astype(float), 9) * 4, 0, 1)
    ears = take(a, gy - 235, gx + 10)  # first the ears, from the bark over them, then the body, from there
    b = a * (1 - f) + ears * f
    side = np.clip((gx - 760) / 160, 0, 1)
    bark = take(b, gy - 430, gx + 350) * (1 - side) + take(b, gy - 430, gx + 30) * side
    ground = 1035 + 60 * np.sin(gx / 260) + 25 * np.sin(gx / 67)  # where the bark ends
    down = np.clip((gy - 640) / 50, 0, 1)
    k = np.clip((gy - ground) / 40, 0, 1)
    new = (ears * (1 - down) + bark * down * 0.86) * (1 - k) + take(a, gy + 215, gx + 130) * 0.72 * k
    sun = 0.74 + 0.62 * np.exp(-(((gx - 1520) / 330) ** 2) - ((gy - 545) / 210) ** 2)  # a last patch of sun lies on the nest and the fork
    tone = lambda v, s=sun: np.clip(6 + v * s, 0, 235)  # noqa: E731
    full = a * (1 - f) + new * f
    stick = near_line(a.shape, STICK, 13) * np.clip((full - soft(full, 26) - 4) / 14, 0, 1) * np.clip((1150 - gy) / 60, 0, 1)
    stick = np.clip(soft(stick, 1) * 1.6, 0, 1)
    band = np.maximum(near_line(a.shape, STICK[1:], 20), near_line(a.shape, STICK[:1], 20) * np.clip((1120 - gy) / 60, 0, 1))
    free = (band < 0.02).astype(float)
    low = soft(full * free, 14) / np.maximum(soft(free, 14), 1e-3)  # its tone goes on from both sides, its bark comes from beside it
    fine, got, much = (full - soft(full, 14)) * free, np.zeros(a.shape), np.full(a.shape, 1e-3)
    for dx, dy in ((62, 58), (-50, -75), (58, -40), (-64, 34)):  # four places, each only where it has bark, with soft ends
        way = np.clip(soft(take(free, gy + dy, gx + dx), 6) * 2 - 1, 0, 1) ** 2 * (1 if dx == 62 else 0.12)
        got, much = got + take(fine, gy + dy, gx + dx) * way, much + way
    band = np.clip(soft(band, 4) * 1.5, 0, 1)
    clean = full * (1 - band) + (low + got / much) * band
    # a leaf in the hollow, and the hollow itself: round and dark
    leaf = area(a.shape, [(1325, 545), (1350, 540), (1410, 590), (1410, 640), (1370, 650), (1325, 590)], 5)
    clean = clean * (1 - leaf) + take(clean, gy - 10, gx + 75) * leaf
    away = np.clip(soft(area(a.shape, FORK, 5), 3) * 2.2, 0, 1) * np.clip((866 - gy) / 20, 0, 1)
    clean = clean * (1 - away) + take(clean, gy + 118, gx + 120) * away
    hole = hollow(gx, gy, clean)
    np.save(kit.SRC / "hollow.npy", hole[380:640, 1300:1560])
    save("wrenfox-oak", tone(clean) * (1 - 0.80 * hole), np.ones(a.shape), (0, 0), (0, 0, w, h))
    line = [(560, 1185), (700, 1120), (860, 1060), (1040, 1000), (1250, 948), (1360, 905), (1470, 850), (1500, 905), (1640, 960), (2048, 1000), (2048, 1367), (0, 1367), (0, 1260), (330, 1262)]
    save("wrenfox-front", tone(full), np.maximum(area(a.shape, line, 2), area(a.shape, BEAM, 1)), (0, 0), (0, 0, w, h))
    save("wrenfox-stick", tone(full), stick, (100, 1064))
    # the fork is seen near: three times as large, with the fine grain of its own bark laid over it
    x0, y0, x1, y1 = 1440, 480, 1890, 890
    big = lambda v: np.asarray(Image.fromarray(v[y0:y1, x0:x1].astype(np.float32)).resize(((x1 - x0) * 3, (y1 - y0) * 3), Image.Resampling.BICUBIC), float)  # noqa: E731
    fine = np.asarray(Image.open(kit.SRC / "oak-255.jpg").convert("L"), float)[100 : 100 + (y1 - y0) * 3, 698:2048]
    fine = fine - soft(fine, 9)
    fine = np.pad(fine, ((0, (y1 - y0) * 3 - fine.shape[0]), (0, 0)), mode="reflect")
    save("wrenfox-fork", tone(big(full), big(sun)) + 0.38 * fine, np.clip((soft(np.clip((big(area(a.shape, FORK, 1)) - 0.35) / 0.3, 0, 1) * np.clip((soft(big(full), 7) - 62) / 12, 0, 1), 4) - 0.35) / 0.3, 0, 1), ((1500 - x0) * 3, (862 - y0) * 3))


def nest():
    """The nest of a Carolina wren: its round dark door and the straws round it. The eggs in it are too dark to see."""
    a = np.asarray(Image.open(kit.SRC / "nest.jpg").convert("L"), float)
    gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
    far = np.hypot((gx - 1215) / 540, (gy - 1165) / 345)
    straw = np.clip((a - soft(a, 40)) / 40, -0.6, 1)
    # one pixel of the tree is 1 / 0.085 pixels of the nest (1 / 0.115 upright): the nest is only where the hollow is
    hx, hy = (gx - 1215) * 0.085 + 1430 - 1300, (gy - 1165) * 0.115 + 512 - 380
    mouth = np.load(kit.SRC / "hollow.npy")
    i, j = np.clip(hy, 0, 258.9), np.clip(hx, 0, 258.9)
    y, x = i.astype(int), j.astype(int)
    v, u = i - y, j - x
    mouth = (mouth[y, x] * (1 - u) + mouth[y, x + 1] * u) * (1 - v) + (mouth[y + 1, x] * (1 - u) + mouth[y + 1, x + 1] * u) * v
    low = np.clip((gy - 1165) / 345, -1, 1.6)
    mouth = mouth * np.clip((2048 - gx) / 260, 0, 1)
    straw = straw * np.clip((2048 - gx) / 260, 0, 1)
    m = np.clip((mouth + 0.45 * straw * np.clip(low, 0, 1) - 0.35) / 0.35, 0, 1)
    door = np.clip((1.12 - far) / 0.2, 0, 1) * np.clip((105 - soft(a, 2)) / 30, 0, 1)
    g = a * (0.52 + 0.40 * np.clip(low, -0.8, 1)) * (1 - 0.93 * door)  # deep in the shade above, some light on the sill
    save("wrenfox-nest", np.clip(g + 2, 0, 225), m, (1215, 1165))
    rim = np.clip((np.hypot((gx - 1215) / 500, (gy - 1165) / 335) - 0.93) / 0.12, 0, 1) * np.clip((gy - 1290) / 60, 0, 1)
    save("wrenfox-nest-rim", np.clip(g + 2, 0, 225), m * rim, (1215, 1165))  # the straws before the bird


def tuft():
    """A loose tuft of the fox's own fur: the long pale hairs at its cheek, which end in the dark, laid over each other.
    The second sheet has the loose hairs round it, so that the air can move them."""
    a, _ = photo("fox-387")
    cut = a[1040:1290, 1390:1720]
    h, w = cut.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    hair = np.clip((cut - soft(cut, 16) * 0.72 - 26) / 62, 0, 1) * np.clip(1.25 - np.hypot((gx - 165) / 165, (gy - 120) / 118), 0, 1) ** 0.6
    pic = Image.fromarray(np.uint8(hair * 255))
    for name, L in (("tuft", ((0, 0.62, 0, 0), (168, 0.58, 14, 10), (35, 0.52, -26, 14), (-50, 0.5, 30, 6), (100, 0.42, 0, 4))), ("tuft-loose", ((12, 0.86, -22, -14), (150, 0.80, 34, -4), (-75, 0.62, 6, -26)))):
        out = np.zeros((360, 480))
        for turn, k, dx, dy in L:
            q = pic.resize((round(w * k), round(h * k)), Image.Resampling.LANCZOS).rotate(turn, expand=True, resample=Image.Resampling.BICUBIC)
            page = Image.new("L", (480, 360), 0)
            page.paste(q, (240 + dx - q.size[0] // 2, 180 + dy - q.size[1] // 2))
            one = np.asarray(page, float) / 255 * (0.95 if name == "tuft" else 0.62)
            out = out * (1 - one) + one
        save(f"wrenfox-{name}", 132 + 100 * out ** 1.5, out ** 0.85, (240, 230), (0, 0, 480, 360))


def leaves():
    """Dead leaves near the eye: the leaves of the library, dark and out of focus."""
    for i, n in enumerate((1, 3, 4), 1):
        img = Image.open(next((ROOT / f"assets/bank-leaf-{n}/parts").glob("*.png"))).convert("LA")
        g, m = (np.pad(np.asarray(v, float), 50) for v in img.split())
        s = soft(m / 255, 9)
        save(f"wrenfox-leaf-{i}", soft(g * m / 255, 9) / np.maximum(s, 1e-3) * 0.62, s, (g.shape[1] / 2, g.shape[0] / 2), (0, 0, g.shape[1], g.shape[0]))


if __name__ == "__main__":
    for n in sys.argv[1:] or ("foxes", "wrens", "oak", "nest", "tuft", "leaves"):
        globals()[n]()
