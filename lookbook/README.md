# The lookbook

A lookbook page is a reference for one place. It says what a scene in that
place looks like: the trees, the leaf shapes, the ground, the light and the
water. It also lists the pictures that we cut for the place, with their
sources. Mikey (2026-12-08): not too exact, "just something to pay a bit
of attention to".

## The places

| Place | Page | First used in |
|---|---|---|
| Georgia fall woods | [georgia-fall-woods.md](georgia-fall-woods.md) | The skunk video (B-010) |

## How a scene names its place

The scene format (`plan/format.md`) has no place field, and a reader
refuses unknown fields. So a scene names its place in two other ways:

1. The script that writes the scene (`scenes/<scene>_scene.py`) has a line
   `Place: lookbook/<place>.md` in its doc comment.
2. The lookbook page lists the scenes that use it, in "Used in".

A scene takes its background and its leaves from the assets that the
page lists. It can mix in other parts, but the page is the guide.

## A new place

1. Copy the layout of `georgia-fall-woods.md`: trees, leaf shapes, ground,
   light, water, pictures and sources.
2. Put the research (with links) in the wiki,
   `nowmichaelclark/hub`, `wiki/Bent Fables/`. The page here is short and
   links to it.
3. Find the pictures with the rules of `CLAUDE.md` (D5, D6). Write each
   source in `THIRD-PARTY-NOTICES.md`.
4. Cut leaves and props with `tools/cut.py` into `assets/leaves-<tree>/`
   or `assets/<prop>/`. Put the background in `assets/bg-<place>/`.
5. Add the place to the table above.

## The background folder

`assets/bg-<place>/` holds:

- `backdrop.json`: the source picture (path, URL, page, sha256), the crop
  box in source pixels and the size. Its `how` field says each step.
- `parts/bg.png`: the grey picture at 2880 × 2160, the 4K stage (D9).
- `bg-<place>.rig.json`: a rig with one part, pinned at its top left
  corner. Put it in a scene's cast at `[0, 0]` with the lowest `z`.

B-009 made `parts/bg.png` from `backdrop.json` with a short inline Pillow
script (crop, Lanczos scale, grey). The renderer makes each part grey
anyway. A tool can do this step later (D10: in Rust, with B-012).
