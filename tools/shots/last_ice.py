"""The last piece of ice (B-054): a dark seal on a floe and a pale one in the water, on a lagoon before a glacier.

    ~/.cache/bentfables/venv/bin/python tools/shots/last_ice.py

It reads the photos in ~/.cache/bentfables/sources/ice (iNaturalist, see
THIRD-PARTY-NOTICES.md) and their masks by BiRefNet-lite (MIT), NAME-mask.png.
A name after the script makes one group only: water, dark, pale, rings, rim, floe, views, shore.
"""

import sys

import numpy as np
import rabbit_owl as kit
from PIL import Image
from rabbit_owl import area, biggest, photo, save, soft, warp

kit.SRC = kit.Path("~/.cache/bentfables/sources/ice").expanduser()
PHASES = 6  # the swell goes round in so many pictures


def swell(gx, gy, i, far=490, much=6.0):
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


def breath(name, g, m, pin):
    """The same animal with its flank a little higher: the two go over into each other when it breathes."""
    gy, gx = np.mgrid[0 : g.shape[0], 0 : g.shape[1]].astype(float)
    h, w = g.shape
    f = np.exp(-(((gx - 0.52 * w) / (0.23 * w)) ** 2)) * np.clip((h - gy) / h, 0, 1) * np.clip((m > 0.02).any(0)[None, :], 0, 1)
    save(f"{name}-in", warp(g, 0 * f, -15 * f), warp(m, 0 * f, -15 * f), pin, (0, 0, w, h))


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
            breath(f"lastice-dark-{name}", g, m, pin)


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
    """Rings on the water: crests that are light on the side of the sky and dark on the other one, uneven all round.
    The first one is young, the second one old and wide. Their shape is ours, the grain is from the photo of the lagoon."""
    a = np.asarray(Image.open(kit.SRC / "ice-84158.jpg").convert("L"), float)[740:1050, 100:1900]
    w, h = 1800, 520
    grain = np.asarray(Image.fromarray((a - soft(a, 10)).astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC), float) / 14
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    dx, dy = (gx - w / 2) / 860, (gy - h / 2) / 238
    turn = np.arctan2(dy, dx)
    for i, (at, wide, much, seed) in enumerate(((0.78, 0.085, 0.95, 4), (0.80, 0.150, 0.60, 9)), 1):
        rng = np.random.default_rng(seed)
        wob = sum(rng.uniform(0.3, 1) / k * np.sin(k * turn + rng.uniform(0, 6.3)) for k in range(2, 9))
        r = np.hypot(dx, dy) * (1 + 0.018 * wob) + 0.010 * grain
        wave = np.sin((r - at) * 6.28 / (wide * 0.95)) * np.exp(-(((r - at) / (wide * 1.35)) ** 2))
        some = np.clip(0.62 + 0.30 * wob, 0.05, 1.1)  # here strong, there nearly gone
        light = wave * some * (0.92 * np.sin(turn) + 0.14) * (1 + 0.5 * grain) * much
        light *= np.clip((1.22 - r) / 0.12, 0, 1)
        save(f"lastice-ring-{i}", np.where(light > 0, 158, 3), soft(np.clip(np.abs(light), 0, 0.85), 1), (w / 2, h / 2), (0, 0, w, h))


BLOCK = [(735, 505), (850, 452), (985, 402), (984, 376), (1080, 364), (1200, 310), (1400, 285), (1560, 300), (1730, 268), (1788, 330), (1815, 420), (1830, 530), (1800, 610), (1760, 700), (1690, 790), (1620, 850), (1500, 892), (1400, 896), (1340, 870), (1180, 800), (1050, 760), (940, 690), (780, 650)]
FLOE = (2240, 760, 330)  # its picture: width, height, the middle of its top


def wander(n, seed, big, small=0.55):
    """An uneven line: large bends with smaller ones on them, as ice melts and breaks."""
    rng, out = np.random.default_rng(seed), np.zeros(n)
    k = 5
    while k < n / 4:
        out += np.interp(np.arange(n), np.linspace(0, n - 1, k), rng.uniform(-1, 1, k)) * big
        big, k = big * small, k * 2
    return out


