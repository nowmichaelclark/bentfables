"""Rows of leaf banks: a forest floor with no floor of a photo in it (B-057).

    python3 tools/shots/rows.py          writes the figures `bank-*` (Pillow and NumPy)

Each bank is a long strip of real, single leaves from the library (oak, maple,
sweetgum, tulip poplar, birch). It is solid from its ragged upper edge down, goes
into the dark at its foot, and throws a soft shade up on the row behind. Its left
end fits its right end. A floor is many of
them, one behind the other: small and soft far away, large and sharp near. The
feet of the trunks stand between two rows.

- `bank-near-1`, `-2`: 3000 pixels are one metre. For a look from close to the ground.
- `bank-mid-1`, `-2`: 1000 pixels are one metre. For 3 to 9 metres from the eye.
- `bank-wide-1`, `-2`: as mid, but 6 metres long. For rows that come near while one walks.
- `bank-big-1`, `-2`: 700, 6 metres long, with leaves 1.7 times as large, some of them standing. For the front.
- `bank-hill-1`, `-2`: 300, one low mound 9 metres long. Its ends go down under the ground line, so do not use `run`.
- `bank-rise-1`, `-2`: 110, 27 metres long: the soft uneven edge of the ground far away.
- `bank-far-1`, `-2`: 300 pixels are one metre, and a little soft.
The pin [0, 0] is at the middle of the strip, on the ground line of the row.

A scene script takes the numbers from here:
    from rows import ground, spread, KINDS
"""

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
KINDS = {"near": (3000, 3000, 2640), "mid": (1000, 3000, 880), "wide": (1000, 6000, 880), "big": (700, 4200, 616), "hill": (300, 2700, 420), "rise": (110, 3000, 264), "far": (300, 3000, 264)}  # pixels for a metre, width, height
UP_ROW, DOWN, UP_HILL = 0.46, 0.42, 0.98  # metres of the strip above and below the ground line
LEAVES = (("leaves-scarlet-oak/props/o1", 0.21, 5), ("leaves-scarlet-oak/props/o2", 0.21, 5), ("leaves-scarlet-oak/props/o3", 0.21, 5), ("leaves-tulip-poplar/props/t1", 0.19, 18),
          ("leaves-maple/props/m1", 0.19, 7), ("leaves-maple/props/m2", 0.19, 7), ("leaves-sweetgum/props/g1", 0.17, 20), ("leaves-birch/props/b2", 0.11, 2), ("leaves-birch/props/b5", 0.11, 2))  # a little large, how often


def ground(z):
    """How high the ground is at z metres: flat, then a slow slope up, so that the far rows close the picture."""
    u = max(0.0, z - 11)
    return 0.115 * u * u / (u + 6)


def spread(near, far, step=1.13):
    """The distances of the rows from near to far, in metres. They grow farther apart."""
    out, z = [], near
    while z < far:
        out.append(z)
        z *= step
    return out


