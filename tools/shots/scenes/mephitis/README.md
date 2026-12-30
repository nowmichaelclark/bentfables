# Working scripts of the skunk film (B-055)

The scene file `scenes/quiet-mephitis.scene.json` is the original. These
scripts made it. They write drafts to `out/` and never to `scenes/`.

- `film.py` puts the whole film together: the walk first, then the shots of
  the skunk, with their order, cuts and still leaves. On 2026-12-30 its result
  was exactly the scene on `main`. Start here to change a cut or the order.
  It reads the walk from `scenes/` and two older states of the scenes from
  git (`ee0936a6` and `fd665795`), so your clone must have these two commits.
- `film_ground.py` is a part of `film.py`: the bare soil between the leaves
  after the walk.
- `second_part.py` made the pictures after the walk: the ground in metres, the
  figure, the leaves, the profile. Its result is older than the film. Use it to
  look up how a thing was made, and do not copy the result.
- `world.py` is a part of `second_part.py`: the horizon and the place of the eye.
- `what_moves.py` lists what still moves in each shot. It writes nothing.
  Give it a scene file, or it reads the film on `main`.

The walk has its own script, `tools/shots/mephitis_walk_scene.py`.

```sh
python3 tools/shots/scenes/mephitis/film.py
python3 tools/shots/scenes/mephitis/what_moves.py out/quiet-mephitis.scene.json
```