def floe():
    """One floe, seen a little from above: the snow of its top and its broken front are from two photos of real floes.
    Its outline and the line where it breaks are ours. It comes whole and as two halves, with the broken face of the left one."""
    w, h, cy = FLOE
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    x = np.arange(w)
    u = np.clip(np.abs((x - w / 2 + wander(w, 3, 62)) / 1062), 0, 1)
    arc = (1 - u**3.4) ** (1 / 2.2)
    yb, yf = cy - 104 * arc + wander(w, 5, 20) * arc, cy + 116 * arc + wander(w, 6, 27) * arc
    thick = (128 + wander(w, 8, 20)) * np.clip(1 - u**7, 0, 1) ** 0.6
    yw = yf + thick
    a1 = np.asarray(Image.open(kit.SRC / "floe-1.jpg").convert("L"), float)
    a2 = np.asarray(Image.open(kit.SRC / "floe-2.jpg").convert("L"), float)
    # the top: snow of the second photo, with a hollow and soft rises
    snow = a2[1004:1146]
    snow = np.asarray(Image.fromarray(snow.astype(np.float32)).resize((w, 320), Image.Resampling.BICUBIC), float)
    fine = snow - soft(snow, 40)
    v = np.clip((gy - yb) / np.maximum(yf - yb, 1), 0, 1)
    top = 196 + 3.0 * fine[np.clip((v * 319).astype(int), 0, 319), gx.astype(int)]
    rise = np.zeros((h, w))
    rng = np.random.default_rng(12)
    for _ in range(26):
        cx, cv, s, k = rng.uniform(60, w - 60), rng.uniform(0.05, 0.95), rng.uniform(60, 190), rng.uniform(-1, 1)
        rise += k * np.exp(-(((gx - cx) / s) ** 2) - ((v - cv) / 0.22) ** 2) * (v - cv) / 0.22
    top += 15 * rise - 16 * (1 - v) ** 2
    for cx, wide in ((1010, 420), (560, 330), (1690, 330)):  # hollows, where a seal lies
        top -= 22 * np.exp(-(((gx - cx) / wide) ** 4) - ((v - 0.50) / 0.20) ** 2) - 12 * np.exp(-(((gx - cx) / wide) ** 4) - ((v - 0.80) / 0.09) ** 2)
    # the front: the thick broken edge of the first photo, bent round the ends
    q = np.clip((gy - yf) / np.maximum(thick, 1), 0, 1)
    dirt = np.clip(soft(((a1 < 196) * (np.mgrid[0:1367, 0:2048][0] < 985)).astype(float), 9) * 5, 0, 1)
    a1 = a1 * (1 - dirt) + 206 * dirt
    py, px = np.clip(962 + q * 250, 0, 1366), np.clip(gx / w * 1735 + 10, 0, 2047)
    front = a1[py.astype(int), px.astype(int)]
    front = 190 - (226 - front) * 2.1 - 34 * q - 46 * (u[None, :] ** 5)
    on_top = np.clip((gy - yb) / 2.5, 0, 1) * np.clip((yf - gy) / 2 + 1, 0, 1)
    on_front = np.clip((gy - yf + 1) / 2, 0, 1) * np.clip((yw - gy) / 2 + 1, 0, 1)
    mix = np.clip((gy - yf) / 14 + 0.5, 0, 1)  # the edge is round
    tone = top * (1 - mix) + front * mix
    m = np.clip(on_top + on_front, 0, 1) * (arc > 0.02)
    lay = [(0.36, 1540, cy - 44, False), (0.15, 380, cy - 40, True)]  # the high blocks at the back
    b, bm = 196 - (228 - a2) * 2.3, np.maximum(area(a2.shape, BLOCK, 6) * np.clip((soft(a2, 2) - 203) / 8, 0, 1), area(a2.shape, [(x_ + (1300 - x_) * 0.06, y_ + (620 - y_) * 0.08) for x_, y_ in BLOCK], 3))
    for k, x0, foot, flip in lay:
        g_, m_ = (np.asarray(Image.fromarray(s[255:905, 720:1850].astype(np.float32)).resize((round(1130 * k * 1.12), round(650 * k)), Image.Resampling.LANCZOS), float) for s in (b, bm))
        g_, m_ = (g_[:, ::-1], m_[:, ::-1]) if flip else (g_, m_)
        m_ = m_ * np.clip(np.linspace(1, 0, m_.shape[0])[:, None] / 0.16, 0, 1)
        d = np.s_[int(foot) - m_.shape[0] : int(foot), x0 : x0 + m_.shape[1]]
        m_ = m_ * (1 - m[d])  # it stands behind the edge
        tone[d] = tone[d] * (1 - m_) + g_ * m_
        m[d] = np.maximum(m[d], m_)
    tone = np.clip(tone, 0, 220)
    low_ = np.clip((gy - yw) / 150, 0, 1)
    foot = np.clip((gy - yw + 2) / 3, 0, 1) * (1 - low_) ** 1.4 * np.clip(1.25 - 1.2 * u[None, :] ** 3, 0, 1) * (0.62 + 0.10 * np.sin(gx / 90 + gy / 40))
    # where it breaks: on the top from the front to the back, and down the front
    xt = 1128 + (yf[1128] - gy[:, 0]) * 0.62 + wander(h, 21, 17)
    xd = np.interp(np.arange(h), [yf[1128], yf[1128] + 170], [0, 14]) + wander(h, 22, 13)
    side = np.where(gy < yf[None, :], xt[:, None], (xt[int(yf[1128])] + xd - xd[int(yf[1128])])[:, None])
    left = np.clip(side - gx, 0, 1)
    # the broken face of the left half: below the line of the top, as deep as the ice is thick
    rows = np.arange(int(yb[1240]), int(yf[1128]) + 1)
    order = np.argsort(xt[rows])
    yc = np.interp(x, xt[rows][order], rows[order], left=-999, right=-999)
    face = ((gy >= yc) & (gy <= yc + thick) & (yc > 0)).astype(float)
    face = soft(face, 1)
    grain = a1[np.clip(990 + (gy * 1.5) % 230, 0, 1366).astype(int), np.clip(300 + (gx - 1100) * 3, 0, 2047).astype(int)]
    rough = np.clip(96 - (214 - grain) * 1.7 + 0.10 * (gx - 1130), 26, 168)
    pin = (w / 2, cy)
    for name in ("", "-left", "-right"):
        part = {"": 1 + 0 * gx, "-left": left, "-right": 1 - left}[name]
        g, k = tone * 1.0, m * part
        if name == "-left":
            f = face * (1 - left)
            g, k = g * (1 - f) + rough * f, np.maximum(k, f)
        if name:
            g = g * (1 - 0.35 * np.exp(-np.abs(gx - side) / 7) * (gy > yf) * (1 if name == "-right" else 1))
        under = foot * part
        save(f"lastice-floe{name}", g, k, pin, (0, 0, w, 640))
        save(f"lastice-floe{name}-foot", 112 - 84 * low_, under, pin, (0, 0, w, h))
        # the wet ice that comes up when it tips
        base = yw[None, :]
        if name == "-left":
            base = np.where(gx > side, np.maximum(yc + thick, 0)[None, :], base)
        deep = warp(np.clip(g, 0, 220), 0 * gx, 2 * (gy - base))
        body = np.clip((gy - base + 10) / 3, 0, 1) * np.clip((base + 120 - gy) / 40, 0, 1) * (np.maximum(part, (face * (1 - left)).max(0)[None, :]) if name == "-left" else part) * np.clip((arc - 0.30) * 5, 0, 1)[None, :]
        save(f"lastice-floe{name}-low", np.clip(deep * 0.55 - 4, 12, 150), body, pin, (0, 0, w, h))
        # the mirror picture of the front: each column turned over at its own water line
        mir, on = warp(g, 0 * gx, 2 * (gy - base)), warp(k, 0 * gx, 2 * (gy - base)) * (gy > base) * (gy < base + thick + 6)
        for i in range(PHASES):
            p = 2 * np.pi * i / PHASES
            d = np.clip((gy - base) / 150, 0, 1)
            line = np.sin((gy - base) / (5 + 9 * d) + 2.2 * np.sin(gx / 160 + p) - p) + 0.6 * np.sin(gy / 3.7 + gx / 90 + p)
            bx = (3 + 14 * d) * line
            save(f"lastice-floe{name}-mirror-{i + 1}", soft(warp(mir, bx, 0 * bx), 1.5) * 0.46, soft(warp(on, bx, 0 * bx), 2) * (0.85 - 0.45 * d), pin, (0, 0, w, h))
            # the wet edge of the water along the ice
            e = base + 4 + 5 * np.sin(gx / 130 - p) + 3 * np.sin(gx / 47 + p) + 1.5 * np.sin(gx / 17 - 2 * p)
            band = np.clip((gy - e) / 3, 0, 1) * np.clip((e + 40 - gy) / 36, 0, 1)
            shine = np.exp(-(((gy - e) / 1.7) ** 2)) * (0.5 + 0.5 * np.sin(gx / 61 + p))
            save(f"lastice-floe{name}-wet-{i + 1}", 8 + 130 * shine, np.clip(0.85 * band + 0.6 * shine, 0, 1) * np.clip(warp(np.maximum(k, 0), 0 * gx, 0 * gx + 14), 0, 1).max(0)[None, :] * (arc > 0.12)[None, :], pin, (0, 0, w, h))
        at = np.linspace(0, w - 1, 60).astype(int)
        if name == "":
            (kit.SRC / "ice-line.json").write_text(kit.json.dumps([[float(q_ - w / 2), float(yw[q_] - cy)] for q_ in at]))
    line = np.exp(-(((gx - side) / (2.4 + 1.6 * np.sin(gy / 13))) ** 2)) * m * (gy > yb + 6)
    save("lastice-crack", line * 0 + 10, line, pin, (0, 0, w, 640))


