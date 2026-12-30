"""The last piece of ice (B-054): a dark seal on a floe and a pale one in the water, on a lagoon before a glacier.

    ~/.cache/bentfables/venv/bin/python tools/shots/last_ice.py

It reads the photos in ~/.cache/bentfables/sources/ice (iNaturalist, see
THIRD-PARTY-NOTICES.md) and their masks by BiRefNet-lite (MIT), NAME-mask.png.
A name after the script makes one group only: water, dark, pale, rings, rim, floe, shore.
"""

import sys

import numpy as np
import rabbit_owl as kit
from PIL import Image
from rabbit_owl import area, biggest, photo, save, soft, warp

kit.SRC = kit.Path("~/.cache/bentfables/sources/ice").expanduser()
PHASES = 6  # the swell goes round in so many pictures


def swell(gx, gy, i, far=490, much=3.4):
    """How far the water moves each place of the picture in phase i: waves come toward us and get longer near the eye."""
    deep = np.clip(gy - far, 1, None)
    size = much * np.clip(deep / 420, 0, 1.3) ** 0.9
    p = 2 * np.pi * i / PHASES
    way = 26 * np.log(deep / 18 + 1)
    return 1.6 * size * np.sin(way * 0.55 + gx / 210 + p), size * (np.sin(way + gx / 330 + 0.8 * np.sin(gx / 170) - p) + 0.45 * np.sin(1.9 * way - gx / 120 - p))


def water():
    a = np.asarray(Image.open(kit.SRC / "ice-84158.jpg").convert("L"), float)
    h, w = a.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    # the far seals and their line of ice go: ripples from below lie there
    f = np.clip((gy - 540) / 24, 0, 1) * np.clip((716 - gy) / 24, 0, 1)
    below = a[np.clip((gy + 150).astype(int), 0, h - 1), gx.astype(int)]
    low = np.interp(gy[:, 0], [530, 720], [a[528:538].mean(), a[722:740].mean()])[:, None]
    a = a * (1 - f) + (low + (below - soft(below, 24)) * 0.7) * f
    deep = np.clip((gy - 512) / (h - 512), 0, 1)
    land = np.clip((516 - gy) / 6, 0, 1)
    dark = 8 + (a - 60) * (0.60 - 0.34 * deep) * np.clip(1.05 - 0.75 * deep, 0.2, 1)
    tone = dark * (1 - land) + np.clip(20 + (a - 74) * 1.05, 0, 215) * land
    for i in range(PHASES):
        dx, dy = swell(gx, gy, i)
        save(f"lastice-water-{i + 1}", np.clip(warp(tone, dx * (1 - land), dy * (1 - land)), 3, 215), np.ones(a.shape), (0, 0), (0, 0, w, h))


def mirror(name, g, m, pin, light=0.42):
    """The picture of a thing in the water: turned over, darker, broken by the ripples, in each phase of the swell."""
    g, m = g[::-1], m[::-1]
    h, w = m.shape
    g, m = np.pad(g, 40, mode="edge"), np.pad(m, 40)
    gy, gx = np.mgrid[0 : h + 80, 0 : w + 80].astype(float)
    for i in range(PHASES):
        p = 2 * np.pi * i / PHASES
        d = np.clip(gy / h, 0, 1)
        line = np.sin(gy / (5 + 9 * d) + 2.2 * np.sin(gx / 160 + p) - p) + 0.6 * np.sin(gy / 3.7 + gx / 90 + p)
        dx, dy = (3 + 15 * d) * line, 3 * np.sin(gy / 17 + gx / 200 - p)
        k, s = warp(g, dx, dy), warp(m, dx, dy)
        save(f"{name}-mirror-{i + 1}", soft(k, 1.5) * light, soft(s, 1.5) * (0.92 - 0.50 * d) * np.clip(1.0 - 0.28 * (line - 0.7), 0.4, 1), (pin[0] + 40, h - pin[1] + 40), (0, 0, w + 80, h + 80))


DARK = {"looks": ("83950", 0.0), "faces": ("83969", 0.0), "shuts": ("83983", 0.0), "lies": ("84104", 0.0), "near": ("84070", 0.0)}


