"""The first rain on fallen leaves: beads of real water, and leaves that get wet (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/rain.py

It reads a.jpg in ~/.cache/bentfables/sources/rain (iNaturalist observation
321550160, photo 581544002, CC BY: a leaf after rain).

- `rainbead-1` to `-6`: single beads. Each pixel says only how much darker or
  brighter the water makes the leaf below it (black or white, with that much
  alpha). So a bead takes the tone of any leaf that it lies on.
- `leafdrop`: a real drop that hangs, from hang.jpg (iNaturalist photo 175261438, CC0,
  a twig with berries after rain). Its foot, its rim and its light are those of the
  photo. It hangs from a wide berry there, so its neck is made narrower here.
- `rainhang` (no scene needs it now; see `leafdrop`): the water of `rainbead-1`, drawn into the pear of a drop that hangs.
- `rainleaf-1` to `-9`: single leaves of the library, turned and seen from a low
  place, in the tone of the banks (rows.py). `rainleaf-1` is the large one: VEIN is
  the way of the water on it, in its own pixels. `rainshade-N`: their soft shade.
- `rainbed`: near banks of rows.py, laid together once as one picture of the stage,
  because they do not move. Below the tip of the large leaf it is dark, for the drop. `rainbed-wet`, `rainleaf-wet-N`: the same bed and leaves when
  they are wet: darker, and the light on them is harder.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ratsnake import bilinear, leaves  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = Path("~/.cache/bentfables/sources/rain").expanduser()
BEADS = [(578, 1015, 34, 38), (500, 1207, 29, 33), (249, 806, 27, 28), (811, 745, 18, 18), (699, 866, 14, 16), (336, 1280, 12, 16)]  # x, y and the half sizes


def save(name, img, pin, part="body"):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    img.save(d / f"parts/{part}.png", optimize=True)
    p = {"name": part, "file": f"parts/{part}.png", "pin": [round(float(v), 1) for v in pin], "at": [0, 0], "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [p]}, indent=2) + "\n")


def soft(a, r):
    return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float)


def beads(a):
    for n, (x, y, rx, ry) in enumerate(BEADS, 1):
        m = 22
        g = a[y - ry - m : y + ry + m, x - rx - m : x + rx + m]
        k = 4
        g = np.asarray(Image.fromarray(g.astype(np.float32)).resize((g.shape[1] * k, g.shape[0] * k), Image.Resampling.BICUBIC), float)
        gy, gx = np.mgrid[0 : g.shape[0], 0 : g.shape[1]]
        far = np.hypot((gx - g.shape[1] / 2) / (rx * k), (gy - g.shape[0] / 2) / (ry * k))
        ring = (far > 1.15) & (far < 1.55)
        # the leaf round it, as a slope of light
        A = np.stack([np.ones(ring.sum()), gx[ring], gy[ring]], 1)
        c = np.linalg.lstsq(A, g[ring], rcond=None)[0]
        leaf = c[0] + c[1] * gx + c[2] * gy
        t = np.clip((1.14 - far) / 0.16, 0, 1)
        q = (g / leaf - 1) * t * t * (3 - 2 * t)
        dark, light = np.clip(-q * 1.5, 0, 0.9), np.clip((q - 0.02) * 1.5, 0, 0.85)
        alpha = np.maximum(dark, light)
        la = Image.merge("LA", (Image.fromarray(((light > dark) * 245).astype("uint8")), Image.fromarray((alpha * 255).astype("uint8"))))
        save(f"rainbead-{n}", la, (la.width / 2, la.height / 2))


def drop(a):
    x, y, r, k = *BEADS[0][:2], 60, 4
    g = np.asarray(Image.fromarray(a[y - r : y + r, x - r : x + r].astype(np.float32)).resize((2 * r * k, 2 * r * k), Image.Resampling.BICUBIC), float)
    rx, ry = BEADS[0][2] * k, BEADS[0][3] * k
    R, H = 150, 168
    gy, gx = np.mgrid[-H - 4 : H + 4, -R - 4 : R + 4].astype(float) + 0.5
    v, u = gy / H, gx / R
    n = np.clip((v + 1) / 1.45, 0, 1)
    wide = np.sqrt(np.clip(1 - v**2, 1e-4, 1)) * (0.56 + 0.44 * n * n * (3 - 2 * n)) * 1.02
    s = np.clip(u / wide, -1, 1)
    round_ = np.sqrt(np.clip(1 - v**2, 0, 1))
    q = bilinear(g, r * k + s * round_ * rx * 0.99, r * k + v * ry * 0.99) / 158 - 1  # 158: the leaf round it
    rim = np.clip((np.abs(s) - 0.80) / 0.20, 0, 1) ** 1.5
    q = q - 0.20 * rim - 0.03 + 0.16 * np.clip((v - 0.15) / 0.6, 0, 1) * (1 - rim)
    dark, light = np.clip(-q * 1.7, 0, 0.92), np.clip((q - 0.02) * 2.3, 0, 0.92)
    edge = np.clip((wide - np.abs(u)) / 0.03, 0, 1) * np.clip((1 - np.abs(v)) / 0.02, 0, 1)
    la = Image.merge("LA", (Image.fromarray(((light > dark) * 245).astype("uint8")), Image.fromarray((np.maximum(dark, light) * edge * 255).astype("uint8"))))
    save("rainhang", la, (la.width / 2, 6))
    print("rainhang", la.size)


def hang():
    a = np.asarray(Image.open(SRC / "hang.jpg").convert("L"), float)
    row = [1127, 1140, 1150, 1160, 1170, 1180, 1190, 1200, 1206, 1210, 1213, 1216]  # the outline in the photo, with its dark rim
    left = [739, 742, 745, 748, 753, 760, 769, 782, 793, 804, 815, 829]
    right = [920, 916, 911, 906, 899, 891, 881, 868, 857, 847, 838, 829]
    k, tall = 4, 1.12
    H, R = round(89 * k * tall), 100 * k
    gy, gx = np.mgrid[0:H, -R:R].astype(float) + 0.5
    y = 1127 + gy / (k * tall)
    lo, hi = np.interp(y, row, left), np.interp(y, row, right)
    n = np.clip((gy / H + 0.03) / 0.46, 0, 1)
    neck = 0.60 + 0.40 * np.sqrt(1 - (1 - n) ** 2)
    half = (hi - lo) / 2 * k * neck
    s = gx / np.maximum(half, 1)
    g = bilinear(a, (lo + hi) / 2 + np.clip(s, -1, 1) * (hi - lo) / 2, y)
    foot = np.clip((gy / H - 0.25) / 0.6, 0, 1)
    foot = foot * foot * (3 - 2 * foot)
    lit = np.clip((g - 95) / 150, 0, 1) ** 1.4 * (0.12 + 0.88 * foot)  # the light: all of it at the foot, a little above
    rim = np.clip((np.abs(s) - 0.86) / 0.14, 0, 1) * np.clip((150 - g) / 90, 0, 1)
    dark = np.clip((120 - g) / 100, 0, 1) * 0.55 + 0.34 * (1 - foot) + 0.10
    alpha = np.maximum(np.maximum(lit * 0.95, dark * (1 - lit)), rim * 0.85)
    tone = 240 * lit / np.maximum(alpha, 0.05)
    alpha = alpha * np.clip((half - np.abs(gx)) / 3, 0, 1) * np.clip(gy / 14, 0, 1)
    g = tone / 0.86
    la = Image.merge("LA", (Image.fromarray(np.clip(g * 0.86, 0, 255).astype("uint8")), Image.fromarray((alpha * 255).astype("uint8"))))
    save("leafdrop", la, (la.width / 2, 0))
    print("leafdrop", la.size)


def wet(g):
    """Wet leaves: darker, and the light on them is harder. g is 0 to 255."""
    v = np.clip(g, 0, 255) / 255
    return 255 * (0.90 * v**1.10 + 2.5 * np.clip(v - 0.36, 0, 1) ** 1.05)


def single():
    # (leaf of rows.LEAVES, width, turn, how flat, light)
    pool = leaves(np.random.default_rng(1), 1500)
    want = [(6, 1180, -10, 0.80, 0.80), (3, 760, 200, 0.62, 0.92), (4, 700, 35, 0.60, 0.85), (1, 760, 120, 0.66, 0.90), (5, 640, -70, 0.58, 0.82), (3, 560, 80, 0.60, 0.84), (0, 640, 250, 0.60, 0.94), (6, 560, 150, 0.60, 0.78), (4, 600, -150, 0.62, 0.92)]
    for n, (i, wide, turn, flat, light) in enumerate(want, 1):
        g, a, _, _ = pool[i]
        k = wide / max(g.shape)
        pics = [Image.fromarray((v * 255).astype("uint8")).rotate(turn, Image.Resampling.BICUBIC, expand=True) for v in (g, a)]
        size = (round(pics[0].width * k), round(pics[0].height * k * flat))
        p, m = (np.asarray(v.resize(size, Image.Resampling.LANCZOS), float) / 255 for v in pics)
        dry = 24 + p**1.15 * 182 * light
        for kind, tone in (("rainleaf", dry * 1.32 + 8), ("rainleaf-wet", wet(dry))):
            save(f"{kind}-{n}", Image.merge("LA", (Image.fromarray(np.clip(tone, 0, 255).astype("uint8")), Image.fromarray((m * 255).astype("uint8")))), (size[0] / 2, size[1] / 2), "leaf")
        s = soft(np.pad(m, 70) * 255, 20)
        small = Image.fromarray(np.clip(s, 0, 255).astype("uint8")).resize((s.shape[1] // 4, s.shape[0] // 4), Image.Resampling.BOX)
        save(f"rainshade-{n}", Image.merge("LA", (Image.new("L", small.size, 0), small)), (small.width / 2, small.height / 2), "shade")
        print("leaf", n, size)


def bed():
    import random

    rr = random.Random(8)
    w, h, m = 2880, 2160, 60
    page = Image.new("L", (w + 2 * m, h + 2 * m), 8)
    pics = []
    for n in (1, 2):
        p = json.loads((ROOT / f"assets/bank-near-{n}/bank-near-{n}.rig.json").read_text())["parts"][0]
        pics.append((Image.open(ROOT / f"assets/bank-near-{n}" / p["file"]).convert("LA"), p["pin"]))
    for i, (y, k) in enumerate(((150, 0.40), (330, 0.47), (540, 0.56), (790, 0.67), (1080, 0.80), (1500, 0.98), (1950, 1.18), (2420, 1.4))):
        img, pin = pics[i % 2]
        img = img.resize((round(img.width * k), round(img.height * k)), Image.Resampling.LANCZOS)
        wide, off = 3000 * k, rr.random()
        c = int(1700 / wide) + 1
        for q in range(-c, c + 1):
            x = 1440 + (q + off) * wide
            page.paste(img.getchannel("L"), (round(x - pin[0] * k) + m, round(y - pin[1] * k) + m), img.getchannel("A"))
    g = np.asarray(page, float)
    # deep shade below the tip of the large leaf, so that the drop hangs before dark leaves
    gy, gx = np.mgrid[0 : g.shape[0], 0 : g.shape[1]]
    g = 8 + (g - 8) * (1 - 0.88 * np.exp(-((np.hypot((gx - m - 1095) / 270, (gy - m - 1500) / 215)) ** 4)))
    for name, tone in (("rainbed", g * 1.38 + 7), ("rainbed-wet", wet(g))):
        save(name, Image.fromarray((np.clip(tone, 0, 255) // 3 * 3).astype("uint8")), (m, m), "leaves")


if __name__ == "__main__":
    photo = np.asarray(Image.open(SRC / "a.jpg").convert("L"), float)
    beads(photo)
    drop(photo)
    hang()
    single()
    bed()
