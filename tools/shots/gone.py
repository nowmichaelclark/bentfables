"""Find each thing that comes or goes while it is in the picture, and no cut hides it.

    python3 tools/shots/gone.py scenes/NAME.scene.json CUT CUT ...

CUT is the time of a plain cut in seconds. For each member it reads `fade` and
the outline of its pictures (all its parts, turned and scaled), and the camera.
A member that comes or goes at another time than a cut must be outside of the
frame then. It prints each one that is not, with the time and its place on the stage.
It does not know what covers a thing: look at those places yourself.
"""

import json
import math
import sys
from bisect import bisect_right
from pathlib import Path

from PIL import Image


def value(keys, t, start):
    i = bisect_right([k[0] for k in keys], t + 1e-7) - 1
    if i < 0:
        return start if start is not None else keys[0][1]
    if i + 1 >= len(keys) or keys[i + 1][2] == "step":
        return keys[i][1]
    a, b = keys[i], keys[i + 1]
    u = (t - a[0]) / max(1e-9, b[0] - a[0])
    u = u * u * (3 - 2 * u) if b[2] == "inout" else u
    pair = isinstance(a[1], list) or isinstance(b[1], list)
    p, q = (v if isinstance(v, list) or not pair else [v, v] for v in (a[1], b[1]))
    return [x + (y - x) * u for x, y in zip(p, q)] if pair else p + (q - p) * u


def main():
    path = Path(sys.argv[1])
    d = json.loads(path.read_text())
    cuts = [0.0, d["length"], *map(float, sys.argv[2:])]
    by = {}
    for k in sorted(d["keys"], key=lambda k: k["t"]):
        if "part" not in k:
            for c in ("move", "scale", "turn", "fade"):
                if c in k:
                    by.setdefault((k["who"], c), []).append((k["t"], k[c], k.get("ease", "step")))
    cam = {c: [(k["t"], k[c], k.get("ease", "step")) for k in d.get("camera", []) if c in k] for c in ("at", "zoom")}
    boxes, found = {}, 0
    for m in d["cast"]:
        if "on" in m or "run" in m or m.get("depth", 1) == 0:
            continue
        n, rig = m["name"], path.parent / m["rig"]
        if rig not in boxes:
            b = []
            for p in json.loads(rig.read_text())["parts"]:
                if "file" not in p:
                    continue
                w, h = Image.open(rig.parent / p["file"]).size
                x, y = p.get("at", [0, 0])[0] - p["pin"][0], p.get("at", [0, 0])[1] - p["pin"][1]
                b.append((x, y, x + w, y + h))
            if not b:
                boxes[rig] = None
                continue
            boxes[rig] = (min(v[0] for v in b), min(v[1] for v in b), max(v[2] for v in b), max(v[3] for v in b))
        if not boxes[rig]:
            continue
        box, px = boxes[rig], m.get("pin", [0, 0])
        fades = by.get((n, "fade"), [])
        for i, (t, v, e) in enumerate(fades):
            before = fades[i - 1][1] if i else 1
            if (before > 0) == (v > 0) or min(abs(t - c) for c in cuts) < 0.04:
                continue
            q = t - 0.02 if v <= 0 and e == "step" else t + 0.02 if v > 0 and e == "step" else (fades[i - 1][0] if v > 0 else t) if i else t
            s = value(by[n, "scale"], q, m.get("scale", 1)) if (n, "scale") in by else m.get("scale", 1)
            sx, sy = s if isinstance(s, list) else (s, s)
            mv = value(by[n, "move"], q, [0, 0]) if (n, "move") in by else [0, 0]
            r = math.radians(value(by[n, "turn"], q, 0) + 0 if (n, "turn") in by else m.get("turn", 0))
            at, z, dep = value(cam["at"], q, [1440, 1080]), value(cam["zoom"], q, 1), m.get("depth", 1)
            pts = []
            for x in (box[0], box[2]):
                for y in (box[1], box[3]):
                    X, Y = (x - px[0]) * sx, (y - px[1]) * sy
                    X, Y = m["at"][0] + mv[0] + X * math.cos(r) - Y * math.sin(r), m["at"][1] + mv[1] + X * math.sin(r) + Y * math.cos(r)
                    pts.append((1440 + (X - 1440 - (at[0] - 1440) * dep) * z**dep, 1080 + (Y - 1080 - (at[1] - 1080) * dep) * z**dep))
            x0, x1, y0, y1 = (f(p[i] for p in pts) for i in (0, 1) for f in (min, max))
            if x1 > 0 and x0 < 2880 and y1 > 0 and y0 < 2160:
                found += 1
                print(f"{t:7.2f} s  {'comes' if v > 0 else 'goes '}  {n:18s} x {x0:.0f} to {x1:.0f}, y {y0:.0f} to {y1:.0f}")
    print("gone:", found, "things come or go in the picture")


main()
