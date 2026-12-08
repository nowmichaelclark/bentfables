"""Writes the skunk scene (B-006): skunk.scene.json (15 drawn fps) and
skunk-30.scene.json (30 drawn fps). The two files differ only in drawn_fps.

Run it from the repo root: python3 scenes/skunk_scene.py
Change the numbers here, not in the JSON files, then run it again. The
leaf bed uses a fixed seed, so the same script writes the same files.
"""
import json
from pathlib import Path

L = 24.0
K = 0.50                      # skunk scale
AT = [60, 110]               # figure space origin on the stage
B = "../assets/leaves-birch/props/"
M = "../assets/leaves-maple/props/"

cast = [{"name": "skunk", "rig": "../assets/skunk/skunk.rig.json",
         "at": AT, "scale": K, "z": 1}]
# Leaves behind the skunk (z 0) and in front of it (z 2).
import random
rnd = random.Random(5)        # fixed, so the scene file is always the same
birch = ["b1", "b2", "b3", "b4", "b5", "b6", "b7"]
def leaf(i):
    if i % 5 == 2:
        return ("m1" if i % 2 else "m2"), M, round(rnd.uniform(0.36, 0.44), 3)
    return birch[i % 7], B, round(rnd.uniform(0.95, 1.2), 3)
def bed(rows, z, prefix):
    i = 0
    for y, x0, x1, step in rows:
        x = x0 + rnd.uniform(0, step / 2)
        while x < x1:
            rig, d, s = leaf(i)
            cast.append({"name": f"{prefix}{i}", "rig": d + rig + ".rig.json",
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
for j, (rig, at, turn, s) in enumerate([("b3", [300, 1440], 70, 1.1),
        ("m2", [820, 1480], -30, 0.42), ("b6", [1880, 1470], 120, 1.1),
        ("b2", [2160, 1480], -60, 1.05)]):
    d = M if rig[0] == "m" else B
    cast.append({"name": f"top{j}", "rig": d + rig + ".rig.json",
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
    (Path(__file__).parent / (name + ".scene.json")).write_text(json.dumps(scene, indent=1) + "\n")
