#!/usr/bin/env python3
"""Cut one picture into paper parts and write a rig file.

Run it with the shared venv: ~/.cache/bentfables/venv/bin/python tools/cut.py

`bent cut mask|parts|sheet <figure>` (src/cut/, B-012) is the Rust copy of
this tool. It makes the same files. Change both, or only the Rust one when
this file is gone.

The steps, for a figure folder assets/<figure>/:

1. mask    The model (BiRefNet-lite, MIT, D1) finds the figure. Writes
           mask.png (full size) and preview.png (small, with a grid in
           picture pixels, for Claude to read).
2. Claude  writes cut.json: the source picture, and each part as a polygon
           in picture pixels, with its parent and its pin. A part with
           "shape" instead of "polygon" is a plain paper shape (an open
           mouth): a polygon in picture pixels and a "grey". An optional
           "trim" list holds polygons that are cut away from the figure.
3. parts   Cuts each part at full size with a crisp paper edge and a pad at
           the joints, makes it black and white, and writes parts/*.png and
           <figure>.rig.json (plan/format.md).
4. sheet   Writes sheet.png: the parts put back together, with the pins
           marked, to check the cut.

The same input always makes the same files: no randomness, a fixed thread
count for the model, and PNG files without time stamps.
"""

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

Image.MAX_IMAGE_PIXELS = 60_000_000

MODELS = Path.home() / ".cache/bentfables/models"
# BiRefNet-lite (MIT, D1) at two input sizes. The 1024 px file is the
# published one: onnxruntime needs about 3.5 GB of RAM for it (measured),
# over the laptop limit, so use it only for one picture at a time when
# nothing else runs. The 512 px file comes from tools/export_birefnet.py;
# the mask step needs 1.2 GB of RAM with it (measured).
MODEL_FILES = {
    512: {"file": "birefnet-lite-512.onnx", "sigmoid": False,
          "sha256": "a52c9f4836f3e6f5a6c24c2f31c1174e9fbfee5e8a93ade238d7a22c8529e5b1",
          "how": "run tools/export_birefnet.py (see its doc comment)"},
    1024: {"file": "birefnet-general-lite.onnx", "sigmoid": True,
           "sha256": "5600024376f572a557870a5eb0afb1e5961636bef4e1e22132025467d0f03333",
           "how": "download it (224 MB) from https://github.com/danielgatis/"
                  "rembg/releases/download/v0.0.0/"
                  "BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx"},
}
PREVIEW_W = 1000     # width of preview.png and sheet.png
THREADS = 4          # fixed, so that the model gives the same mask each run


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_source(cut, figure_dir):
    path = Path(os.path.expanduser(cut["source"]["path"]))
    if not path.is_absolute():
        path = figure_dir / path
    want = cut["source"].get("sha256")
    if want and sha256(path) != want:
        sys.exit(f"{path}: the sha256 is not the one in cut.json")
    return Image.open(path).convert("RGB")


# ---------------------------------------------------------------- mask

def cmd_mask(args):
    figure_dir = Path(args.figure)
    cut = json.loads((figure_dir / "cut.json").read_text())
    img = load_source(cut, figure_dir)

    size = args.size
    spec = MODEL_FILES[size]
    model = MODELS / spec["file"]
    if not model.exists():
        sys.exit(f"No model at {model}: {spec['how']}")
    if sha256(model) != spec["sha256"]:
        print(f"warning: {model} is not the file that was tested "
              f"(sha256 differs), so the mask can differ", file=sys.stderr)
    import onnxruntime as ort
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = THREADS
    opts.inter_op_num_threads = 1
    opts.enable_cpu_mem_arena = False   # keeps the peak RAM lower
    sess = ort.InferenceSession(str(model), opts, providers=["CPUExecutionProvider"])

    small = img.resize((size, size), Image.Resampling.LANCZOS)
    x = np.asarray(small, dtype=np.float32) / 255.0
    x = (x - (0.485, 0.456, 0.406)) / (0.229, 0.224, 0.225)
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    out = sess.run(None, {sess.get_inputs()[0].name: x})[0][0, 0]
    del sess
    prob = 1.0 / (1.0 + np.exp(-out)) if spec["sigmoid"] else out
    m = Image.fromarray(np.clip(prob * 255 + 0.5, 0, 255).astype(np.uint8), "L")
    m = m.resize(img.size, Image.Resampling.BICUBIC)
    m.save(figure_dir / "mask.png", optimize=True)
    write_preview(img, m, figure_dir / "preview.png", args.grid)
    print(f"wrote {figure_dir/'mask.png'} {img.size} and preview.png")


def font(px):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", px)
    except OSError:
        return ImageFont.load_default()