def build(kind, n):
    import numpy as np
    from PIL import Image, ImageFilter

    ppm, w0, _ = KINDS[kind]
    fine = 1.0 if kind == "near" else 1.5  # drawn larger, then made small
    q, long = ppm * fine, w0 / ppm
    big = 1.7 if kind == "big" else 1.0
    UP = {"hill": UP_HILL, "rise": 1.98}.get(kind, UP_ROW)
    rng = np.random.default_rng({"near": 100, "mid": 200, "far": 300, "wide": 400, "big": 500, "hill": 600, "rise": 700}[kind] + n)
    ramp = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))  # noqa: E731
    pool, odds, most = [], [], round(min(900, max(120, 0.27 * q)))
    for name, size, often in LEAVES:
        rig = ROOT / "assets" / f"{name}.rig.json"
        img = Image.open(rig.parent / json.loads(rig.read_text())["parts"][0]["file"]).convert("LA")
        img = img.crop(img.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())
        k = most / max(img.size)
        img = img.resize((max(4, round(img.width * k)), max(4, round(img.height * k))), Image.Resampling.LANCZOS)
        g, a = (np.asarray(c, float) for c in img.split())
        lo, hi = np.percentile(g[a > 200], (2, 98))
        light = np.clip((g - lo) / (hi - lo), 0, 1)
        light = np.clip(light - (light[a > 200].mean() - 0.42) * 0.8, 0, 1)  # one light for all leaves
        if "maple" in name:  # its folds shine: the eye would find the same leaf again
            light = light * 0.72
        light = light * 255
        pool.append((Image.fromarray(light.astype("uint8")), Image.fromarray((ramp((a / 255 - 0.25) / 0.4) * 255).astype("uint8")), size))
        odds.append(often)
    odds = np.array(odds, float) / sum(odds)
    w, h, line = round(long * q), round((UP + DOWN) * q), UP * q
    page, seen = np.full((h, w), 20.0), np.zeros((h, w))
    x, y = np.arange(w), np.arange(h)[:, None]
    # The upper edge goes up and down slowly.
    crest = np.full(w, line - 0.15 * q)
    more = 1.7 if kind == "far" else 1.0
    for metres, high in ((3.4, 0.035 * more), (1.7, 0.032 * more), (1.0, 0.028), (0.6, 0.018)):
        waves = max(1, round(long / metres))
        crest += high * q * np.sin(2 * np.pi * (waves * x / w + rng.random()))
    if kind == "rise":
        for metres, high in ((13.5, 0.40), (9.0, 0.32), (5.4, 0.17), (3.0, 0.08)):
            crest -= high * q * (1 + np.sin(2 * np.pi * (round(long / metres) * x / w + rng.random()))) * 0.8
    if kind == "hill":
        u = np.linspace(-1, 1, w)
        top = (1 - u * u) ** 2 * (1 + 0.22 * np.sin(5 * u + n) + 0.10 * np.sin(11 * u))
        crest = line - 0.62 * q * top + 0.22 * q * (1 - ramp((1 - abs(u)) / 0.22)) + (crest - line + 0.15 * q)
    seen = np.maximum(seen, ramp((y - crest - 0.035 * q) / (0.008 * q)))
    count = round(long / 0.074 / big)
    layers = {"hill": 18, "rise": 34}.get(kind, 9)
    for layer in range(layers):
        t = layer / (layers - 1)
        for i in rng.permutation(count):
            g, a, size = pool[rng.choice(len(pool), p=odds)]
            k = size * big * rng.uniform(0.8, 1.25) * q / most
            # At the crest some leaves stand. Lower down they lie, and are seen flat.
            flat, turn = rng.uniform(0.62, 1.0) if layer < 2 else rng.uniform(0.42, 0.85), rng.uniform(0, 360)
            pics = [v.rotate(turn, Image.Resampling.BICUBIC, expand=True) for v in (a, g)]
            dim = (max(3, round(pics[0].width * k)), max(3, round(pics[0].height * k * flat)))
            m, p = (np.asarray(v.resize(dim, Image.Resampling.LANCZOS), float) / 255 for v in pics)
            cx = (i + rng.uniform(-0.6, 0.6)) / count * w
            cy = crest[int(cx) % w] + (0.012 + t * {"hill": 0.98, "rise": 1.9}.get(kind, 0.47) + rng.uniform(-0.028, 0.028)) * q
            x0, y0 = round(cx - dim[0] / 2), round(cy - dim[1] / 2)
            if y0 < 0:
                continue
            tall = min(dim[1], h - y0)
            if tall < 2:
                continue
            m, p = m[:tall], p[:tall]
            rows, cols = np.arange(y0, y0 + tall), np.arange(x0, x0 + dim[0]) % w
            # Its shade on the leaves behind it.
            edge = max(3, round(0.022 * q))
            s = np.asarray(Image.fromarray((np.pad(m, edge) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.011 * q)), float) / 255
            sr = np.arange(y0 - edge, y0 + tall + edge) - round(0.006 * q)
            ok = (sr >= 0) & (sr < h)
            page[np.ix_(sr[ok], np.arange(x0 - edge, x0 + dim[0] + edge) % w)] *= 1 - 0.46 * s[ok]
            bright = rng.uniform(0.62, 1.08) * (1 - 0.30 * ramp((t - 0.35) / 0.65))
            at = np.ix_(rows, cols)
            page[at] = page[at] * (1 - m) + np.minimum(20 + p**1.15 * 208 * bright, 226) * m
            seen[at] = np.maximum(seen[at], m)
    page *= 1 - 0.40 * ramp((y - line - 0.12 * q) / (0.28 * q))  # down to the foot it goes into the dark

    def soft(a, radius):
        """A soft mean that closes with itself at the sides."""
        r = max(1, round(3 * radius))
        k = np.exp(-0.5 * (np.arange(-r, r + 1) / radius) ** 2)
        k /= k.sum()
        a = np.apply_along_axis(lambda c: np.convolve(np.pad(c, r, mode="edge"), k, "valid"), 0, a)
        return np.apply_along_axis(lambda c: np.convolve(np.pad(c, r, mode="wrap"), k, "valid"), 1, a)

    size = (w0, round((UP + DOWN) * ppm))
    a = np.asarray(Image.fromarray(seen.astype("float32")).resize(size, Image.Resampling.BOX), float)
    g = np.asarray(Image.fromarray((page * seen).astype("float32")).resize(size, Image.Resampling.BOX), float)
    if kind in ("far", "rise"):
        a, g = soft(a, 0.9), soft(g, 0.9)
    g = g / np.maximum(a, 0.02)
    if kind in ("far", "hill", "rise"):
        pale = 0.5 if kind == "rise" else 0.3
        g = g * (1 - pale) + 118 * pale  # pale with the air
    # Above the leaves a soft shade: it falls on the row behind.
    shade = np.roll(soft(a, 0.026 * ppm), -round(0.024 * ppm), 0) * {"rise": 0.08, "far": 0.42}.get(kind, 0.62)
    shade[-round(0.04 * ppm) :] = 1
    full = a + shade * (1 - a)
    g = (g * a + 6 * shade * (1 - a)) / np.maximum(full, 0.01)
    full[full < 0.03] = 0
    # `run` mirrors each second copy: a light leaf at the seam would make a face. The seam goes to the calmest place.
    top = slice(round(0.18 * ppm), round(0.75 * ppm))
    light = soft((g * full)[top], 0.012 * ppm)
    worst = np.array([light[:, c] for c in range(w0)]).max(1)
    worst = soft(np.tile(worst, (3, 1)), 0.03 * ppm)[1]
    if kind != "hill":
        g, full = (np.roll(v, -int(worst.argmin()), 1) for v in (g, full))
    la = Image.merge("LA", tuple(Image.fromarray(np.clip(np.where(full > 0, v, 0) // s * s, 0, 255).astype("uint8")) for v, s in ((g, 8), (full * 255, 5))))
    name = f"bank-{kind}-{n}"
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    la.save(d / "parts/leaves.png", optimize=True)
    part = {"name": "leaves", "file": "parts/leaves.png", "pin": [w0 / 2, round(UP * ppm, 1)], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")
    print(name, la.size)


if __name__ == "__main__":
    for kind in sys.argv[1:] or KINDS:
        for n in ((1, 2, 3) if kind == "big" else (1, 2)):
            build(kind, n)
