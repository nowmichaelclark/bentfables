"""A branch heavy with snow, for the first snow in the wood (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/snowbough.py

It reads bough.jpg in ~/.cache/bentfables/sources/snowwood (iNaturalist photo
622152900, CC BY: a white cedar in deep snow), and turns it over, left to right.

- `snowbough`: the branch without snow. The twigs and leaves that the photo shows
  are where they are in it. Behind the heaps of snow, where nobody can see the
  branch, stand copies of the sprays and twigs of the same photo.
- `snowheap-1` to `-12`: the heaps of the photo, each one cut out by hand.
  On `snowbough` they give the photo again. Each one can grow and fall alone.
- `snowbough-white`: a first thin snow on the upper sides of the bare branch, with
  the grain of the snow of the photo.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from snowwood import SRC, bilinear, down, save, soft  # noqa: E402

HEAPS = [
    [(118, 495), (118, 460), (160, 430), (175, 385), (205, 370), (240, 375), (262, 395), (290, 385), (330, 368), (370, 370), (400, 390), (412, 430), (425, 480), (432, 515), (425, 545), (400, 570), (370, 590), (345, 610), (310, 600), (285, 585), (255, 580), (225, 600), (212, 592), (235, 545), (245, 500), (215, 490), (200, 500), (170, 490), (150, 505)],
    [(455, 700), (490, 650), (510, 590), (525, 540), (545, 470), (560, 420), (600, 385), (650, 365), (690, 370), (730, 400), (755, 445), (775, 500), (790, 540), (832, 556), (842, 620), (820, 680), (760, 690), (700, 670), (640, 690), (590, 665), (540, 665), (490, 692), (460, 715)],
    [(890, 645), (940, 630), (1010, 625), (1080, 650), (1130, 700), (1150, 760), (1170, 850), (1185, 930), (1205, 1000), (1210, 1040), (1180, 1060), (1120, 1040), (1050, 1010), (1010, 1000), (1000, 960), (940, 985), (880, 990), (850, 1010), (790, 1000), (775, 980), (780, 900), (800, 820), (820, 760), (840, 700)],
    [(790, 800), (740, 840), (700, 890), (680, 950), (665, 1030), (655, 1100), (665, 1140), (690, 1120), (730, 1150), (770, 1155), (775, 1100), (760, 1030), (775, 960), (790, 900)],
    [(795, 1090), (830, 1060), (880, 1030), (940, 960), (970, 940), (975, 1010), (990, 1060), (1010, 1160), (960, 1170), (930, 1130), (900, 1150), (840, 1150), (800, 1140)],
    [(985, 1050), (1040, 1040), (1090, 1070), (1150, 1140), (1190, 1220), (1205, 1300), (1190, 1330), (1130, 1300), (1080, 1250), (1050, 1200), (1010, 1160)],
    [(830, 1235), (890, 1200), (890, 1290), (940, 1330), (1000, 1330), (1080, 1310), (1130, 1350), (1170, 1420), (1195, 1530), (1130, 1510), (1090, 1590), (1060, 1600), (1010, 1540), (960, 1480), (930, 1400), (890, 1390), (870, 1440), (840, 1520), (800, 1530), (770, 1470), (740, 1480), (720, 1470), (740, 1400), (760, 1310)],
    [(650, 1560), (690, 1520), (730, 1490), (745, 1510), (720, 1560), (760, 1580), (750, 1600), (740, 1660), (735, 1710), (700, 1730), (655, 1680), (645, 1620)],
    [(40, 1650), (35, 1600), (60, 1520), (110, 1450), (160, 1400), (210, 1375), (270, 1360), (320, 1320), (355, 1330), (400, 1290), (470, 1255), (520, 1245), (530, 1255), (470, 1285), (390, 1320), (370, 1350), (340, 1390), (290, 1440), (255, 1430), (200, 1480), (150, 1530), (120, 1560), (80, 1600), (60, 1640)],
    [(597, 1250), (585, 1300), (610, 1390), (600, 1450), (590, 1500), (600, 1520), (560, 1510), (520, 1490), (515, 1420), (520, 1380), (545, 1300), (570, 1260)],
    [(750, 390), (760, 340), (790, 280), (830, 235), (870, 225), (890, 240), (885, 215), (920, 190), (990, 140), (1080, 110), (1244, 100), (1244, 250), (1180, 260), (1130, 310), (1125, 360), (1100, 400), (1060, 430), (1010, 440), (980, 420), (950, 370), (930, 330), (900, 320), (880, 360), (870, 400), (830, 370), (800, 360)],
    [(1110, 440), (1120, 370), (1150, 330), (1190, 320), (1244, 330), (1244, 470), (1200, 510), (1160, 480), (1130, 490)],
]
# sprays of the photo (x0, y0, x1, y1), and where copies of them stand behind the heaps: (spray, x, y, turned over, size)
SPRAYS = {"a": (425, 780, 760, 1110), "b": (745, 1545, 1035, 1850), "c": (545, 1640, 760, 1910), "d": (0, 1640, 245, 1825), "e": (435, 1320, 650, 1640)}
COPIES = [("a", 180, 410, 0, 0.62), ("e", 300, 430, 1, 0.6), ("a", 520, 440, 0, 0.75), ("e", 640, 520, 1, 0.8), ("b", 560, 560, 1, 0.6), ("b", 880, 640, 0, 0.95), ("c", 1040, 700, 1, 1.0), ("a", 850, 760, 1, 0.8), ("c", 690, 860, 0, 0.95), ("e", 720, 930, 1, 0.7), ("c", 860, 980, 0, 0.8), ("b", 1010, 1060, 1, 0.8),
          ("b", 780, 1250, 0, 0.85), ("a", 940, 1330, 1, 0.8), ("c", 1050, 1340, 0, 0.9), ("d", 660, 1520, 1, 0.8), ("d", 120, 1430, 0, 0.7), ("d", 30, 1520, 0, 0.7), ("d", 260, 1380, 1, 0.7), ("c", 500, 1270, 0, 0.8), ("b", 780, 240, 0, 0.6), ("a", 930, 200, 1, 0.75), ("c", 1050, 190, 0, 0.8), ("b", 1100, 330, 1, 0.6)]
TWIGS = [((60, 480), (250, 425), 9), ((250, 428), (560, 440), 12), ((560, 440), (900, 560), 14), ((880, 560), (1244, 690), 20), ((890, 650), (1080, 600), 12), ((860, 1172), (1100, 1080), 14), ((1090, 1070), (1244, 1000), 16), ((560, 680), (890, 560), 11), ((830, 1230), (1000, 1330), 12), ((1000, 1330), (1244, 1400), 15), ((800, 1540), (900, 1390), 11), ((900, 1390), (1010, 1330), 12),
         ((120, 1590), (390, 1345), 12), ((750, 380), (960, 260), 11), ((960, 260), (1244, 190), 15), ((1110, 420), (1244, 380), 11), ((790, 1010), (890, 660), 11), ((700, 1130), (800, 1000), 10), ((660, 1660), (760, 1560), 9), ((590, 1262), (570, 1500), 8)]


def main():
    a = np.asarray(Image.open(SRC / "bough.jpg").convert("L"), float)
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    edge = np.where(gy < 760, 66, 100)
    dark = np.clip((edge - soft(a, 1)) / 26, 0, 1)
    dark[(gy < 415) & (gx < 740)] = 0
    dark[(gy < 215) | (gy > 1925)] = 0
    dark[(gy < 330) & (gx < 880)] = 0
    dark[(gx > 1090) & (gy < 330)] = 0
    dark *= np.clip((soft(dark, 4) - 0.10) / 0.08, 0, 1)  # no single specks
    tone = 8 + np.clip(a, 0, 100) * 0.62
    g, al = np.zeros((h, w)), np.zeros((h, w))

    def over(gg, aa):
        nonlocal g, al
        out = aa + al * (1 - aa)
        g = np.where(out > 0.01, (gg * aa + g * al * (1 - aa)) / np.maximum(out, 0.01), g)
        al = out

    for (x0, y0), (x1, y1), wide in TWIGS:  # the strip of one real twig, laid from one point to the other
        ln = np.hypot(x1 - x0, y1 - y0)
        u = ((gx - x0) * (x1 - x0) + (gy - y0) * (y1 - y0)) / ln**2
        v = (-(gx - x0) * (y1 - y0) + (gy - y0) * (x1 - x0)) / ln + 0.035 * ln * np.sin(np.pi * np.clip(u, 0, 1)) * -1
        on = (u > -0.01) & (u < 1.01) & (np.abs(v) < wide)
        sx, sy = 640 + np.clip(u, 0, 1) * 120, 1244 - np.clip(u, 0, 1) * 47 + v * 9 / wide
        over(np.where(on, np.clip(bilinear(tone, sx, sy), 14, 32), 0), np.where(on, np.clip((wide / 2 - np.abs(v)) / 1.5, 0, 1), 0))
    for name, x, y, flip, k in COPIES:
        x0, y0, x1, y1 = SPRAYS[name]
        size = (round((x1 - x0) * k), round((y1 - y0) * k))
        gg, aa = (np.asarray(Image.fromarray(v[y0:y1, x0:x1].astype(np.float32)).resize(size, Image.Resampling.BILINEAR), float) for v in (tone, dark))
        rag = 14 + 26 * np.abs(np.sin(np.arange(size[0]) * 0.13 + x) * np.sin(np.arange(size[0]) * 0.047 + y))
        aa = aa * np.clip((np.arange(size[1])[:, None] - rag[None, :]) / 6, 0, 1)  # no straight upper end
        if flip:
            gg, aa = gg[:, ::-1], aa[:, ::-1]
        full_g, full_a = np.zeros((h, w)), np.zeros((h, w))
        cut = np.s_[y : min(h, y + size[1]), x : min(w, x + size[0])]
        full_g[cut], full_a[cut] = (v[: cut[0].stop - y, : cut[1].stop - x] for v in (gg, aa))
        over(full_g, full_a)
    over(tone, dark)
    pin = (0, 760)
    save("snowbough", Image.merge("LA", (Image.fromarray(np.clip(g[:, ::-1], 0, 255).astype("uint8")), Image.fromarray((al[:, ::-1] * 255).astype("uint8")))), pin)
    # thin snow on the upper sides, broken by a slow pattern, matt
    rng = np.random.default_rng(6)
    lump = np.asarray(Image.fromarray(rng.uniform(0, 255, (h // 45, w // 45)).astype("uint8")).resize((w, h), Image.Resampling.BICUBIC), float) / 255
    snow = a[665:845, 890:1110]
    snow = np.block([[snow, snow[:, ::-1]], [snow[::-1], snow[::-1, ::-1]]])
    snow = np.tile(snow, (6, 3))[:h, :w]
    fine = snow - soft(snow, 12)
    # it sits on top of the thicker twigs and of the dense sprays, in single caps
    thick = np.clip((soft(al, 6) - 0.42) / 0.2, 0, 1)
    top = np.clip(np.vstack([al[4:], np.zeros((4, w))]) - 0.75 * down(al, 7), 0, 1)
    q = soft(top * thick, 2.0) * np.clip((lump - 0.40) / 0.18, 0, 1)
    q = np.clip((q + np.clip(fine, -16, 16) / 110 - 0.20) / 0.30, 0, 1)
    save("snowbough-white", Image.merge("LA", (Image.fromarray(np.clip(168 + 1.4 * fine + 20 * lump, 0, 255)[:, ::-1].astype("uint8")), Image.fromarray((np.round(q[:, ::-1] * 15) * 17).astype("uint8")))), pin)
    for n, pts in enumerate(HEAPS, 1):
        m = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in pts], fill=255)
        m = soft(np.asarray(m.resize((w, h), Image.Resampling.BOX), float) / 255, 5)
        m = np.clip((m + np.clip(fine, -14, 14) / 90 - 0.60) / 0.14, 0, 1)  # an edge as rough as the snow
        ys, xs = np.nonzero(m > 0.05)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        near_ = a[y0:y1, x0:x1]
        t = np.clip(172 + (soft(near_, 5) - 178) * 1.35 + (near_ - soft(near_, 5)) * 1.5, 20, 238)
        base = [p for p in pts if p[1] > (y0 + y1) / 2] or pts
        px, py = np.mean([p[0] for p in base]), np.mean([p[1] for p in base])
        img = Image.merge("LA", (Image.fromarray(t[:, ::-1].astype("uint8")), Image.fromarray((m[y0:y1, x0:x1][:, ::-1] * 255).astype("uint8"))))
        save(f"snowheap-{n}", img, (x1 - px, py - y0))
        print("   at", round(w - px, 1), round(float(py), 1))


if __name__ == "__main__":
    main()