def write_preview(img, mask, out, grid):
    """A small picture with the mask's edge and a grid in picture pixels."""
    k = PREVIEW_W / img.width
    size = (PREVIEW_W, round(img.height * k))
    p = img.convert("L").resize(size, Image.Resampling.BILINEAR).convert("RGB")
    ms = mask.resize(size, Image.Resampling.BILINEAR)
    # Dim the background, so that the figure stands out.
    bg = np.asarray(ms) < 128
    a = np.asarray(p).copy()
    a[bg] = (a[bg] * 0.35 + 165).astype(np.uint8)
    p = Image.fromarray(a)
    d = ImageDraw.Draw(p)
    f = font(11)
    for gx in range(0, img.width, grid):
        d.line([(gx * k, 0), (gx * k, size[1])], fill=(0, 140, 255), width=1)
        d.text((gx * k + 2, 2), str(gx), fill=(0, 90, 200), font=f)
    for gy in range(0, img.height, grid):
        d.line([(0, gy * k), (size[0], gy * k)], fill=(0, 140, 255), width=1)
        d.text((2, gy * k + 2), str(gy), fill=(0, 90, 200), font=f)
    p.save(out, optimize=True)


# ---------------------------------------------------------------- parts

def polygon_mask(size, pts, pad):
    """A hard mask of a polygon, grown by `pad` px on each side."""
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    return grow(m, pad)


def grow(m, pad):
    """Grow a hard mask by `pad` px."""
    if pad <= 0:
        return m
    if pad < 6:
        return m.filter(ImageFilter.MaxFilter(2 * pad + 1))
    b = m.filter(ImageFilter.BoxBlur(pad))
    return b.point(lambda v: 255 if v > 0 else 0)


def crisp(alpha, smooth):
    """Hard paper edge: smooth the jaggies, threshold, then a 1 px soft rim."""
    if smooth > 0:
        alpha = alpha.filter(ImageFilter.GaussianBlur(smooth))
    hard = alpha.point(lambda v: 255 if v >= 128 else 0)
    # A very small blur gives an anti-aliased edge that is still crisp.
    return hard.filter(ImageFilter.GaussianBlur(0.6))


def to_grey(rgb, alpha, levels):
    """Black and white with BT.709 weights, stretched inside the figure."""
    a = np.asarray(rgb, dtype=np.float32)
    y = a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722
    inside = np.asarray(alpha) > 128
    lo, hi = np.percentile(y[inside], levels) if inside.any() else (0, 255)
    y = np.clip((y - lo) * (255.0 / max(hi - lo, 1.0)), 0, 255)
    return Image.fromarray((y + 0.5).astype(np.uint8), "L")


