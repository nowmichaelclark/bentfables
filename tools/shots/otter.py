"""One river otter in black water at first light, for quiet-otter-looks (B-057).

    ~/.cache/bentfables/venv/bin/python tools/shots/otter.py

It reads 0.jpg, 4.jpg and 5.jpg in ~/.cache/bentfables/sources/otter
(iNaturalist observation 325746284, CC BY, the photos counted from 0) and
4-mask.png, the head in photo 4 by BiRefNet-lite (MIT). The otter comes from
photo 4 alone. All figures are on the stage, with the pin of [0, 0]:

- `otter-water`: the water of photo 4 without the otter: water from beside it,
  mirrored, lies in its place.
- `otter-bands`: the same water in level bands, one part for each, with soft
  edges, so that a wave can go through them.
- `otter-head-0` to `-2`: the head. The nose moves a little (stretch.py).
  `otter-lids`: fur from above the eyes, to shut them.
- `otter-mirror`: the picture of the head in the water.
- `otter-lines`: the bright ripples beside the head in photo 4.
- `otter-rings`: the ripples round an otter in photo 5, without it.
- `otter-light`: the bands of light in the near water of photo 0, in six parts.
Nothing is drawn.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, ramp  # noqa: E402
from stretch import bend  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/otter").expanduser()
W, H = 2880, 2160
K, LEFT, TOP = 1.9, 330, 228  # stage pixels for one pixel of a photo, and its corner
BANDS = 22


def arr(img):
    return np.asarray(img, float)


def img8(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def blur(a, r):
    return arr(img8(a * 255).filter(ImageFilter.GaussianBlur(r))) / 255


def lay(img, left=LEFT, top=TOP, k=K):
    return arr(img.resize((W, H), Image.Resampling.BICUBIC, box=(left, top, left + W / k, top + H / k)))


def at(points):
    return [((x - LEFT) * K, (y - TOP) * K) for x, y in points]


def shape(points, r):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(at(points), fill=255)
    return arr(page.filter(ImageFilter.GaussianBlur(r))) / 255


def light(p):
    """The first light: the dark stays black, the rest is lifted."""
    v = np.clip(p / 255 - 0.045, 0, 1)
    return 3 + 247 * np.clip(1.42 * v**0.97, 0, 1)


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, picture, alpha) in enumerate(layers):
        la = Image.merge("LA", (img8(np.round(picture / 2) * 2), img8(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
        la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
        box = seen.getbbox()
        la.crop(box).save(d / f"parts/{part}.png", optimize=True)
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [-box[0], -box[1]], "at": [0, 0], "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def beside(p, hole, left, right):
    """The water from the left and the right of the hole, mirrored, and mixed in the middle."""
    x = np.arange(W)

    def fold(d, room):
        d = np.abs(d) % (2 * room)
        return np.where(d < room, d, 2 * room - d)

    a = p[:, np.clip(left - 1 - fold(left - x, left - 2), 0, W - 1).astype(int)]
    b = p[:, np.clip(right + 1 + fold(x - right, W - right - 3), 0, W - 1).astype(int)]
    t = ramp((x - left) / (right - left) * 4 - 3)[None, :]
    return p * (1 - hole) + (a * (1 - t) + b * t) * hole


def main():
    four = light(lay(Image.open(SRC / "4.jpg").convert("L")))
    y = np.arange(H)[:, None]
    x = np.arange(W)[None, :]
    # ---- the water
    hole = shape([(625, 520), (1200, 520), (1300, 480), (1540, 500), (1560, 700), (1500, 800), (1010, 850), (640, 850)], 22)
    left, right = round((610 - LEFT) * K), round((1570 - LEFT) * K)
    water = beside(four, hole, left, right)
    rig("otter-water", [("body", water, np.ones((H, W)))])
    edges = np.linspace(0, 1, BANDS + 1) ** 1.35 * (H - 560) + 560
    layers = []
    for i in range(BANDS):
        a, b = edges[i], edges[i + 1]
        soft = (b - a) * 0.8
        layers.append((f"b{i}", water, ramp((y - a + soft) / soft) * ramp((b + soft - y) / soft) * np.ones((1, W))))
    rig("otter-bands", layers)
    # ---- the otter
    mask = lay(Image.open(SRC / "4-mask.png")) / 255 * (x < (1010 - LEFT) * K)
    inner = (mask > 0.95).astype(float)
    near = blur(inner, 4)
    head = np.where((mask < 0.95) & (near > 0.03), blur(four / 255 * inner, 4) * 255 / np.maximum(near, 0.02), four)
    # the light that the photo has in the eyes, raised
    for ex, ey in at([(715, 667), (877, 668)]):
        o = np.exp(-(((x - ex) / 26) ** 2 + ((y - ey) / 24) ** 2) ** 2)
        head = head * (1 - o) + o * np.clip((head - 24) * 1.75, 3, 250)
    still = at([(560, 460), (1010, 460), (560, 860), (1010, 860), (715, 667), (877, 668), (680, 640), (930, 640), (790, 625), (700, 726), (900, 726)]) + [(0, 0), (W, 0), (0, H), (W, H)]
    nose = at([(752, 698), (788, 676), (826, 698), (788, 712)])
    frm = np.array(still + nose, float)
    for i, (dx, dy, wide) in enumerate(((0, 0, 1), (0, -4, 1.05), (2, -2, 0.96))):
        cx = (788 - LEFT) * K
        to = np.array(still + [(cx + (px - cx) * wide + dx, py + dy) for px, py in nose], float)
        rig(f"otter-head-{i}", [("body", head if i == 0 else bend(head, to, frm), mask if i == 0 else bend(mask, to, frm))])
    lids = np.zeros((H, W))
    for ex, ey in at([(715, 667), (877, 668)]):
        page = Image.new("L", (W, H), 0)
        ImageDraw.Draw(page).ellipse((ex - 27, ey - 25, ex + 27, ey + 25), fill=255)
        lids = np.maximum(lids, arr(page.filter(ImageFilter.GaussianBlur(3))) / 255)
    rig("otter-lids", [("body", np.roll(head, 50, axis=0) * 0.85, lids)])
    mirror = shape([(662, 738), (950, 734), (960, 790), (940, 842), (675, 844), (660, 790)], 9)
    rig("otter-mirror", [("body", four, mirror * np.clip((four - water) / 26 + 0.2, 0, 1))])
    # ---- ripples: only the light of them
    zone = shape([(500, 706), (950, 714), (1010, 722), (1300, 716), (1500, 694), (1900, 680), (1900, 775), (1000, 800), (500, 790)], 9)
    rig("otter-lines", [("body", np.maximum(four, 40), zone * np.clip((four - 62) / 70, 0, 1) * (1 - np.clip(blur(mask, 3) * 2, 0, 1)))])
    five = light(lay(Image.open(SRC / "5.jpg").convert("L"), 180, 100))
    a, b = round((790 - 180) * K), round((1090 - 180) * K)
    hole = np.zeros((H, W))
    hole[:, a:b] = 1
    five = beside(five, blur(hole, 10) * (y < 2160), a, b)
    low = np.stack([arr(img8(five).filter(ImageFilter.BoxBlur(26)))])[0]
    c = np.array([(940 - 180) * K, (815 - 100) * K])
    far = np.hypot((x - c[0]) / 1420, (y - c[1]) / 215)
    rig("otter-rings", [("body", np.full((H, W), 214.0), np.clip((five - low - 4) / 45, 0, 1) * ramp((1 - far) / 0.45))])
    print("rings: middle", c)
    zero = light(lay(Image.open(SRC / "0.jpg").convert("L"), 330, 228))
    # toward the back the bands get thinner and closer together, and their far edge is not a line
    u = np.clip((np.arange(H) - 1020) / 1140, 0, 1)
    deep = 1560 * u**0.72 % 1658
    rows = np.clip(1330 + np.where(deep < 829, 829 - deep, deep - 829), 0, H - 1).astype(int)
    a = np.clip((zero[rows] - 96) / 100, 0, 1)
    q = np.random.RandomState(4)
    edge = arr(Image.fromarray((q.rand(24, 7) * 255).astype(np.uint8)).resize((W, H), Image.Resampling.BICUBIC)) / 255
    a = a * ramp((u[:, None] - 0.34 * edge) / 0.40) * (0.5 + 0.5 * edge)
    parts = []
    for i in range(6):
        t0, t1 = 1020 + 190 * i, 1020 + 190 * (i + 1)
        parts.append((f"l{i}", np.full((H, W), 205.0), a * ramp((y - t0 + 40) / 80) * ramp((t1 + 40 - y) / 80)))
    rig("otter-light", parts)


if __name__ == "__main__":
    main()