def dark():
    """The seal on the ice, in five poses. Its place on the ice is the middle of its belly."""
    for name, (n, _) in DARK.items():
        a, m = photo(f"ice-{n}")
        m = biggest(m, 4)
        ys, xs = np.nonzero(m > 0.5)
        x0, y0, x1, y1 = max(0, xs.min() - 6), max(0, ys.min() - 6), min(a.shape[1], xs.max() + 7), min(a.shape[0], ys.max() + 7)
        g = np.clip(4 + a[y0:y1, x0:x1] * 0.86, 0, 214)
        m = m[y0:y1, x0:x1]
        gy = np.mgrid[0 : g.shape[0], 0 : g.shape[1]][0].astype(float)
        low = soft(np.tile(np.where((m > 0.5).any(0), len(m) - 1 - (m > 0.5)[::-1].argmax(0), 0).astype(float), (3, 1)), 6)[1][None, :]
        g = g * (1 - 0.55 * np.clip((gy - low + 60) / 60, 0, 1))  # the shade of its belly
        pin = ((x1 - x0) * 0.46, y1 - y0 - 12)
        save(f"lastice-dark-{name}", g, m, pin, (0, 0, x1 - x0, y1 - y0))
        if name != "near":
            mirror(f"lastice-dark-{name}", g, m, pin)


# photo, how far it is turned so that the water is level, the water line after that, the light, the place on that line
PALE = {"near": ("78243", -8.0, 1120, 0.80, 900), "side": ("78253", 2.0, 1165, 1.25, 950), "front": ("78249", 0.0, 1345, 0.98, 1690)}


def pale():
    """The seal in the water: its head, cut at the water line, which is wet and dark, and its mirror picture."""
    for name, (n, turn, line, light, mid) in PALE.items():
        a, m = photo(f"swim-{n}")
        if name == "front":
            m = m * area(m.shape, [(1200, 700), (2048, 700), (2048, 1500), (1200, 1500)], 4)
        m = biggest(m, 4)
        a, m = (np.asarray(Image.fromarray(v.astype(np.float32)).rotate(turn, resample=Image.Resampling.BICUBIC), float) for v in (a, m))
        gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
        edge = line + 5 * np.sin(gx / 71) + 3 * np.sin(gx / 29 + 1)
        m = m * np.clip((edge - gy) / 5, 0, 1)
        if name == "near":  # of the whiskers beside the nose only the hairs stay
            m = m * np.clip((gx - 262) / 16, 0, 1)
            back = np.clip((gx - 1560) / 220, 0, 1)
            m = m * (1 - back) + np.clip(soft(m, 16) * 2 - 1, 0, 1) * back
        g = np.clip(4 + a * light, 0, 232) * (1 - 0.55 * np.clip((gy - edge + 34) / 34, 0, 1) ** 2)
        ys, xs = np.nonzero(m > 0.5)
        x0, y0, x1, y1 = max(0, xs.min() - 6), max(0, ys.min() - 6), min(a.shape[1], xs.max() + 7), line + 10
        g, m = g[y0:y1, x0:x1], m[y0:y1, x0:x1]
        if name == "near":  # the eye mirrored the whole bright sky: only its small light stays
            v, u = np.mgrid[0 : g.shape[0], 0 : g.shape[1]].astype(float)
            c, s = np.cos(0.22), np.sin(0.22)
            du, dv = u - 888, v - 458
            f = np.clip((1.02 - np.hypot((du * c + dv * s) / 128, (-du * s + dv * c) / 82)) / 0.10, 0, 1)
            g = g * (1 - f) + np.where(g > 128, g * 1.25, g * 0.16) * f
        pin = (mid - x0, line - y0)
        save(f"lastice-pale-{name}", g, m, pin, (0, 0, x1 - x0, y1 - y0))
        mirror(f"lastice-pale-{name}", g, m, pin, 0.34)


