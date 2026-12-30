# How to open and change a scene

A scene is a small text file in `scenes/`: `<name>.scene.json`. **That
file is the original** (D42). It names the puppets, the background, the
camera, the keys and the music. A video is only made from it, and never
goes into the repo. So any session, in the cloud or on the laptop, can
open an old scene, change it and make the video again.

## First, in a new session

`cargo build --release` makes `target/release/bent` (about 5 minutes the
first time in the cloud). Nothing else is needed. `ffmpeg` is there.

## The steps

1. **Find it.** `bent scene list` gives each scene, its length and its
   cast. `bent scene list owl` gives the scenes with an owl.
2. **Look.** `bent scenes/shot-owl-moth.scene.json --sheet out/a.png`
   makes 12 frames. `bent scene show <scene>` prints the camera, the cast
   and the keys. `bent scene show <scene> <who>` prints one member only,
   which is better for a big scene.
3. **Try a change in a copy.** Copy the file in `scenes/` to another name,
   or give `--out scenes/<new name>.scene.json` to an edit command. The
   new file must stay in `scenes/`, because it names its puppets from there.
4. **Change it** with `bent scene` (`claude-tools.md`) or in the app. You
   can also edit the text: each cast member and each key is one line.
5. **Check it:** `bent scene check <scene>` and `bent scene doctor <scene>`. Then make the sheet again.
6. **Send the video to Mikey:** `bent <scene> --out out/a.mp4`. The folder
   `out/` is not in git.
7. **Save it:** commit the scene file. Git keeps each older version:
   `git log --oneline -- <scene>` lists them, and
   `git show <commit>:<scene> > scenes/<new name>.scene.json` opens one.

A big change, such as another story, is a new scene with a new name.

## The camera in the app

Click "Camera" in the timeline (or Mode > Camera) and pause. The yellow
frame is what the viewer sees. A drag moves it, and a corner or the mouse
wheel goes closer. Each change sets a mark at the time on the screen.
The marks are the row "Camera" of the timeline: click, drag, Delete, and Z
to undo. A click on the ruler goes to a time. "Near or far" in the panel
sets the depth of the thing that you click. While the scene plays, the
picture is the video.

## What to change for what

| Mikey says | Change |
|---|---|
| "Closer", "too far away" | `bent scene camera add <scene> <time> --at X,Y --zoom Z` |
| "Bigger", "more to the left" | `bent scene cast move <scene> <who> X,Y --scale S` |
| "The background moves too much" | `bent scene cast depth <scene> background 0.2` |
| "He should look up there" | `bent scene key pose` or `key add`, on the head |
| "He should jump", "he shakes" | `bent scene do <scene> <who> hop <time>` |
| "Later", "earlier" | `bent scene key move`, one key at a time |
| "Another puppet" | `bent library find <word>`, then `cast remove` and `cast add` |
| "Not on the beat" | `bent scene beat snap <scene>` |
| "Give him a cat's head" | `bent scene change <scene> man/head cat <time>` |
| "Let them race past the field" | `bent scene cast run <scene> background -900` |
| "Make it rain" | `bent scene effect add <scene> rain 0` |
| "Slower music" | the `music` line: `bpm=80` |

## Near views

For a near view of an animal use the whole photo, with its own ground round
it, not a cutout. A cut edge looks like a mask when it is near. The animal
moves with a wide soft border, and the same photo, out of focus, lies behind
it (`face()` in `tools/shots/hedgehog.py`).

## The scripts in `tools/shots/`

The first 241 scenes (`shot-*`) came from Python scripts. The scripts do
not write over a scene that is there, because an edit would be lost. Do
not use them to change a scene. They stay as examples for new scenes. 14
scenes have no script, or an old one. They work the same, but their camera
is still inside the keys of each member (label `camera`).
