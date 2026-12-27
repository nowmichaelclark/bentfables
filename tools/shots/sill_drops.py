"""Water comes through a box of plants and creeps over a window sill, for scenes/quiet-sill (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/sill_drops.py

It reads ~/.cache/bentfables/sources/walk/chairman.jpg (from "Street Life in
London", John Thomson, 1877, Art Institute of Chicago 215529, public domain,
2449 x 3000 px). The two people are not cut and not changed. It writes:

- `sill-place`: the photo, cut to the stage.
- `sill-wet-01` to `-30`: the wet line on the sill, each time a little longer: along the foot
  of the box, over the lip of the sill and down its face, in two arms. It is the sill's own grain, darker.
- `sill-drop`: a drop that hangs from a berry after rain, cut out of `dropberry.jpg` (photo 175261438
  on iNaturalist, CC0, 1536 x 2048 px), as soft as the other photo and with its grain.
- `sill-drop-falls`: the same drop in the air: its lower half, and over it the same once more, turned over.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/chairman.jpg").expanduser()
DROP = SRC.with_name("dropberry.jpg")
HANGS = (738, 1098, 924, 1214)  # the drop in that photo: left, top, right, foot
BERRY = [(738, 1118), (752, 1121), (778, 1126), (800, 1118), (832, 1123), (870, 1118), (900, 1116), (924, 1116)]  # the edge of the berry above it
W, H = 2880, 2160
X0, Y0, WIDE = 527, 1056, 1372  # the stage in pixels of the photo
U = W / WIDE
STEPS = 30


def near(x, y):
    """Points are in a view of the sill: 2.7417 times the photo, from (598, 1582)."""
    return 598 + x / 2.7417, 1582 + y / 2.7417


# The way of the water: x, y, half width, and when it is there (in steps)
SEAM = [(508, 648, 9, 7), (528, 672, 24, 4.5), (556, 694, 32, 2), (586, 709, 31, 0), (612, 716, 24, 0), (650, 716, 19, 1.5), (690, 710, 15, 4), (730, 702, 12, 7), (770, 695, 8, 11), (812, 688, 5, 16)]
RUN = [(654, 716, 19, 2), (653, 732, 17, 5), (650, 748, 14, 8), (649, 764, 12.5, 11), (650, 784, 11.5, 14), (652, 808, 12, 17), (651, 832, 11.5, 20), (650, 856, 12, 23), (650, 888, 14, 26)]
SHORT = [(566, 716, 19, 5), (563, 736, 16, 9), (561, 754, 13, 13), (562, 774, 11.5, 17), (560, 794, 11, 21), (559, 808, 10, 24)]  # this arm stops half way
SPECKS = [(993, 655), (1187, 826), (1353, 1079)]  # white specks of the print, which look like drops


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    lo, hi = np.percentile(raw[Y0 : Y0 + 1029, X0 : X0 + WIDE], (0.3, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.04 * 220 + 8

    for point in SPECKS:
        cx, cy = near(*point)
        a, b, c, d = round(cx) - 12, round(cy) - 12, round(cx) + 13, round(cy) + 13
        r = np.hypot(np.arange(a, c)[None, :] - cx, np.arange(b, d)[:, None] - cy)
        calm = np.asarray(Image.fromarray(raw[b:d, a:c].astype(np.uint8)).filter(ImageFilter.MedianFilter(11)), float)
        raw[b:d, a:c] += (np.minimum(calm, raw[b:d, a:c]) - raw[b:d, a:c]) * ramp((9 - r) / 3)
    big = np.asarray(Image.fromarray(raw.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=(X0, Y0, X0 + WIDE, Y0 + 1029)), float)
    write("sill-place", grey(tone(big) // 4 * 4), [0, 0])

    (ax, ay), (bx, by) = near(450, 610), near(850, 920)
    x0, y0, x1, y1 = (round(v) for v in ((ax - X0) * U, (ay - Y0) * U, (bx - X0) * U, (by - Y0) * U))
    px, py = np.meshgrid(np.arange(x0, x1, dtype=float), np.arange(y0, y1, dtype=float))
    vx, vy = ((px + 0.5) / U + X0 - 598) * 2.7417, ((py + 0.5) / U + Y0 - 1582) * 2.7417  # back in the view
    rng = np.random.default_rng(1877)

    def cloud(rows, cols):
        a = Image.fromarray((rng.random((rows, cols)) * 255).astype(np.uint8)).resize(vx.shape[::-1], Image.Resampling.BICUBIC)
        return np.asarray(a, float) / 255 - 0.5

    rough = cloud(9, 9) + 0.7 * cloud(24, 26)
    grain = blur(big[y0:y1, x0:x1], 1.0) - blur(big[y0:y1, x0:x1], 8)  # water goes first where the wood is dark
    when, body = np.full(vx.shape, 99.0), np.zeros(vx.shape)
    for way in (SEAM, RUN, SHORT):
        p = np.array(way, float)
        s = np.arange(len(p))
        for q in np.linspace(0, len(p) - 1, 200):
            cx, cy, wide, t = (np.interp(q, s, p[:, k]) for k in range(4))
            r = np.hypot(vx - cx, (vy - cy) * (1.3 if way is SEAM else 0.8)) + rough * (3 + 0.32 * wide) + grain * 0.03
            core = ramp((wide + 3.5 - r) / 7)
            stain = 0.40 * np.exp(-((np.maximum(r, 0) / (wide + 17)) ** 2))  # round it the wood only grows a little darker
            new = np.maximum(core, stain)
            late = t + 1.3 * np.clip(r / wide, 0, 4)
            when = np.where((new > 0.06) & (late < when), late, when)
            body = np.maximum(body, new)
    # Below the sill and on the box there is no wet: it stays on the white wood.
    foot = np.interp(vx, [450, 850], [909, 862])
    top = np.interp(vx, [450, 498, 600, 850], [600, 628, 692, 668])
    body = body * ramp((foot - vy) / 5) * ramp((vy - top) / 9)
    dark = tone(big[y0:y1, x0:x1]) * 0.50 + grain * 1.5
    for way, end in ((RUN, 872), (SHORT, 790)):  # the light of the sky on the wet runs
        middle = np.interp(vy, [q[1] for q in way], [q[0] for q in way]) - 3
        dark = dark + np.exp(-(((vx - middle) / 2.6) ** 2)) * ramp((vy - 742) / 10) * ramp((end - vy) / 14) * 50 * np.clip(0.7 + 1.6 * rough, 0, 1)
    # As soft as the photo is here, with a feathered edge and the grain of the print over it.
    feather = cloud(60, 60)
    body = np.clip(blur(body, 1.6) * (1 + 0.45 * feather) + 0.10 * feather * (blur(body, 6) > 0.05), 0, 1)
    print_grain = tone(big[1300 : 1300 + y1 - y0, 60 : 60 + x1 - x0])  # the plain cloth and wall beside it
    print_grain = (print_grain - blur(print_grain, 4)).clip(-16, 16)
    dark = blur(dark, 1.4) + print_grain * 1.2
    for k in range(1, STEPS + 1):
        a = blur(body * ramp((k - when) / 4), 0.8) * 0.88
        one(f"sill-wet-{k:02d}", dark // 3 * 3, np.maximum(a, 0.031), (0, 0))
    # The drop: a real one, that hangs from a berry. Its flat top is where it holds on.
    berry = np.asarray(Image.open(DROP).convert("L"), float)
    (l, t, r, b), n = HANGS, 148
    k = n / (r - l)
    m = round((b - t) * k)
    pad = 10
    box = (l - pad / k, t - pad / k, r + pad / k, b + pad / k)
    water = np.asarray(Image.fromarray(berry.astype(np.float32)).resize((n + 2 * pad, m + 2 * pad), Image.Resampling.BICUBIC, box=box), float)
    yy, xx = np.mgrid[0 : m + 2 * pad, 0 : n + 2 * pad]
    u, v = (xx - pad - n / 2) / (n / 2), (yy - pad) / m
    held = (np.interp((xx - pad) / k + l, *zip(*BERRY)) - t) * k + pad + 3  # below the berry
    # Its outline in the photo: nearly straight at the top, round at the foot.
    wide = np.sqrt(np.clip(1 - np.clip((v - 0.12) / 0.88, 0, 1) ** 2.3, 0, 1)) * (0.96 + 0.04 * np.clip(v / 0.12, 0, 1))
    inside = ((np.abs(u) < wide) & (yy > held) & (v < 1)).astype(float)
    lo2, hi2 = np.percentile(water[inside > 0], (1, 99))
    lit = np.clip((water - lo2) / (hi2 - lo2), 0, 1) * 205 + 14
    grit = blur(np.random.default_rng(3).normal(size=lit.shape), 5) * 45  # the grain of the print, in the size of the drop on the stage
    one("sill-drop", (blur(lit, 3) + grit * 1.4).clip(0, 250), blur(inside, 3), (pad + n / 2, pad + 21))
    # When it has let go it is round: the same water, and over it the same once more, turned over.
    top = pad + 26
    foot, seen = lit[top:], inside[top:]
    both = np.vstack([foot[::-1] * 0.8, foot])
    seen = np.vstack([seen[::-1], seen])
    one("sill-drop-falls", (blur(both, 3) + blur(np.random.default_rng(4).normal(size=both.shape), 5) * 60).clip(0, 250), blur(seen, 3), (both.shape[1] / 2, both.shape[0] / 2))
    print("the wet pieces lie at", (x0, y0), "the drop hangs at", [round(v) for v in ((near(646, 886)[0] - X0) * U, (near(646, 886)[1] - Y0) * U)])


if __name__ == "__main__":
    main()
