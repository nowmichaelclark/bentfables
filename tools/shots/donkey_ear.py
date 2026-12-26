"""A donkey turns one ear, for scenes/quiet-donkey (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/donkey_ear.py

It reads, in ~/.cache/bentfables/sources/walk, `donkey.jpg` (Félix Bonfils,
about 1880, Cleveland Museum of Art 2021.208.a, CC0, 2378 x 3400 px) and
`donkey-mask.png` (rider and donkey, by `bent cut mask`). The rider is not cut and
not changed. It writes:

- `donkey-ear-place`: the photo without the tall ear and the tail. The hill and the
  stones beside them stand there.
- `donkey-ear-turn-00` to `-20`: the ear, bent at its foot in steps of 2 degrees, from 8 forward to
  32 back. Bent back, it is a little narrower. The joint is its foot in the fur.
- `donkey-ear-tail`: the tail in two parts, `up` and `low`.
- `donkey-ear-breath-01` to `-10`: the donkey's chest before the rider's leg, each time a little wider.
- `donkey-ear-lid-1` to `-5`: the eye, each time closed a little more, with the fur of its own lid.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from flax import grey, one, shape, take  # noqa: E402
from kettle import ROOT, ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources/walk").expanduser()
W, H = 2880, 2160
X0, Y0, WIDE = 190, 695, 2026  # the stage in pixels of the photo
U = W / WIDE
EAR = [(1960, 1532), (1957, 1500), (1954, 1450), (1953, 1405), (1960, 1380), (1972, 1366), (1994, 1361), (2008, 1355), (2018, 1358), (2036, 1382), (2048, 1420),
       (2056, 1462), (2061, 1510), (2062, 1545), (2030, 1560), (1990, 1556)]
SKULL = [(1900, 1500), (1945, 1505), (1962, 1516), (2000, 1530), (2040, 1541), (2062, 1555), (2080, 1590), (2080, 1700), (1900, 1700)]  # the fur under the ear
TAIL = [(1006, 1680), (985, 1720), (955, 1810), (930, 1910), (905, 2020), (880, 2120), (858, 2190), (872, 2206), (905, 2190), (950, 2130), (985, 2070), (1000, 1990), (1010, 1935),
        (1004, 1860), (1001, 1760)]
FOOT, ROOT_OF_TAIL, BEND = (2010, 1538), (1004, 1712), (958, 1960)
SLIT = [(1916, 1779, 1781), (1930, 1787, 1793), (1945, 1794, 1802), (1960, 1796, 1805), (1975, 1801, 1808), (1990, 1810, 1812)]  # the open eye: x, upper edge, lower edge


def main():
    raw = np.asarray(Image.open(SRC / "donkey.jpg").convert("L"), float)
    mask = np.asarray(Image.open(SRC / "donkey-mask.png").convert("L"), float) / 255
    h, w = raw.shape
    size = (w, h)
    lo, hi = np.percentile(raw[Y0 : Y0 + 1519, X0 : X0 + WIDE], (0.3, 99.8))

    def tone(a):
        return np.clip((a - lo) / (hi - lo), 0, 1.02) * 220 + 8

    def stage(a):
        box = (X0, Y0, X0 + WIDE, Y0 + WIDE * 0.75)
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.Resampling.BICUBIC, box=box), float)

    def at(p):
        return ((p[0] - X0) * U, (p[1] - Y0) * U)

    def cut(name, alpha, joint, pic):
        one(name, tone(stage(pic)) // 3 * 3, np.clip(stage(alpha), 0, 1), at(joint))

    x, y = np.arange(w)[None, :], np.arange(h)[:, None]
    ear, skull, tail = shape(EAR, 1, size), shape(SKULL, 1.5, size), shape(TAIL, 1.5, size)
    ear = ear * np.maximum(np.clip(mask * 1.6 - 0.3, 0, 1), skull)
    tail = tail * np.clip(mask * 1.5 - 0.2, 0, 1)

    # The hill behind the ear and the stones behind the tail: their soft tone from round about, their detail from beside.
    room = raw.copy()
    for piece, (a, b, c, d), shift in ((ear * (1 - skull), (1880, 1290, 2160, 1600), 118), (tail, (780, 1640, 1080, 2215), -150)):
        part, m = raw[b:d, a:c], np.clip(blur(piece[b:d, a:c], 6) * 6, 0, 1)
        if shift > 0:
            m = m * (1 - skull[b:d, a:c])
        else:
            m = m * (np.arange(a, c)[None, :] < 1001 + np.clip((np.arange(b, d)[:, None] - 1850) * 0.14, 0, 14))  # the robe and the leg stay
        see = (m < 0.02) & (mask[b:d, a:c] < 0.05)
        other = raw[b:d, a + shift : c + shift]
        fill = beside(part, see, (10, 30, 90)) + (other - blur(other, 26)) * 0.85
        room[b:d, a:c] = part * (1 - m) + fill * m
    write("donkey-ear-place", grey(tone(stage(room)) // 4 * 4), [0, 0])

    # The ear grows out of the head: its foot stays, and it bends in the lowest third.
    a, b, c, e = 1780, 1300, 2150, 1580
    gx, gy = x[:, a:c] * np.ones((e - b, 1)), y[b:e] * np.ones((1, c - a))
    along = np.arange(-36, 215, 0.5)
    for k in range(21):
        turn = 8 - 2 * k
        lean = np.radians(turn) * ramp(along / 62) ** 1.2 * (1 + 0.10 * ramp((along - 60) / 140))
        px, py = FOOT[0] + np.cumsum(np.sin(lean)) * 0.5, FOOT[1] - np.cumsum(np.cos(lean)) * 0.5
        zero = int(np.argmin(np.abs(along)))
        px, py = px + FOOT[0] - px[zero], py + FOOT[1] - py[zero]
        best, up, off = np.full(gx.shape, 1e9), np.zeros(gx.shape), np.zeros(gx.shape)
        for i in range(len(along)):
            dx, dy = gx - px[i], gy - py[i]
            far = dx * dx + dy * dy
            near = far < best
            best = np.where(near, far, best)
            up, off = np.where(near, along[i], up), np.where(near, dx * np.cos(lean[i]) + dy * np.sin(lean[i]), off)
        thin = 1 - 0.17 * ramp(-turn / 32) * ramp(up / 80)
        sx, sy = FOOT[0] + off / thin, FOOT[1] - up
        bent, alpha = raw.copy(), np.zeros((h, w))
        bent[b:e, a:c] = take(raw, sx, sy)
        alpha[b:e, a:c] = take(ear * ramp((1562 - y) / 18), sx, sy)
        cut(f"donkey-ear-turn-{k:02d}", alpha, FOOT, bent)

    pic = tone(stage(raw)) // 3 * 3
    d = ROOT / "assets/donkey-ear-tail"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    parts, corner = [], None
    for name, alpha, joint in (("up", tail * ramp((1985 - y) / 30), ROOT_OF_TAIL), ("low", tail * ramp((y - 1925) / 30), BEND)):
        a = np.clip(stage(alpha), 0, 1)
        la = Image.merge("LA", (grey(pic), grey(np.where(a < 0.03, 0, a) * 255)))
        box = la.getchannel("A").getbbox()
        la.crop(box).save(d / f"parts/{name}.png", optimize=True)
        p = [round(v) for v in at(joint)]
        part = {"name": name, "file": f"parts/{name}.png", "pin": [p[0] - box[0], p[1] - box[1]]}
        if corner:
            part |= {"parent": "up", "at": [p[0] - corner[0], p[1] - corner[1]], "z": 2}
        else:
            part |= {"at": part["pin"], "z": 1}
            corner = box
        parts.append(part)
    (d / "donkey-ear-tail.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "donkey-ear-tail", "parts": parts}, indent=2) + "\n")

    # The breath: the photo itself, bent a little more each time. The rider's leg and the edge of the saddle stay.
    a, b, c, e = 1512, 1800, 1850, 2214
    gx, gy = x[:, a:c] * np.ones((e - b, 1)), y[b:e] * np.ones((1, c - a))
    held = ramp((gx - np.interp(gy, [1800, 1900, 2000, 2060, 2214], [1590, 1545, 1525, 1545, 1530])) / 60) * ramp((1845 - gx) / 110)
    held = held * ramp((gy - 1805) / 90) * (1 - 0.35 * ramp((gy - 2120) / 90))
    soft = ramp((gx - a) / 10) * ramp((c - gx) / 10) * ramp((gy - b) / 10)
    for k in range(1, 11):
        bent, alpha = raw.copy(), np.zeros((h, w))
        bent[b:e, a:c] = take(raw, gx - 0.62 * k * held * np.clip((gx - 1590) / 90, -0.4, 1), gy - 0.42 * k * held)
        alpha[b:e, a:c] = soft
        cut(f"donkey-ear-breath-{k:02d}", alpha, (a, b), bent)

    # The lid: the fur above the eye comes down over it. The dark line of the lashes stays.
    a, b, c, e = 1890, 1740, 2020, 1840
    gx, gy = x[:, a:c] * np.ones((e - b, 1)), y[b:e] * np.ones((1, c - a))
    xs, top, low = zip(*SLIT)
    t, l = np.interp(gx, xs, top), np.interp(gx, xs, low)
    inside = ramp((gx - 1908) / 12) * ramp((1998 - gx) / 12)
    soft = ramp((gx - a) / 10) * ramp((c - gx) / 10) * ramp((gy - b) / 10) * ramp((e - gy) / 10)
    for k in range(1, 6):
        edge = t + (l + 2 - t) * k / 5 * inside  # where the edge of the lid is now
        start = t - 26
        src = np.where(gy < start, gy, np.where(gy < edge, start + (gy - start) * (t - 1.5 - start) / np.maximum(edge - start, 1), gy))
        shut, alpha = raw.copy(), np.zeros((h, w))
        new = take(raw, gx, src)
        lash = np.exp(-(((gy - edge) / 1.7) ** 2)) * inside * (0.55 + 0.45 * ramp((gx - 1925) / 20) * ramp((1990 - gx) / 20))
        shut[b:e, a:c] = new * (1 - lash) + np.minimum(new, 52) * lash
        alpha[b:e, a:c] = soft
        cut(f"donkey-ear-lid-{k}", alpha, (a, b), shut)


if __name__ == "__main__":
    main()
