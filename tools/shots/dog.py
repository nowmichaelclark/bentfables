"""A dog on a balcony with its chin on the ledge, for scenes/quiet-dog (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/dog.py

It reads 0.jpg, 1.jpg and 2.jpg in ~/.cache/bentfables/sources/dog (iNaturalist
observation 328295406, CC BY) and N-mask.png by `bent cut mask`. It writes,
with the pin of [0, 0] of the stage:

- `dog-far`: photo 1, the whole wall with the small dog. `dog-far-ear`: its ear.
- `dog-near`: photo 2 without the dog. Behind it stands what photo 0 shows there.
- `dog-near-wall`: the corner of the wall, in front of the dog.
- `dog-us` (photo 2, it looks at us) and `dog-street` (photo 0, it looks to the
  left). The ears and the long hair are parts, for the wind.
- `dog-lids-half`, `dog-lids-shut`: lids of its own fur, for `dog-us`.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/dog").expanduser()
W, H, K = 2880, 2160, 2880 / 2048
# Where photo 0 lies on photo 2, measured on the wall and the ledge (0.93 alike).
ON = (0.99729, -0.04453, -67.29, 0.04453, 0.99729, 153.05)
# In pixels of the photos (2048 wide): outline and joint of each part that the wind moves.
US = {"ear_right": ([(1235, 560), (1225, 470), (1330, 430), (1480, 400), (1640, 400), (1640, 900), (1560, 960), (1440, 900), (1370, 760), (1290, 660)], (1330, 720)),
      "ear_left": ([(540, 700), (640, 610), (740, 640), (800, 690), (770, 800), (740, 900), (690, 1000), (520, 1060)], (790, 800))}
STREET = {"ear": ([(1070, 640), (1105, 500), (1420, 520), (1440, 760), (1390, 1010), (1290, 1000), (1190, 1010), (1080, 960), (1040, 850)], (1165, 790))}
WALL = [(1642, -10), (1606, 470), (1597, 900), (1592, 1006), (2070, 1000), (2070, -10)]
FAR_EAR = ([(1070, 700), (1075, 670), (1180, 665), (1185, 830), (1110, 825), (1080, 770)], (1092, 800))
EYES = [(874, 773, 40, 27), (1215, 778, 40, 27)]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def load(n, mask=False):
    img = Image.open(SRC / (f"{n}-mask.png" if mask else f"{n}.jpg")).convert("L")
    if n == 0:
        img = img.transform((2048, 1536), Image.Transform.AFFINE, ON, Image.Resampling.BICUBIC)
    return np.asarray(img.resize((W, H), Image.Resampling.LANCZOS), float)


def shape(points, soft):
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon([(x * K, y * K) for x, y in points], fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def wider(m, n):
    small = grey(m * 255).resize((W // 4, H // 4)).filter(ImageFilter.MaxFilter(n // 4 * 2 + 1))
    return np.asarray(small.resize((W, H)), float) / 255


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, pic, alpha, joint) in enumerate(layers):
        la = Image.merge("LA", (grey(pic // 3 * 3), grey(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 3 else 0)
        box = seen.getbbox()
        Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box).save(d / f"parts/{part}.png", optimize=True)
        joint = [round(v) for v in joint]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def main():
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    raw, mask = {n: load(n) for n in (0, 1, 2)}, {n: np.clip(load(n, True), 0, 255) / 255 for n in (0, 1, 2)}
    lo, hi = np.percentile(raw[2], (0.3, 99.7))
    pic = {n: np.clip((raw[n] - lo) / (hi - lo), 0, 1.03) ** 1.12 * 224 + 9 for n in (0, 2)}
    lo, hi = np.percentile(raw[1], (0.3, 99.5))
    pic[1] = np.clip((raw[1] - lo) / (hi - lo), 0, 1.03) ** 1.1 * 226 + 8

    # Far: the wall. The ear is its own figure, and behind it goes the dark of the balcony.
    s = shape(FAR_EAR[0], 3) * mask[1]
    dark = beside(pic[1], (wider(mask[1], 12) < 0.05) & (x < 1186 * K) & (y < 830 * K), (10, 30, 90))
    far = np.hypot(x - FAR_EAR[1][0] * K, y - FAR_EAR[1][1] * K)
    gone = wider(s, 8) * ramp((far - 40) / 40)
    write("dog-far", grey((pic[1] * (1 - gone) + dark * gone) // 4 * 4), [0, 0])
    rig("dog-far-ear", [("ear", pic[1], s, (FAR_EAR[1][0] * K, FAR_EAR[1][1] * K))])

    # Near: the place without the dog.
    hide, hide0 = wider(mask[2], 12), wider(mask[0], 12)
    # The ledge goes right up to the dog: below its lower edge the photo stays as it is.
    solid = mask[2] > 0.5
    low = np.where(solid.any(0), H - 1 - solid[::-1].argmax(0), H)[None, :]
    under = y > low - 3
    know = np.asarray(Image.new("L", (2048, 1536), 255).transform((2048, 1536), Image.Transform.AFFINE, ON).resize((W, H)), float) > 250
    know &= hide0 < 0.02
    know[: 8] = False
    hole = hide > 0.02
    both = know & ~hole & (y < 1500)
    other = pic[0] + np.median(pic[2][both] - pic[0][both])
    w2 = np.maximum(ramp((blur((~hole).astype(float), 5) - 0.5) / 0.4), ramp((y - low + 3) / 4) * under)
    w0 = ramp((blur(know.astype(float), 8) - 0.5) / 0.4) * (1 - w2)
    out, done = pic[2] * w2 + other * w0, w2 + w0
    ledge = np.interp(np.arange(W) / K, [0, 792, 1734], [1188, 1092, 1005])[None, :] * K
    see = (done > 0.95) & (y < ledge - 12) & (x < 1590 * K)
    out = out + beside(out, see, (20, 60, 160, 400)) * (1 - done)
    write("dog-near", grey(out // 4 * 4), [0, 0])
    a = shape(WALL, 1.5) * (1 - np.where(x < 1604 * K, mask[2], 0))
    a[:, 1800 * round(K * 100) // 100 :] = 0  # the rest of the wall is in dog-near
    rig("dog-near-wall", [("wall", pic[2], a * ramp((1780 * K - x) / 40), (1600 * K, 700 * K))])

    for name, n, parts in (("dog-us", 2, US), ("dog-street", 0, STREET)):
        head, layers = mask[n].copy(), []
        for part, (line, joint) in parts.items():
            e = shape(line, 9)
            far = np.hypot(x - joint[0] * K, y - joint[1] * K)
            more = blur(wider(e, 24), 5)
            layers.append((part, pic[n], mask[n] * more, (joint[0] * K, joint[1] * K)))
            # the hole in the head is smaller than the ear, so that no line opens when the ear turns
            less = 1 - blur(wider(1 - e, 40), 5)
            head = head * (1 - less * ramp((far - 130) / 90))
        rig(name, [("head", pic[n], head, (1100 * K, 1040 * K))] + layers)

    for kind, down in (("half", 0.18), ("shut", 0.66)):
        lids, cover = np.zeros((H, W)), np.zeros((H, W))
        for u, v, ru, rv in EYES:
            cx, cy, rx, ry = u * K, v * K, ru * K * 1.05, rv * K * 1.1
            r = np.hypot((x - cx) / rx, (y - cy) / ry)
            line = cy + ry * down * (1 - ((x - cx) / rx) ** 2)
            a = ramp((1.12 - r) / 0.2) * ramp((line - y) / 5 + 1)
            fur = np.roll(pic[2], round(ry * 2.0), 0)
            fur = fur - blur(fur, 24) + beside(pic[2], (r > 1.35) & (r < 2.3) & (y < cy), (14, 40))
            lash = np.exp(-(((y - line) / 6) ** 2)) * (np.abs(x - cx) < rx)
            lids += fur * (1 - 0.6 * lash) * (a > 0)
            cover = np.maximum(cover, a)
        rig(f"dog-lids-{kind}", [("lids", lids, cover, (1100 * K, 1040 * K))])
    print("wrote the wall, the place, the two heads and the lids")


if __name__ == "__main__":
    main()