def rings():
    """Rings on the water: ripples of the photo, light only on the crests of a ring. The shape of the ring is ours."""
    a = np.asarray(Image.open(kit.SRC / "ice-84158.jpg").convert("L"), float)[740:1050, 100:1900]
    w, h = 1800, 420
    r = np.asarray(Image.fromarray((a - soft(a, 14)).astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC), float)
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    far = np.hypot((gx - w / 2) / (w / 2 - 30), (gy - h / 2) / (h / 2 - 12))
    for i, (n, thin) in enumerate(((1, 0.030), (2, 0.026), (3, 0.022)), 1):
        crest = sum(np.exp(-(((far - 0.94 + 0.17 * k + 0.012 * np.sin(gx / 90 + k)) / thin) ** 2)) * (1 - 0.26 * k) for k in range(n))
        rough = np.clip(0.52 + r / 26, 0.06, 1)
        near = 0.55 + 0.45 * gy / h
        save(f"lastice-ring-{i}", 126 + 1.6 * r, np.clip(crest * rough * near, 0, 0.9), (w / 2, h / 2), (0, 0, w, h))


END = [(-10, 582), (300, 574), (640, 584), (900, 572), (1200, 586), (1500, 576), (1760, 590), (1880, 618), (1950, 640), (1957, 870), (1962, 905), (1948, 958), (1902, 968), (1846, 962), (1852, 1010), (1876, 1070), (1872, 1113), (1846, 1122), (1838, 1166), (1800, 1172), (1770, 1168), (1776, 1226), (1730, 1240), (1600, 1250), (1300, 1254), (1000, 1242), (700, 1238), (300, 1244), (-10, 1240)]
BLOCK = [(735, 505), (850, 452), (985, 402), (984, 376), (1080, 364), (1200, 310), (1400, 285), (1560, 300), (1730, 268), (1788, 330), (1815, 420), (1830, 530), (1800, 610), (1760, 700), (1690, 790), (1620, 850), (1500, 892), (1400, 896), (1340, 870), (1180, 800), (1050, 760), (940, 690), (780, 650)]


def end(x0, wide, tall, bend):
    """The broken end of a real floe, from x0 of its photo to its tip. The rows with the seal of that photo are left out."""
    a = np.asarray(Image.open(kit.SRC / "floe-1.jpg").convert("L"), float)
    m = area(a.shape, END, 1.5)
    gy, gx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(float)
    dirt = np.clip(soft(((a < 196) * (gy > 868) * (gy < 985) * (gx < 1480)).astype(float), 9) * 5, 0, 1)  # brown spots in the snow
    a = a * (1 - dirt) + (np.where(gy < 930, 212, 206) + (a[np.clip(gy + 130, 0, 1366).astype(int), gx.astype(int)] - 205) * 0.6) * dirt
    rows = np.r_[566:640, 872:1262]
    k = np.clip(np.arange(-14, len(rows) - 14) - 60, 0, 28)[:, None] / 28
    g, m = a[rows], m[rows]
    g = soft(g, 1) * 0.3 + g * 0.7
    g = np.where((k > 0) & (k < 1), soft(g, 10), g)
    g = 206 - (222 - g) * 1.9  # more light and shade than on that grey day
    g, m = g[:, x0:1990], m[:, x0:1990]
    w, h = round(g.shape[1] * wide), round(g.shape[0] * tall)
    g, m = (np.asarray(Image.fromarray(v.astype(np.float32)).resize((w, h), Image.Resampling.LANCZOS), float) for v in (g, m))
    # each column goes down to one water line, a little higher at the tip: we look from lower than that photo
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    low = np.where((m > 0.5).any(0), h - 1 - (m > 0.5)[::-1].argmax(0), 1).astype(float)
    tip = int(np.nonzero(low > 0.62 * h)[0].max())
    low = soft(np.tile(low, (3, 1)), 9)[1]
    base = (h - 8) - bend * np.clip((np.arange(w) - tip + 260) / 260, 0, 1) ** 2
    start = 74 * tall  # above this row, the snow on top, nothing moves
    back = start + (gy - start) * ((low - start) / (base - start))[None, :]
    back = np.where(gy > start, back, gy)
    g, m = warp(g, 0 * gx, gy - back), warp(m, 0 * gx, gy - back)
    return g, np.clip(m, 0, 1) * np.clip((tip - gx + 7 * np.sin(gy / 19) + 5 * np.sin(gy / 7)) / 3, 0, 1)


