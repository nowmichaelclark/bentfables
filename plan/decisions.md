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
| D9 | The YouTube videos are 4:3 at 4K, 30 fps, in high quality. Mikey's export settings show the target (`tech.md`, "Output"). The settings can change. | Mikey, 2026-12-07 |
| D10 | Tools are written in Rust where a good Rust option exists, to keep them fast and light on the laptop. Python stays only where Rust has no good option (for example the one-time PyTorch export of a model). | Mikey, 2026-12-08 |
| D11 | The skunk video uses 30 drawn fps ("Let's stick with 30fps for now"). | Mikey, 2026-12-08 |
| D12 | Puppet keyframes are pose by pose: Mikey pauses the scene, sets the pose of a part, and sets a key at that time. | Mikey, 2026-12-08 |
| D13 | Each joint can have a range of motion (a limit). Claude sets a first limit for each joint of a puppet. Mikey can change a limit, lock it or unlock it in puppet mode. Claude and the tools learn his preferences for limits from his changes over time. | Mikey, 2026-12-08 |
| D14 | Delete the Python cutting tool `tools/cut.py`: `bent cut` (B-012) makes the same files ("Can delete it"). | Mikey, 2026-12-08 |
| D15 | Bent Fables becomes an app on Mikey's computer, made in Rust, only for cut-out animation. Mikey uses it himself (cut out a puppet, pick a background from a picture, add several puppets to a scene, change joint limits), and Claude and the local tools use it too, through the same files and commands. Puppet mode is the starting point. | Mikey, 2026-12-08 |
| D16 | Claude sets the first joint limits of a puppet, and Mikey can change them easily in the app. | Mikey, 2026-12-08 |
| D17 | The white hair edge in the skunk v4 video (B-015) is good enough for now. Some white still shows on the fine hairs. Make it better later ("I would love for it to be even better at some point"). | Mikey, 2026-12-09 |
| D18 | A hole under a cut part (for example an arm cut out of the chest) gets a paper patch. The app picks a first colour from the pixels around the cut, and Mikey can change it with a colour picker. A part can also keep its hole ("allowing a hole as well might make sense in some instances"). | Mikey, 2026-12-09 |
| D19 | The app has a joint viewport: a panel beside the 4:3 stage that shows the picked joint's part up close, apart from the scene that plays. | Mikey, 2026-12-09 |
| D20 | The app gets a full timeline under the stage, the full width of the window. It shows every puppet and all their keys. Mikey can show one joint alone, and only its turns, squashes and stretches, or moves. | Mikey, 2026-12-10 |
| D21 | When Claude changes a scene that Mikey has open, Claude's version is a separate copy. Mikey can go back and forth between his version and Claude's easily. | Mikey, 2026-12-10 |
| D22 | Auto-keying is a mode that Mikey turns on and off. When it is off, no pose is saved, and he can move and turn parts freely, also while the scene plays, "so I can just play around". This adds to D12. | Mikey, 2026-12-10 |
| D23 | Mikey can pose the joints in the joint viewport (D19), not only look at them. | Mikey, 2026-12-10 |
| D24 | Tonight's run: split `src/puppet.rs` first, then all the timeline rows and all of Claude's new tools (`bent scene`, live reload, a test that drives the app window). | Mikey, 2026-12-10 |
| D25 | Prose uses American English, as in Ballad Falls, Broken Friends and the hub ("Add it to all three"). Identifiers and data fields keep their spelling. | Mikey, 2026-12-11 |
| D26 | One-part figures (props, such as the leaves) can be picked and posed in the app, apart from the puppets: "a way to differentiate between prop and puppet to where we don't have to press tab hundreds of times when we only want to play with the puppets". Claude's pick: Tab steps through the puppets, P through the props (Shift goes back). A prop shows in the timeline once it has a key. | Mikey, 2026-12-16 (the keys: Claude) |
| D27 | A drag in Cast mode while the scene plays records move keys of the whole puppet (a take, as in Puppet mode), "but only if autokeying is turned on". With auto-key off, or while paused, the drag places the puppet for the whole scene, as before. | Mikey, 2026-12-16 |
| D28 | The skunk scene gets no music ("Skip adding music to the skunk scene"). | Mikey, 2026-12-19 |
| D29 | The Rust tool owns the skunk scenes: they are changed with the app and `bent scene`, and `scenes/skunk_scene.py` is gone ("make the rust tool the only owner"). | Mikey, 2026-12-19 |
| D30 | A zoom of the stage stays sharp: the app draws the stage again at the zoom, down to the pictures' own pixels ("sharp zoom is also a good idea"). | Mikey, 2026-12-19 |
| D31 | The app turns and flips a whole cast member ("turn and flip would also be a good idea"). The keys are Claude's pick: in Cast mode R and Shift+R turn the picked member 5 degrees on its `at`, and F flips it left to right in place. | Mikey, 2026-12-19 (the keys: Claude) |
| D32 | A new background goes into the open scene from the Background panel ("background into the open scene sounds good"). Claude's pick: it takes the place of the old background, or comes in at `z` -1. The panel offers the plain or the quiet copy. | Mikey, 2026-12-19 (the details: Claude) |
| D33 | The app opens a scene from anywhere ("yes, open a scene from anywhere"). Claude's pick: a box under Scene > Open takes a pasted path (quotes, a `file://` link and `~` work), with no new file-picker library. | Mikey, 2026-12-19 (the box: Claude) |
| D35 | No grain that changes with each drawing ("We don't need film grain"). The paper grain stays the same in every drawing; the `paper.boil` option of PR 30 is taken out again. | Mikey, 2026-12-19 |
| D36 | Each figure and each background says how it can be used: hide the cut edge of a figure that is "only from the waist up", no vehicles "back and forth" on a road that goes away, and puppets come toward the camera only "if they are orientated that way". The kinds in `assets/uses.txt` and the check in `tools/uses.py` are Claude's pick. | Mikey, 2026-12-22 (the kinds: Claude) |
| D37 | A creature moves in the way that fits it, not mostly with a walk cycle ("a bit too often you lean towards making creatures have a walk cycle instead of doing some other sort of movement"). Scenes also use "overhead shots, medium shots, close ups". | Mikey, 2026-12-22 |
| D38 | Pictures can come from any site, not only those of D5: "you can use art, pictures, clip art, etc. just have it be free to use stuff". The licence must allow changes and commercial use. D6 stays. | Mikey, 2026-12-22 |
| D39 | Use real pictures, not drawn shapes, for backgrounds, props and small effects: "I would prefer you not draw things unless you have to as the pictures or art look much better". | Mikey, 2026-12-22 |
| D40 | The goal is "hundreds of short scenes that all rate 9/10 or higher", on a harder scale "where 9/10 is really more like a 6/10". Claude's pick: five marks of 0 to 2, in `tools/shots/scores.txt`. | Mikey, 2026-12-22 (the marks: Claude) |

## Decided against

None yet. The technical choices that are not Mikey's decisions are in
`tech.md`.
