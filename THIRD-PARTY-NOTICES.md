# Third-party notices

Each picture, model, font and sound from outside this repo, with its source
and licence. Each one must allow commercial use (D1).

| What | Source | Licence | Used in |
|---|---|---|---|
| Picture: "Common skunk - Mephitis mephitica", L. Prang & Co., 1874, colour lithograph (Library of Congress, LCCN 2017660725) | https://commons.wikimedia.org/wiki/File:Common_skunk_-_Mephitis_mephitica_-_E.K._LCCN2017660725.jpg | Public domain (PD-old-100-expired) | `assets/skunk/` |
| Picture: birch leaves on a white background, photo 8236225 by Julia Filirovska (the 3200 px download, cropped) | https://www.pexels.com/photo/8236225/ | Pexels licence | `assets/leaves-birch/` |
| Picture: two dry maple leaves on a white background, photo 5533464 by Oscar Helgstrand (the 2800 px download) | https://www.pexels.com/photo/5533464/ | Pexels licence | `assets/leaves-maple/` |
| Picture: a waterfall in fall woods near Cleveland, Georgia, photo 14067412 by Cole Kitchen (the 4000 px download, cropped to 4:3 and made grey; B-010 also makes a lighter, softer copy, `bg-quiet.png`) | https://www.pexels.com/photo/14067412/ | Pexels licence | `assets/bg-georgia-woods/` |
| Picture: a red sweetgum leaf on wood, photo 41141143 by A G (the 4000 px download) | https://www.pexels.com/photo/41141143/ | Pexels licence | `assets/leaves-sweetgum/` |
| Picture: "Tulip tree leaf", by Stiller Beobachter from Ansbach, Germany (Flickr, 2018), cut out and made grey; B-010 trimmed two dark flaps from its edge and made a small copy for the leaf pile | https://commons.wikimedia.org/wiki/File:Tulip_tree_leaf_-_Flickr_-_Stiller_Beobachter.jpg | CC BY 2.0 (https://creativecommons.org/licenses/by/2.0/) | `assets/leaves-tulip-poplar/` |
| Picture: "Quercus coccinea-Leaf R 148 m1", by Bruce Kirchoff from Greensboro, NC, USA (Flickr, 2015), cut out into three leaves and made grey | https://commons.wikimedia.org/wiki/File:Quercus_coccinea-Leaf_R_148_m1_(23910793320).jpg | CC BY 2.0 (https://creativecommons.org/licenses/by/2.0/) | `assets/leaves-scarlet-oak/` |
| Model: BiRefNet-lite weights and code (ZhengPeng7/BiRefNet_lite, commit aa62cd8), not stored in the repo | https://huggingface.co/ZhengPeng7/BiRefNet_lite | MIT | `bent cut`, `tools/export_birefnet.py` |
| Model: BiRefNet-lite ONNX, 1024 px (rembg release file, same bytes as onnx-community/BiRefNet_lite-ONNX), not stored in the repo | https://github.com/danielgatis/rembg/releases/tag/v0.0.0 | MIT | `bent cut mask --size 1024` |
| Code: the resize, blur, max filter and polygon fill of Pillow 13.0 (`src/libImaging`), written again in Rust | https://github.com/python-pillow/Pillow | MIT-CMU (HPND) | `src/cut/pil.rs` (`bent cut`, `bent backdrop`) |
| Code: mozjpeg (a fork of libjpeg-turbo), built into `bent` by the `mozjpeg` crate. This software is based in part on the work of the Independent JPEG Group. | https://github.com/mozilla/mozjpeg | IJG, BSD-3-Clause, zlib | `bent cut` |
| Library: ONNX Runtime 1.32.0, loaded at run time from the Python venv, not stored in the repo | https://github.com/microsoft/onnxruntime | MIT | `bent cut mask` |
| Picture: Kurdish Man smoking a pipe by Max Karl Tilke (1920; National Museum of Georgia), 538 x 881 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Kurd_Man.png | Public domain | `assets/kurd-man/` |
| Picture: Bald Eagle (PSF) by Pearson Scott Foresman, 1280 x 1175 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Bald_Eagle_(PSF).png | Public domain | `assets/bald-eagle/` |
| Picture: Deer (PSF) by Pearson Scott Foresman, 1920 x 1566 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Deer_(PSF).png | Public domain | `assets/deer/` |
| Picture: Dove (PSF) by Pearson Scott Foresman, 1920 x 1747 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Dove_(PSF).png | Public domain | `assets/dove/` |
| Picture: Eagle (PSF) by Pearson Scott Foresman, 1920 x 1584 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Eagle_(PSF).png | Public domain | `assets/eagle/` |
| Picture: Fawn (PSF) by Pearson Scott Foresman, 1920 x 1639 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Fawn_(PSF).png | Public domain | `assets/fawn/` |
| Picture: Flying Squirrel (PSF) by Pearson Scott Foresman, 1280 x 993 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Flying_Squirrel_(PSF).png | Public domain | `assets/flying-squirrel/` |
| Picture: Fox (PSF) by Pearson Scott Foresman, 1920 x 743 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Fox_(PSF).png | Public domain | `assets/fox/` |
| Picture: Opossum (PSF) by Pearson Scott Foresman, 1920 x 934 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Opossum_(PSF).png | Public domain | `assets/opossum/` |
| Picture: Oriole (PSF) by Pearson Scott Foresman, 960 x 1071 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Oriole_(PSF).png | Public domain | `assets/oriole/` |
| Picture: Otter (PSF) by Pearson Scott Foresman, 1920 x 1810 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Otter_(PSF).png | Public domain | `assets/otter/` |
| Picture: Owl (PSF) by Pearson Scott Foresman, 1920 x 2361 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Owl_(PSF).png | Public domain | `assets/owl/` |
| Picture: Pig (PSF) by Pearson Scott Foresman, 1280 x 823 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Pig_(PSF).png | Public domain | `assets/pig/` |
| Picture: Pigeon (PSF) by Pearson Scott Foresman, 1280 x 1082 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Pigeon_(PSF).png | Public domain | `assets/pigeon/` |
| Picture: Puma (PSF) by Pearson Scott Foresman, 1920 x 1648 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Puma_(PSF).png | Public domain | `assets/puma/` |
| Picture: Squirrel (PSF) by Pearson Scott Foresman, 1920 x 993 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Squirrel_(PSF).png | Public domain | `assets/squirrel/` |
| Picture: Thrasher (PSF) by Pearson Scott Foresman, 1920 x 1454 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Thrasher_(PSF).png | Public domain | `assets/thrasher/` |
| Picture: Turkey Buzzard (PSF) by Pearson Scott Foresman, 1920 x 3107 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Turkey_Buzzard_(PSF).png | Public domain | `assets/turkey-buzzard/` |
| Picture: Woodchuck (PSF) by Pearson Scott Foresman, 1920 x 1403 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Woodchuck_(PSF).png | Public domain | `assets/woodchuck/` |
| Picture: Woodcock (PSF) by Pearson Scott Foresman, 1280 x 1399 px; `bent cut` (B-020) cut the figure out of it, cut it into parts and made them black and white. Checked: not AI-made | https://commons.wikimedia.org/wiki/File:Woodcock_(PSF).png | Public domain | `assets/woodcock/` |

## Credits for CC BY pictures

A video that shows a CC BY picture must credit it, for example in the
YouTube description: the title, the author, the source link and the
licence, and that we changed it (cut out and made grey).
