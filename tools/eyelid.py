#!/usr/bin/env python3
"""Give a figure eyelids, cut from its own fur, so that it can blink (B-056).

    ~/.cache/bentfables/venv/bin/python -I tools/eyelid.py [FIGURE...]

It reads `assets/puppets.lids.txt` (the format is at its top). Run it after
`bent cut joint` or `bent cut parts`, because those write the rig again
without the lids. Nothing is drawn or made up (D6, D39): the lid is a piece
of the parent part, moved over the eye. A second run gives the same files.

The lid is `hidden` at the start and its pin is on the upper edge of the eye.
A blink is: `show` true with `scale` [1, 0.1], `scale` [1, 1] about 0.1 s
later, back to [1, 0.1], then `show` false.
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent


def pts(text):
    return [tuple(float(v) for v in p.split(",")) for p in text.split()]


def lid(line):
    head, shift, outline = (s.strip() for s in line.split(":"))
    shift, dim = [*shift.split(), "1"][:2]
    figure, name, parent, z = head.split()
    d = ROOT / "assets" / figure
    rig_path = d / f"{figure}.rig.json"
    rig = json.loads(rig_path.read_text())
    cut = json.loads((d / "cut.json").read_text())
    part = next(p for p in rig["parts"] if p["name"] == parent)
    k = Image.open(d / "mask.png").width / 1000
    # Where the parent's own picture starts in the whole picture.
    pin = next(p for p in cut["parts"] if p["name"] == parent)["pin"]
    ox, oy = pin[0] - part["pin"][0], pin[1] - part["pin"][1]
    eye = [(x * k - ox, y * k - oy) for x, y in pts(outline)]
    (dx, dy), = pts(shift)
    soft = max(1, round(k / 2))
    x0, y0 = (int(min(p[i] for p in eye)) - 3 * soft for i in (0, 1))
    x1, y1 = (int(max(p[i] for p in eye)) + 3 * soft for i in (0, 1))
    move = (round(dx * k), round(dy * k))
    picture = Image.open(d / part["file"]).convert("LA")
    fur = picture.crop((x0 + move[0], y0 + move[1], x1 + move[0], y1 + move[1]))
    if fur.getchannel("A").getextrema()[0] < 255:
        sys.exit(f"{figure}/{name}: the fur is not all inside {parent}: change dx,dy")
    shape = Image.new("L", fur.size, 0)
    ImageDraw.Draw(shape).polygon([(x - x0, y - y0) for x, y in eye], fill=255)
    out = Image.merge("LA", (fur.getchannel("L").point(lambda v: round(v * float(dim))), shape.filter(ImageFilter.GaussianBlur(soft))))
    file = f"parts/{name}.png"
    out.save(d / file, optimize=True)
    top = min(p[1] for p in eye)
    mid = round(sum(p[0] for p in eye) / len(eye))
    new = {"name": name, "file": file, "parent": parent,
           "pin": [mid - x0, round(top) - y0], "at": [mid, round(top)],
           "z": int(z), "hidden": True}
    rig["parts"] = [p for p in rig["parts"] if p["name"] != name] + [new]
    rig_path.write_text(json.dumps(rig, indent=2) + "\n")
    print(f"{figure}/{name}: {out.width}x{out.height}")


def main():
    only = sys.argv[1:]
    for line in (ROOT / "assets/puppets.lids.txt").read_text().splitlines():
        line = line.split("#")[0].strip()
        if line and (not only or line.split()[0] in only):
            lid(line)


if __name__ == "__main__":
    main()