VIEWS = {"asleep": ("ice-83983", (372, 432, 1142, 1010)), "awake": ("ice-84070", (300, 380, 1200, 1055)), "head": ("swim-78243", (0, 240, 2008, 1746)), "front": ("swim-78249", (1000, 640, 2048, 1426))}


def views():
    """Near views: whole photos, only darker. What moves in them is their own skin and their own water, bent a little."""
    for name, (n, (x0, y0, x1, y1)) in VIEWS.items():
        a, m = photo(n)
        a, m = a[y0:y1, x0:x1], m[y0:y1, x0:x1]
        h, w = a.shape
        gy, gx = np.mgrid[0:h, 0:w].astype(float)
        at = (w / 2, h / 2)
        box = (0, 0, w, h)
        if name in ("asleep", "awake"):
            g = np.clip(2 + a * (0.92 * m + 0.62 * (1 - m)), 0, 214)
            save(f"lastice-view-{name}", g, np.ones(a.shape), at, box)
            cx, cy_ = (620, 330) if name == "asleep" else (560, 480)
            f = np.exp(-(((gx - cx) / 230) ** 2) - ((gy - cy_) / 170) ** 2) * soft(m, 4)
            save(f"lastice-view-{name}-in", warp(g, 2 * f, -7 * f), np.ones(a.shape), at, box)
            nx, ny = (36, 82) if name == "asleep" else (92, 197)  # the nostril opens
            f = np.exp(-(((gx - nx) / 15) ** 2) - ((gy - ny) / 12) ** 2)
            save(f"lastice-view-{name}-nose", warp(g, -3.0 * f * np.sign(gx - nx + 0.01) * np.clip(np.abs(gx - nx) / 7, 0, 1), -3.0 * f), np.clip(f * 3, 0, 1), at, box)
        if name == "awake":
            ex, ey, rx, ry = 220, 150, 31, 18  # its eye shuts: the fur over it comes down
            for i, shut in enumerate((0.5, 1.0), 1):
                c, s = np.cos(-0.12), np.sin(-0.12)
                u, v = ((gx - ex) * c + (gy - ey) * s) / rx, (-(gx - ex) * s + (gy - ey) * c) / ry
                edge = -0.9 + 1.6 * shut
                k = np.clip((1.05 - np.hypot(u, v * 0.92)) / 0.14, 0, 1) * np.clip((edge - v) / 0.12, 0, 1)
                fur = g[np.clip(gy - 31, 0, h - 1).astype(int), np.clip(gx + 4, 0, w - 1).astype(int)]
                lash = np.exp(-(((v - edge + 0.10) / 0.11) ** 2)) * np.clip((1 - abs(u)) / 0.3, 0, 1)
                save(f"lastice-view-awake-lid-{i}", fur * (1 - 0.75 * lash), k, at, box)
            # the flipper on its side scratches
            jx, jy = 640, 225
            f = np.clip(1.15 - np.hypot((gx - 715) / 150, (gy - 345) / 175), 0, 1) ** 0.7
            for i, d in enumerate((-0.07, 0.07), 1):
                save(f"lastice-view-awake-scratch-{i}", warp(g, -(gy - jy) * d * f, (gx - jx) * d * f), np.clip(f * 6, 0, 1), at, box)
        if name in ("head", "front"):
            sea = 5 + 0.34 * np.clip(a - 40, 0, 255) * (0.45 + 0.55 * np.clip(1 - np.abs(gy - h * 0.55) / (h * 0.6), 0, 1))
            skin = np.clip(3 + a * (0.80 if name == "head" else 0.78), 0, 220)
            eyes = [((1130, 625), 128, 82, 0.10)] if name == "head" else [((494, 430), 41, 37, 0), ((804, 432), 38, 35, 0)]
            for (ex, ey), rx, ry, lean in eyes:
                c, s = np.cos(lean), np.sin(lean)
                f = np.clip((1.02 - np.hypot(((gx - ex) * c + (gy - ey) * s) / rx, (-(gx - ex) * s + (gy - ey) * c) / ry)) / 0.12, 0, 1)
                skin = skin * (1 - f) + np.where(skin > 128, skin * 1.2, skin * 0.16) * f
            k = np.clip(soft(m, 2) * 1.4 - 0.2, 0, 1)
            if name == "head":
                k = k * np.clip(np.maximum((gx - 282) / 14, (820 - gy) / 20), 0, 1)
            else:  # the whiskers go over into the water
                k = k * np.clip(np.maximum(1.5 - np.hypot((gx - 640) / 262, (gy - 440) / 250), 0) / 0.5, 0, 1)
            free = 1 - np.clip(soft(m, 26) * 2.4, 0, 1)
            for i in range(PHASES):
                p = 2 * np.pi * i / PHASES
                size = (9 if name == "head" else 5) * free
                dx, dy = size * np.sin(gx / 150 + gy / 60 + p), size * 0.8 * np.sin(gy / 48 - p + 0.8 * np.sin(gx / 210))
                save(f"lastice-view-{name}-{i + 1}", warp(sea, dx, dy) * (1 - k) + skin * k, np.ones(a.shape), at, box)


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


