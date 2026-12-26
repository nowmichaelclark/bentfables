"""A moth sits on the tip of a violin bow, for scenes/quiet-violin (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/bow_moth.py

It reads, in ~/.cache/bentfables/sources/walk, `violin.jpg` ("Herr Joseph
Joachim", Julia Margaret Cameron, 1868, Art Institute of Chicago 66871, public
domain, 1720 px wide), and `mo92.jpg` with `mo92-mask.png` (iNaturalist photo
668254019, CC BY; the mask by `bent cut mask`). The person, the violin and the
bow are not cut and not changed. The moth is added: it is not in the photo of
1868. It writes:

- `violin-place`: the photo, cut to the stage.
- `bow-moth-body`, `-feeler-1`, `-feeler-2`, `-wing`, `-wing-far`: the moth, looking
  to the right. The feelers and wings have their joints where they grow.
- `bow-moth-fly-1` to `-3`: the moth in the air, its wings drawn out by their beat.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 470, 213, 1216  # the stage in pixels of the photo
K = 0.21  # pixels of the moth's figure for each pixel of its photo
WING = [(596, 940), (640, 870), (700, 780), (900, 620), (1100, 500), (1250, 490), (1330, 560), (1400, 800), (1400, 1100), (1320, 1300), (1230, 1395), (1150, 1360), (1040, 1290),
        (900, 1200), (760, 1120), (680, 1070), (620, 1010)]
HINGE = (650, 1020)
FEELERS = [([(500, 520), (560, 520), (590, 905), (548, 915)], (572, 918)), ([(110, 770), (200, 780), (500, 865), (548, 905), (520, 922), (400, 890), (110, 830)], (540, 915))]


def main():
    raw = np.asarray(Image.open(SRC / "violin.jpg").convert("L"), float)
    lo, hi = np.percentile(raw[Y0 : Y0 + 912, X0 : X0 + WIDE], (0.5, 99.9))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) * 216 + 10

    box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
    big = np.asarray(Image.fromarray(raw.astype(np.float32)).resize((W // 2, H // 2), Image.Resampling.LANCZOS, box=box), float)
    write("violin-place", grey(tone(big) // 3 * 3), [0, 0])

    photo = np.asarray(Image.open(SRC / "mo92.jpg").convert("L"), float)[:, ::-1]
    mask = np.asarray(Image.open(SRC / "mo92-mask.png").convert("L"), float)[:, ::-1] / 255
    h, w = photo.shape
    size = (w, h)

    def turned(points):
        return [(w - 1 - px, py) for px, py in points]

    wing = shape(turned(WING), 3, size)
    feelers = [shape(turned(p), 2, size) for p, _ in FEELERS]
    # In the tone of the print: soft, not white. The dark legs and feelers get a little light, or black would hide them.
    soft = blur(photo, 5)
    ink = 40 + 168 * np.clip((soft + 1.8 * (blur(photo, 2) - blur(photo, 40)) - 60) / 150, 0, 1) ** 1.25
    x, y = np.arange(w)[None, :], np.arange(h)[:, None]
    thin = np.clip(1.35 - blur(mask, 22) * 1.6, 0, 1)
    ink = np.maximum(ink, 46 + 74 * thin)

    def small(a):
        q = 4
        im = Image.fromarray(a.astype(np.float32)).resize((round(w * K) * q, round(h * K) * q), Image.Resampling.BOX)
        return np.asarray(im.resize((round(w * K), round(h * K)), Image.Resampling.BOX), float)

    rng = np.random.default_rng(1868)
    grain = blur(rng.normal(size=(round(h * K), round(w * K))), 1)
    grain = grain / grain.std() * 7

    def cut(name, alpha, joint, light=1.0, wide=1.0):
        a = small(blur(alpha, wide / K / 2))
        g = small(ink * mask + 60 * (1 - mask))
        one(name, np.clip(blur(g, 0.8) * light + grain, 8, 226), np.clip(a, 0, 1), ((w - 1 - joint[0]) * K, joint[1] * K))

    rest = np.prod([1 - f for f in feelers], axis=0)
    under = np.clip(blur(wing, 4), 0, 1)
    cut("bow-moth-body", mask * rest * (1 - under), (800, 1512))
    for i, (f, (_, joint)) in enumerate(zip(feelers, FEELERS), 1):
        cut(f"bow-moth-feeler-{i}", np.clip(blur(mask * f, 3) * 1.5, 0, 1), joint)
    cut("bow-moth-wing", mask * wing, HINGE)
    cut("bow-moth-wing-far", mask * wing, HINGE, 0.62)

    # In the air: the wings beat faster than the picture can show.
    body, one_wing = small(mask * rest * (1 - under) * ramp((1330 - y) / 200)), small(mask * wing)
    gy, gx = np.mgrid[0 : body.shape[0] + 200, 0 : body.shape[1] + 200] - 100.0
    jx, jy = (w - 1 - HINGE[0]) * K, HINGE[1] * K

    def place(a, angle, tall):
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        dx, dy = gx - jx, gy - jy
        px, py = jx + dx * c + dy * s, jy + (-dx * s + dy * c) / tall
        ok = (px > 0) & (py > 0) & (px < a.shape[1] - 1) & (py < a.shape[0] - 1)
        return take(a, px, py) * ok

    for i, (first, last) in enumerate(((-34, 8), (6, 44), (40, 84)), 1):
        turns = np.linspace(first, last, 7)
        fan = np.mean([place(one_wing, t, 0.92) for t in turns], axis=0) * 1.15
        a = np.maximum(np.clip(blur(fan, 1) * 0.62, 0, 0.62), blur(place(body, 0, 1), 1) * 0.95)
        one(f"bow-moth-fly-{i}", np.full(a.shape, 176.0), a, (jx + 100, jy + 100))


if __name__ == "__main__":
    main()
