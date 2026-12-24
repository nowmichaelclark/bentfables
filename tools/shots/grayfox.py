"""One gray fox at dusk, from five photos of one minute (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/grayfox.py

It reads 0.jpg to 4.jpg in ~/.cache/bentfables/sources/grayfox (iNaturalist
observation 148028421, CC BY, the photos in their order there) and their masks
0-mask.png to 4-mask.png, made by BiRefNet-lite (MIT).

In photos 0, 1 and 2 the feet stand in the same place, and only the head moves.
`LIES` lays 0 and 2 over 1 by the body. These figures have the pixels of photo 1:
- `grayfox-left-0` to `-2`: the fox looks to the left.
- `grayfox-look-0` to `-3`: it looks at us. `grayfox-lids-0` to `-3`: its eyes
  shut, from the fur above them.
- `grayfox-back-0` to `-2`: it looks back along its side.
The steps are one photo, bent a little (stretch.py). In the pixels of their own
photos:
- `grayfox-over`: turned round, it looks back over its shoulder (photo 4).
- `grayfox-away`: turned round, it looks away (photo 3). The four legs are parts.
- `grayfox-wood`: the wood of `walk-wood-1` in the last light.
- `grayfox-dark-far`, `grayfox-dark-near`: the dark on the ground.
The light is made low: the bright rim of the sun is pressed down.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp  # noqa: E402
from stretch import bend  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/grayfox").expanduser()
W, H = 2048, 1536
# From a pixel of photo 1 to a pixel of photo 0 or 2 (an affine map, measured on the body)
LIES = {0: (1.0689, -0.0565, 15.2145, 0.0113, 1.0529, -123.0463), 2: (1.1194, -0.0545, -132.1305, 0.0065, 1.0241, -240.6166)}
STILL = [(840, 670), (1000, 640), (1200, 620), (1500, 760), (1700, 1180), (600, 1230), (820, 1250), (1320, 1260), (1000, 930), (760, 1000)]
HEADS = {
    "left": (0, [(454, 490), (634, 510), (554, 720), (464, 806), (530, 820), (690, 600), (520, 640)], (690, 780), [(600, 900), (720, 900)], [(0, 0, 0), (-3, 0, 2), (3, 0, -2)]),
    "look": (1, [(534, 480), (784, 516), (594, 710), (690, 720), (644, 810), (530, 740), (760, 690)], (680, 800), [(590, 900), (780, 900)], [(0, 0, 0), (-2.5, -2, 3), (2.5, 3, 2), (0, 0, 10)]),
    "back": (2, [(680, 660), (804, 644), (730, 870), (816, 960), (796, 980), (640, 780)], (600, 800), [(560, 940), (620, 1000), (870, 720)], [(0, 0, 0), (-3, 0, 0), (3, -2, 4)]),
}
LEGS = {  # of photo 3: the outline, and the joint
    "leg_front_far": ([(1115, 930), (1205, 915), (1222, 1120), (1232, 1320), (1132, 1320), (1120, 1100)], (1165, 960)),
    "leg_hind_far": ([(735, 880), (875, 870), (860, 1060), (915, 1270), (780, 1270), (742, 1080)], (805, 920)),
    "leg_front_near": ([(1005, 920), (1122, 930), (1120, 1100), (1130, 1350), (1035, 1350), (1026, 1150)], (1068, 965)),
    "leg_hind_near": ([(565, 880), (705, 890), (662, 1080), (690, 1310), (565, 1310), (568, 1080)], (640, 940)),
}


def arr(img):
    return np.asarray(img, float)


def img8(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def blur(a, r):
    return arr(img8(a * 255).filter(ImageFilter.GaussianBlur(r))) / 255


def shape(size, points, r):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def dusk(p):
    v = p / 255
    v = np.where(v > 0.46, 0.46 + (v - 0.46) * 0.72, v)
    # more difference: the dark of the back and the eyes, the light of the throat
    v = np.clip(v + 0.55 * (v - 0.36) * (1 - np.abs(v - 0.36)), 0, 1)
    return 3 + 238 * v


def clean(p, m):
    """No bright grass in the soft edge."""
    inside = (m > 0.95).astype(float)
    near = blur(inside, 4)
    fill = blur(p / 255 * inside, 4) * 255 / np.maximum(near, 0.02)
    return np.where((m < 0.95) & (near > 0.03), np.minimum(p, fill), p)


def rig(name, layers):
    """layers: (part, picture, alpha, joint), from the back to the front."""
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, picture, alpha, joint) in enumerate(layers):
        la = Image.merge("LA", (img8(np.round(picture / 2) * 2), img8(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
        la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
        box = seen.getbbox()
        la.crop(box).save(d / f"parts/{part}.png", optimize=True)
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": list(joint), "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def read(i):
    p = Image.open(SRC / f"{i}.jpg").convert("L")
    m = Image.open(SRC / f"{i}-mask.png").convert("L")
    if i in LIES:
        p, m = (q.transform((W, H), Image.Transform.AFFINE, LIES[i], Image.Resampling.BICUBIC, fillcolor=0) for q in (p, m))
    p, m = arr(p), arr(m) / 255
    return dusk(clean(p, m)), m


def main():
    fix = [(0, 0), (W, 0), (0, H), (W, H), (W / 2, 0), (W / 2, H), (0, H / 2), (W, H / 2)]
    for name, (i, head, about, neck, moves) in HEADS.items():
        p, m = read(i)
        frm = np.array(STILL + neck + fix + head, float)
        if name == "look":  # the light that the photo has in the eyes, raised
            raw = arr(Image.open(SRC / "1.jpg").convert("L")) / 255
            for x, y in ((594, 710), (690, 720)):
                page = Image.new("L", (W, H), 0)
                ImageDraw.Draw(page).ellipse((x - 22, y - 14, x + 22, y + 14), fill=255)
                o = arr(page.filter(ImageFilter.GaussianBlur(5))) / 255
                low, high = np.percentile(raw[o > 0.6], (35, 99.5))
                p = p * (1 - o) + o * np.where(raw > low, 3 + 215 * np.clip((raw - low) / (high - low), 0, 1) ** 1.6, 3)
        if name == "look":
            up = np.roll(p, 30, axis=0) * 0.92
            lid = np.zeros_like(p)
            for x, y in ((594, 709), (690, 718)):
                page = Image.new("L", (W, H), 0)
                ImageDraw.Draw(page).ellipse((x - 27, y - 17, x + 27, y + 17), fill=255)
                lid = np.maximum(lid, arr(page.filter(ImageFilter.GaussianBlur(4))) / 255)
        for k, (deg, dx, dy) in enumerate(moves):
            t = np.radians(deg)
            q = np.array(head, float) - about
            q = np.stack([q[:, 0] * np.cos(t) - q[:, 1] * np.sin(t), q[:, 0] * np.sin(t) + q[:, 1] * np.cos(t)], 1) + about + (dx, dy)
            to = np.vstack([np.array(STILL + neck + fix, float), q])
            same = k == 0
            rig(f"grayfox-{name}-{k}", [("body", p if same else bend(p, to, frm), m if same else bend(m, to, frm), (960, 1270))])
            if name == "look":
                rig(f"grayfox-lids-{k}", [("body", up if same else bend(up, to, frm), lid if same else bend(lid, to, frm), (960, 1270))])
    p, m = read(4)
    rig("grayfox-over", [("body", p, m, (1040, 1330))])
    p, m = read(3)
    size = (p.shape[1], p.shape[0])
    rows = np.arange(size[1])[:, None]
    rest, layers = m.copy(), []
    for part, (points, joint) in LEGS.items():
        leg = shape(size, points, 3)
        layers.append((part, p, m * leg * ramp((rows - joint[1] + 60) / 60), joint))
        wide = shape(size, [(joint[0] + (x - joint[0]) * 1.35, y) for x, y in points], 5)
        rest = rest * (1 - wide * ramp((rows - joint[1] - 40) / 60))
    body = ("body", p, rest, (880, 1290))
    rig("grayfox-away", layers[:2] + [body] + layers[2:])
    # ---- the wood in the last light: the sky is pale, and mist stands between the trunks
    wood = arr(Image.open(ROOT / "assets/walk-wood-1/parts/wood.png").convert("L")) / 255
    h, w = wood.shape
    y = np.arange(h)[:, None] / h
    sky = np.clip((blur(wood, 2) - 0.36) / 0.26, 0, 1) * ramp((0.50 - y) / 0.25)
    mist = 0.62 * np.exp(-(((y - 0.40) / 0.20) ** 2)) + 0.30 * ramp((0.40 - y) / 0.4)
    v = np.clip((wood - 0.05) * 1.02, 0, 1)
    v = v * (1 - mist) + 0.64 * mist
    v = v * (1 - sky) + 0.93 * sky
    v = v * (1 - 0.45 * ramp((y - 0.55) / 0.3))
    rig("grayfox-wood", [("body", v * 255, np.ones_like(v), (960, 600))])
    # ---- the dark that lies on the ground, on a page of 2880 x 2160 made a quarter as big
    yy = np.arange(540)[:, None] * 4.0
    xx = np.arange(720)[None, :] * 4.0
    side = 0.25 * np.abs((xx - 1300) / 1440) ** 2
    black = np.zeros((540, 720))
    rig("grayfox-dark-far", [("body", black + 6, np.clip(ramp((yy - 1290) / 260) * (0.34 + side), 0, 1), (360, 270))])
    rig("grayfox-dark-near", [("body", black + 6, np.clip(ramp((yy - 1690) / 230) * (0.64 + side), 0, 1), (360, 270))])


if __name__ == "__main__":
    main()
