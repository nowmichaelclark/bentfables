"""One fawn behind a milkweed, from three photos of one place (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/fawn.py

It reads g0.png to g2.png and mask-0.png to mask-2.png in
~/.cache/bentfables/sources/fawn (iNaturalist observation 374425490, CC BY; the
masks come from `bent cut mask`). The camera moved a little between the photos.
The milkweed flower in front fits in all three (FIT), so it holds them
together. All figures have the pin of [0, 0] of the place:

- `fawn-grass`: the soft grass behind her. Where she hides it in one photo,
  another photo shows it. Behind her body it is grass from higher up.
- `fawn-body`: the back with its spots.
- `fawn-head-look`, `fawn-head-back`, `fawn-head-side`: head and neck. She
  looks at us, back over her shoulder, and to the left. Show one at a time.
  `-look` and `-back` have the ears as parts.
- `fawn-lids`: both eyes shut, over `fawn-head-look`.
- `fawn-milkweed`: the flower and its leaves, in front of all.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/fawn").expanduser()
W, H = 2880, 2160
FIT = {0: (0.96, 399, -72), 1: (1.0, 0, 0), 2: (1.14, -1014, -46)}  # size, right, down: into photo 1
LEFT, K = 250, 2160 / 1592
T = 2048 / 750  # some outlines are in a view of the photo, 750 wide
# The milkweed, in half pixels from (560, 1040) of photo 1.
WEED = [(172, 92), (250, 95), (330, 140), (355, 180), (330, 260), (345, 320), (385, 390), (440, 410), (470, 350), (510, 295), (570, 245),
        (620, 235), (740, 245), (820, 280), (845, 245), (895, 222), (925, 290), (945, 370), (930, 430), (960, 455), (1020, 432), (1090, 478),
        (1113, 495), (1115, 330), (1150, 308), (1180, 340), (1182, 430), (1290, 362), (1325, 440), (1335, 530), (1392, 545), (1445, 610), (1400, 690),
        (1330, 712), (1262, 780), (1210, 805), (1270, 850), (1315, 910), (1352, 1120), (740, 1120), (640, 1068), (560, 1060), (505, 1020), (465, 920),
        (410, 760), (395, 640), (350, 540), (315, 440), (270, 330), (200, 220)]
NECK = {0: [(152, 440), (322, 440), (330, 640), (120, 640)], 1: [(170, 400), (300, 380), (380, 400), (300, 590), (200, 590)],
        2: [(512, 360), (684, 330), (682, 470), (505, 470)]}
# In photo 0 her chin lies over her back: this is the back.
BACK = [(322, 470), (345, 467), (368, 479), (392, 485), (425, 481), (452, 464), (471, 452), (473, 402), (482, 394), (760, 375), (760, 640), (322, 640)]
GAP = [(400, 760), (500, 900), (640, 1068), (820, 1000), (860, 1120), (440, 1120)]
EARS = {1: {"ear_left": ([(8, 12), (100, 60), (214, 146), (178, 190), (156, 206), (98, 168), (36, 90)], (176, 182)),
            "ear_right": ([(314, 150), (358, 90), (448, 34), (502, 30), (502, 92), (446, 172), (382, 202), (356, 192)], (350, 178))},
        0: {"ear_left": ([(0, 48), (62, 88), (202, 190), (176, 216), (130, 246), (68, 202), (36, 120)], (166, 216)),
            "ear_right": ([(262, 190), (298, 80), (343, 26), (380, 34), (377, 150), (338, 216), (300, 202)], (304, 202))}}
EYES = [(491, 741, 50, 44), (893, 741, 50, 44)]


def to_stage(points, i=1):
    s, x, y = FIT[i]
    return [((px * s + x + LEFT) * K, (py * s + y) * K) for px, py in points]


def half(points):
    return [(560 + x / 2, 1040 + y / 2) for x, y in points]


def view(points):
    return [(x * T, y * T) for x, y in points]


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def load(name, i):
    s, x, y = FIT[i]
    img = Image.open(SRC / name).convert("L")
    m = (1 / (K * s), 0, -(LEFT + x) / s, 0, 1 / (K * s), -y / s)
    see = Image.new("L", img.size, 255).transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BILINEAR)
    return np.asarray(img.transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BICUBIC), float), np.asarray(see) > 250


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def wider(a, n):
    img = grey(a * 255).resize((W // 4, H // 4))
    return np.asarray(img.filter(ImageFilter.MaxFilter(n // 4 * 2 + 1)).resize((W, H)), float) / 255


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, picture, alpha, joint) in enumerate(layers):
        la = Image.merge("LA", (grey(picture // 3 * 3), grey(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
        la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
        box = seen.getbbox()
        la.crop(box).save(d / f"parts/{part}.png", optimize=True)
        joint = [round(v) for v in joint]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def main():
    pic, see, mask = {}, {}, {}
    for i in FIT:
        pic[i], see[i] = load(f"g{i}.png", i)
        mask[i] = load(f"mask-{i}.png", i)[0].clip(0, 255) / 255
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    weed = shape(to_stage(half(WEED)), 5)

    # The grass. Photo 1 first, then 0, then 2, each only where it shows grass.
    out, done = np.zeros((H, W)), np.zeros((H, W))

    def add(picture, good, soft):
        nonlocal out, done
        good = ramp((blur(good.astype(float), soft) - 0.5) / 0.42)  # 0 at the edge of what is good
        w = good * (1 - done)
        out, done = out + w * picture, done + w

    for i in (1, 0, 2):
        inside = np.pad(see[i][1:-1, 1:-1], 1)
        add(pic[i], inside & (wider(np.maximum(mask[i], weed), 44) < 0.03), 34)
    know = done > 0.985
    tone = beside(np.where(know, out, 0), know, (40, 120, 300, 700, 1200))
    first = np.where(know, out, tone)
    detail = first - blur(first, 90)
    # Then pieces of that same grass from other places, in the tone of their new place.
    for dy, dx in ((0, -560), (0, 640), (560, 0), (760, 260), (-420, 300), (620, -700), (300, 1150), (-500, -600), (900, 700), (420, -1300)):
        ok = np.roll(know, (dy, dx), (0, 1))
        if dy:
            ok[(slice(0, dy) if dy > 0 else slice(dy, None))] = False
        if dx:
            ok[:, (slice(0, dx) if dx > 0 else slice(dx, None))] = False
        add(np.roll(detail, (dy, dx), (0, 1)) + blur(tone, 30), ok, 26)
    grass = out + tone * (1 - done)
    write("fawn-grass", grey(blur(grass, 2) // 3 * 3), [0, 0])

    right = ramp((x - (1115 + LEFT) * K) / 30) * (y > 820 * K)
    rig("fawn-body", [("body", pic[1], mask[1] * right, [0, 0])])

    # Her own short hair, from the neck, to go on where the milkweed hid it.
    (hx, hy), = to_stage([(600, 1230)])
    bit = (pic[1] - blur(pic[1], 9))[round(hy):round(hy) + 330, round(hx):round(hx) + 110]
    bit = np.block([[bit, bit[:, ::-1]], [bit[::-1], bit[::-1, ::-1]]])
    hair = np.tile(bit, (H // bit.shape[0] + 1, W // bit.shape[1] + 1))[:H, :W]

    names, joint = {1: "look", 0: "back", 2: "side"}, to_stage([(700, 1500)])[0]
    for i, name in names.items():
        # Behind the milkweed the neck goes on, in the soft tone of the fur beside it.
        own = weed if i == 1 else shape(to_stage(half(WEED)), 9)
        front = blur(wider(own, 8 if i == 1 else 16), 3)
        sure = (mask[i] > 0.95) & (front < 0.05) & (y > 1000 * K)
        fur = beside(pic[i], sure, (14, 40, 120, 300)) + hair
        neck = shape(to_stage(view(NECK[i]), i), 6)
        under = np.minimum(front, neck)
        back = shape(to_stage(view(BACK), 0), 2) if i == 0 else right
        alpha = mask[i] * (1 - (front if i != 1 else own)) * (1 - back)
        picture = pic[i] * (1 - under) + fur * under
        alpha = np.maximum(alpha, under)
        if i == 1:
            gap = shape(to_stage(half(GAP)), 4) * (1 - own)
            picture, alpha = picture * (1 - gap) + pic[1] * gap, np.maximum(alpha, gap)
        if i == 2:  # photo 2 ends higher than photo 1: the neck of photo 1 goes on below
            low = ramp((y - 1235 * K) / 200)
            first_neck = mask[1] * (1 - right) * (x < 1000 * K)
            picture = picture * (1 - low) + pic[1] * low
            alpha = alpha * (1 - low) + np.maximum(first_neck, np.minimum(front, shape(to_stage(view(NECK[1])), 6))) * low
        ears = EARS.get(i, {})
        layers, all_ears = [], np.zeros((H, W))
        for part, (points, base) in ears.items():
            e = shape(to_stage(view(points), i), 4)
            layers.append((part, picture, alpha * e, to_stage(view([base]), i)[0]))
            all_ears = np.maximum(all_ears, e)
        rig(f"fawn-head-{name}", layers + [("head", picture, alpha * (1 - all_ears), joint)])

    lids, cover = np.zeros((H, W)), np.zeros((H, W))
    for ex, ey, rx, ry in EYES:
        (cx, cy), = to_stage([(ex, ey)])
        rx, ry = rx * K, ry * K
        r = np.hypot((x - cx) / rx, (y - cy) / ry)
        a = ramp((1.1 - r) / 0.2)
        fur = np.roll(pic[1], (round(cy - 560 * K), round(cx - (692 + LEFT) * K)), (0, 1))
        curve = cy + ry * 0.5 * (1 - ((x - cx) / rx) ** 2)
        lash = np.exp(-(((y - curve) / 5) ** 2)) * (np.abs(x - cx) < rx)
        lids += fur * (1 - 0.8 * lash) * (a > 0)
        cover = np.maximum(cover, a)
    rig("fawn-lids", [("lids", lids, cover, joint)])
    rig("fawn-milkweed", [("flower", pic[1], weed, to_stage([(960, 1592)])[0])])
    print("wrote fawn-grass, fawn-body, three heads, fawn-lids, fawn-milkweed")


if __name__ == "__main__":
    main()
