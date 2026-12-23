# Cold open, version B: the montage
154 frames, 5.133 s, 1920x1080, 30 fps: the same length, voice and lettering as version A (`edit-cold-open`), so either one fits the timeline. On the board it is `clips/cold-montage`, on the layer above version A; the eye on that clip switches between the two.

**What the user asked for** (23 Dec 2026): "one version with in his quote line starting from everybody want to know part we have part of montages, from my drive with this typography only and then like a monetage of his speech clip + b rolls. guess we'll never know has to be kanye's clip though."

Hard cuts on his words, no two neighbours the same length, nothing but footage and the lettering.

| Frames | He says | Picture | From |
|---|---|---|---|
| 0-8 | everybody | his speech clip | the user's caption-free Grammy clip |
| 9-15 | | the 2005 Grammy audience, Jay-Z applauding | the same clip, 0:19.4 |
| 16-24 | want to | paparazzi scrum at night | `04` 5:02.7 |
| 25-36 | know | the same, closer | `04` 5:03.0 |
| 37-42 | what I | 2009 VMAs: Taylor Swift lifts the award | `23` 0:02.5 |
| 43-49 | would | he is beside her with the microphone | `23` 0:06.9 |
| 50-57 | do | his close-up in sunglasses, pointing | `23` 0:13.7 |
| 58-62 | | Beyoncé gasps | `23` 0:16.0 |
| 63-74 | if I | his speech clip | |
| 75-87 | didn't | tuxedo interview, both hands to his head | `05` 3:49.8 |
| 88-101 | win | he smiles with the Grammy in his hand | the Grammy clip, 0:10.1 |
| 102-153 | (his silence) I guess we'll never know | his speech clip, frame for frame version A | |

- **Lettering:** as in version A, but only one block stands at a time, always on the left: "what I would do" takes the place of "everybody want to know". With two blocks the words ran into his head and the lights in the close-up. "win" and the last line stand on the right, as in A.
- **Words behind people** at the VMAs, the interview and the Grammys: outlines from `u2net_human_seg` (it comes with `hyperframes remove-background`), pulled onto the edges with a guided filter. Over the audience and the scrum the words lie on top.
- **Crops** keep out every channel mark (Recording Academy, CNBC Make It, MTV, Dripped TV). The scrum uses the stretch where the left side stays dark: on the big flashes white words are lost.
- The 720p sources go through the scene's own sharpening network.
- **Sound:** his voice only.

```bash
python3 ../edit-cold-open/scripts/prep_montage.py FOOTAGE_DIR CLIP WORK      # WORK of version A
COOLVETICA=font.otf python3 ../edit-cold-open/scripts/build_montage.py WORK OUT
```