def shore():
    """The pale seal out of the water: one photo, without a part of its neighbour. Its belly lies flat on the ice.
    Once it looks, and once its eyes are shut by the skin over them."""
    a, m = photo("shore-looks")
    m = m * (1 - area(m.shape, [(225, 256), (330, 262), (330, 379), (200, 379)], 2)) * (1 - area(m.shape, [(1044, 60), (1100, 60), (1100, 150), (1040, 150)], 2))
    m = biggest(m, 4)
    m = m * (1 - area(m.shape, [(1005, 176), (1100, 150), (1100, 379), (1005, 379)], 3))
    ys, xs = np.nonzero(m > 0.5)
    x0, y0, x1, y1 = xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 40
    g, m = a[y0:y1, x0:x1], m[y0:y1, x0:x1]
    h, w = g.shape
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    low = np.where((m > 0.5).any(0), h - 1 - (m > 0.5)[::-1].argmax(0), 0).astype(float)
    low = soft(np.tile(low, (3, 1)), 5)[1]
    flat = np.interp(np.arange(w), [0, 60, 170, 260, 800, 880, w], [low[8], low[60], 236, 256, 258, 236, low[-8]])
    flat = np.where((np.arange(w) > 90) & (np.arange(w) < 860), np.maximum(flat, 0), low)
    flat = soft(np.tile(flat, (3, 1)), 12)[1]
    mid = 120.0
    back = np.where(gy > mid, mid + (gy - mid) * ((low - mid) / np.maximum(flat - mid, 1))[None, :], gy)
    g, m = warp(g, 0 * gx, gy - back), np.clip(warp(m, 0 * gx, gy - back), 0, 1)
    m = m * np.clip((soft(m, 5) - 0.28) / 0.15, 0, 1)  # no thin hairs that the bending made long
    g = np.clip(4 + g * 0.84, 0, 206) * (1 - 0.62 * np.clip((gy - flat[None, :] + 66) / 66, 0, 1))
    shut = g.copy()
    for (ex, ey), rx, ry in (((962 - x0, 83 - y0), 17, 12), ((1027 - x0, 94 - y0), 15, 10)):
        u, v = (gx - ex) / rx, (gy - ey) / ry
        k = np.clip((1.15 - np.hypot(u, v)) / 0.25, 0, 1)
        fur = g[np.clip(gy - 20, 0, h - 1).astype(int), gx.astype(int)] * 0.55 + g[np.clip(gy + 22, 0, h - 1).astype(int), gx.astype(int)] * 0.45
        slit = np.exp(-(((v - 0.25 - 0.25 * u * u) / 0.16) ** 2)) * np.clip((1.05 - abs(u)) / 0.3, 0, 1)
        shut = shut * (1 - k) + fur * (1 - 0.62 * slit) * k
    at = (w / 2, 250)
    save("lastice-pale-looks", g, m, at, (0, 0, w, h))
    save("lastice-pale-rests", shut, m, at, (0, 0, w, h))
    mirror("lastice-pale-looks", g, m, at)
    breath("lastice-pale-looks", g, m, at)
    breath("lastice-pale-rests", shut, m, at)


if __name__ == "__main__":
    for n in sys.argv[1:] or ("water", "dark", "pale", "rings", "rim", "floe", "views", "shore"):
        globals()[n]()
