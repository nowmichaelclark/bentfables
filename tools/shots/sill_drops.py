"""Water comes through a box of plants and creeps over a window sill, for scenes/quiet-sill (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/sill_drops.py

It reads ~/.cache/bentfables/sources/walk/chairman.jpg (from "Street Life in
London", John Thomson, 1877, Art Institute of Chicago 215529, public domain,
2449 x 3000 px). The two people are not cut and not changed. It writes:

- `sill-place`: the photo, cut to the stage.
- `sill-wet-01` to `-30`: the wet line on the sill, each time a little longer: along the foot
  of the box, over the lip of the sill and down its face. It is the sill's own grain, darker.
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
W, H = 2880, 2160
X0, Y0, WIDE = 527, 1056, 1372  # the stage in pixels of the photo
U = W / WIDE
STEPS = 30


def near(x, y):
    """Points are in a view of the sill: 2.7417 times the photo, from (598, 1582)."""
    return 598 + x / 2.7417, 1582 + y / 2.7417


# The way of the water: x, y, half width, and when it is there (in steps)
SEAM = [(606, 702, 6, 1), (630, 706, 11, 0.5), (655, 708, 15, 1), (690, 704, 14, 3), (725, 699, 11, 6), (765, 693, 8, 10), (812, 687, 5, 15)]
RUN = [(652, 706, 17, 2), (652, 722, 16, 4), (650, 740, 14, 7), (649, 758, 12, 10), (650, 780, 11, 13), (652, 804, 11.5, 16), (651, 830, 11, 19), (650, 856, 11.5, 22), (650, 888, 14, 25)]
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

    (ax, ay), (bx, by) = near(560, 660), near(850, 920)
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
    for way in (SEAM, RUN):
        p = np.array(way, float)
        s = np.arange(len(p))
        for q in np.linspace(0, len(p) - 1, 200):
            cx, cy, wide, t = (np.interp(q, s, p[:, k]) for k in range(4))
            r = np.hypot(vx - cx, (vy - cy) * (1.3 if way is SEAM else 0.8)) + rough * 5 + grain * 0.03
            core = ramp((wide + 3.5 - r) / 7)
            stain = 0.40 * np.exp(-((np.maximum(r, 0) / (wide + 17)) ** 2))  # round it the wood only grows a little darker
            new = np.maximum(core, stain)
            late = t + 1.3 * np.clip(r / wide, 0, 4)
            when = np.where((new > 0.06) & (late < when), late, when)
            body = np.maximum(body, new)
    # Below the sill and on the box there is no wet: it stays on the white wood.
    foot = np.interp(vx, [560, 850], [896, 862])
    top = np.interp(vx, [560, 600, 850], [660, 688, 668])
    body = body * ramp((foot - vy) / 5) * ramp((vy - top) / 9)
    dark = tone(big[y0:y1, x0:x1]) * 0.50 + grain * 1.5
    shine = np.exp(-(((vx - np.interp(vy, [q[1] for q in RUN], [q[0] for q in RUN]) + 2.5) / 2.4) ** 2)) * ramp((vy - 742) / 10) * ramp((872 - vy) / 14)
    dark = dark + shine * 48 * np.clip(0.7 + 1.6 * rough, 0, 1)  # the light of the sky on the wet run
    for k in range(1, STEPS + 1):
        a = body * ramp((k - when) / 3.5) * 0.86
        one(f"sill-wet-{k:02d}", dark // 3 * 3, np.maximum(a, 0.031), (0, 0))
    print("the wet pieces lie at", (x0, y0), "the drop hangs at", [round(v) for v in ((near(646, 886)[0] - X0) * U, (near(646, 886)[1] - Y0) * U)])


if __name__ == "__main__":
    main()
