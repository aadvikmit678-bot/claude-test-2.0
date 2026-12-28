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

Pick one of his moments per shot from `pulkit-broll/catalogue/` (`CATALOGUE.md`, `selects-sheet.jpg`). Match, in this order: what he is doing, how the shot is framed, which way he faces, the camera's move, the light. `flip` mirrors a shot; never use it on one with readable words. Don't repeat a moment inside a reel, and spread them across a batch.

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

## 4. Light and colour

- **Dark reel, bright room:** give the shot `relight`. His rooms are mostly white, and darkening the whole frame only turns the walls grey. Relight cuts the people out, takes the room down and keeps the light on his face. Leave screens on with `lights`, using their corners so the glow has the screen's shape. A mic or chair that the cut-out took along looks odd when lit: `hide` it.
- **Otherwise:** `python3 -I tools/tone.py <name> source.mp4` matches each shot's brightness and highlights to the reel's. Set a shot by hand with `tone_lock` when his face goes too dark.
- Colour goes in `looks`, which `hyperframes media-treatment` puts on. Shift a sky with curves, not a hue key: a key leaves a jagged edge across it.

## 5. Build, look, fix

```bash
python3 -I tools/cut.py <name> "$W/orig"
python3 -I tools/compare.py <name> source.mp4 clips "$W/a.jpg"
python3 -I tools/build.py <name> --check
cd <name> && node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs render --output renders/look.mp4 --fps FPS --quality draft
python3 -I tools/compare.py <name> source.mp4 <name>/renders/look.mp4 "$W/b.jpg"
```

Compare on the same frame numbers, then look at the busiest frames at full size: edges round hair, ghosts on fast hands, faces too dark, the text's width against the reel's.

**Read every screen in shot at full size** (laptops, monitors, phones, whiteboards). These go on a public page: a readable chat, email, name or client means a different shot. Selects marked `private` in `selects.json` have one.

## 6. Render, prove, hand over

```bash
python3 -I tools/build.py <name> --render
python3 -I tools/verify.py <name> source.mp4
```

One render at a time. `verify.py` proves the same frames, the same cuts and the sound in sync. Send every finished file of the batch in one go, each with its caption under it when asked. Say once that the music is the reel's own sound: on Instagram, post the `-no-music` copy and pick "Use audio" on that reel, so the sound is licensed and the video joins the trend.

Commit the project without footage, music, the reel or renders (`.gitignore` covers them).
