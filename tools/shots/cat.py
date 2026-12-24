"""One cat on one table, with her head in several positions, for scenes/quiet-cat (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/cat.py line   # first: lay the photos over each other
    ~/.cache/bentfables/venv/bin/python tools/shots/cat.py        # then, with the masks: the figures

It reads 0.jpg to 6.jpg in ~/.cache/bentfables/sources/cat (iNaturalist
observation 329521289, CC BY). `line` writes line-N.png, so that her body
lies the same in all of them. mask-N.png come from `bent cut mask` of these.
All figures have the pin of [0, 0] of the room:

- `cat-room`: photo 6 without her head. The room behind it comes from the
  other photos, where her head lies elsewhere. The framed photos behind her
  are made too soft to know a person.
- `cat-body`: her body up to the neck. The part `chest` can swell when she
  breathes. `cat-breath`: the light on it at the top of a breath.
- `cat-head-look`, `-look-2` (at us), `-down`, `-window` (to the right),
  `-side` (farther to the right), `-back` (at us, both ears turned back):
  show one at a time. The ears are parts, where they can turn.
- `cat-lids-half-NAME`, `cat-lids-shut-NAME`: lids of her own fur, for the
  heads `look` and `down`.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/cat").expanduser()
W, H, K = 2880, 2160, 2880 / 2048
MID = (1252, 1122)
# photo: where MID of photo 6 lies in it, its size and its turn. Measured on the body.
FIT = {0: (1345.4, 1146.1, 1.3809, -0.0078), 1: (1345.2, 1252.6, 1.5004, 0.0170), 2: (1031.0, 1044.0, 1.0073, -0.0148),
       3: (1204.4, 1096.7, 1.0078, -0.0189), 4: (1111.9, 990.2, 1.3948, 0.0242), 5: (1105.0, 1172.4, 0.9965, 0.0025), 6: (1252.0, 1122.0, 1.0, 0.0)}


def line():
    for i, (x, y, a, b) in FIT.items():
        img = Image.open(SRC / f"{i}.jpg").convert("L")
        m = (a / K, -b / K, x - a * MID[0] + b * MID[1], b / K, a / K, y - b * MID[0] - a * MID[1])
        img.transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BICUBIC).save(SRC / f"line-{i}.png")


SEAM = [(600, 1400), (820, 1410), (1000, 1480), (1300, 1545), (1700, 1545), (1880, 1440), (2020, 1345), (2300, 1330)]
# The masks of two photos take the vase for a part of her.
VASE = {6: [(1731, 690), (1980, 690), (1980, 1290), (1850, 1200), (1762, 1100), (1735, 1060)],
        5: [(1824, 690), (1980, 690), (1980, 1290), (1880, 1200), (1830, 1110)]}
FRAMES = [(2320, 1290), (2880, 1290), (2880, 1590), (2320, 1590)]
# The outlines are in a view: x = 1.633 u + 700, y = 1.633 v + 350.
HEADS = {
    6: ("look", {"ear_left": ([(140, 112), (165, 118), (290, 205), (306, 240), (240, 262), (176, 304), (158, 230)], (238, 262)),
                 "ear_right": ([(462, 240), (500, 190), (560, 140), (622, 126), (640, 190), (616, 280), (600, 320), (540, 282)], (545, 270))}),
    0: ("look-2", {"ear_left": ([(106, 150), (140, 155), (262, 212), (290, 262), (220, 290), (150, 318), (124, 250)], (215, 290)),
                   "ear_right": ([(440, 262), (470, 200), (540, 140), (592, 112), (604, 180), (590, 270), (580, 310), (510, 290)], (520, 280))}),
    4: ("down", {"ear_left": ([(270, 230), (296, 205), (340, 210), (400, 250), (455, 330), (370, 345), (300, 360), (268, 320)], (355, 335)),
                 "ear_right": ([(584, 246), (660, 230), (765, 206), (720, 270), (688, 350), (600, 335)], (620, 325))}),
    5: ("window", {"ear_left": ([(285, 180), (300, 110), (350, 75), (400, 90), (432, 160), (480, 220), (400, 260), (310, 310), (280, 240)], (380, 255)),
                   "ear_right": ([(560, 205), (640, 155), (700, 115), (680, 190), (640, 270), (590, 240)], (610, 235))}),
    2: ("side", {}),
    3: ("back", {}),
}
EYES = {6: [(283, 404, 40, 30), (480, 410, 40, 28)], 4: [(458, 500, 40, 29), (632, 490, 33, 29)]}


def shape(points, soft, view=False):
    if view:
        points = [(1.633 * u + 700, 1.633 * v + 350) for u, v in points]
    page = Image.new("L", (W, H), 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def grow(a, n):
    small = grey(a * 255.0).resize((W // 4, H // 4))
    return np.asarray(small.filter(ImageFilter.MaxFilter(n // 4 * 2 + 1)).resize((W, H)), float) / 255


def one_piece(there, start):
    """The piece of a mask that holds the point, without holes and thin arms."""
    img = grey(there * 255.0)
    for size in (9, -25, 35, -19):
        img = img.filter(ImageFilter.MinFilter(size) if size > 0 else ImageFilter.MaxFilter(-size))
    img = img.point(lambda v: 255 if v > 127 else 0)
    ImageDraw.floodfill(img, start, 128)
    return (np.asarray(img) == 128).astype(float)


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, picture, alpha, joint) in enumerate(layers):
        la = Image.merge("LA", (grey(picture // 2 * 2), grey(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
        box = seen.getbbox()
        Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box).save(d / f"parts/{part}.png", optimize=True)
        joint = [round(v) for v in joint]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def room_fit(ref, img, hide, start):
    """Where the room of photo 6 lies in another photo: shift, size, turn. By random search."""
    rng = np.random.default_rng(5)
    pts = np.c_[rng.uniform(560, 2250, 9000), rng.uniform(200, 1300, 9000)].astype(int)
    pts = pts[~hide[0][pts[:, 1], pts[:, 0]]]
    mid, p, best = np.array([1400, 750]), np.array([start[0], start[1], 1.0, 0.0]), -1
    for soft, step, n in ((16, (30, 30, 0.02, 0.01), 500), (6, (8, 8, 0.008, 0.004), 700)):
        a, b = blur(ref, soft), blur(img, soft)
        best = -1
        for _ in range(n):
            z = p + rng.normal(size=4) * step * rng.choice([1, 0.4, 0.1]) * (best > -1)
            q = pts - mid
            u = (mid[0] + z[0] + z[2] * q[:, 0] - z[3] * q[:, 1]).astype(int)
            v = (mid[1] + z[1] + z[3] * q[:, 0] + z[2] * q[:, 1]).astype(int)
            ok = (u > 0) & (v > 0) & (u < W) & (v < H)
            ok[ok] &= ~hide[1][v[ok], u[ok]]
            if ok.mean() < 0.3:
                continue
            r = np.corrcoef(a[pts[ok, 1], pts[ok, 0]], b[v[ok], u[ok]])[0, 1]
            if r > best:
                p, best = z, r
    x, y, a, b = p
    return (a, -b, mid[0] + x - a * mid[0] + b * mid[1], b, a, mid[1] + y - b * mid[0] - a * mid[1]), best


def main():
    pic, mask, there = {}, {}, {}
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    seam = np.interp(np.arange(W), *zip(*SEAM))[None, :]
    chest = (y > seam + 20) & (y < 1800) & (x > 900) & (x < 2000)
    for i in HEADS:
        pic[i] = np.asarray(Image.open(SRC / f"line-{i}.png"), float)
        m = np.asarray(Image.open(SRC / f"mask-{i}.png").convert("L"), float) / 255
        if i in VASE:
            m = m * (1 - shape(VASE[i], 3))
        mask[i], there[i] = m, pic[i] > 2
    for i in HEADS:  # all in the light of photo 6
        if i != 6:
            k, c = np.polyfit(blur(pic[i], 8)[chest], blur(pic[6], 8)[chest], 1)
            pic[i] = pic[i] * k + c
    lo, hi = np.percentile(pic[6], (0.5, 99.8))
    for i in HEADS:  # the photos are flat and dim: the same curve for all
        pic[i] = np.clip((pic[i] - lo) / (hi - lo), 0, 1.05) ** 1.08 * 226 + 9

    # The room: photo 6, and behind her head what the others show there.
    hide6 = grow(mask[6], 20) > 0.03
    know = ~hide6
    done = ramp((blur(know.astype(float), 10) - 0.5) / 0.4)
    out = pic[6] * done
    for i, start in ((5, (0, -25)), (3, (-120, 8)), (2, (-115, 16)), (0, (-75, 16))):
        hidden = (grow(mask[i], 28) > 0.03) | ~there[i]
        m, r = room_fit(pic[6], pic[i], (hide6, hidden), start)
        got = np.asarray(Image.fromarray(pic[i].astype(np.float32)).transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BICUBIC), float)
        ok = np.asarray(grey((~hidden) * 255.0).transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BILINEAR), float) > 250
        both = ok & know & (y < 1250) & (x > 500) & (x < 2300)
        got = got + np.median(pic[6][both] - got[both])
        w = ramp((blur(ok.astype(float), 14) - 0.5) / 0.45) * (1 - done)
        out, done = out + got * w, done + w
        print("photo", i, "room fits", round(float(r), 3), "still open", int((done[600:1300, 800:2000] < 0.5).sum()))
    tone = beside(out / np.maximum(done, 1e-6), done > 0.9, (30, 90, 260, 600))
    plate = out + tone * (1 - done)
    faces = shape(FRAMES, 14) * (1 - blur(grow(mask[6], 12), 3))
    soft = beside(plate, grow(mask[6], 8) < 0.1, (34, 80))
    plate = plate * (1 - faces) + blur(soft, 10) * faces
    # The masks take the dark chair at her back for a part of her. It belongs to the room, and
    # goes on a little behind her, so that no gap opens when her head turns.
    back = (x < 1060) & (y > 1090) & ((x < 830) | (y < 1490))
    chair, wider = {}, {}
    for i in HEADS:
        c = one_piece(back & (blur(pic[i], 4) < 62) & (mask[i] > 0.02), (800, 1450))
        chair[i], wider[i] = blur(c, 3), blur(grow(c, 12), 3)
    # Its own cloth, moved to the right and up along its top edge. Without the rim, which has fur in it.
    core = blur(np.asarray(grey(chair[6] * 255).filter(ImageFilter.MinFilter(21)), float) / 255, 3)
    dark = beside(pic[6], core > 0.97, (12, 40, 120))
    behind = chair[6]
    for n in range(100, 0, -20):
        to = (-round(n * 0.6), n)
        part = np.roll(core, to, (0, 1))
        dark = dark * (1 - part) + np.roll(pic[6], to, (0, 1)) * part
        behind = np.maximum(behind, np.roll(chair[6], to, (0, 1)))
    dark = dark * (1 - core) + pic[6] * core
    left = ramp((np.argmax(core > 0.5, 1)[:, None] + 12 - x) / 12)  # its own outer edge stays
    dark = dark * (1 - left) + pic[6] * left
    plate = plate * (1 - behind) + dark * behind
    write("cat-room", grey(plate // 3 * 3), [0, 0])

    low = ramp((y - seam) / 90 + 0.5)
    body = mask[6] * ramp((y - seam + 130) / 60)
    # The chest lies on the body a second time, with a soft edge: it can swell when she breathes.
    swell = ramp((1 - np.hypot((x - 1500) / 440, (y - 1620) / 235)) / 0.55)
    rig("cat-body", [("body", pic[6], body, (1300, 1860)), ("chest", pic[6], body * swell, (1500, 1760))])
    # A chest that swells takes more light above and gives more shade below. Same place as `chest`.
    light = np.clip((1640 - y) / 130, -1, 1) * 30 * np.ones((H, W))
    rig("cat-breath", [("breath", np.roll(pic[6], -8, 0) + light, body * swell, (1500, 1760))])
    for i, (name, ears) in HEADS.items():
        alpha, layers, both = mask[i] * (1 - low) * (1 - wider[i]), [], np.zeros((H, W))
        for part, (points, joint) in ears.items():
            e = shape(points, 7, True)
            # The ear is wider than its hole in the head, so that no gap opens at its foot.
            wide = np.asarray(grey(e * 255).filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(4)), float) / 255
            layers.append((part, pic[i], alpha * wide, (1.633 * joint[0] + 700, 1.633 * joint[1] + 350)))
            # The head keeps only the foot of the ear: a turned ear must not show its old place.
            far = np.hypot(x - (1.633 * joint[0] + 700), y - (1.633 * joint[1] + 350))
            both = np.maximum(both, e * ramp((far - 70) / 60))
        rig(f"cat-head-{name}", [("head", pic[i], alpha * (1 - both), (1400, 1500))] + layers)

    for i, eyes in EYES.items():
        for kind, far in (("half", 0.16), ("shut", 0.62)):
            lids, cover = np.zeros((H, W)), np.zeros((H, W))
            for u, v, ru, rv in eyes:
                cx, cy, rx, ry = 1.633 * u + 700, 1.633 * v + 350, 1.633 * ru * 1.06, 1.633 * rv * 1.12
                r = np.hypot((x - cx) / rx, (y - cy) / ry)
                line = cy + ry * far * (1 - ((x - cx) / rx) ** 2) - ry * 0.02
                a = ramp((1.12 - r) / 0.2) * ramp((line - y) / 5 + 1)
                fur = np.roll(pic[i], round(ry * 1.75), 0)
                fur = fur - blur(fur, 30) + beside(pic[i], (r > 1.15) & (r < 2.1) & (y < cy + ry), (14, 40))
                lash = np.exp(-(((y - line) / 7) ** 2)) * (np.abs(x - cx) < rx)
                fold = np.exp(-(((y - (cy - ry * 0.75)) / 7) ** 2)) * 0.18
                lids += fur * (1 - 0.5 * lash - fold) * (a > 0)
                cover = np.maximum(cover, a)
            rig(f"cat-lids-{kind}-{HEADS[i][0]}", [("lids", lids, cover, (1400, 1500))])
    print("wrote the room, the body, six heads and the lids")


if __name__ == "__main__":
    line() if sys.argv[1:] == ["line"] else main()
