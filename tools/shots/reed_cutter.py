"""Tall reeds in the wind behind a reed-cutter, for scenes/quiet-reed-cutter (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/reed_cutter.py

It reads two files in ~/.cache/bentfables/sources/walk: `reedcutter.jpg` ("A
Reed-Cutter at Work", Peter Henry Emerson, 1886, Art Institute of Chicago
145584, public domain, 2261 x 3000 px) and `reedcutter-mask.png` (the person, by
`bent cut mask`). All parts lie in one tall sheet, 2880 px wide, with the pin of
[0, 0] of the sheet. A scene shows the upper or the lower part of it. It writes:

- `reedcut-place`: the photo. Where the reeds move, it is only their soft tone,
  and at the top only the sky.
- `reedcut-tops`, `reedcut-stems`: the reeds in tufts, one part for each. The stems
  have the joint at the water, the tops have it half way up, so a reed can bend.
  Behind the person they hold reeds from beside them.
- `reedcut-water`: the water in level bands.
- `reedcut-front`: the person, the cut bundles, and the straws that stand in the water. They do not move.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
# Outlines are in a view of the photo, 1131 wide. The sheet begins at X0, Y0 of it.
X0, Y0, WIDE, TALL = 42, 42, 1034, 1418
W = 2880
U = W / WIDE
H = round(TALL * U)
SKY = [(0, 60), (60, 62), (150, 68), (290, 62), (380, 84), (430, 130), (520, 130), (560, 104), (620, 100), (680, 118), (760, 105), (800, 70), (830, 100), (900, 130), (1000, 82), (1131, 82)]
FOOT = [(0, 960), (330, 960), (560, 930), (620, 880), (800, 880), (1131, 930)]
BUNDLES = [(20, 690), (52, 722), (84, 780), (118, 850), (150, 905), (158, 945), (225, 960), (262, 990), (300, 1020), (330, 1090), (372, 1150), (390, 1240), (340, 1318), (300, 1336), (130, 1350), (20, 1350)]
SHORE = [(20, 1010), (290, 1010), (420, 1006), (524, 1012), (600, 992), (618, 900), (680, 878), (820, 880), (880, 912), (940, 930), (1000, 950), (1131, 960)]
TOP_JOINT, STEP, WIDTH, PAD = 640, 66, 94, 150


def at(points):
    return [((x - X0) * U, (y - Y0) * U) for x, y in points]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(at(points), fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def level(points):
    return np.interp(np.arange(W) / U + X0, *zip(*points))[None, :]


def sheet(picture, alpha):
    la = Image.merge("LA", (grey(picture), grey(alpha * 255 // 5 * 5)))
    return Image.composite(la, Image.new("LA", la.size, (0, 0)), la.getchannel("A").point(lambda v: 255 if v > 4 else 0))


def longer(a, far=420, blend=60):
    """The sheet with PAD more at each side: the same picture from `far` farther in, never a mirror."""
    a = np.broadcast_to(a, (H, W)).astype(float)
    wide = np.pad(a, ((0, 0), (PAD, PAD)), "edge")
    n = PAD + blend
    g = ramp((np.arange(n) - PAD) / blend)[None, :]
    wide[:, :n] = wide[:, :n] * g + a[:, far : far + n] * (1 - g)
    wide[:, -n:] = wide[:, -n:] * g[:, ::-1] + a[:, W - far - n : W - far] * (1 - g[:, ::-1])
    return wide


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, la, corner, joint) in enumerate(layers):
        box = la.getchannel("A").getbbox()
        la.crop(box).save(d / f"parts/{part}.png", optimize=True)
        pin = [round(joint[0] - corner[0] - box[0]), round(joint[1] - corner[1] - box[1])]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": pin, "at": [round(v) for v in joint], "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def main():
    img = Image.open(SRC / "reedcutter.jpg").convert("L")
    k = img.width / 1131
    box = (X0 * k, Y0 * k, (X0 + WIDE) * k, (Y0 + TALL) * k)

    def stage(a):
        return np.asarray(a.resize((W, H), Image.Resampling.LANCZOS, box=box), float)

    raw, who = stage(img), stage(Image.open(SRC / "reedcutter-mask.png").convert("L")).clip(0, 255) / 255
    lo, hi = np.percentile(raw, (0.3, 99.7))
    photo = np.clip((raw - lo) / (hi - lo), 0, 1.03) ** 0.94 * 218 + 10
    calm = np.asarray(grey(photo).filter(ImageFilter.MedianFilter(13)), float)
    speck = blur((np.abs(photo - calm) > 34).astype(float), 3) * 6 * (np.arange(H)[:, None] < 330)
    photo = photo + (calm - photo) * np.clip(speck, 0, 1)  # small black specks of the print, in the sky
    y = np.arange(H)[:, None] / U + Y0
    x = np.arange(W)[None, :] / U + X0
    who = who * ramp((1152 - y) / 8)  # below that it is the picture in the water

    # The sky, and what is darker than the sky at the tops of the reeds.
    line = level(SKY)
    sky = beside(photo, (y < line - 4), (30, 90, 260))
    near = ramp((y - 215) / 45)  # from here down the reeds are closed
    dark = np.clip((sky - blur(photo, 2.5) + 3) / 75, 0, 1) * ramp((y - line + 34) / 24)
    cover = np.maximum(dark, near)
    ink = np.where(near > 0.99, photo, np.clip(sky - (sky - photo) / np.maximum(cover, 0.1), 30, 250))

    # Reeds behind the person, from the same height farther left or right.
    wide = np.asarray(grey(who * 255).filter(ImageFilter.MaxFilter(21)), float) > 12
    ok = ~wide
    done = blur(ok.astype(float), 3) * ok
    out = ink * done
    tone = beside(photo, ok, (12, 40, 120, 300))
    detail = photo - beside(photo, ok, (45, 120, 300))
    for dx in (170, -190, 260, -280, 350, -370, 440, 530, -480):
        s = round(dx * U)
        free = np.roll(ok, s, 1).astype(float)
        if s > 0:
            free[:, :s] = 0
        else:
            free[:, s:] = 0
        g = ramp((blur(free, 8) - 0.5) / 0.4) * (1 - done)
        out, done = out + (np.roll(detail, s, 1) + tone) * g, done + g
    reeds = blur(np.where(done > 0.02, out / np.maximum(done, 0.02), ink), 1.1)  # less grain, smaller files

    # The place: sky, then the soft tone of the reeds, then the photo at the water.
    soft = np.asarray(grey(tone).resize((W // 16, H // 16)).filter(ImageFilter.GaussianBlur(3)).resize((W, H)), float)
    low = ramp((y - 770) / 80)
    place = (sky * (1 - near) + soft * near) * (1 - low) + photo * low

    hidden = shape(SHORE + [(1131, 1500), (20, 1500)], 5) > 0.97
    hidden = np.asarray(grey(np.maximum(hidden, who > 0.97) * 255.0).filter(ImageFilter.MinFilter(25)), float) > 0
    place = np.where(hidden, blur(place, 20) // 12 * 12, place)  # other parts lie over it
    write("reedcut-place", grey(np.where(low > 0, place // 6 * 6, place // 2 * 2)), [0, 0])

    foot = level(FOOT)
    # At the sides the reeds go on for a little, so that no gap opens when they lean.
    reeds, over, closed = (longer(a) for a in (reeds, cover, near))
    x = np.arange(-PAD, W + PAD)[None, :] / U + X0
    tops, stems = [], []
    for row, layers, t, b, fade in ((0, tops, 42, 610, 120), (1, stems, 440, 862, 150)):
        for i in range(-1, 18):
            cx = 40 + (i + 0.35 * row) * STEP
            fy = TOP_JOINT if row == 0 else float(foot[0, min(W - 1, max(0, int((cx - X0) * U)))])
            (px, py), (qx, qy) = at([(cx - WIDTH * 0.75, t), (cx + WIDTH * 0.75, b)])
            bx0, by0, bx1, by1 = max(0, int(px) + PAD), max(0, int(py)), min(W + 2 * PAD, int(qx) + PAD), min(H, int(qy))
            if bx1 - bx0 < 40:
                continue
            here = (slice(by0, by1), slice(bx0, bx1))
            xx, yy = x[:, bx0:bx1], y[by0:by1]
            # Closed reeds lie over each other. Single plumes must not, or they grow darker there.
            a = ramp((WIDTH * 0.74 - np.abs(xx - cx)) / (WIDTH * 0.36)) * closed[here]
            a = a + ramp((STEP / 2 + 13 - np.abs(xx - cx)) / 26) * (1 - closed[here])
            a = a * (ramp((b - yy) / fade) if row == 0 else ramp((yy - t) / fade) * ramp((b - yy) / 90))
            layers.append((f"t{i + 2}", sheet(reeds[here] // 16 * 16 + 4, a * over[here]), (bx0 - PAD, by0), at([(cx, fy)])[0]))
    rig("reedcut-tops", tops)
    rig("reedcut-stems", stems)

    # The water in level bands. Straws and stubs stay in front of it.
    wet = shape(SHORE + [(1131, 1500), (20, 1500)], 5)
    front = np.maximum(who, shape(BUNDLES, 2))
    fine = photo - blur(photo, 14)
    straws = ramp((fine - 13) / 16)
    straws = np.asarray(grey(straws * 255).filter(ImageFilter.MaxFilter(3)), float) / 255 * wet
    hide = np.asarray(grey(np.maximum(front, straws) * 255).filter(ImageFilter.MaxFilter(7)), float) / 255
    under = beside(photo, hide < 0.03, (6, 16, 50, 160))
    water = photo * (1 - hide) + under * hide
    water = blur(water, 1.1)
    water = 10 + 1.35 * (water - 10) * (1 - 0.18 * ramp((water - 60) / 80))  # a little more light, for small screens
    water, wet = longer(water), longer(wet)
    bands, a, n = [], 872.0, 0
    while a < 1465:
        high = 9 + (a - 872) * 0.034
        t, b = a - high * 0.5, a + high * 1.5
        by0, by1 = max(0, int((t - Y0) * U)), min(H, int((b - Y0) * U))
        if by1 - by0 > 8:
            yy = y[by0:by1]
            alpha = ramp((yy - t) / (high * 0.6)) * ramp((b + 1 - yy) / 2) * wet[by0:by1]
            if alpha.max() > 0.1:
                n += 1
                bands.append((f"b{n}", sheet(water[by0:by1] // 8 * 8, alpha), (-PAD, by0), (W / 2, (a - Y0) * U)))
        a += high
    rig("reedcut-water", bands)

    alone = np.clip(np.maximum(front, straws * 0.95), 0, 1)
    write("reedcut-front", sheet(photo // 10 * 10, alone), [0, 0])
    print("wrote", len(tops), "tops,", len(stems), "stems,", n, "bands")


if __name__ == "__main__":
    main()
