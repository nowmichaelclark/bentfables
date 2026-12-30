"""The last piece of ice (B-054): a dark seal on a floe and a pale one in the water, on a lagoon before a glacier.

    ~/.cache/bentfables/venv/bin/python tools/shots/last_ice.py

It reads the photos in ~/.cache/bentfables/sources/ice (iNaturalist, see
THIRD-PARTY-NOTICES.md) and their masks by BiRefNet-lite (MIT), NAME-mask.png.
A name after the script makes one group only: water, dark, pale, rings, floe.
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
        g = np.clip(4 + a[y0:y1, x0:x1] * 0.72, 0, 200)
        m = m[y0:y1, x0:x1]
        pin = ((x1 - x0) * 0.46, y1 - y0 - 12)
        save(f"lastice-dark-{name}", g, m, pin, (0, 0, x1 - x0, y1 - y0))
        if name != "near":
            mirror(f"lastice-dark-{name}", g, m, pin)


# photo, how far it is turned so that the water is level, the water line after that, the light, the place on that line
PALE = {"near": ("78243", -8.0, 1120, 0.92, 900), "side": ("78253", 2.0, 1165, 1.25, 950), "front": ("78249", 0.0, 1345, 0.98, 1690)}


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
            m = m * np.clip(np.maximum((gx - 268) / 14, (a - soft(a, 6) - 6) / 16), 0, 1)
        g = np.clip(4 + a * light, 0, 232) * (1 - 0.55 * np.clip((gy - edge + 34) / 34, 0, 1) ** 2)
        ys, xs = np.nonzero(m > 0.5)
        x0, y0, x1, y1 = max(0, xs.min() - 6), max(0, ys.min() - 6), min(a.shape[1], xs.max() + 7), line + 10
        g, m = g[y0:y1, x0:x1], m[y0:y1, x0:x1]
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


def floe():
    """The floe: a flat top, a broken edge as thick as an arm, a wet line, and under the water the pale foot of the ice.
    It comes whole, and as two halves with a crack between them."""
    a = np.asarray(Image.open(kit.SRC / "ice-83983.jpg").convert("L"), float)
    w, h = 1900, 420
    gy, gx = np.mgrid[0:h, 0:w].astype(float)

    def rough(n, much, seed):
        q = np.random.default_rng(seed).uniform(-1, 1, n)
        return np.interp(np.arange(w), np.linspace(0, w, n), q)[None, :] * much

    def steps(n, much, seed):
        """Flat faces with sharp corners between them, as ice breaks."""
        rng = np.random.default_rng(seed)
        cuts = np.sort(rng.uniform(0, w, n))
        return rng.uniform(-1, 1, n + 1)[np.searchsorted(cuts, np.arange(w))][None, :] * much

    big = lambda v, hh: np.asarray(Image.fromarray(v.astype(np.float32)).resize((w, hh), Image.Resampling.BICUBIC), float)  # noqa: E731
    u = (gx - w / 2 + rough(9, 26, 21)) / (w / 2 - 40)
    edge = np.clip(1 - np.abs(u) ** 5, 0, 1) ** 0.42
    back = 96 - 62 * edge + rough(22, 9, 1) + rough(90, 3, 2)
    front = 96 + 68 * edge + rough(15, 13, 3) + rough(60, 5, 4)
    thick = (58 + rough(18, 15, 6) + rough(120, 5, 7)) * np.clip(edge * 1.5, 0, 1)
    crack = 1010 + 34 * np.sin(gy / 31) + 16 * np.sin(gy / 11 + 1) + (gy - 100) * 0.35
    clear = a[892:1000, 40:900]  # only clear ice of the photo, and once more turned over
    clear = np.hstack([clear, clear[:, ::-1]])
    surf = big(clear, h)
    surf = 150 + (surf - soft(surf, 60)) * 1.5 + (soft(surf, 60) - 176) * 0.8
    grain = big(clear[::-1, ::-1], 90)
    grain = np.vstack([grain, grain[::-1]] * 3)[:h]
    q = np.clip((gy - front) / 58, 0, 1)
    side = 128 + soft(np.repeat(steps(40, 20, 8), 3, 0), 3)[1][None, :] + 0.5 * steps(90, 16, 9) + (grain - soft(grain, 9)) * 3 - 46 * q
    on_top = np.clip((gy - back) / 3, 0, 1) * np.clip((front - gy) / 2, 0, 1)
    on_side = np.clip((gy - front + 2) / 2, 0, 1) * np.clip((front + thick - gy) / 2, 0, 1)
    down = np.clip((gy - front - thick) / 110, 0, 1)
    under = np.clip((gy - front - thick + 3) / 3, 0, 1) * (1 - down) ** 1.3 * np.clip((edge - 0.35) * 2.2, 0, 1)
    lip = np.exp(-(((gy - front) / 3.4) ** 2)) * 48 * np.clip(0.55 + rough(80, 0.6, 12), 0, 1)
    wet = 1 - 0.60 * np.exp(-(((gy - front - thick) / 8.0) ** 2))
    tone = np.where(on_top > 0.5, surf, side)
    tone = np.clip((tone + lip * np.clip(edge * 2, 0, 1)) * wet, 0, 224)
    m = biggest(np.clip(on_top + on_side, 0, 1), 4)
    seen = np.maximum(m, 0.60 * under)
    tone = np.where(m > 0.5, tone, 96 - 66 * down)
    cut = 330
    for name, part in (("", np.ones(m.shape)), ("-left", np.clip(crack - gx, 0, 1)), ("-right", np.clip(gx - crack, 0, 1))):
        near = np.exp(-np.abs(gx - crack) / 7) if name else 0
        face = np.clip(tone + 46 * near * (m > 0.5), 0, 232)
        save(f"lastice-floe{name}", face, seen * part, (w / 2, 120), (0, 0, w, h))
        mirror(f"lastice-floe{name}", face[:cut], (m * part)[:cut], (w / 2, 222), 0.55)
    line = np.exp(-(((gx - crack) / (2.6 + 1.6 * np.sin(gy / 9))) ** 2)) * m
    save("lastice-crack", line * 0 + 10, line, (w / 2, 120), (0, 0, w, h))


if __name__ == "__main__":
    for n in sys.argv[1:] or ("water", "dark", "pale", "rings", "floe"):
        globals()[n]()
