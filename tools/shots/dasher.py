"""One blue dasher on a cut stick, from three photos of one minute (B-056).

    ~/.cache/bentfables/venv/bin/python tools/shots/dasher.py

It reads 3.jpg, 4.jpg and 5.jpg in ~/.cache/bentfables/sources/dasher
(iNaturalist observation 224769396, CC BY). All figures have the pin of [0, 0]
of the place:

- `dasher-ground`: the soft ground without her and without the stick.
- `dasher-stick`: the stick alone. Its bark comes from a clean piece of it in
  photo 5, in the outline of photo 3.
- `dasher`: abdomen, thorax with the legs, head, and the two lower wings.
- `dasher-wings-up` and `dasher-wings-forward`: the two upper wings in two
  positions. Show one at a time. The wings are dark veins, so that the ground
  shows through them.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/dasher").expanduser()
W, H = 2880, 2160
K = 2160 / 1511
T = 2048 / 1500 * K  # the outlines are in a view of photo 3, 1500 wide
ABDOMEN = [(160, 798), (180, 776), (300, 712), (400, 672), (480, 636), (560, 588), (640, 543), (668, 548), (674, 600), (580, 662), (490, 698),
           (400, 742), (300, 788), (240, 815), (172, 818)]
THORAX = [(650, 520), (690, 488), (728, 455), (770, 448), (840, 478), (866, 488), (872, 548), (890, 566), (850, 566), (835, 584), (762, 602), (694, 586), (664, 560)]
HEAD = [(856, 484), (876, 442), (930, 436), (972, 460), (1004, 505), (978, 535), (962, 570), (918, 584), (888, 576), (866, 545)]
LEGS = [(762, 590), (850, 556), (890, 556), (960, 600), (998, 640), (1003, 720), (960, 728), (884, 694), (872, 760), (868, 798), (848, 792), (850, 752), (757, 714), (755, 660), (788, 608)]
DOWN_NEAR = [(684, 580), (722, 588), (784, 660), (862, 768), (964, 900), (1032, 1060), (1030, 1100), (972, 1052), (878, 968), (788, 898), (698, 804), (636, 722), (618, 680), (638, 638), (670, 600)]
DOWN_FAR = [(958, 640), (990, 652), (1062, 688), (1144, 744), (1194, 800), (1220, 870), (1208, 930), (1160, 936), (1080, 918), (1026, 894), (1014, 800), (1006, 730), (985, 690)]
UP = {"wing_left": ([(568, 202), (586, 202), (628, 360), (676, 488), (664, 520), (642, 548), (598, 562), (595, 480), (600, 420), (587, 330)], (664, 520)),
      "wing_right": ([(768, 70), (788, 84), (778, 220), (765, 360), (752, 452), (726, 464), (680, 482), (652, 400), (664, 320), (697, 220), (732, 130)], (734, 466))}
STICK = [(866, 700), (880, 655), (925, 644), (952, 616), (968, 620), (986, 664), (1004, 722), (1016, 870), (1024, 1000), (1030, 1112), (884, 1112), (879, 960), (868, 800)]
# In photo 4: a view of it, 668 wide. Her body is turned there by 6 degrees.
FORWARD = {"wing_left": ([(290, 112), (301, 110), (311, 140), (308, 212), (297, 238), (281, 230), (286, 170)], (290, 232)),
           "wing_right": ([(386, 58), (396, 64), (364, 140), (340, 200), (326, 216), (303, 210), (312, 186), (346, 126)], (322, 214))}


def at(points):
    return [(x * T, y * T) for x, y in points]


def shape(points, soft, size=(W, H)):
    page = Image.new("L", size, 0)
    ImageDraw.Draw(page).polygon(points, fill=255)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def grow(a, n):
    small = grey(a * 255.0).resize((a.shape[1] // 4, a.shape[0] // 4))
    return np.asarray(small.filter(ImageFilter.MaxFilter(n // 4 * 2 + 1)).resize((a.shape[1], a.shape[0])), float) / 255


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, picture, alpha, joint) in enumerate(layers):
        la = Image.merge("LA", (grey(picture), grey(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 2 else 0)
        la = Image.composite(la, Image.new("LA", la.size, (0, 0)), seen)
        box = seen.getbbox()
        la.crop(box).save(d / f"parts/{part}.png", optimize=True)
        joint = [round(v) for v in joint]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


def veins(photo, ground):
    """How much darker than the ground: the veins, and a little of the skin of a wing."""
    a = np.clip((ground - photo) / np.maximum(ground - 28, 1), 0, 1)
    return np.clip(ramp((a - 0.03) / 0.14) * a * 1.15, 0, 1)


def main():
    img = Image.open(SRC / "3.jpg").convert("L").crop((0, 0, 2015, 1511)).resize((W, H), Image.Resampling.LANCZOS)
    photo = np.asarray(img, float)
    outlines = [ABDOMEN, THORAX, HEAD, LEGS, DOWN_NEAR, DOWN_FAR, STICK] + [p for p, _ in UP.values()]
    whole = grow(np.maximum.reduce([shape(at(p), 2) for p in outlines]), 30) > 0.05
    ground = blur(beside(photo, ~whole, (30, 80, 220, 600)), 12)
    k = blur(whole.astype(float), 9)
    k = np.maximum(k, whole)
    grain = (photo - blur(photo, 3))[100:500, 200:900]
    plate = photo * (1 - k) + (ground + np.tile(grain, (6, 5))[:H, :W]) * k
    write("dasher-ground", grey(blur(plate, 1) // 2 * 2), [0, 0])

    # The stick: the bark of photo 5, below her wings there, in the outline of photo 3.
    five = Image.open(SRC / "5.jpg").convert("L")
    bark = np.asarray(five, float)
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    left = np.interp(np.arange(H) / T, *zip(*[(616, 870), (700, 866), (800, 868), (960, 879), (1112, 884)]))[:, None] * T
    right = np.interp(np.arange(H) / T, *zip(*[(616, 975), (664, 986), (722, 1004), (870, 1016), (1000, 1024), (1112, 1030)]))[:, None] * T
    u, v = (x - left) / (right - left), (y - 616 * T) / ((1112 - 616) * T)
    # The clean piece is 185 px long: it goes there and back again.
    way = np.abs((v * 430) % 370 - 185)
    py = 1160 + way + 0 * u
    px = 1189 + u * (130 + 6 * way / 185)
    ix, iy = np.clip(px, 0, bark.shape[1] - 2), np.clip(py, 0, bark.shape[0] - 2)
    x0, y0 = ix.astype(int), iy.astype(int)
    fx, fy = ix - x0, iy - y0
    wood = (bark[y0, x0] * (1 - fx) + bark[y0, x0 + 1] * fx) * (1 - fy) + (bark[y0 + 1, x0] * (1 - fx) + bark[y0 + 1, x0 + 1] * fx) * fy
    stick = shape(at(STICK), 2.5)
    # Its own lower left side, where no wing lies.
    own = shape(at([(860, 985), (925, 1000), (980, 1070), (1000, 1130), (860, 1130)]), 10)
    wood = wood * (1 - own) + photo * own
    rig("dasher-stick", [("stick", wood // 2 * 2, stick, at([(955, 1111)])[0])])

    # Her body: all that is not ground, without holes.
    def solid(points, soft=1.5):
        a = ramp((np.abs(blur(photo, 1) - ground) - 9) / 14)
        shut = grey(a * 255).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.MinFilter(17))
        core = np.asarray(shape(at(points), 1) > 0.5)
        inner = np.asarray(Image.fromarray(core).convert("L").filter(ImageFilter.MinFilter(41)), float) / 255
        return np.maximum(np.asarray(shut, float) / 255, blur(inner, 3)) * shape(at(points), soft)

    legs = ramp((118 - blur(photo, 1)) / 46) * shape(at(LEGS), 4)
    reference = np.where(stick > 0.3, np.maximum(blur(photo, 13), blur(photo, 40)), ground)
    vein = veins(photo, blur(reference, 3)) * (1 - np.clip(legs * 1.6, 0, 1))
    ink = np.full((H, W), 30.0)
    head = solid(HEAD)
    chest = np.maximum(solid(THORAX), legs) * (1 - head)
    tail = solid(ABDOMEN) * (1 - solid(THORAX))
    far, near = vein * shape(at(DOWN_FAR), 3), vein * shape(at(DOWN_NEAR), 3)
    # The far wing is lighter than the dark spot behind it: here the photo itself, a little clear.
    skin = shape(at([(1012, 700), (1062, 688), (1144, 744), (1194, 800), (1219, 870), (1208, 928), (1160, 934), (1080, 914), (1024, 890)]), 3) * (1 - stick)
    plain = blur(photo, 26)
    pale = np.clip(np.abs(photo - blur(plain, 8)) / 26, 0, 1) * 0.75 + 0.2
    far = np.maximum(far, pale * skin)
    far_ink = np.where(skin > 0.1, photo, 30.0)
    rig("dasher", [("wing_far", far_ink, far, at([(862, 566)])[0]), ("abdomen", photo, tail, at([(662, 572)])[0]), ("thorax", photo, chest, at([(780, 540)])[0]),
                   ("head", photo, head, at([(866, 516)])[0]), ("wing_near", ink, near * (1 - np.clip(chest, 0, 1)), at([(694, 582)])[0])])
    rig("dasher-wings-up", [(n, ink, vein * shape(at(p), 3) * (1 - chest) * (1 - tail), at([j])[0]) for n, (p, j) in UP.items()])

    # The other position, from photo 4: turned by 6 degrees, and put on the same joints.
    four = Image.open(SRC / "4.jpg").convert("L")
    f = 2048 / 668
    size = four.size
    a4 = np.asarray(four, float)
    hole = grow(np.maximum.reduce([shape([(px * f, py * f) for px, py in p], 2, size) for p, _ in FORWARD.values()]
                                  + [shape([(px * f, py * f) for px, py in [(60, 320), (300, 225), (330, 200), (440, 200), (440, 280), (520, 420), (440, 480), (380, 440), (270, 300), (60, 345)]], 2, size)]), 26) > 0.05
    g4 = blur(beside(a4, ~hole, (24, 70, 200)), 8)
    v4 = veins(a4, g4)
    layers = []
    for n, (p, j) in FORWARD.items():
        alpha = grey(v4 * shape([(px * f, py * f) for px, py in p], 2, size) * 255)
        jx, jy = at([UP[n][1]])[0]
        c, s = np.cos(np.radians(6.1)), np.sin(np.radians(6.1))
        # stage -> photo 4: turn back around the joint
        m = (c / K, s / K, j[0] * f - (c * jx + s * jy) / K, -s / K, c / K, j[1] * f - (-s * jx + c * jy) / K)
        layers.append((n, ink, np.asarray(alpha.transform((W, H), Image.Transform.AFFINE, m, Image.Resampling.BICUBIC), float) / 255 * (1 - chest) * (1 - tail), (jx, jy)))
    rig("dasher-wings-forward", layers)
    print("wrote dasher-ground, dasher-stick, dasher, dasher-wings-up, dasher-wings-forward")


if __name__ == "__main__":
    main()