def floe():
    """One floe of real ice: two broken ends of one photo, a high block of another one behind, and between the ends the
    line where it will break. It comes whole and as two halves. The ice under the water is a pale shade, that is ours."""
    w, h, top, mid = 2240, 760, 330, 1130
    tone, seen = np.full((h, w), 200.0), np.zeros((h, w))

    def lay(g, m, x, y):
        x0, x1, y0, y1 = max(0, x), min(w, x + g.shape[1]), max(0, y), min(h, y + g.shape[0])
        c, d = np.s_[y0 - y : y1 - y, x0 - x : x1 - x], np.s_[y0:y1, x0:x1]
        tone[d] = tone[d] * (1 - m[c]) + g[c] * m[c]
        seen[d] = np.maximum(seen[d], m[c])

    a = np.asarray(Image.open(kit.SRC / "floe-2.jpg").convert("L"), float)
    b, bm = 200 - (228 - a) * 2.3, area(a.shape, BLOCK, 6) * np.clip((soft(a, 2) - 203) / 8, 0, 1)
    bm = np.maximum(bm, area(a.shape, [(x + (1300 - x) * 0.06, y + (620 - y) * 0.08) for x, y in BLOCK], 3))
    for box, k, x, y, flip in (((720, 255, 1850, 905), 0.44, 1530, 160, False), ((720, 255, 1850, 905), 0.17, 420, 292, True)):
        g, m = b[box[1] : box[3], box[0] : box[2]], bm[box[1] : box[3], box[0] : box[2]]
        g, m = (np.asarray(Image.fromarray(v.astype(np.float32)).resize((round(v.shape[1] * k * 1.12), round(v.shape[0] * k)), Image.Resampling.LANCZOS), float) for v in (g, m))
        foot = np.clip(np.linspace(1.0, 0, m.shape[0])[:, None] / 0.12, 0, 1)
        lay((g[:, ::-1] if flip else g) * (0.86 + 0.14 * foot), (m[:, ::-1] if flip else m) * foot, x, y)
    g, m = end(860, 1.10, 0.62, 26)
    lay(g[:, ::-1], m[:, ::-1], 0, top)
    g, m = end(705, 1.00, 0.62, 16)
    ramp = np.clip((np.arange(g.shape[1])[None, :]) / 60, 0, 1)
    lay(g, m * ramp, w - g.shape[1], top)
    seen = biggest(seen, 4) * np.clip((seen - 0.12) / 0.5, 0, 1)
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    low = np.where((seen > 0.5).any(0), h - 1 - (seen > 0.5)[::-1].argmax(0), 0).astype(float)
    low = soft(np.tile(low, (3, 1)), 2)[1][None, :]  # the lower edge of the ice at each place
    wet = 1 - 0.62 * np.exp(-(((gy - low) / 13) ** 2)) - 0.22 * np.clip((gy - low + 70) / 70, 0, 1)
    tone = np.clip(tone * np.clip(wet, 0.2, 1) * 0.95, 0, 218)
    down = np.clip((gy - low) / 120, 0, 1)
    wavy = 0.75 + 0.25 * np.sin(gx / 60 + gy / 17) * np.sin(gx / 23)
    foot = np.clip((gy - low + 2) / 3, 0, 1) * (1 - down) ** 1.5 * (low > 200) * wavy * np.clip(np.minimum(gx, w - gx) / 160, 0, 1)
    out, full = np.where(seen > 0.5, tone, 104 - 74 * down), np.maximum(seen, 0.62 * foot)
    rng = np.random.default_rng(7)
    knots = np.r_[0, np.sort(rng.uniform(300, 640, 15)), h]
    crack = mid + np.interp(np.arange(h), knots, rng.uniform(-20, 20, 17))[:, None] + rng.uniform(-2, 2, (h, 1)) + (gy - 420) * 0.42
    pin = (w / 2, 470)
    for name, part in (("", 1 + 0 * gx), ("-left", np.clip(crack - gx, 0, 1)), ("-right", np.clip(gx - crack, 0, 1))):
        face = out * (1 - (0.45 * np.exp(-np.abs(gx - crack) / 9) if name else 0))
        save(f"lastice-floe{name}", face, full * part, pin, (0, 0, w, h))
        # the wet ice below the water line: one sees it only when the floe tips
        deep_ = warp(tone, 0 * gx, 2 * (gy - low))
        body = np.clip((gy - low + 12) / 3, 0, 1) * np.clip((low + 210 - gy) / 30, 0, 1) * np.clip(np.minimum(gx - 128, w - 128 - gx) / 12, 0, 1)
        save(f"lastice-floe{name}-low", np.clip(deep_ * 0.62 - 6, 14, 190), body * part, pin, (0, 0, w, h))
        mirror(f"lastice-floe{name}", face[:660], (seen * part)[:660], pin, 0.50)
    line = np.exp(-(((gx - crack) / (3.0 + 2.0 * np.sin(gy / 13))) ** 2)) * seen
    save("lastice-crack", line * 0 + 12, line, pin, (0, 0, w, h))


