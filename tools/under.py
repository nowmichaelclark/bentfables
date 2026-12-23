#!/usr/bin/env python3
"""Fill the place under a moving part with the pixels beside it (B-055).

    ~/.cache/bentfables/venv/bin/python -I tools/under.py FIGURE PART[:down|:near] [PART...]

`bent cut parts` leaves a hole, or one flat grey, under a part that lies on
the body. When the part turns, a crack or a jagged edge shows. This fills that
place in the body with the photo's own pixels from beside the part, mirrored
from its edge, and makes the edge of the part a little soft. Nothing is drawn
or made up (D6, D39). For a figure that stands in its own photo
(own_place.py), because the pixels beside the part can be the ground.
`PART:down` fills from above and below: use it for an arm that lies sideways.
`PART:near` fills only close to the body: use it for a wing that goes past it.
Run it after `bent cut joint` or `bent cut parts`, one time.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from own_place import fill  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    d = ROOT / "assets" / Path(sys.argv[1]).name
    rig_path = d / f"{d.name}.rig.json"
    rig, cut = (json.loads(p.read_text()) for p in (rig_path, d / "cut.json"))
    parts = {p["name"]: p for p in rig["parts"]}
    pins = {p["name"]: p.get("pin") for p in cut["parts"]}
    body = parts["body"]
    img = Image.open(Path(cut["source"]["path"]).expanduser()).convert("L")
    bx, by = (body["at"][i] - body["pin"][i] for i in (0, 1))
    own = Image.open(d / body["file"]).convert("LA")
    grey = np.zeros((img.height, img.width))
    alpha = np.zeros((img.height, img.width))
    grey[by:by + own.height, bx:bx + own.width] = np.asarray(own)[..., 0]
    alpha[by:by + own.height, bx:bx + own.width] = np.asarray(own)[..., 1]
    photo = np.asarray(img, float)
    # The photo gets the tones that `bent cut parts` gave the body.
    see = (alpha > 250) & (grey > 8) & (grey < 247)
    k, c = np.polyfit(photo[see][::97], grey[see][::97], 1)
    photo = np.clip(k * photo + c, 0, 255)
    soft = max(2, round(img.width / 1000))
    for word in sys.argv[2:]:
        name, _, way = word.partition(":")
        p = parts[name]
        file = d / p["file"]
        limb = Image.open(file).convert("LA")
        x0, y0 = (pins[name][i] - p["pin"][i] for i in (0, 1))
        # Only a window round the part, as wide again as the part on each side.
        wx, wy = max(0, x0 - limb.width), max(0, y0 - limb.height)
        window = (slice(wy, y0 + 2 * limb.height), slice(wx, x0 + 2 * limb.width))
        near = photo[window]
        page = Image.new("L", near.shape[::-1], 0)
        page.paste(limb.getchannel("A"), (x0 - wx, y0 - wy))
        # MaxFilter is slow for a big size: small steps give the same square.
        for _ in range(3 * soft):
            page = page.filter(ImageFilter.MaxFilter(3))
        place = np.asarray(page) > 20
        if way == "near":
            reach = Image.fromarray(((alpha[window] > 200) * 255).astype(np.uint8))
            for _ in range(max(1, round(img.width / 130))):
                reach = reach.filter(ImageFilter.MaxFilter(9))
            place &= np.asarray(reach) > 127
        under, base, where = near.copy(), near, place
        if way == "down":
            under, base, where = under.T, base.T, where.T
        for y in np.nonzero(where.any(axis=1))[0]:
            xs = np.nonzero(where[y])[0]
            for run in np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1):
                got = fill(base[y], run)
                if got is not None:
                    under[y, run] = got
        if way == "down":
            under = under.T
        t = np.array(Image.fromarray((place * 255).astype(np.uint8))
                     .filter(ImageFilter.GaussianBlur(soft)), float) / 255
        t[place] = 1
        g, al = grey[window], alpha[window]
        grey[window] = np.where(al > 0, g * (1 - t) + under * t, under)
        alpha[window] = np.maximum(al, t * 255)
        # The part: a step in from its edge, then soft.
        edge = limb.getchannel("A").filter(ImageFilter.MinFilter(2 * soft + 1))
        limb.putalpha(edge.filter(ImageFilter.GaussianBlur(soft)))
        limb.save(file, optimize=True)
        print(f"{d.name}: filled under {name}")
    ys, xs = np.nonzero(alpha > 0)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    out = Image.merge("LA", [Image.fromarray(np.round(v).astype(np.uint8)) for v in (grey, alpha)])
    out.crop(box).save(d / body["file"], optimize=True)
    body["pin"] = [body["at"][0] - box[0], body["at"][1] - box[1]]
    rig_path.write_text(json.dumps(rig, indent=2) + "\n")


if __name__ == "__main__":
    main()
