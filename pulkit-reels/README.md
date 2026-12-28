# Pulkit's reel remakes

A reel link goes in, the same reel with Pulkit in it comes out: same cuts on the same frames, same words, same look, same music.

| Folder | Reel | Line |
| --- | --- | --- |
| `2027-winning` | https://www.instagram.com/reel/DhTxbnFpbl0/ | 2026 was the warm up. / 2027 we are winning. |
| `agency-in-my-20s` | https://www.instagram.com/reel/Df5izdRNwyp/ | Building a creative agency in my 20s |

Each folder is a HyperFrames project. `shots.json` is the whole edit: which of Pulkit's moments stands in for which shot, on which frames, with what light and colour. The steps are in `.claude/skills/pulkit-remake/SKILL.md`, and each tool explains itself at the top of its file:

`study.py` (the reel, frame by frame) → `cut.py` (his shots, plain footage) → `tone.py` (light matched to the reel) → `build.py` (the project, check, render) → `compare.py` and `verify.py` (side by side, then proof).

Pulkit's footage is used as it is: a brightness curve and one grade, no cut-outs, masks or relighting.

Not in the repo: footage, music, the reels themselves and renders. To rebuild one, fetch the originals (`pulkit-broll/tools/fetch.cjs --original`), run `study.py` on the link, copy its sound to `assets/bgm.m4a`, then run `cut.py` and `build.py --render`.
