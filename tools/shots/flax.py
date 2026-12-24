"""A wisp of flax comes free, for scenes/quiet-flax (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/flax.py

It reads ~/.cache/bentfables/sources/walk/a229751.jpg ("Rope-Spinning", Peter
Henry Emerson, 1887, Art Institute of Chicago 229751, public domain, 3000 px
wide). The person is not cut and not changed. It writes:

- `flax-place`: the right part of the photo, with the person, without the loose
  ends of flax at the right. The black wall goes on there with its own grain.
- `flax-curl`, `flax-tail`: these loose ends. Their joint is the edge of the bundle.
- `flax-wisp-00` to `-20`: a wisp of the photo's own flax (the tail, smaller),
  bent from one side to the other. Its joint is its core.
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
CORE = (2222, 1150)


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

    # The wisp: the tail once more, its root let go thin, bent along its length.
    across = np.array([-along[1], along[0]])
    t = (x - CORE[0]) * along[0] + (y - CORE[1]) * along[1]
    s = (x - CORE[0]) * across[0] + (y - CORE[1]) * across[1]
    thin = ramp((t + 78) / 60) * ramp((172 - t) / 60) * ramp((60 - abs(s)) / 40)
    flax = np.clip(light["flax-tail"] * 1.5, 0, 1) * shape(TAIL, 3, (w, h)) * thin
    for i in range(21):
        bend = (i - 10) / 10
        px, py = window(0, 0, 420, 420, 1.35)
        # Along the piece the strands swing out to one side at both ends, the thin end more.
        tt = px * along[0] + py * along[1]
        ss = px * across[0] + py * across[1]
        off = bend * (0.0030 * tt**2 * np.where(tt > 0, 1.0, 1.5)) / (1 + abs(tt) / 260) + 9 * bend * np.sin(tt / 34.0)
        pull = 1 + 0.10 * abs(bend)
        qt, qs = tt * pull, (ss - off) * (1 + 0.25 * np.clip(tt / 160, 0, 1))
        a = take(flax, CORE[0] + qt * along[0] + qs * across[0], CORE[1] + qt * along[1] + qs * across[1])
        a = np.clip(a * 1.12, 0, 1)
        one(f"flax-wisp-{i:02d}", tone(np.full(a.shape, 226.0)), blur(a, 0.6), (210 * 1.35, 210 * 1.35))


if __name__ == "__main__":
    main()
