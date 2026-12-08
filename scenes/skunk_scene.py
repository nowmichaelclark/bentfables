"""Writes the skunk scene (B-006): skunk.scene.json (15 drawn fps) and
skunk-30.scene.json (30 drawn fps). The two files differ only in drawn_fps.
B-010: the Georgia fall woods (lookbook/georgia-fall-woods.md) behind the
skunk, and leaves of Georgia trees in the pile. The script also writes the
quiet background, assets/bg-georgia-woods/parts/bg-quiet.png.

Run it from the repo root: python3 scenes/skunk_scene.py
Change the numbers here, not in the JSON files, then run it again. The
leaf bed uses a fixed seed, so the same script writes the same files.
"""
import functools
import json
from pathlib import Path

from PIL import Image, ImageFilter

HERE = Path(__file__).parent

L = 24.0
K = 0.50                      # skunk scale
AT = [60, 110]               # figure space origin on the stage
B = "../assets/leaves-birch/props/"
M = "../assets/leaves-maple/props/"
T = "../assets/leaves-tulip-poplar/props/"
O = "../assets/leaves-scarlet-oak/props/"
G = "../assets/leaves-sweetgum/props/"

# The quiet background (B-010): the woods photo, lighter, with less
# contrast and a little soft, so that the skunk stays the subject. Only
# simple filters: no new pixels (D6).
LIFT = 0.42                   # 1 keeps the photo; 0 makes it all white
SOFT = 5.0                    # blur radius in stage pixels
BG = HERE.parent / "assets/bg-georgia-woods"
bg = Image.open(BG / "parts/bg.png").convert("L")
bg = bg.point(lambda v: round(255 - (255 - v) * LIFT))
bg = bg.filter(ImageFilter.GaussianBlur(SOFT))
bg.save(BG / "parts/bg-quiet.png", optimize=True)
rig = json.loads((BG / "bg-georgia-woods.rig.json").read_text())
rig["name"] = "bg-quiet"
rig["parts"][0]["file"] = "parts/bg-quiet.png"
(BG / "bg-quiet.rig.json").write_text(json.dumps(rig, indent=2) + "\n")

cast = [{"name": "woods", "rig": "../assets/bg-georgia-woods/bg-quiet.rig.json",
         "at": [0, 0], "z": -1},
        {"name": "skunk", "rig": "../assets/skunk/skunk.rig.json",
         "at": AT, "scale": K, "z": 1}]
# Leaves behind the skunk (z 0) and in front of it (z 2).
import random
rnd = random.Random(5)        # fixed, so the scene file is always the same
birch = ["b1", "b2", "b3", "b4", "b5", "b6", "b7"]
# The big leaf pictures are 700 to 3000 px wide, but a leaf in the pile is
# only about 250 to 600 px on the stage. The renderer loads one copy of the
# picture for each cast member, so the pile uses smaller copies: about
# 1.2 times the size on the stage. Resized with premultiplied alpha (La),
# so that no hidden pixels bleed into the edge.
SMALL = {"t1": ("leaves-tulip-poplar", 0.25), "g1": ("leaves-sweetgum", 0.2),
         "o1": ("leaves-scarlet-oak", 0.36), "o2": ("leaves-scarlet-oak", 0.36),
         "o3": ("leaves-scarlet-oak", 0.36), "m1": ("leaves-maple", 0.5),
         "m2": ("leaves-maple", 0.5)}
def small(name, scale):
    """The rig of the small copy of a leaf, and its scale on the stage."""
    folder, f = SMALL[name]
    return write_small(name), round(scale / f, 3)
