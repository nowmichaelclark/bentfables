"""The water, the boat and the light for scenes/quiet-eel-net (B-055).

    ~/.cache/bentfables/venv/bin/python tools/shots/eelnet.py

It reads two files in ~/.cache/bentfables/sources: `eel-net.jpg` ("Taking Up
the Eel Net", Cleveland Museum of Art 2019.98, CC0, the 3400 x 2272 print
file) and `eel-net-mask.png` (the mask of the boat by `bent cut mask`, of the
box BOAT). It writes, all at the size of the stage and with the pin of [0, 0]:

- `eel-water`: the photo without the boat, filled with the water and the
  shore beside it (D6, D39).
- `eel-boat`: the boat with the two men and their net.
- `eel-sky`: the sky alone, with a soft edge, a little wider than the stage.
- `eel-sun-1` to `-3`: the light places of the photo as white sheets of half
  the size, from left to right, for the morning sun.
- `shore-mist` and `thick-mist`: soft noise only.
- `water-ring` and `net-drop`: a ring on still water and a falling drop,
  light only.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bee import beside, blur  # noqa: E402
from kettle import ramp, write  # noqa: E402

SRC = Path("~/.cache/bentfables/sources").expanduser()
CROP = (150, 0, 3179, 2272)
BOAT = (120, 440)
K = 2880 / (CROP[2] - CROP[0])


def stage(a):
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop(CROP)
    return img.resize((2880, 2160), Image.Resampling.LANCZOS)


def layer(name, grey, alpha):
    la = Image.merge("LA", (Image.fromarray(np.asarray(stage(grey)) // 3 * 3), stage(alpha * 255)))
    la = Image.composite(la, Image.new("LA", la.size, (0, 0)), la.getchannel("A").point(lambda v: 255 if v > 1 else 0))
    box = la.getchannel("A").point(lambda v: 255 if v > 1 else 0).getbbox()
    write(name, la.crop(box), [-box[0], -box[1]])


def main():
    img = Image.open(SRC / "eel-net.jpg").convert("L")
    # The old print is grey: give it back its light and its dark.
    raw = np.asarray(img, float)
    raw = np.clip((raw - 38) * 232 / 150 + 8, 0, 255)
    photo = raw * 0.45 + blur(raw, 1) * 0.55  # half of the grain of the paper
    h, w = photo.shape
    y, x = np.arange(h)[:, None], np.arange(w)[None, :]

    mask = Image.new("L", img.size, 0)
    mask.paste(Image.open(SRC / "eel-net-mask.png").convert("L"), BOAT)
    # The long pole at the right lies on the water. It is not a part of the boat.
    ImageDraw.Draw(mask).polygon([(2513, 1150), (2700, 1140), (2700, 1290), (2484, 1290)], fill=0)
    boat = np.asarray(mask, float) / 255

    page = mask.point(lambda v: 255 if v > 12 else 0)
    for _ in range(3):
        page = page.filter(ImageFilter.MaxFilter(9))
    hole = np.asarray(page) > 0
    wide = page
    for _ in range(2):
        wide = wide.filter(ImageFilter.MaxFilter(9))
    # Take the dust of the old print off the open water.
    calm = np.asarray(img.filter(ImageFilter.MedianFilter(11)), float)
    calm = np.clip((calm - 38) * 232 / 150 + 8, 0, 255)
    dust = (blur(raw, 1) < calm - 30) & ~hole & ((y > 800) | (y < 420)) & ~((x > 2380) & (y < 1330))
    dust = blur(np.asarray(Image.fromarray(dust).convert("L").filter(ImageFilter.MaxFilter(7)), float) / 255, 1)
    photo = photo * (1 - dust) + calm * dust
    # In the hole: the soft tone from beside it, with the grain of open water.
    soft = beside(photo, np.asarray(wide) == 0, (14, 40, 120, 400))
    grain = photo[1950:2206, 300:812] - blur(photo[1950:2206, 300:812], 5)
    soft = soft + np.tile(grain, (10, 8))[:h, :w]
    edge = np.maximum(np.asarray(page.filter(ImageFilter.GaussianBlur(5)), float) / 255, hole)
    # The pole on the water goes on behind the pole of the boat.
    pole = ramp((x - 2425) / 20) * ramp((2580 - x) / 20) * ramp((y - 1140) / 20) * ramp((1300 - y) / 20)
    soft = soft * (1 - pole) + np.roll(photo, (18, -130), (0, 1)) * pole
    water = photo * (1 - edge) + soft * edge
    write("eel-water", Image.fromarray(np.asarray(stage(water)) // 5 * 5), [0, 0])
    layer("eel-boat", photo, boat)

    # The sky, up to a little above the trees, and not behind the roof of the shed.
    top = 1 - ramp((y - 250) / 170)
    a = np.asarray(Image.fromarray((top * np.ones((1, w)) * 255).astype(np.uint8)).resize((3300, round(h * K))), float)
    sky = Image.fromarray(np.clip(blur(photo, 1), 0, 255).astype(np.uint8)).resize((3300, round(h * K)), Image.Resampling.LANCZOS)
    la = Image.merge("LA", (sky, Image.fromarray(a.astype(np.uint8)))).crop((0, 0, 3300, round(425 * K)))
    write("eel-sky", la, [210, 0])

    # The sun: where the photo is light, it grows lighter. From left to right.
    smooth = blur(photo, 3)
    light = ramp((smooth - 70) / 150) * (0.35 + 0.65 * ramp((y - 480) / 260))
    cuts = [ramp((x - m) / 900) for m in (550, 1500)]
    for i, k in enumerate((1 - cuts[0], cuts[0] * (1 - cuts[1]), cuts[1])):
        a = stage(light * k * 0.5 * 255).filter(ImageFilter.GaussianBlur(1)).resize((1440, 1080)).point(lambda v: v // 2 * 2)
        box = a.getbbox()
        white = Image.merge("LA", (Image.new("L", a.size, 255), a)).crop(box)
        write(f"eel-sun-{i + 1}", white, [-box[0], -box[1]])

    # Thin mist: soft noise, much wider than high. No picture in it.
    rng = np.random.default_rng(131)
    mist = np.zeros((260, 1500))
    for size, k in (((3, 7), 1.0), ((5, 14), 0.6), ((9, 30), 0.35)):
        n = Image.fromarray((rng.random(size) * 255).astype(np.uint8)).resize((1500, 260), Image.Resampling.BICUBIC)
        mist += blur(np.asarray(n, float) / 255, 5) * k / 1.95
    v, u = np.mgrid[-1:1:260j, -1:1:1500j]
    mist = ramp((mist - 0.2) / 0.5) * ramp((1 - np.abs(v)) / 0.75) * ramp((1 - np.abs(u)) / 0.3)
    a = Image.fromarray((mist * 225).astype(np.uint8))
    write("shore-mist", Image.merge("LA", (Image.new("L", a.size, 214), a)), [750, 130])

    # Thick mist for the whole view: it is never quite even.
    n = np.zeros((540, 960))
    for size, k in (((3, 4), 1.0), ((6, 8), 0.7), ((12, 14), 0.4)):
        page = Image.fromarray((rng.random(size) * 255).astype(np.uint8)).resize((960, 540), Image.Resampling.BICUBIC)
        n += blur(np.asarray(page, float) / 255, 6) * k / 2.1
    v, u = np.mgrid[-1:1:540j, -1:1:960j]
    n = (0.3 + 0.7 * ramp((n - 0.28) / 0.42)) * ramp((1 - np.abs(u)) / 0.2) * ramp((1 - np.abs(v)) / 0.2)
    a = Image.fromarray((n * 250).astype(np.uint8))
    write("thick-mist", Image.merge("LA", (Image.new("L", a.size, 206), a)), [480, 270])

    # Three low waves, one in the other, seen from the side: light on top, dark below.
    v, u = np.mgrid[-1:1:300j, -1:1:1000j]
    r = np.sqrt(u * u + v * v)
    wave = np.sin((r - 0.4) * np.pi * 7) * ramp((r - 0.3) / 0.25) * ramp((0.98 - r) / 0.16)
    # Never quite even: the light lies on the near side, and small waves break it.
    page = Image.fromarray((rng.random((60, 24)) * 255).astype(np.uint8)).resize((1000, 300), Image.Resampling.BICUBIC)
    wave = blur(wave, 5) * (0.45 + 0.35 * v / np.maximum(r, 1e-6)) * (0.45 + 0.95 * np.asarray(page, float) / 255)
    grey = np.where(wave > 0, 250, 8).astype(np.uint8)
    ring = Image.merge("LA", (Image.fromarray(grey), Image.fromarray((np.clip(np.abs(wave) * np.where(wave > 0, 235, 150), 0, 235)).astype(np.uint8))))
    write("water-ring", ring, [500, 150])
    v, u = np.mgrid[-1:1:80j, -1:1:26j]
    drop = ramp(1.25 - 1.25 * np.sqrt(u * u + (v * (1.25 - 0.4 * v)) ** 2))
    a = Image.fromarray((drop * 250).astype(np.uint8))
    write("net-drop", Image.merge("LA", (Image.new("L", a.size, 255), a)), [13, 74])
    print("wrote eel-water, eel-boat, eel-sky, eel-sun-1 to -3, shore-mist, thick-mist, water-ring, net-drop")


if __name__ == "__main__":
    main()
