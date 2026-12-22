#!/usr/bin/env python3
"""Check that figures and backgrounds are used as assets/uses.txt says.

    python3 tools/uses.py                       # each figure has a line
    python3 tools/uses.py KIND                  # the names of one kind
    $PY -I tools/uses.py SCENE.scene.json...    # the scenes ($PY: puppets.py)

A scene has a problem when it shows the edge of a cut figure, drives a vehicle
across a road that goes away from us, brings a figure toward the camera that
is not drawn from the front, puts feet above the land or a boat above
the water, or moves a figure backwards. The numbers are the rest pose with the
move and scale keys of the whole figure.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = "ground wheels cut perch air water float flat hang plant sprig item place".split()
BOTTOM = 2160  # of the stage


def read():
    figures, grounds = {}, {}
    for n, raw in enumerate((ROOT / "assets/uses.txt").read_text().splitlines(), 1):
        f = raw.split("#")[0].split(":")[0].split()
        if not f:
            continue
        if f[0] in figures or f[0] in grounds:
            sys.exit(f"uses.txt:{n}: {f[0]} is here twice")
        if len(f) == 5 and f[1] == "background" and f[2] in ("across", "away", "none"):
            grounds[f[0]] = (f[2], *(None if v == "-" else int(v) for v in f[3:]))
        elif len(f) in (2, 3) and f[1] in KINDS and f[-1] in (*KINDS, "left", "right", "front", "front-left", "front-right"):
            figures[f[0]] = (f[1], f[2] if len(f) == 3 else "")
        else:
            sys.exit(f"uses.txt:{n}: cannot read this line")
    return figures, grounds


def check_list(figures, grounds):
    names = set(re.findall(r"(?m)^@(\S+)", (ROOT / "assets/puppets.spec.txt").read_text()))
    bad = [f"{n}: no line in assets/uses.txt" for n in sorted(names - set(figures))]
    bad += [f"{n}: in uses.txt, but not in puppets.spec.txt" for n in sorted(set(figures) - names)]
    bad += [f"{d.name}: no background line in assets/uses.txt"
            for d in sorted((ROOT / "assets").glob("bg-*")) if d.name not in grounds]
    print("\n".join(bad) or f"uses: {len(figures)} figures and {len(grounds)} backgrounds OK")
    return len(bad)


def pair(v):
    return v if isinstance(v, list) else [v, v]


def box(rig_path):
    """The figure's paper in its own space: left, top, right, bottom."""
    from PIL import Image

    mask = rig_path.parent / "mask.png"
    if mask.exists():
        return Image.open(mask).convert("L").point(lambda v: 255 * (v > 127)).getbbox()
    xs, ys = [], []
    for p in json.loads(rig_path.read_text())["parts"]:
        shape, at, pin = p.get("shape", {}), p.get("at", [0, 0]), p.get("pin", [0, 0])
        for x, y in shape.get("points", [[0, 0], shape.get("size", [0, 0])]):
            xs.append(x + at[0] - pin[0])
            ys.append(y + at[1] - pin[1])
    return min(xs), min(ys), max(xs), max(ys)


def places(member, keys, b):
    """(t, box on the stage, scale) of a member at each of its own keys."""
    at, (kx, ky), move = member["at"], pair(member.get("scale", 1)), [0, 0]
    sx, sy = kx, ky
    out = []
    for k in sorted(keys, key=lambda k: k["t"]) or [{"t": 0}]:
        move = k.get("move", move)
        if "scale" in k:
            x, y = pair(k["scale"])
            sx, sy = kx * x, ky * y
        x = sorted((at[0] + move[0] + sx * b[0], at[0] + move[0] + sx * b[2]))
        out.append((k["t"], (x[0], at[1] + move[1] + sy * b[1], x[1], at[1] + move[1] + sy * b[3]), sx))
    return out


def check_scene(path, figures, grounds):
    scene, bad = json.loads(path.read_text()), []
    lane, land, water, cast = None, None, None, []
    for n, m in enumerate(scene["cast"]):
        rig = (path.parent / m["rig"]).resolve()
        home = rig.parent.name if rig.parent.name in grounds else rig.name[:-9]
        if home in grounds:
            lane, land, water = grounds[home]
            continue
        keys = [k for k in scene["keys"] if k["who"] == m["name"] and "part" not in k]
        cast.append((m, rig.name[:-9], (m.get("z", 0), n), places(m, keys, box(rig))))
    for m, fig, z, way in cast:
        if fig not in figures:
            continue
        kind, faces = figures[fig]
        say = lambda t, text: bad.append(f"{m['name']} at {t:g} s: {text}")
        seen = [(t, b, s) for t, b, s in way if b[2] > 0 and b[0] < 2880]
        # Keys with the take "camera" hold a camera that moves, so the size and the
        # place on the stage say nothing about how the figure moves.
        if any(k["who"] == m["name"] and k.get("take") == "camera" for k in scene["keys"]):
            continue
        if kind == "cut":
            for t, b, _ in seen:
                hidden = b[3] >= BOTTOM or any(
                    z2 > z and any(c[0] <= b[0] and c[2] >= b[2] and c[1] < b[3] <= c[3] + 5
                                   for _, c, _ in way2) for _, _, z2, way2 in cast)
                if not hidden:
                    say(t, f"its cut edge shows at y {b[3]:.0f}")
                    break
        run = way[-1][1][0] - way[0][1][0]
        steps = [(b[1][0] - a[1][0], a, b) for a, b in zip(way, way[1:])]
        if kind == "wheels" and lane not in (None, "across") and abs(run) > 600:
            say(way[0][0], "it drives across, but this background has "
                + ("no lane" if lane == "none" else "a road that goes away from us"))
        sizes = [abs(s) for _, _, s in way]
        if faces and faces != "front" and max(sizes) > 1.5 * min(sizes):
            say(way[0][0], f"it comes toward us or goes away, but it is drawn facing {faces}")
        line = {"ground": land, "wheels": land, "plant": land, "float": water}.get(kind)
        if line and seen and max(b[3] for _, b, _ in seen) < line - 60:
            say(seen[0][0], f"it is above the {'water' if kind == 'float' else 'land'} (y {line})")
        if kind in ("float", "water") and lane and water is None:
            say(way[0][0], "this background has no water")
        faces = faces.removeprefix("front-")
        if faces in ("left", "right") and kind in ("ground", "wheels", "air", "water", "float"):
            for sign in (1, -1):
                far = sum(d for d, _, b in steps if d * sign > 0 and
                          (b[2] > 0) == ((sign > 0) == (faces == "left")))
                if abs(far) > 500:
                    say(way[0][0], "it moves backwards")
                    break
    for line in bad:
        print(f"{path.name}: {line}")
    return len(bad)


def main():
    figures, grounds = read()
    args = sys.argv[1:]
    if args and args[0] in KINDS:
        print(*[n for n, (kind, _) in figures.items() if kind == args[0]])
    elif args:
        bad = sum(check_scene(Path(a), figures, grounds) for a in args)
        print(f"uses: {len(args)} scenes, {bad} problems")
        sys.exit(bool(bad))
    else:
        sys.exit(bool(check_list(figures, grounds)))


main()
