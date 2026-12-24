"""The far boat of scenes/quiet-quay (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/quay.py

`quay-boat` is `sailboat`, small, soft and pale, as far things look in the
haze of the old photo `bg-quay-men`. It always writes the same file.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kettle import ROOT, write  # noqa: E402

if __name__ == "__main__":
    d = ROOT / "assets/sailboat/parts"
    big = max((Image.open(p).convert("LA") for p in sorted(d.glob("*.png"))), key=lambda i: i.width * i.height)
    small = big.resize((round(big.width * 200 / big.height), 200), Image.Resampling.LANCZOS)
    page = Image.new("LA", (small.width + 40, 240), (170, 0))
    page.paste(small, (20, 20))
    grey, alpha = (np.asarray(c.filter(ImageFilter.GaussianBlur(3.2)), float) for c in page.split())
    # The sails catch some light. The hull, at the foot, is dark.
    hull = np.clip((np.arange(240)[:, None] - 196) / 12, 0, 1)
    tone = (150 + 0.22 * grey) * (1 - hull) + 92 * hull
    out = Image.merge("LA", [Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)) for v in (tone, alpha * 0.8)])
    write("quay-boat", out, [page.width // 2, 218])
    print("wrote quay-boat", page.size)
