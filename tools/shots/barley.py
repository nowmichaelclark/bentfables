"""A barley field that goes in waves behind three harvest men, for scenes/quiet-barley (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/barley.py

It reads two files in ~/.cache/bentfables/sources: `barley.jpg` ("In the
Barley-Harvest (Suffolk)", Peter Henry Emerson, Art Institute of Chicago
124615, CC0, 3000 x 2917 px) and `barley-mask.png` (the men by `bent cut
mask`, of the box CUT). It writes, with the pin of [0, 0] of the field:

- `barley-field`: the photo. Its right edge goes on for a little with
  the same field from farther left.
- `barley-men`: the three men, in front of all that moves. They do not move.
- `barley-rows`: tufts of the standing barley in rows, one part for each,
  with the joint at the foot. Behind the men they hold barley from beside them.
- `barley-trees`: the trees at the right.
- `barley-wave`: long, low, soft bands of light and shade, as wind makes them in a field.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
W, H = 2880, 2160
CUT = (70, 440, 2930, 2700)
X0, Y0, U, END = 46, 193, 2880 / 1416, 1352  # the outlines are in a view of the photo, 1400 wide
EDGE = [(40, 572), (300, 556), (620, 540), (980, 527), (1160, 524), (1470, 522)]  # the top of the field
AGAIN = 100
# Rows from far to near: top, foot, width of a tuft, from x, to x
ROWS = [(518, 604, 105, 40, 1460), (560, 672, 125, 40, 1460), (622, 760, 150, 40, 1460), (700, 868, 175, 40, 1460), (800, 985, 180, 40, 400)]
TREES = [(1150, 526), (1150, 440), (1180, 400), (1240, 412), (1290, 398), (1330, 420), (1470, 405), (1470, 526)]


def at(points):
    return [((x - X0) * U, (y - Y0) * U) for x, y in points]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(at(points), fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, la, corner, joint) in enumerate(layers):
        box = la.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox()
        la.crop(box).save(d / f"parts/{part}.png", optimize=True)
        pin = [round(joint[0] - corner[0] - box[0]), round(joint[1] - corner[1] - box[1])]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": pin, "at": [round(v) for v in joint], "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def main():
    img = Image.open(SRC / "barley.jpg").convert("L")
    mask = Image.new("L", img.size, 0)
    mask.paste(Image.open(SRC / "barley-mask.png").convert("L"), CUT[:2])
    k = img.width / 1400

    def stage(a):
        """The box of the stage. Right of END the picture goes on with itself, AGAIN farther left."""
        wide = Image.new("L", (round(1470 * k), a.height))
        wide.paste(a, (0, 0))
        fade = Image.fromarray((ramp((np.arange(wide.width) / k - END + 14) / 14) * 255).astype(np.uint8)[None, :].repeat(a.height, 0))
        more = Image.new("L", wide.size)
        more.paste(a, (round(AGAIN * k), 0))
        wide = Image.composite(more, wide, fade)
        box = (X0 * k, Y0 * k, (X0 + 1416) * k, (Y0 + 1062) * k)
        return np.asarray(wide.resize((W, H), Image.Resampling.LANCZOS, box=box), float)

    raw, men = stage(img), stage(mask).clip(0, 255) / 255
    men[:, round((END - X0) * U):] = 0
    lo, hi = np.percentile(raw, (0.2, 99.8))
    photo = np.clip((raw - lo) / (hi - lo), 0, 1.03) ** 0.95 * 214 + 10
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    top = np.interp(np.arange(W) / U + X0, *zip(*EDGE))[None, :]
    line = (top - Y0) * U
    # The sky has only the grain of the paper.
    trees = shape([(40, 580), (40, 500), (330, 480), (330, 590)], 12) + shape([(560, 560), (560, 470), (700, 470), (720, 560)], 12) + shape([(900, 540), (900, 450), (1130, 440), (1160, 380), (1470, 380), (1470, 540)], 12)
    sky = (1 - ramp((y - line + 20) / 20)) * (1 - np.clip(trees, 0, 1))
    far = np.asarray(grey(men * 255).filter(ImageFilter.MaxFilter(25)), float) < 4
    calm = beside(photo, far & (sky > 0.98), (14, 40, 120, 300))
    as_printed = photo  # the men keep their own edge
    photo = photo * (1 - sky) + calm * sky
    write("barley-field", grey(np.where(sky > 0.5, photo // 2 * 2, photo // 6 * 6)), [0, 0])

    la = Image.merge("LA", (grey(as_printed // 5 * 5), grey(men * 255)))
    la = Image.composite(la, Image.new("LA", la.size, (0, 0)), la.getchannel("A").point(lambda v: 255 if v > 2 else 0))
    box = la.getbbox()
    write("barley-men", la.crop(box), [-box[0], -box[1]])

    # Barley behind the men: from the same height of the field, farther left or right,
    # in the light of the barley round them. Without that a pale line stands round a hat.
    wide = np.asarray(grey(men * 255).filter(ImageFilter.MaxFilter(15)), float) / 255 > 0.06
    out, done = photo * ~wide, blur((~wide).astype(float), 3) * ~wide
    out = photo * done
    tone = beside(photo, ~wide & (y > line + 6), (10, 30, 90, 260))
    detail = photo - beside(photo, ~wide & (y > line + 6), (45, 120, 300))
    for dx in (250, -330, 420, -560, 620, -760, 830, 980, -980):
        s = round(dx * U)
        ok = np.roll(~wide, s, 1).astype(float)
        if s > 0:
            ok[:, :s] = 0
        else:
            ok[:, s:] = 0
        g = ramp((blur(ok, 8) - 0.5) / 0.4) * (1 - done)
        out, done = out + (np.roll(detail, s, 1) + tone) * g, done + g
    barley = np.where(done > 0.02, out / np.maximum(done, 0.02), photo)

    layers = []
    for r, (t, f, wt, a, b) in enumerate(ROWS):
        n = max(1, round((b - a) / (wt * 0.62)))
        for i in range(n):
            cx = a + (i + 0.5) * (b - a) / n
            (px, py), (fx, fy) = at([(cx - wt * 0.75, t - 12)])[0], at([(cx, f)])[0]
            bx0, by0, bx1, by1 = max(0, int(px)), max(0, int(py)), min(W, int(px + wt * 1.5 * U)), min(H, int(fy + 14 * U))
            if bx1 - bx0 < 30:
                continue
            yy, xx = np.mgrid[by0:by1, bx0:bx1]
            side = ramp((wt * 0.72 * U - np.abs(xx - fx)) / (wt * 0.34 * U))
            up = ramp((yy - (t - Y0) * U) / (26 * U))
            low = ramp((fy + 10 * U - yy) / (30 * U))
            field = ramp((yy - line[0, bx0:bx1][None, :] + 5) / 8)
            alpha = side * up * low * field
            piece = Image.merge("LA", (grey(barley[by0:by1, bx0:bx1] // 13 * 13), grey(alpha * 255 // 8 * 8)))
            piece = Image.composite(piece, Image.new("LA", piece.size, (0, 0)), piece.getchannel("A").point(lambda v: 255 if v > 3 else 0))
            layers.append((f"r{r + 1}t{i + 1}", piece, (bx0, by0), (fx, fy)))
    rig("barley-rows", layers)

    a = shape(TREES, 10) * (1 - ramp((y - line + 14) / 16))
    la = Image.merge("LA", (grey(photo // 5 * 5), grey(a * 255)))
    rig("barley-trees", [("trees", la, (0, 0), at([(1300, 524)])[0])])

    rng = np.random.default_rng(1888)
    n = np.zeros((300, 1000))
    for size, w in (((5, 3), 1.0), ((8, 5), 0.8), ((13, 8), 0.4)):
        p = Image.fromarray((rng.random(size) * 255).astype(np.uint8)).resize((1000, 300), Image.Resampling.BICUBIC)
        n += blur(np.asarray(p, float) / 255, 4) * w / 2.25
    v, u = np.mgrid[-1:1:300j, -1:1:1000j]
    n = np.clip((n - n.mean()) / n.std() / 1.9, -1, 1) * ramp((1 - np.abs(u)) / 0.3) * ramp((1 - np.abs(v)) / 0.25)
    wave = Image.merge("LA", (grey(np.where(n > 0, 255, 0)), grey(np.abs(n) ** 1.2 * np.where(n > 0, 40, 120))))
    write("barley-wave", wave, [500, 150])
    print("wrote the field,", len(layers), "tufts, the men, the trees and the wave")


if __name__ == "__main__":
    main()