@functools.cache
def write_small(name):
    folder, f = SMALL[name]
    d = HERE.parent / "assets" / folder
    part = json.loads((d / "props" / (name + ".rig.json")).read_text())["parts"][0]
    im = Image.open(d / "props" / part["file"]).convert("LA").convert("La")
    w, h = round(im.width * f), round(im.height * f)
    im = im.resize((w, h), Image.Resampling.LANCZOS).convert("LA")
    (d / "pile").mkdir(exist_ok=True)
    im.save(d / "pile" / (name + ".png"), optimize=True)
    rig = {"format": "bentfables-rig 1", "name": name, "parts": [
        {"name": "leaf", "file": name + ".png", "pin": [w // 2, h // 2]}]}
    (d / "pile" / (name + ".rig.json")).write_text(json.dumps(rig, indent=2) + "\n")
    return f"../assets/{folder}/pile/{name}.rig.json"

# The Georgia mix (lookbook): tulip poplar and oak the most, then maple
# and sweetgum, a few birch. One pattern of 10 leaves.
MIX = "tomtogtomb"
def leaf(i):
    k = MIX[i % 10]
    if k == "t":
        return "t1", T, round(rnd.uniform(0.19, 0.24), 3)
    if k == "o":
        return ("o1", "o2", "o3")[i % 3], O, round(rnd.uniform(0.27, 0.33), 3)
    if k == "g":
        return "g1", G, round(rnd.uniform(0.15, 0.19), 3)
    if k == "m":
        return ("m1" if i % 2 else "m2"), M, round(rnd.uniform(0.36, 0.44), 3)
    return birch[i % 7], B, round(rnd.uniform(0.95, 1.2), 3)
def bed(rows, z, prefix):
    i = 0
    for y, x0, x1, step in rows:
        x = x0 + rnd.uniform(0, step / 2)
        while x < x1:
            rig, d, s = leaf(i)
            path = d + rig + ".rig.json"
            if rig in SMALL:
                path, s = small(rig, s)
            cast.append({"name": f"{prefix}{i}", "rig": path,
                         "at": [round(x), round(y + rnd.uniform(-40, 40))],
                         "turn": round(rnd.uniform(-180, 180)), "scale": s, "z": z})
            x += step * rnd.uniform(0.8, 1.2)
            i += 1
# Leaves behind the skunk (z 0) and a deep bed in front of it (z 2).
# B-007 tune: the leaves sit about 40% closer, in more rows, so that they
# overlap like a real pile (Mikey, 2026-12-08). Before: steps 260 to 330.
bed([(1430, -100, 3000, 200), (1510, -100, 3000, 190), (1590, -100, 3000, 180)],
    0, "back")
bed([(1540, -60, 2950, 180), (1630, -120, 3000, 170), (1720, -60, 2950, 165),
     (1810, -120, 3000, 160), (1900, -60, 2950, 160), (1990, -120, 3000, 155),
     (2080, -60, 2950, 165), (2170, -120, 3000, 175)], 2, "front")
# A few leaves high on the bed, in front of the chest and the hind leg.
for j, (rig, at, turn, s) in enumerate([("o1", [300, 1440], 70, 0.3),
        ("t1", [820, 1480], -30, 0.21), ("b6", [1880, 1470], 120, 1.1),
        ("o3", [2160, 1480], -60, 0.29)]):
    path = {"m": M, "b": B, "t": T, "o": O, "g": G}[rig[0]] + rig + ".rig.json"
    if rig in SMALL:
        path, s = small(rig, s)
    cast.append({"name": f"top{j}", "rig": path,
                 "at": at, "turn": turn, "scale": s, "z": 3})

keys = []
def key(t, part, ease="inout", who="skunk", **ch):
    k = {"t": round(t, 3), "who": who}
    if part:
        k["part"] = part
    k.update(ch)
    if ease:
        k["ease"] = ease
    keys.append(k)

# The rest pose at time 0: legs tucked, tail laid down, head low.
key(0, "head", None, turn=-3)
# Breathing: the body stretches a little, one breath each 4 s.
t = 0.0
while t + 4.0 <= L + 0.01:
    key(t + 1.8, "body", scale=[1.0, 1.02])
    key(t + 4.0, "body", scale=[1.0, 1.0])
    t += 4.0
# The yawn: the head lifts, the jaw opens, holds, closes, the head lies down.
key(7.6, "head", turn=-3)
key(8.8, "head", turn=7)
key(8.9, "jaw", turn=0)
key(10.0, "jaw", turn=-22)
key(11.2, "jaw", turn=-22)
key(12.0, "jaw", turn=0)
key(12.2, "head", turn=7)
key(13.8, "head", turn=-3)
# The paw: the front leg pulls in a little, then settles.
# The tail sways very slowly.
key(6.0, "tail", turn=2.0)
key(14.0, "tail", turn=-1.5)
key(22.0, "tail", turn=1.0)
# B-007 tune: the tail curls (Mikey, 2026-12-08). The upper tail is a chain
# of three parts. A slow wave runs from the base to the tip: each part
# curls in (positive turn, clockwise) and relaxes, a little later than its
# parent, and the tip turns most.
CURL = 6.0                    # seconds for one curl and relax
for part, amp, lag in (("tail_2", 1.5, 0.0), ("tail_3", 2.5, 0.45),
                       ("tail_tip", 4.0, 0.9)):
    t = 1.0 + lag
    while t + CURL / 2 <= L:
        key(t, part, turn=amp)
        key(t + CURL / 2, part, turn=-0.4 * amp)
        t += CURL
# One leaf in front stirs twice, one behind slides a little.
for t0 in (5.0, 18.5):
    key(t0, None, who="top2", turn=0)
    key(t0 + 0.5, None, who="top2", turn=6)
    key(t0 + 1.2, None, who="top2", turn=0)
key(13.0, None, who="back3", move=[0, 0])
key(14.5, None, who="back3", move=[-18, 4])

for fps, name in ((15, "skunk"), (30, "skunk-30")):
    scene = {"format": "bentfables-scene 1", "length": L, "drawn_fps": fps,
             "seed": 11, "paper": {"grey": 0.92, "grain": 0.05},
             "cast": cast, "keys": keys}
    (HERE / (name + ".scene.json")).write_text(json.dumps(scene, indent=1) + "\n")
