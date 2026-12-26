"""A chin for the puppet `skunk`, with the mouth shut (B-057).

    python3 tools/shots/skunk_chin.py          writes `skunk-chin` (Pillow and NumPy)

The puppet has a notch between nose and jaw, and a white fleck of a tooth on the
jaw. From very near that looks like an open mouth. This piece lies on the head
(`"on": "skunk/head"`) and has the pixels of the head: head and jaw in one, the
notch and the fleck filled with her own fur from beside them, one calm line from
the nose to the throat, and one dark line where the lips meet. Hide the parts
`jaw` and `mouth` of the puppet under it. `assets/skunk` itself does not change.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent.parent
W, H = 900, 760
# the new line from the nose to the throat, then back inside the head
UNDER = [(34, 412), (48, 422), (64, 437), (82, 456), (104, 477), (134, 499), (170, 519), (212, 538), (262, 556), (316, 571), (368, 586), (412, 602), (452, 622)]
BACK = [(520, 600), (500, 520), (430, 466), (330, 436), (230, 420), (150, 412), (90, 402), (50, 398)]
LIPS = [(62, 432), (92, 444), (126, 455), (166, 465), (210, 471), (254, 472), (292, 467), (322, 458)]


def smooth(points, n=24):
    """A soft line through the points (Catmull-Rom)."""
    p = np.array([points[0], *points, points[-1]], float)
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return [tuple(v) for v in out] + [tuple(p[-1])]


def shape(points, r):
    big = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(big).polygon([(x * 2, y * 2) for x, y in points], fill=255)
    return np.asarray(big.resize((W, H), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(r)), float) / 255


def main():
    parts = {p["name"]: p for p in json.loads((ROOT / "assets/skunk/skunk.rig.json").read_text())["parts"]}
    page = Image.new("LA", (W, H), (0, 0))
    head = Image.open(ROOT / "assets/skunk" / parts["head"]["file"]).convert("LA")
    page.paste(head.crop((0, 0, W, H)), (0, 0))
    jaw = Image.open(ROOT / "assets/skunk" / parts["jaw"]["file"]).convert("LA")
    at = [a - p for a, p in zip(parts["jaw"]["at"], parts["jaw"]["pin"])]
    full = Image.new("LA", (W, H), (0, 0))
    full.paste(jaw, tuple(at))
    page = Image.alpha_composite(page.convert("RGBA"), full.convert("RGBA")).convert("LA")
    g, a = (np.asarray(v, float) for v in page.split())
    # the notch, the lip of the old jaw, the fleck, and the step at the throat: fur from beside them
    solid = np.asarray(Image.fromarray((a > 250).astype("uint8") * 255).filter(ImageFilter.MinFilter(9)), float) / 255
    old = shape([(84, 436), (150, 440), (176, 470), (170, 512), (120, 506), (88, 484)], 5)
    fleck = shape([(172, 488), (222, 488), (226, 536), (180, 536)], 5)
    need = np.maximum(np.maximum(1 - solid, old), fleck)
    fur = np.roll(np.roll(g, -150, 1), 28, 0) * 0.55 + np.roll(np.roll(g, -205, 1), 60, 0) * 0.45
    out = g * (1 - need) + fur * need
    # where the lips meet: one dark line, and a little light on the edge of the lower lip
    line = Image.new("L", (W * 2, H * 2), 0)
    way = smooth(LIPS)
    for i, (p, q) in enumerate(zip(way, way[1:])):
        w = 9 * (1 - i / len(way)) ** 0.6 + 2
        ImageDraw.Draw(line).line([p[0] * 2, p[1] * 2, q[0] * 2, q[1] * 2], fill=255, width=round(w))
    line = np.asarray(line.resize((W, H), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(1.1)), float) / 255
    edge = np.roll(line, 6, 0) * (1 - line) * np.clip((330 - np.arange(W)) / 200, 0, 1)
    out = out * (1 - 0.85 * line) + 16 * edge
    outline = shape(smooth(UNDER) + BACK, 0.9)
    body = shape([(x, y - 14) for x, y in smooth(UNDER)] + [(520, 560), (440, 480), (330, 448), (230, 432), (150, 424), (90, 412)], 8)
    soft = np.maximum(body, outline * np.clip((np.arange(H)[:, None] - 405) / 30, 0, 1))
    alpha = outline * np.clip(soft * 1.15, 0, 1)
    seen = Image.fromarray((alpha * 255).astype("uint8"))
    la = Image.merge("LA", (Image.fromarray(np.clip(out, 0, 255).astype("uint8")), seen))
    box = seen.point(lambda v: 255 if v > 3 else 0).getbbox()
    d = ROOT / "assets/skunk-chin"
    (d / "parts").mkdir(parents=True, exist_ok=True)
    la.crop(box).save(d / "parts/chin.png", optimize=True)
    part = {"name": "chin", "file": "parts/chin.png", "pin": [-box[0], -box[1]], "at": [0, 0], "z": 1}
    (d / "skunk-chin.rig.json").write_text(json.dumps({"format": "bentfables-rig 1", "name": "skunk-chin", "parts": [part]}, indent=2) + "\n")
    print("skunk-chin", box)


if __name__ == "__main__":
    main()