def rim():
    """The edge of the water where it touches a body: it goes up and down with the swell, with a thin light on it."""
    w, h = 1500, 90
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    ends = np.clip(np.minimum(gx, w - gx) / 90, 0, 1)
    for i in range(PHASES):
        p = 2 * np.pi * i / PHASES
        edge = 34 + 6 * np.sin(gx / 130 - p) + 3.5 * np.sin(gx / 47 + p) + 1.5 * np.sin(gx / 17 - 2 * p)
        body = np.clip((gy - edge) / 3, 0, 1) * np.clip((edge + 46 - gy) / 40, 0, 1)
        light = np.exp(-(((gy - edge) / 1.8) ** 2)) * (0.55 + 0.45 * np.sin(gx / 61 + p))
        save(f"lastice-rim-{i + 1}", 9 + 150 * light, np.clip(body * 0.9 + 0.7 * light, 0, 1) * ends, (w / 2, 34), (0, 0, w, h))


SHORE = {"looks": (0.0, 0.92, (620, 268)), "sleeps": (-12.5, 0.95, None)}


def shore():
    """The pale seal out of the water, two photos of pale spotted seals. In the first one a part of its neighbour is cut off."""
    for name, (turn, light, pin) in SHORE.items():
        a, m = photo(f"shore-{name}")
        if name == "looks":
            m = m * (1 - area(m.shape, [(225, 256), (330, 262), (330, 379), (200, 379)], 2)) * (1 - area(m.shape, [(1044, 60), (1100, 60), (1100, 150), (1040, 150)], 2))
        a, m = np.pad(a, 160, mode="edge"), np.pad(m, 160)
        a, m = (np.asarray(Image.fromarray(v.astype(np.float32)).rotate(turn, resample=Image.Resampling.BICUBIC), float) for v in (a, m))
        m = biggest(m, 4)
        ys, xs = np.nonzero(m > 0.5)
        x0, y0, x1, y1 = xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7
        g, m = a[y0:y1, x0:x1], m[y0:y1, x0:x1]
        gy = np.mgrid[0 : g.shape[0], 0 : g.shape[1]][0].astype(float)
        low = soft(np.tile(np.where((m > 0.5).any(0), len(m) - 1 - (m > 0.5)[::-1].argmax(0), 0).astype(float), (3, 1)), 6)[1][None, :]
        g = np.clip(4 + g * light, 0, 214) * (1 - 0.5 * np.clip((gy - low + 60) / 60, 0, 1))
        at = (g.shape[1] / 2, len(g) - 10)
        save(f"lastice-pale-{name}", g, m, at, (0, 0, g.shape[1], g.shape[0]))
        mirror(f"lastice-pale-{name}", g, m, at)


if __name__ == "__main__":
    for n in sys.argv[1:] or ("water", "dark", "pale", "rings", "rim", "floe", "shore"):
        globals()[n]()
