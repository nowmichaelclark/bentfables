"""A spinning frame that runs out, for scenes/quiet-spinning-frame (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/spinning_frame.py

It reads `spinner.jpg` in ~/.cache/bentfables/sources ("Old-Time Spinner in
Southern Cotton Mill", Lewis Wickes Hine, 1910, Art Institute of Chicago 23316,
public domain, 3000 px wide). Nothing of the person is cut or changed. It writes,
with the pin of [0, 0] of the stage:

- `frame-place`: the photo, cut to the stage.
- `frame-shake`: soft patches of the machine and its threads, that tremble.
- `frame-front`: the edge of each bobbin and what stands beside it, over that light.
- `frame-turn-1` to `-3`: the light and shade of a bobbin that turns, computed.
  They slide inside the outline of a bobbin.
- `frame-lint-1` to `-5`: tufts of cotton from the photo's own floor.
- `frame-bobbins.json` in out/: the outlines of the bobbins, for the scene.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import blur  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/spinner.jpg").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 120, 285, 1900  # the stage in pixels of the photo
U = W / WIDE
# patches of the machine: middle, half width, half height
PATCHES = [(330, 1000, 150, 150), (560, 990, 150, 140), (790, 980, 140, 130), (1010, 975, 130, 120), (1210, 980, 110, 105),
           (330, 1330, 150, 220), (570, 1300, 150, 200), (800, 1270, 140, 180), (1010, 1240, 130, 160), (1200, 1220, 110, 140),
           (330, 690, 150, 130), (560, 730, 140, 120), (770, 750, 120, 105)]


def grey(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def rig(name, layers):
    d = ROOT / "assets" / name
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts = []
    for z, (part, pic, alpha, joint) in enumerate(layers):
        la = Image.merge("LA", (grey(pic // 4 * 4), grey(alpha * 255)))
        seen = la.getchannel("A").point(lambda v: 255 if v > 3 else 0)
        box = seen.getbbox()
        Image.composite(la, Image.new("LA", la.size, (0, 0)), seen).crop(box).save(d / f"parts/{part}.png", optimize=True)
        joint = [round(v) for v in joint]
        parts.append({"name": part, "file": f"parts/{part}.png", "pin": [joint[0] - box[0], joint[1] - box[1]], "at": joint, "z": z + 1})
    (d / f"{name}.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": name, "parts": parts}, indent=2) + "\n")


# The bobbins of the low row, from left to right, and where a bobbin ends at the foot. Read from the photo.
ROW = [(277, 332), (354, 407), (427, 476), (495, 543), (563, 600), (623, 662), (679, 718), (732, 771), (783, 821), (832, 867), (878, 913),
       (922, 955), (964, 995), (1004, 1035), (1042, 1072), (1079, 1108), (1114, 1142), (1147, 1173), (1180, 1203), (1212, 1236), (1240, 1265),
       (1268, 1293), (1295, 1319), (1322, 1344), (1347, 1369), (1372, 1392), (1396, 1416), (1420, 1438), (1441, 1457)]
FOOT = [(305, 1424), (380, 1411), (451, 1398), (517, 1385), (583, 1373), (642, 1363), (697, 1351), (752, 1342), (800, 1335), (848, 1327),
        (893, 1317), (937, 1310), (979, 1303), (1019, 1296), (1055, 1289), (1250, 1255), (1448, 1228)]
HEAD = [(305, 1254), (520, 1235), (700, 1218), (895, 1198), (1055, 1182), (1250, 1160), (1448, 1146)]


def bobbins():
    out = []
    for x0, x1 in ROW:
        x = (x0 + x1) / 2
        out.append((x0 + 1, float(np.interp(x, *zip(*HEAD))) + 1, x1 - 1, float(np.interp(x, *zip(*FOOT))) - 3))
    return out


def main():
    img = Image.open(SRC).convert("L")
    a = np.asarray(img, float)
    lo, hi = np.percentile(a[100:2000, 150:2800], (0.3, 99.7))

    def tone(v):
        return np.clip((v - lo) / (hi - lo), 0, 1.02) ** 1.08 * 222 + 8

    pic = np.asarray(img.resize((W, H), Image.Resampling.LANCZOS, box=(X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)), float)
    pic = tone(pic)
    write("frame-place", grey(pic // 4 * 4), [0, 0])
    y, x = np.arange(H)[:, None], np.arange(W)[None, :]
    layers = []
    for i, (cx, cy, p, q) in enumerate(PATCHES):
        at = ((cx - X0) * U, (cy - Y0) * U)
        r = np.maximum(np.abs(x - at[0]) / (p * U), np.abs(y - at[1]) / (q * U))
        layers.append((f"p{i + 1}", pic, ramp((1 - r) / 0.45), at))
    rig("frame-shake", layers)

    found = bobbins()
    (ROOT / "out/frame-bobbins.json").write_text(json.dumps([[round((v - o) * U, 1) for v, o in zip(b, (X0, Y0, X0, Y0))] for b in found]))
    print(len(found), "bobbins")

    # What stands round each bobbin, over the light: so the light ends at the photo's own soft edge.
    front = np.zeros((H, W))
    for b in found:
        u0, v0, u1, v1 = [(v - o) * U for v, o in zip(b, (X0, Y0, X0, Y0))]
        front = np.maximum(front, ramp((u1 + 9 - x) / 4) * ramp((x - u0 + 9) / 4) * ramp((v1 + 16 - y) / 5) * ramp((y - v0 + 16) / 5))
    rig("frame-front", [("front", pic, front * ramp((206 - blur(pic, 1)) / 70), (0, 0))])

    # One bobbin is 100 wide on these sheets, a full turn is 200. Yarn lies in soft uneven bands with a slant.
    for n in range(3):
        rng = np.random.default_rng(1910 + n)
        v, u = np.mgrid[0:240, 0:200]
        sheet = np.zeros((240, 200))
        for _ in range(5):
            c, wide, deep, slant = rng.uniform(0, 200), rng.uniform(5, 20), rng.uniform(0.28, 0.66), rng.uniform(-0.10, 0.10)
            d = (u - c - slant * (v - 120) + 100) % 200 - 100
            sheet = np.maximum(sheet, deep * np.exp(-((d / wide) ** 2)) * (0.75 + 0.25 * np.sin(v / rng.uniform(9, 30) + c)))
        sheet = sheet * ramp((v + 1) / 26) * ramp((240 - v) / 44)  # no line at the head and the foot
        sheet = np.tile(sheet, (1, 11))
        write(f"frame-turn-{n + 1}", Image.merge("LA", (Image.new("L", (2200, 240), 52), grey(sheet * 255))), [0, 120])

    # Tufts on the floor: small bright spots on dark boards.
    f = blur(a, 1.5)
    up = np.clip(f - blur(a, 30), 0, None)
    used, tufts = np.zeros(a.shape, bool), []
    region = up[1660:2030, 1980:2760]
    for i in np.argsort(region.ravel())[::-1][:40000]:
        ty, tx = divmod(int(i), region.shape[1])
        ty, tx = ty + 1660, tx + 1980
        if used[ty, tx] or up[ty, tx] < 35:
            continue
        used[ty - 40 : ty + 41, tx - 40 : tx + 41] = True
        gy, gx = np.mgrid[-26:27, -26:27]
        cut = np.clip(up[ty - 26 : ty + 27, tx - 26 : tx + 27] / up[ty, tx] - 0.22, 0, 1) / 0.78 * ramp((25 - np.hypot(gy, gx)) / 9)
        if 60 < cut.sum() < 420:
            tufts.append((tx, ty, cut, a[ty - 26 : ty + 27, tx - 26 : tx + 27]))
    print(len(tufts), "tufts", [(t[0], t[1], round(t[2].sum())) for t in tufts[:9]])
    for n, (_, _, cut, look) in enumerate(tufts[:5]):
        size = (round(53 * U), round(53 * U))
        m = np.asarray(grey(cut * 255).resize(size, Image.Resampling.BICUBIC), float) / 255
        p = np.asarray(grey(tone(look)).filter(ImageFilter.GaussianBlur(1)).resize(size, Image.Resampling.BICUBIC), float)
        rig(f"frame-lint-{n + 1}", [("lint", np.maximum(p, 196), np.clip(m * 1.9, 0, 0.95), (size[0] / 2, size[1] / 2))])
    print("wrote the place, the patches, the light on the bobbins and the lint")


if __name__ == "__main__":
    main()
