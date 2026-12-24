#!/usr/bin/env python3
"""The names to put under a video: each CC BY picture in a scene.

    python3 tools/credits.py                       # all quiet scenes
    python3 tools/credits.py quiet-owl-moon ...    # these scenes, to paste

CC BY allows us to use and change a picture if we name its maker, the source,
the licence, and say that we changed it. The other licences that we use
(public domain, CC0, Pexels) do not ask for that. This reads the cast of each
scene and the rows of THIRD-PARTY-NOTICES.md, so the notices must be right. It
stops with an error if a figure has no row or a row has no name that it can
read. Two rows for one picture give one line.
"""

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
AUTHOR = re.compile(r".* by (.+?)(?:, \d+ x \d+ px| \((?:Flickr|iNaturalist)\b)")


def notices():
    """{asset folder: [(what, page, licence)]}"""
    rows = {}
    for line in (ROOT / "THIRD-PARTY-NOTICES.md").read_text().splitlines():
        cells = line.strip().strip("|").split(" | ")
        if len(cells) != 4:
            continue
        what, page, licence, used = (c.strip() for c in cells)
        for folder in re.findall(r"`(assets/[^/`]+)/?", used):
            rows.setdefault(folder, []).append((what, page, licence))
    return rows


def credit(what, page, licence):
    """One line, such as: "Savannah" by Jeff Gunn, CC BY 2.0 (link), changed: page"""
    m = AUTHOR.match(what)
    if not m:
        sys.exit(f"credits: no maker's name in the row of {page}: {what[:90]}")
    name = re.search(r"/File:(.+)\.\w+$", page)
    title = unquote(name[1]).replace("_", " ") if name else what[: m.start(1) - 4].removeprefix("Picture: ")
    kind, _, link = licence.partition(" (")
    link = link.rstrip(")") or f"https://creativecommons.org/licenses/by/{kind.split()[-1]}/"
    return f'"{title}" by {m[1]}, {kind} ({link}), cut out or cropped, made black and white: {page}'


def of_scene(path, rows):
    lines = []
    for member in json.loads(path.read_text())["cast"]:
        rig = os.path.relpath(os.path.normpath(path.parent / member["rig"]), ROOT)
        folder = "/".join(rig.split("/")[:2])
        if folder not in rows:
            sys.exit(f"credits: {path.name}: {folder} has no row in THIRD-PARTY-NOTICES.md")
        for what, page, licence in rows[folder]:
            if not licence.startswith("CC BY"):
                continue
            if "[unverified]" in what:
                print(f"credits: look again at the licence of {page}", file=sys.stderr)
            line = credit(what, page, licence)
            if line not in lines:
                lines.append(line)
    return lines


def main():
    names = [Path(a).name.removesuffix(".scene.json") for a in sys.argv[1:]]
    if any(n.startswith("-") for n in names):
        sys.exit(__doc__)
    paths = [ROOT / f"scenes/{n}.scene.json" for n in names] or sorted((ROOT / "scenes").glob("quiet-*.scene.json"))
    rows, free = notices(), []
    for path in paths:
        if not path.exists():
            sys.exit(f"credits: no scene {path.name}")
        name = path.name.removesuffix(".scene.json")
        lines = of_scene(path, rows)
        if lines:
            print(f"{name}\nPictures:", *lines, sep="\n", end="\n\n")
        else:
            free.append(name)
    if free:
        print("No names needed:", ", ".join(free))


if __name__ == "__main__":
    main()
