"""A wisp of flax comes free, for scenes/quiet-flax (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/flax.py

It reads ~/.cache/bentfables/sources/walk/a229751.jpg ("Rope-Spinning", Peter
Henry Emerson, 1887, Art Institute of Chicago 229751, public domain, 3000 px
wide). The person is not cut and not changed. It writes:

- `flax-place`: the right part of the photo, with the person, without the loose
  ends of flax at the right. The black wall goes on there with its own grain.
- `flax-curl`, `flax-tail`: these loose ends. Their joint is the edge of the bundle.
- `flax-wisp-1` to `-3`: a loose curl of a few long threads. Each thread is one of
  the photo, made straight and laid along a new curve. The three parts lie along
  each other, and a scene can open and close them.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402
from sunroom import take  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk/a229751.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 1085, 125, 1790  # the stage in pixels of the photo
U = W / WIDE
CURL = [(2186, 806), (2235, 806), (2320, 880), (2330, 930), (2280, 945), (2240, 965), (2214, 950), (2222, 915), (2236, 890), (2226, 872), (2196, 866)]
TAIL = [(2172, 1082), (2215, 1088), (2300, 1130), (2362, 1180), (2362, 1225), (2356, 1300), (2322, 1318), (2290, 1290), (2230, 1215), (2150, 1160), (2128, 1130), (2140, 1100)]
# Long single threads in the photo, at the lower edge and at the right of the bundle.
THREADS = [[(1800, 1355), (1830, 1385), (1865, 1405), (1905, 1411), (1950, 1403), (1990, 1385), (2015, 1360)],
           [(1826, 1300), (1860, 1312), (1905, 1316), (1950, 1320), (1985, 1338), (2017, 1352)],
           [(2200, 838), (2226, 846), (2250, 862), (2275, 890)]]
THICK = 1.33  # a little thicker than in the photo, for small screens
# The wisp: three loose parts that lie along each other, one with an open loop at its right end and one with a curl
# at its left. They never cross at one place, or it looks like a spider. Which thread, its way in pixels of the
# stage, how wide.
WISP = {"wisp-1": [(0, [(-222, 66), (-134, -4), (-42, -19), (50, 11), (140, 27), (232, -26)], 1.55),
                   (1, [(-192, 96), (-112, 24), (-30, -5), (60, 23), (152, 54), (246, 34)], 1.3)],
        "wisp-2": [(1, [(-158, -12), (-62, -28), (30, -3), (108, 32), (186, 24), (232, -18), (222, -58), (158, -66), (104, -30), (124, 34), (192, 92)], 1.4),
                   (2, [(-70, -10), (20, 7), (92, 31), (160, 14)], 1.15)],
        "wisp-3": [(0, [(156, 14), (60, 5), (-30, -23), (-110, -24), (-178, 12), (-198, 64), (-158, 98), (-114, 78), (-110, 34)], 1.35),
                   (2, [(46, 2), (-40, -13), (-120, 6), (-182, 48)], 1.15)]}


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shape(points, soft, size):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def one(name, picture, alpha, joint):
    la = Image.merge("LA", (grey(picture), grey(np.where(alpha < 0.03, 0, alpha) * 255)))
    box = la.getchannel("A").getbbox()
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    la.crop(box).save(d / "parts/body.png", optimize=True)
    pin = [round(joint[0] - box[0]), round(joint[1] - box[1])]
    part = {"name": "body", "file": "parts/body.png", "pin": pin, "at": pin, "z": 1}
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": [part]}, indent=2) + "\n")


def main():
    raw = np.asarray(Image.open(SRC).convert("L"), float)
    h, w = raw.shape
    y, x = np.arange(h)[:, None], np.arange(w)[None, :]
    inside = raw[Y0 : Y0 + 1342, X0 : X0 + WIDE]
    lo, hi = np.percentile(inside, (1, 99.7))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) ** 1.05 * 226 + 8

    loose = np.maximum(shape(CURL, 2, (w, h)), shape(TAIL, 2, (w, h)))
    # The wall without the loose ends: its soft tone, and grain from beside.
    sy, sx = slice(740, 1400), slice(2000, 2700)
    part, m = raw[sy, sx], loose[sy, sx]
    wall = (m < 0.01) & (blur(part, 3) < 75)
    soft = beside(part, wall, (8, 25, 70))
    grain = raw[250:910, 2150:2850] - blur(raw[250:910, 2150:2850], 6)
    room = raw.copy()
    room[sy, sx] = part * (1 - m) + (soft + grain * 0.9) * m
    box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
    big = np.asarray(Image.fromarray(room.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)
    write("flax-place", grey(tone(big) // 3 * 3), [0, 0])

    # Flax is what is brighter than the wall.
    ground = np.full((h, w), 60.0)
    ground[sy, sx] = soft
    along = np.array([0.52, 0.854])  # how the strands of the tail lie

    def flax_of(a, soft_a, low, gate):
        over, wide = ((tone(v) - tone(ground)) / (tone(222.0) - tone(ground)) for v in (a, soft_a))
        near = np.clip(blur(np.clip(wide - gate, 0, 1), 8) * 14 - 0.15, 0, 1)  # not the grain of the wall
        return np.clip((over - low) / (1 - low), 0, 1) * near

    fine = np.asarray(Image.fromarray(raw.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), float)
    # Along the strands a soft mean closes the gaps that the grain of the print makes.
    yy, xx = y * np.ones((1, w)), x * np.ones((h, 1))
    row = slice(1040, 1360)
    drawn = fine.copy()
    drawn[row] = np.mean([take(fine, xx[row] + d * along[0], yy[row] + d * along[1]) for d in range(-14, 15, 2)], axis=0)
    light = {"flax-curl": flax_of(fine, blur(fine, 1), 0.04, 0.075), "flax-tail": flax_of(0.35 * drawn + 0.65 * fine, drawn, 0.03, 0.06)}

    def window(cx, cy, ww, wh, k):
        size = (round(ww * k), round(wh * k))
        px = cx + (np.arange(size[0]) + 0.5) / k - ww / 2 - 0.5
        py = cy + (np.arange(size[1]) + 0.5) / k - wh / 2 - 0.5
        return px[None, :] * np.ones((size[1], 1)), py[:, None] * np.ones((1, size[0]))

    for name, points, joint in (("flax-curl", CURL, (2192, 842)), ("flax-tail", TAIL, (2160, 1100))):
        px, py = window(joint[0] + 60, joint[1] + 90, 420, 420, U)
        a = take(light[name] * shape(points, 3, (w, h)), px, py)
        one(name, tone(np.full(a.shape, 222.0)), a * 0.96, ((210 - 60) * U, (210 - 90) * U))

    # The wisp: single long threads of the photo, taken straight along their middle, and laid along new curves.
    strips = [straight(fine, points) for points in THREADS]
    ink = tone(np.array(222.0)) * 0.68  # greyer than the bundle
    for name, curves in WISP.items():
        size, q = 560, 2
        page = np.zeros((size * q, size * q))
        for k, points, wide in curves:
            strip = strips[k]
            line = curve(points, 0.35)
            n = len(line)
            way = np.gradient(line, axis=0)
            way = way / np.maximum(np.hypot(*way.T), 1e-6)[:, None]
            row = np.linspace(0, strip.shape[0] - 1.01, n)
            end = np.minimum(np.arange(n), np.arange(n)[::-1]) * 0.35
            for off in np.arange(-7.0, 7.01, 0.35):
                a = take(strip, np.full(n, strip.shape[1] / 2 - 0.5 + off / (wide * THICK)), row) * ramp((end + 4) / 60)
                at = (line + np.c_[-way[:, 1], way[:, 0]] * off + size / 2) * q
                ix = np.clip(at.round().astype(int), 0, size * q - 1)
                np.maximum.at(page, (ix[:, 1], ix[:, 0]), a)
        page = blur(page, 1)
        page = page.reshape(size, q, size, q).mean((1, 3))
        one(f"flax-{name}", np.full(page.shape, ink), np.clip(page * 1.35, 0, 1), (size / 2, size / 2))


def curve(points, step):
    """A soft line through the points (Catmull-Rom), with a point at each `step`."""
    p = np.array([2 * np.array(points[0]) - points[1], *points, 2 * np.array(points[-1]) - points[-2]], float)
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        u = np.linspace(0, 1, 60, endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3))
    line = np.concatenate([*out, p[-2:-1]])
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    at = np.arange(0, far[-1], step)
    return np.c_[np.interp(at, far, line[:, 0]), np.interp(at, far, line[:, 1])]


def straight(img, points):
    """A thread of the photo, made straight: one row for each pixel of its length, 1 where it is brightest."""
    line = curve(points, 1.0)
    way = np.gradient(line, axis=0)
    way = way / np.hypot(*way.T)[:, None]
    side = np.c_[-way[:, 1], way[:, 0]]
    reach = np.arange(-9, 9.01, 0.5)
    rows = np.array([take(img, line[:, 0] + side[:, 0] * o, line[:, 1] + side[:, 1] * o) for o in reach]).T
    calm = blur(rows, 2)
    mid = reach[calm[:, 6:-6].argmax(1) + 6]
    mid = np.convolve(np.pad(mid, 6, mode="edge"), np.ones(13) / 13, "valid")
    line = line + side * mid[:, None]
    reach = np.arange(-6, 6.01, 1.0)
    rows = np.array([take(img, line[:, 0] + side[:, 0] * o, line[:, 1] + side[:, 1] * o) for o in reach]).T
    base = np.minimum(rows[:, :2].mean(1), rows[:, -2:].mean(1))[:, None]
    base = np.convolve(np.pad(base[:, 0], 8, mode="edge"), np.ones(17) / 17, "valid")[:, None]
    top = np.percentile(rows[:, 5:8] - base, 80)
    inside = np.exp(-((reach / 2.6) ** 4))[None, :]  # one thread, not its neighbour
    even = 0.35 * np.exp(-((reach / 1.3) ** 2))[None, :]  # the print has gaps in its grain: the thread goes on
    return np.clip(np.maximum((rows - base) / top * inside, even), 0, 1)


if __name__ == "__main__":
    main()