def cmd_parts(args):
    figure_dir = Path(args.figure)
    cut = json.loads((figure_dir / "cut.json").read_text())
    img = load_source(cut, figure_dir)
    mask = Image.open(figure_dir / "mask.png").convert("L")
    assert mask.size == img.size, "mask.png does not fit the picture: run mask"
    # "trim": polygons in picture pixels that are cut away from the figure,
    # as with scissors (for example to round a sharp lip). No new pixels.
    if cut.get("trim"):
        d = ImageDraw.Draw(mask)
        for pts in cut["trim"]:
            d.polygon([tuple(p) for p in pts], fill=0)
    opt = cut.get("options", {})
    pad_frac = opt.get("pad", 0.01)          # pad at each joint, part length
    smooth = opt.get("smooth", 2.0)          # px of blur before threshold
    rim = opt.get("rim", 0)                  # white paper rim in px
    levels = opt.get("levels", [1, 99])      # percentiles for black, white

    # Black and white for the whole figure at once, so parts match.
    fig_alpha = mask.point(lambda v: 255 if v >= 128 else 0)
    grey = to_grey(img, fig_alpha, levels)
    del img

    names = [p["name"] for p in cut["parts"]]
    # Shape parts are plain paper, not cut from the picture.
    shapes = [p for p in cut["parts"] if "shape" in p]
    cut_parts = [p for p in cut["parts"] if "shape" not in p]
    parts_dir = figure_dir / "parts"
    parts_dir.mkdir(exist_ok=True)
    rig_parts = []
    # The polygons without pads. One part may say "polygon": "rest": it
    # gets all of the figure that no other polygon has (often the body).
    plain = {}
    for part in cut_parts:
        if part["polygon"] != "rest":
            plain[part["name"]] = np.asarray(polygon_mask(mask.size, part["polygon"], 0))
    union = np.zeros(mask.size[::-1], np.uint8)
    for m_ in plain.values():
        union = np.maximum(union, m_)
    for part in cut_parts:
        if part["polygon"] == "rest":
            plain[part["name"]] = 255 - union
    zs = {p["name"]: p.get("z", i) for i, p in enumerate(cut["parts"])}
    fig_box = fig_alpha.getbbox()

    for part in cut_parts:
        z = zs[part["name"]]
        if part["polygon"] == "rest":
            length = max(fig_box[2] - fig_box[0], fig_box[3] - fig_box[1])
        else:
            xs = [q[0] for q in part["polygon"]]; ys = [q[1] for q in part["polygon"]]
            length = max(max(xs) - min(xs), max(ys) - min(ys))
        pad = part.get("pad_px", max(1, round(length * pad_frac)))
        # The part grows past its cut lines by the pad, so no gap shows when
        # a part above it turns. It grows only under the parts above it
        # (higher z), never over a part below it. The figure's own edge
        # stays where it is.
        own = Image.fromarray(plain[part["name"]])
        grown = np.asarray(grow(own, pad))
        below = np.zeros_like(grown)
        for other in cut_parts:
            if zs[other["name"]] < z:
                below = np.maximum(below, plain[other["name"]])
        region = np.where(below > 0, plain[part["name"]], grown)
        alpha = Image.fromarray(np.minimum(np.asarray(mask), region))
        alpha = crisp(alpha, smooth)
        box = alpha.getbbox()
        if box is None:
            sys.exit(f"part {part['name']}: nothing inside the mask")
        m = rim + 4
        box = (max(box[0] - m, 0), max(box[1] - m, 0),
               min(box[2] + m, mask.size[0]), min(box[3] + m, mask.size[1]))
        a = alpha.crop(box)
        g = grey.crop(box)
        if rim > 0:
            # Paper rim: white paper shows around the ink.
            outer = crisp(a.filter(ImageFilter.MaxFilter(2 * rim + 1)), 0)
            white = Image.new("L", a.size, 255)
            g = Image.composite(g, white, a)
            a = outer
        out = Image.merge("LA", (g, a))
        fname = f"parts/{part['name']}.png"
        out.save(figure_dir / fname, optimize=True)

        parent = part.get("parent")
        if parent is not None and parent not in names:
            sys.exit(f"part {part['name']}: no parent {parent}")
        pin = part.get("pin")
        rig_parts.append({
            "name": part["name"],
            "file": fname,
            "parent": parent,
            "z": part.get("z", z),
            # Where the part's image sits in the picture (top left).
            "offset": [box[0], box[1]],
            "size": [box[2] - box[0], box[3] - box[1]],
            # The pin in the part's own image pixels, and the same point in
            # the parent's image pixels.
            "pin": None if pin is None else [pin[0] - box[0], pin[1] - box[1]],
            "pin_picture": pin,
        })
        print(f"{fname}: {out.size[0]}x{out.size[1]}, pad {pad} px")

    by_name = {p["name"]: p for p in rig_parts}
    for p in rig_parts:
        if p["parent"] and p["pin_picture"]:
            q = by_name[p["parent"]]
            p["pin_parent"] = [p["pin_picture"][0] - q["offset"][0],
                               p["pin_picture"][1] - q["offset"][1]]
        else:
            p["pin_parent"] = None

    covered = np.maximum.reduce(list(plain.values()))
    lost = (np.asarray(fig_alpha) > 0) & (covered == 0)
    lost_pct = 100.0 * lost.sum() / max((np.asarray(fig_alpha) > 0).sum(), 1)
    print(f"figure pixels outside every part: {lost_pct:.2f}%")

    # The rig in the format of plan/format.md ("bentfables-rig 1"). The
    # figure's own space is the source picture: a root's `at` is its pin
    # in picture pixels.
    out_parts = []
    for p in sorted(rig_parts, key=lambda p: p["z"]):
        pin = p["pin"]
        if pin is None:     # a root without a pin turns on its centre
            pin = [p["size"][0] // 2, p["size"][1] // 2]
        q = {"name": p["name"], "file": p["file"]}
        if p["parent"]:
            q["parent"] = p["parent"]
        q["pin"] = pin
        q["at"] = p["pin_parent"] if p["parent"] else \
            [p["offset"][0] + pin[0], p["offset"][1] + pin[1]]
        q["z"] = p["z"]
        out_parts.append(q)
    # A shape uses its parent's picture pixels: pin and at are (0, 0).
    for s_ in shapes:
        par = by_name.get(s_.get("parent"))
        if par is None:
            sys.exit(f"shape {s_['name']}: it needs a parent part")
        ox, oy = par["offset"]
        pts = [[x - ox, y - oy] for x, y in s_["shape"]]
        out_parts.append({"name": s_["name"],
                          "shape": {"kind": "polygon", "points": pts},
                          "grey": s_.get("grey", 0.0), "parent": par["name"],
                          "pin": [0, 0], "at": [0, 0], "z": zs[s_["name"]]})
    out_parts.sort(key=lambda q: q["z"])
    rig = {"format": "bentfables-rig 1", "name": cut["figure"], "parts": out_parts}
    rig_path = figure_dir / f"{cut['figure']}.rig.json"
    rig_path.write_text(json.dumps(rig, indent=2) + "\n")
    print(f"wrote {rig_path}")


def place(rig):
    """The top left corner of each part at rest, in the figure's space."""
    parts = {p["name"]: p for p in rig["parts"]}
    pos = {}

    def at(name):
        if name not in pos:
            p = parts[name]
            ax, ay = p.get("at", [0, 0])
            if p.get("parent"):
                px, py = at(p["parent"])
                ax, ay = ax + px, ay + py
            pos[name] = (ax - p["pin"][0], ay - p["pin"][1])
        return pos[name]

    for n in parts:
        at(n)
    return pos


# ---------------------------------------------------------------- sheet

def cmd_sheet(args):
    """The parts put back together at rest, pins in red, and each part apart."""
    figure_dir = Path(args.figure)
    rig_path, = figure_dir.glob("*.rig.json")
    rig = json.loads(rig_path.read_text())
    pos = place(rig)
    ims = {p["name"]: Image.open(figure_dir / p["file"])
           for p in rig["parts"] if "file" in p}
    W = max(pos[n][0] + im.width for n, im in ims.items())
    H = max(pos[n][1] + im.height for n, im in ims.items())
    k = PREVIEW_W / W
    size = (PREVIEW_W, round(H * k))
    whole = Image.new("RGB", size, (150, 150, 150))
    thumbs = []
    for p in sorted(rig["parts"], key=lambda p: p.get("z", 0)):
        if p["name"] not in ims:
            continue
        im = ims[p["name"]]
        sw = max(1, round(im.width * k)); sh = max(1, round(im.height * k))
        small = im.convert("LA").resize((sw, sh), Image.Resampling.LANCZOS)
        g, a = small.split()
        whole.paste(g.convert("RGB"), (round(pos[p["name"]][0] * k),
                                       round(pos[p["name"]][1] * k)), a)
        thumbs.append((p, small))
    d = ImageDraw.Draw(whole)
    f = font(12)
    for p in rig["parts"]:
        if p["pin"]:
            x = (pos[p["name"]][0] + p["pin"][0]) * k
            y = (pos[p["name"]][1] + p["pin"][1]) * k
            d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(255, 0, 0), width=2)
            d.text((x + 6, y - 6), p["name"], fill=(200, 0, 0), font=f)
    # Each part apart, on a row below, with its outline box.
    row_h = 180
    strip = Image.new("RGB", (PREVIEW_W, row_h), (150, 150, 150))
    x = 4
    for p, small in thumbs:
        s = min(1.0, (row_h - 20) / small.height, 240 / small.width)
        t = small.resize((max(1, round(small.width * s)), max(1, round(small.height * s))))
        g, a = t.split()
        if x + t.width > PREVIEW_W:
            break
        strip.paste(g.convert("RGB"), (x, 16), a)
        ImageDraw.Draw(strip).rectangle([x, 16, x + t.width - 1, 16 + t.height - 1],
                                        outline=(0, 120, 255))
        ImageDraw.Draw(strip).text((x, 1), p["name"], fill=(0, 0, 0), font=f)
        x += t.width + 8
    sheet = Image.new("RGB", (PREVIEW_W, size[1] + row_h), (150, 150, 150))
    sheet.paste(whole, (0, 0))
    sheet.paste(strip, (0, size[1]))
    sheet.save(figure_dir / "sheet.png", optimize=True)
    print(f"wrote {figure_dir/'sheet.png'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("mask", help="find the figure, write mask.png and preview.png")
    a.add_argument("figure", help="the figure folder, e.g. assets/skunk")
    a.add_argument("--grid", type=int, default=250, help="grid step in picture px")
    a.add_argument("--size", type=int, choices=sorted(MODEL_FILES), default=512,
                   help="model input size: 512 (light, default) or 1024 "
                        "(about 3.5 GB of RAM)")
    a.set_defaults(fn=cmd_mask)
    b = sub.add_parser("parts", help="cut the parts of cut.json, write <figure>.rig.json")
    b.add_argument("figure")
    b.set_defaults(fn=cmd_parts)
    c = sub.add_parser("sheet", help="write sheet.png to check the cut")
    c.add_argument("figure")
    c.set_defaults(fn=cmd_sheet)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
