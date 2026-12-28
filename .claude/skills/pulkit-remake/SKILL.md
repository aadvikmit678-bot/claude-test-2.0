---
name: pulkit-remake
description: Remake any Instagram reel exactly for Pulkit Saini, with his own footage and the reel's own cuts, text, look and music. Use whenever the user drops a reel link for Pulkit, several links one after another, or says "make this exact reel for Pulkit" or "this also". Handles a batch - every link studied with watch-video, remade one after another, all renders handed over together, and the reel's caption pasted under a video when asked.
---

# Remake a reel for Pulkit

What the user asked for, in short: paste a link, get that exact reel with Pulkit in it. Links come one by one or in a pile. Use `/watch-video` on every one. Make them one after another and hand over **all the renders together**. If they say they need the caption for a video, copy it word for word and paste it below that video. The music is the reel's own.

Load `/watch-video`, `/hyperframes` and `/media-use` first. Work in the chat, not with a fleet of agents. Everything below runs from `pulkit-reels/`. `W` is a scratch folder outside the repo.

## 1. Study the link

```bash
python3 -I tools/study.py "<link>" --work "$W"
```

It downloads the reel for private study and writes every frame into labelled sheets, plus `study.json`: size, fps, every cut, black gaps, flashes, the music's hits, the words sung, and the post's caption (`post`). **Read every sheet.** For each shot note what happens, where the person is in frame, which way they face, how the camera moves and how dark it is. Zoom into the text for its font, weight, colour and place. Copy the words exactly.

## 2. Cast Pulkit

Pick one of his moments per shot from `pulkit-broll/catalogue/` (`CATALOGUE.md`, `selects-sheet.jpg`). Match, in this order: what he is doing, how the shot is framed, which way he faces, the camera's move, the light. Match a dark shot with a dark clip where you can. Don't repeat a moment inside a reel, and spread them across a batch.

The reel's words must be true for him. He runs a creative agency and talks about building one in your 20s. If a line isn't true of him, say so and suggest the smallest change.

Get the camera originals for the clips you picked. Several are 4K and 10-bit, so they crop and grade far better than the 1080 copies:

```bash
node ../pulkit-broll/tools/fetch.cjs "$W/orig" --original --only p13,p23
```

## 3. Write `<name>/shots.json`

Copy the newest reel's file. Keep the reel's size, fps and frame count, with each shot's `from` and `to` on the reel's own frames. The keys are explained at the top of `tools/cut.py` and `tools/build.py`. `step` 1 for 30 fps sources and 2 for 60 fps ones plays them slightly slow with no judder. Put the reel's sound in:

```bash
ffmpeg -i source.mp4 -vn -c:a copy <name>/assets/bgm.m4a
```

## 4. Light and colour: normal B-roll only

The user turned down the first `2027-winning` for its "distorted mask effect" and asked for **normal B-rolls**. The people had been cut out and relit to turn bright rooms into night. Never do that again: no cut-outs or masks, no relighting, no mirrored shots, no tint that fakes a light on his face. Real footage, one brightness curve, one grade.

- **Dark reel:** use his naturally dark clips first: the river (p35), the club (p04, p05), the cars (p03, p28, p43, p58), the night stairs (p30), the red light (p22), the watches (p01), the team at night (p29). A bright room gets a plain moody curve and stays brighter than the reel. That is fine.
- `python3 -I tools/tone.py <name> source.mp4` matches each shot's brightness and highlights to the reel's, and `cut.py --tone-only` applies it. His face comes first: when it goes dark, set the shot by hand (`level` about 0.8, `gamma` 1.2 to 1.35) and add `tone_lock`.
- Colour goes in `looks`, which `hyperframes media-treatment` puts on. Shift a colour with curves, never with a hue key (`secondaries`): a key leaves jagged edges in a sky and patches on dark clothes.

## 5. Build, look, fix

```bash
python3 -I tools/cut.py <name> "$W/orig"
python3 -I tools/compare.py <name> source.mp4 clips "$W/a.jpg"
python3 -I tools/build.py <name> --check
cd <name> && node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs render --output renders/look.mp4 --fps FPS --quality draft
python3 -I tools/compare.py <name> source.mp4 <name>/renders/look.mp4 "$W/b.jpg"
```

Compare on the same frame numbers, then look at a frame of every shot at full size: faces too dark, patches in dark clothes and corners, the text's width against the reel's. Anything that looks processed is wrong.

**Read every screen in shot at full size** (laptops, monitors, phones, whiteboards). These go on a public page: a readable chat, email, name or client means a different shot. Selects marked `private` in `selects.json` have one.

## 6. Render, prove, hand over

```bash
python3 -I tools/build.py <name> --render
python3 -I tools/verify.py <name> source.mp4
```

One render at a time. `verify.py` proves the same frames, the same cuts and the sound in sync. Send every finished file of the batch in one go, each with its caption under it when asked. Say once that the music is the reel's own sound: on Instagram, post the `-no-music` copy and pick "Use audio" on that reel, so the sound is licensed and the video joins the trend.

Commit the project without footage, music, the reel or renders (`.gitignore` covers them).
