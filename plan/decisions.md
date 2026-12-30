# Decisions

Only Mikey makes decisions. Each row has his name and the date.

| # | Decision | Who, when |
|---|---|---|
| D1 | Background removal uses BiRefNet (MIT licence), not BRIA RMBG-2.0 (non-commercial licence). Mikey may sell the work later, so every part must be safe for commercial use. | Mikey, 2026-12-07 |
| D2 | The music comes from the Ballad Falls core. In Broken Friends the music will change with the place: a deep cave gets a new song that fits it (Ballad Falls roadmap item 18). | Mikey, 2026-12-07 |
| D3 | The animation work has its own repo, Bent Fables, and not a folder in Broken Friends. YouTube videos come first. Broken Friends cutscenes come later, from the same files. | Mikey, 2026-12-07 |
| D4 | The look: black and white paper cutouts on pins, like the early Monty Python animations ("Sit Up", series 1, episode 1). Splashes of colour may come later. | Mikey, 2026-12-07 |
| D5 | Pictures come from Pexels, Unsplash (the free photos only, not Unsplash+), Wikimedia Commons and Openverse, or from Mikey. | Mikey, 2026-12-07 |
| D6 | No AI-generated pictures. | Mikey, 2026-12-07 |
| D7 | The first videos need no music. Mikey can add music himself when he uploads them to YouTube. The Ballad Falls music (B-002) comes later. | Mikey, 2026-12-07 |
| D8 | Each video has its own feel. The first video is gentle and looks somewhat natural: a skunk lies among fallen leaves, opens its mouth and moves its paws, legs or belly a little. | Mikey, 2026-12-07 |
| D9 | The YouTube videos are 4:3 at 4K, 30 fps, in high quality. The settings are in `tech.md`, "Output", and can change. | Mikey, 2026-12-07 |
| D10 | Tools are written in Rust where a good Rust option exists, to keep them fast and light on the laptop. Python stays only where Rust has no good option. | Mikey, 2026-12-08 |
| D11 | The skunk video uses 30 drawn fps ("Let's stick with 30fps for now"). | Mikey, 2026-12-08 |
| D12 | Puppet keyframes are pose by pose: Mikey pauses the scene, sets the pose of a part, and sets a key at that time. | Mikey, 2026-12-08 |
| D13 | Each joint can have a range of motion (a limit). Claude sets a first limit for each joint of a puppet. Mikey can change, lock or unlock it in puppet mode. Claude learns his limits from his changes. | Mikey, 2026-12-08 |
| D14 | Delete the Python cutting tool `tools/cut.py`: `bent cut` (B-012) makes the same files ("Can delete it"). | Mikey, 2026-12-08 |
| D15 | Bent Fables becomes an app on Mikey's computer, made in Rust, only for cut-out animation. Mikey uses it himself. Claude and the local tools use the same files and commands. | Mikey, 2026-12-08 |
| D16 | Claude sets the first joint limits of a puppet, and Mikey can change them easily in the app. | Mikey, 2026-12-08 |
| D17 | The white hair edge in the skunk v4 video (B-015) is good enough for now. Some white still shows on the fine hairs. Make it better later ("I would love for it to be even better at some point"). | Mikey, 2026-12-09 |
| D18 | A hole under a cut part gets a paper patch. The app picks a first colour from the pixels around the cut, and Mikey can change it. A part can also keep its hole. | Mikey, 2026-12-09 |
| D19 | The app has a joint viewport beside the stage: the picked joint's part up close. | Mikey, 2026-12-09 |
| D20 | The app gets a full timeline under the stage. It shows every key, one joint alone, or one kind of key. | Mikey, 2026-12-10 |
| D21 | When Claude changes a scene that Mikey has open, Claude's version is a separate copy. Mikey can switch between them. | Mikey, 2026-12-10 |
| D22 | Auto-keying is a mode that Mikey turns on and off. When it is off, no pose is saved, and he can move and turn parts freely, also while the scene plays, "so I can just play around". This adds to D12. | Mikey, 2026-12-10 |
| D23 | Mikey can pose the joints in the joint viewport (D19), not only look at them. | Mikey, 2026-12-10 |
| D24 | Done: the timeline rows and `bent scene`. | Mikey, 2026-12-10 |
| D25 | Prose uses American English, as in Ballad Falls, Broken Friends and the hub ("Add it to all three"). Identifiers and data fields keep their spelling. | Mikey, 2026-12-11 |
| D26 | Props (one-part figures, such as the leaves) are picked apart from the puppets, so that "we don't have to press tab hundreds of times". Tab steps through puppets, P through props. | Mikey, 2026-12-16 (the keys: Claude) |
| D27 | A drag in Cast mode while the scene plays records move keys of the whole puppet, "but only if autokeying is turned on". | Mikey, 2026-12-16 |
| D28 | The skunk scene gets no music ("Skip adding music to the skunk scene"). | Mikey, 2026-12-19 |
| D29 | The Rust tool owns the skunk scenes: they are changed with the app and `bent scene`, and `scenes/skunk_scene.py` is gone ("make the rust tool the only owner"). | Mikey, 2026-12-19 |
| D30 | A zoom of the stage stays sharp: the app draws the stage again at the zoom, down to the pictures' own pixels ("sharp zoom is also a good idea"). | Mikey, 2026-12-19 |
| D31 | The app turns and flips a whole cast member ("turn and flip would also be a good idea"). Claude's pick, in Cast mode: R and Shift+R turn it 5 degrees, F flips it. | Mikey, 2026-12-19 (the keys: Claude) |
| D32 | A new background goes into the open scene from the Background panel ("background into the open scene sounds good"). It replaces the old one. | Mikey, 2026-12-19 (the details: Claude) |
| D33 | The app opens a scene from anywhere ("yes, open a scene from anywhere"). Claude's pick: a box under Scene > Open takes a pasted path. | Mikey, 2026-12-19 (the box: Claude) |
| D35 | No grain that changes with each drawing ("We don't need film grain"). The paper grain stays the same in every drawing; the `paper.boil` option of PR 30 is taken out again. | Mikey, 2026-12-19 |
| D36 | Each figure and each background says how it can be used: hide the cut edge of a figure that is "only from the waist up", no vehicles "back and forth" on a road that goes away, and puppets come toward the camera only "if they are orientated that way". The kinds are Claude's pick (`assets/uses.txt`). | Mikey, 2026-12-22 (the kinds: Claude) |
| D37 | A creature moves in the way that fits it, not mostly with a walk cycle. Scenes also use "overhead shots, medium shots, close ups". | Mikey, 2026-12-22 |
| D38 | Pictures can come from any site, not only those of D5: "you can use art, pictures, clip art, etc. just have it be free to use stuff". The licence must allow changes and commercial use. D6 stays. | Mikey, 2026-12-22 |
| D39 | Use real pictures, not drawn shapes, for backgrounds, props and small effects: "I would prefer you not draw things unless you have to as the pictures or art look much better". | Mikey, 2026-12-22 |
| D40 | The goal is "hundreds of short scenes that all rate 9/10 or higher", on a harder scale "where 9/10 is really more like a 6/10". Claude's pick: five marks of 0 to 2, in `tools/shots/README.md`. | Mikey, 2026-12-22 (the marks: Claude) |
| D41 | "Any tools or techniques" that Claude uses go into the app, for "humans using the app" and for Claude (`plan/app-tools.md`). | Mikey, 2026-12-23 |
| D42 | The scene file is the original: sessions "can open and edit scenes in the cloud", with no "large mp4 files" (`plan/scenes.md`). | Mikey, 2026-12-23 |
| D43 | Claude merges its own pull requests when the checks are green: "you don't need to ask me". | Mikey, 2026-12-23 |
| D44 | More scenes that feel natural: a forest, "simple vignettes of every day people". No story is needed. Less "cartoon logic" and fewer jokes; use each puppet and prop "with the grain". The how: `tools/shots/README.md`. | Mikey, 2026-12-23 |
| D45 | The bar is the first skunk (without the man), "at its best" 6/10. Aim for 9/10, at any length, and "iterate on one if it's close". Run all night until Mikey says stop. Make new puppets and props "as you see fit". | Mikey, 2026-12-23 |
| D46 | For now the photos and the finished scenes stay in this repo. Near 5 GB, the finished scenes and their photos move to a second GitHub repo ("let's go ahead and make that the plan for now"). | Mikey, 2026-12-27 (5 GB and the second repo: Claude's idea) |
| D47 | A scene has a story and a character: "I like seeing more of a story, these are like short cartoons, or comic strips. That doesn't mean they need to be funny, they can keep the general mood, but there still needs to be things that happen." And "feel a bit of a character in whatever it is we are watching", also "something simple like a leaf". This changes D44, where no story was needed. The ratings of 65 scenes agree: 16 of the 17 sevens are living animals that do something, and still people average 2.8. | Mikey, 2026-12-30 |

## Decided against

None yet.
