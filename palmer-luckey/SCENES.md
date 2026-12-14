# Palmer Luckey edit: scene index

Second pass over the Drive folder "Palmer Lucky", 14 Dec 2026. `CATALOGUE.md` maps the script to clips. This file is the other way round: every file, every scene, and a finder by subject, so any clip can be pulled when a part of the edit is asked for.

**Where the files are**
- All 178 files (34 videos, the voiceover, 139 photos, 4 `sources.txt`) are downloaded to `palmer-src/raw/` (3.1 GB, git-ignored).
- `palmer-src/k/<key>.<ext>` are short-name links to the videos. The keys below are those names; `notes/keys.tsv` maps each key to its Drive name.
- 33 of the 34 videos open. `geo_doc` ("Anduril - The Startup Reshaping Geopolitics.mp4", 187 MB) is still broken (no index). It needs a re-upload.

**How to read the times**
- Times are `m:ss.s` in the source file. A number in brackets is how long the shot runs.
- Shot times come from cut detection, so they are the first frame of the shot.
- `circuit` and `min60_putin` were read every 6 s, so their times are within 3 s.
- Quote times are from the transcripts, within about 1 s.
- Frames checked exactly are in `checks/` (`picks1–10.jpg`). Check any other pick with `tools/footage/picks.py` before cutting to it.

---

## 1. What this pass adds

| # | Find | Where |
|---|---|---|
| 1 | Jake Paul says **"This guy is Tony Stark. Dude, this is Tony Stark right here."** | `secretlab` 2:47.6–2:51.8. Burned subtitle; the picture is a whip-pan across the lobby. Frame proof: `checks/secretlab_tony_stark_subtitle.jpg` |
| 2 | The Tony Stark photo pack's `sources.txt` names the hook as Palmer's line **"Tony Stark, except Tony Stark got out of building weapons and I moved into it."** | Not spoken in any readable file. It needs its own clip, or it goes on screen as type |
| 3 | The cleanest "flip-flops, shorts, Hawaiian shirt" still | Photo `final_palmer/32_…full_body_Hawaiian_shirt_on_stage.jpg`: TED stage, water-lily shirt, khaki shorts, flip-flops, Roadrunner beside him. 1413×2000, no logo, CC BY 2.0 (Steve Jurvetson) |
| 4 | Flip-flops also show in the Shawn Ryan wide shot | `zuck_fired` 3:12.6 and 12:07.6 (lime shirt, chinos, flip-flops, leather chair) |
| 5 | Trae Stephens: "when we started Anduril in 2017, it was kind of **the pariah of Silicon Valley**… incredibly unpopular, and now all of a sudden it's a much cooler place than most places in Silicon Valley" | `edit2` 0:36.8–0:52.7 (he is on camera 0:37.3–0:47.1). Fits "Silicon Valley hated it" |
| 6 | "How do you build an **Apple for defense**?" | `edit2` 0:52.7–0:57.5 |
| 7 | Iron Man lines for a build montage: JARVIS "Shall we start machining the parts?", Tony "Not bad for a bunch of ones and zeros." | `ironman_mk2` 0:15.7 and 0:24.5 |
| 8 | Radio chatter: "Bravo split. Alpha set. One tango west container in the open. Bravo, move out and engage." | `nightvision` 0:00–0:19.8 |
| 9 | "Are you going to be **Batman**, or are you going to be you?" | `billionaires` 1:10.8–1:16.9 |
| 10 | "I have plenty of money. I sold my first company for billions of dollars. I don't need to work. I could retire. I'm not doing any of this for the money." | `china` 10:38.0–10:46 |
| 11 | "Their most powerful weapon is not any bomb or missile or drone." | `rogan` 0:19.8–0:23.6 |
| 12 | A subtitle-free fireball inside the subtitled vlog | `secretlab` 1:46.0–1:46.9. The subtitles return at ~1:47; the "FURY-1" card at 2:57.8 carries one |
| 13 | `edit1`'s voice is FDR's "arsenal of democracy" speech | Lines and times in section 3 |
| 14 | Measured crops | `headset_demo` picture = 1080×770 at y 632. `ironman_cave` and `ironman_mk2` picture = 1920×800 at y 140. `driving` is a full square |
| 15 | Four files are AV1 | `bolt`, `bluechip`, `ironman_cave` (4K) and `jakepaul` (1440p). Transcode to H.264 before editing |
| 16 | The five style references read at 2–10 frames a second | Section 4; sheets in `sheets/dense/` |

New transcripts saved: `edit1`, `edit2`, `ironman_mk2`, `nightvision`. These have no speech (music or effects only): `anduril_16`, `anduril_87`, `drones`, `edit_montage`, `fact`, `montage2`, `jet`, `ironman_cave`, `pinterest_ref`, `ref_1scene`; `furyssv` and `shock_vfx` carry a song.

---

## 2. Finder by subject

### Palmer on camera, by look

| Look | File | Best moments |
|---|---|---|
| Navy-grey Hawaiian shirt with cream ships and red flowers, Anduril lobby (1440p, clean) | `jakepaul` | **Both arms up 0:54.2**; leads up the stairs 0:50.8; gesturing 0:51.9; arms crossed, looking up 2:21.2; arm out 3:06.6 and 5:26.4; close with a Roadrunner behind 3:57.9 (29 s); arms crossed wide 4:38.1; laughing 7:45.7; the Meta answer 8:14.3 (39 s) |
| Same shirt, same day, with subtitles | `secretlab` | Arm out 1:12.0; hand wave 1:37.1; points up 2:15.3; arms crossed 3:12.5; arms out 3:43.1 |
| Pink and purple 80s-pattern shirt | `min60_auto` | **Studio portraits on black: leaning on a Roadrunner 1:23.7 (6.6 s), lying under a Ghost 1:30.3 (6.5 s)**; walking outside, pointing up 9:10.2 (7.6 s); laughing 10:01.2; in his Humvee 10:20.6; black hoodie on the dock 10:37.6 |
| Mint shirt with red hibiscus, library, US flag | `min60_putin` | Face-palm 5:57; both hands up 10:39; arms straight out 20:27; hand to camera 21:15; laughing 23:15–23:21; **both arms wide 32:27**; finger up 42:57; fist 47:27 |
| Black and yellow water-lily shirt, khaki shorts, flip-flops | `ted` | **Full body beside the Roadrunner 0:02.2–0:13.6** (name super from ~0:07); full body 0:38.8 (16 s), 5:47.2 (53 s); with the giant TED letters 7:39.6 (87 s) |
| White bird-print shirt, shorts, flip-flops | `circuit` | Terrace wide 0:57 and 1:27; hallway walk 12:33; campus walk 22:51–23:09; red Autopia car 2:57–4:57; beach house 6:09–7:15 |
| Blue tropical shirt on the patrol boat | `circuit` | At the helm 24:15; smiling in profile 24:39; deck interview 26:21–28:39 |
| Beige Hawaiian shirt | `wsj` | In front of the Fury 1:08.8 (7.1 s) and 1:20.5 (5.7 s); interview 5:20.3–7:43 |
| Orange floral shirt, black Anduril jacket | `bluechip`, `edit1` | Talking 0:02.7–0:49.9; close 1:12.2 (5.4 s); with a laptop 1:21.7–1:32.5; `edit1` 0:41.1 (0.7 s, clean) |
| Cream floral shirt | `edit2` | With his name super 0:07.3 and 0:08.0; with the host by a robot 1:16.4; **laughing, close 1:19.6 (4.1 s)** |
| Lime-green shirt, chinos, flip-flops, dark bar studio | `zuck_fired` | Front 4:26; wide in the chair 3:12.6 and 12:07.6; side profile against the red logo 0:10, 5:30; shrug, palms up 14:30; big gestures 3:10, 5:10, 7:30–7:50 |
| Tan suede jacket, headphones, red curtain | `rogan`, `china` | `rogan` 0:00.0, 0:42.5, 1:15.5, 2:06.6, 3:36.4; `china` is one angle for 14 minutes |
| Cream palm-leaf shirt and the EagleEye helmet | `headset_demo` | Hands on the helmet 0:37; arm out 0:39–0:45; excited 0:51–0:57 (small window, soft) |
| Olive-khaki shirt, grey studio | `billionaires` | Hand on chin 1:03.7; long takes 1:37.1 (44 s) and 3:19.5 (40 s); hand up 5:23.0 |
| Olive jacket, outdoors | `driving` | Waves at the camera 0:00–0:05.6; seated in the Jetson 0:15.9–0:31.9 |
| Stock close-up, blue Hawaiian shirt on green | `secretlab` | 0:25.1 (with a name strap) |

### Young Palmer, Oculus and Facebook

| Beat | Clips |
|---|---|
| Family and childhood | `min60_auto` 7:39.0 family photo in Star Trek shirts |
| The workbench | `min60_auto` 7:43.5 (7.9 s, "Oculus" sign, thumbs up); `wsj` 1:32.5 soldering; `circuit` 5:15 holding a prototype, 5:21 at a desk with a Rift |
| Kickstarter, 2012 | `wsj` 1:31.3 ("My name is Palmer Luckey… designer of the Rift"); `wsj` 1:34.0 prototype sketches |
| In the headset | `min60_auto` 7:51.4 DK1 (6.2 s); photos 25–31, 46 |
| On stage | `min60_auto` 7:57.6 arm up under a giant "oculus" logo (5 s) |
| Facebook buys it | `wsj` 1:35.5 "MARCH 25, 2014 Facebook Buys Oculus for $2 Billion" (7.2 s); `min60_auto` 8:02.6 "oculus from FACEBOOK" display; `circuit` 5:27 press photographers |
| Fame | `min60_auto` 8:06.5 magazine covers (TIME, Forbes, Popular Mechanics); `ted` 2:41.2 covers slide |
| Zuckerberg (real) | `circuit` 5:33 wearing a Rift, smiling; `min60_auto` 8:37.6 on stage under a giant Oculus Go (5.8 s) |
| Zuckerberg (actor) | `socialnet` 0:45.2, 1:30.1, 1:45.2, 1:53.4, 2:09.3, 2:16.3, 2:29.8 |
| Fired | `wsj` 1:42.7 and 1:44.3 "2017 Facebook fires Palmer Luckey"; `circuit` 5:51 CNET headline, 5:57 CNBC Trump-fundraiser headline; `zuck_fired` whole file |
| The comeback | `jakepaul` 8:18.6–8:45.1 "I've ended up working with Meta again"; `zuck_fired` 1:08.2 "I acquired them"; `socialnet` 2:25.6 "I'm coming back for everything" |

### The life

| Thing | Clips |
|---|---|
| Red 1967 Disneyland Autopia car | `circuit` 2:57–4:57 (driving at camera 3:15–3:21; hood POV 3:39, 4:15, 4:21, 4:39) |
| 1985 Humvee | `min60_auto` 10:20.6 (gets in), 10:27.3, 10:29.1 (8.5 s on the street) |
| Mark V patrol boat | `circuit` 0:03–0:45 (aerials), 23:15–26:15 (machine gun against the sun 23:15, at speed 24:45–25:27, flag 28:09) |
| Jetson ONE personal aircraft | `driving` lift-off 0:31.9; **close pass 0:55–0:57**; against clear sky 1:05–1:15 |
| Beach house | `circuit` 6:09–7:15 (teal shag staircase 6:27, anime figurines 6:57) |
| Palm trees at sunset | `circuit` 5:03 |
| Two Black Hawks (framed photo) | `circuit` 24:21 |
| "No open toe shoes" floor sign | `min60_auto` 10:16.9 (3.8 s) |

### Anduril products

| Product | Best clips |
|---|---|
| **Fury** (YFQ-44A) | **`anduril_16` 0:03.4–0:16.1 hangar doors part, head-on with flag (hero)**; `min60_auto` 11:37.4–12:08.1 in the hangar, 12:18.5 frame under a huge flag; `wsj` 1:02.9–1:20.5 in the factory; `jakepaul` 0:24.8 taxi, 0:25.4 flight, 5:37.0–5:47 dusk, runway POV, gear; `secretlab` 2:47.5–3:05.8 and 3:17.2–3:22.3; `montage2` 0:36.6 underside "US AIR FORCE", 0:38.1; `edit_montage` 0:03.4 take-off, 0:15.0 gear and tyre smoke; `edit1` 0:21.3, 0:23.4, 0:41.8; half-scale model `circuit` 11:15, `jakepaul` 0:31.5 and 0:48.0; photos 64, 69, 72 |
| **Roadrunner** | `wsj` 0:00–0:16 full sequence (intercept 0:11.6, lands upright 0:13.4); `min60_auto` 1:36.8–1:52.9 (in clouds 1:52.9, 8.7 s); `drones` whole file (vertical); `fight_unfair` 0:02.4; `montage2` 0:28.5–0:30.2; `jakepaul` 0:15.7–0:16.8; `secretlab` 2:05.3–2:22.8 (air fireball 2:11.5); `circuit` 1:15, 12:57–13:03; `edit2` 0:08.0–0:10.1, 0:52.1 exhaust flame; on the TED stage `ted` 5:31.3 (15.9 s); photo 67 |
| **Bolt / Bolt-M** | `bolt`: clean flights 0:41.2, 0:47.6, 0:48.8, 0:50.4, 0:52.5, 0:54.8, 0:58.3, 1:18.3; dive POV 1:51.7; windscreen shatters 1:59.8; **fireball 2:00.5–2:07.7**. `min60_auto` 3:04.2–3:17.5 (fireball 3:17.5) |
| **Altius-600** | `secretlab` 1:29.5–1:38.3 (map graphic 1:35.0); photo 61 |
| **Barracuda** | `secretlab` 1:48.8 on its stand, 1:50.4 in flight; `edit1` 0:29.8; `jakepaul` 3:04.8 Palmer points at one |
| **Ghost / Ghost-X** | `wsj` 0:28.9–0:37.9; **`min60_auto` 2:17.1 silhouette at sunset (8.8 s)**; `circuit` 12:45, 18:03; `edit_montage` 0:14.2; `ted` 5:30.0; `montage2` 0:17.0; photo 65 |
| **Sentry tower** | `montage2` 0:01.3 on a peak; `wsj` 0:17.9, 2:08.2 sunset, 4:31.6, 6:35.8 (8.8 s); `circuit` 10:57–11:03 desert with solar panels; `secretlab` 1:14.1–1:26.1; `edit1` 0:35.4; `edit2` 0:55.0; photos 63 (night), 68 |
| **Dive-LD / Dive-XL sub** | `min60_auto` 10:45–11:28.8; `wsj` 0:16.1, 0:16.9, 2:07.3, 3:01.9, 3:32.5; `fact` 0:13.5–0:35.5 (CG: hull, barge at sunset 0:24.5, underwater 0:29.2); `fight_unfair` 0:03.8; `montage2` 0:26.4; `edit_montage` 0:05.2; `secretlab` 2:27.8–2:34.7; `ted` 5:23.7; `edit2` 0:00, 0:13.8, 0:26.6 |
| **EagleEye** helmet | `nightvision` whole file (POV); `headset_demo` 0:07–0:21 (POV), Palmer wearing it 0:00–0:06 and 0:23–0:59; `secretlab` 0:51.1–0:57.2, 3:31.7–3:53.8; `jakepaul` 0:22.4, 0:28.8, 7:01.9–7:11.2; `ted` 5:27.9–5:28.9; `fight_unfair` 0:04.8, 0:08.2; `montage2` 0:11.5–0:12.9; `edit_montage` 0:10.8, 0:13.3 |
| **Lattice** | `wsj` 1:55.3 graphic of a soldier commanding helicopter drones (11 s), 2:12.0–2:34.9 map UI; `min60_auto` 3:42.6 wall screen (17.1 s); `montage2` 0:03.3 "Confirm Execute", 0:18.6, 0:34.8 "Hostile"; `edit_montage` 0:04.3 globe; `circuit` 15:27, 16:09–17:51, 18:09; `jakepaul` 0:24.3 "Confirm command taxi"; `edit2` 1:05.1; photo 66 |
| **Pulsar** | `montage2` 0:08.7; `min60_auto` 2:07.9; `circuit` 1:39, 11:33 |
| **Omen** (tail-sitter) | `jakepaul` 0:33.3–0:34.2; `edit_montage` 0:06.2; `edit1` 0:00 |
| Drone swarms | `montage2` 0:07.5, 0:10.1; `min60_auto` 2:14.9, 4:52.0–4:59.9; `edit1` 0:22.7, 0:39.7; `circuit` 14:15 |
| Factories and Arsenal-1 | `fact` 0:00–0:13.5 (CG); `edit1` 0:03.0, 0:27.0, 0:29.1 robot arms; `wsj` 0:25.5 factory with flag; `circuit` 10:45–10:51; `bluechip` laptop line; `min60_auto` 10:11.9–10:14.7; photos 62, 73 |
| HQ, signs, campus | `min60_auto` 6:07.4 ANDURIL sign (7.9 s), 3:59.6 conference room, 5:35.8, 10:04.7 aerial; `wsj` 0:22.1, 0:24.1; `circuit` 9:45–10:15, 22:39–22:45; `secretlab` 0:00.4–0:05.8, 1:01.6–1:02.9; `edit2` 0:03.2–0:03.6, 0:17.6 |

### Explosions and impacts

| Clip | What |
|---|---|
| `bolt` 1:59.8 → 2:00.5–2:07.7 | Windscreen shatters, then a wide fireball over a pickup (4K, no text) |
| `min60_auto` 3:16.5–3:17.5 | The same strike, with the bug top-left |
| `wsj` 0:11.6 (1.8 s) | Roadrunner intercept in the air |
| `drones` 0:14.0 | Intercept, red debris (vertical) |
| `secretlab` 1:40.8–1:46.0 | Shipping containers blown up, four angles |
| `secretlab` 2:11.5 (3.8 s) | Air fireball (subtitled) |
| `circuit` 1:51, 7:51 | Container explosion, desert explosion |
| `fight_unfair` 0:16.7 | Rocket-motor static fire |

### Ready-made cards, headlines and charts

| Card | Clip |
|---|---|
| "$8.48 BILLION, market valuation as of Nov. 27, 2023" | `wsj` 0:41.0 (out of date against the script's $61B) |
| "MARCH 25, 2014 Facebook Buys Oculus for $2 Billion" | `wsj` 1:35.5 |
| "2017 Facebook fires Palmer Luckey" | `wsj` 1:42.7, 1:44.3 |
| CNET "Facebook Reportedly Fired Palmer Luckey for Political Views" | `circuit` 5:51 |
| CNBC Trump-fundraiser headline | `circuit` 5:57 |
| Prime-contractor logos (Northrop Grumman, General Dynamics, Boeing, Lockheed Martin, Raytheon) | `min60_auto` 6:39.8 (6.1 s) |
| Prime-consolidation chart | `wsj` 4:54.8 (25.5 s) |
| Pentagon with Boeing and Northrop logos | `circuit` 8:33 |
| Pentagon | `circuit` 8:09 aerial in a rounded frame; 2:09 satellite graphic |
| Peter Thiel | `circuit` 9:15 holding cash; 9:03 with Elon Musk |
| "Valley of Death" drawing | `circuit` 8:51 |
| Bloomberg "Pentagon Seeks $300 Million… Replicator Drones" | `circuit` 14:21 |
| Bloomberg "Microsoft $22 Billion US Army Deal for HoloLens Advances" | `circuit` 14:45 |
| Protest sign "PRISM… MAVEN… GOOGLE AGAINST HUMANITY!" | `circuit` 14:51; body bags with the Google logo 14:57 |
| Bloomberg "Google Engineers Refused to Build Security Tool…" | `circuit` 17:57 |
| China vs US shipbuilding chart | `circuit` 21:45 |
| China slide ("World's Largest Army, 232x Shipbuilding Capacity") | `ted` 6:39.8 (7.4 s) |
| Taiwan invasion map | `ted` 0:13.6 (20.1 s) |
| "COST-PLUS CONTRACTS" | `wsj` 5:24.9 |
| "FURY-1" HUD card | `secretlab` 2:57.8 (subtitled) |
| "Roadrunner" and "Roadrunner-M" title cards | `secretlab` 2:05.3, 2:22.1 |
| "Bolt-M", DEPLOY, TRACK, STRIKE cards | `bolt` 0:07.9, 0:16.6, 0:36.8, 1:31.0 |

### Tony Stark

| What | Where |
|---|---|
| "This guy is Tony Stark" | `secretlab` 2:47.6–2:51.8 |
| Cave forge | `ironman_cave` hammering 0:06.8–0:09.8; sparks 0:11–0:12.8; **Tony close 0:14.2–0:15.8**; molten pour 0:17.2, 0:21.8; arc reactor 0:23.2; Mark I helmet steaming 0:27.8–0:30.8 |
| Mask with glowing eyes on black, full frame | `ironman_cave` 0:32.2–0:51.6 (the best plate for a Palmer-to-Tony transition) |
| Workshop | `ironman_mk2` hologram monitors 0:05–0:15, 0:29; CNC machining 0:31–0:41; robot arms 0:43–0:51 |
| Tony's first flight, mirrored | `driving` (Palmer flying the Jetson) |
| Gadget talk | `min60_auto` 9:47.2–9:58.4 "I owe that to the James Bond franchise… I'm the wacky gadget man" |
| Superhero lines | `billionaires` 1:10.8 Batman; `jakepaul` 7:01.4 and `secretlab` 3:31.7 "turns soldiers into superheroes" |
| Photos | `Tony_Stark_RDJ_10_best_closeups` (10), `Tony_Stark_Iron_Man_ALL_photos` (30), `final_palmer` 04 and 21 |

### Archive and world

| What | Clips |
|---|---|
| WWII black and white | `bluechip` 0:06.1–0:16.6 (pillarboxed), ENIAC 0:16.6; `edit1` 0:18.5–0:19.9; `circuit` 2:21–2:45, 27:09 |
| Ukraine | `circuit` 13:27–13:51 |
| Chinese warships | `circuit` 20:21, 20:27, 20:45; factory workers 21:03 |
| F-35, MQ-9, F-16, warships | `wsj` 6:28.3, 6:31.4, 4:19.3–4:22.1, 4:12.8; `circuit` 15:39, 20:09 |
| B-2 bomber and blueprints (Northrop) | `shock_vfx` 0:15.0–0:19.2 |

---

## 3. Every file, scene by scene

### Anduril's own footage

**`anduril_16`** · "Video by anduril [0-16s]" · 0:16 · 1916×1080 24 fps · clean, no speech
- 0:00–0:01.7 dark, a bright vertical slit of light.
- 0:01.7–0:03.4 dark floor with sunlight patches.
- **0:03.4–0:12.5 white hangar doors part to show the Fury head-on**, US flag left, black Anduril banner right, engine-test tunnel ring behind.
- 0:12.5–0:16.1 3/4 view of the Fury in the hangar, flag above.

**`anduril_87`** · "Video by anduril [0-8.7s]" · 0:09 · 60 fps · clean
- 0:00–0:06.1 desert terrain from an aircraft, dark wing edge top-left. 0:06.1–0:08.8 Anduril end card.

**`fight_unfair`** · "Anduril Fight Unfair" · 0:31 · 1080p · official spot
- 0:00 hangar doors, flag, banner. 0:02.4 Roadrunner launch with a US flag. 0:03.8 sub underwater. 0:04.8 soldier in red light with EagleEye. 0:06.6 hands on a 3-D map table. 0:08.2 EagleEye thermal HUD ("Ghost-X").
- 0:10.8 quadcopter over a black pickup. 0:14.3 dark factory, cyan-lit machine. 0:15.5 clean room, satellite. 0:16.7 rocket-motor static fire. 0:17.9 marine on a fast-rope. 0:18.5 CH-53K sling-loading a container. 0:19.1 Apache over a canyon. 0:19.9 tan tracked vehicle.
- 0:21.5–0:27.4 pale sky with a tiny aircraft. 0:27.4 end card "Transforming defense capabilities…".
- Audio: FDR, JFK and Reagan speech clips.

**`montage2`** · "anduril montage 2" · 0:39 · 1916×1080 23.976 · clean, music only
- 0:00 sunset clouds. **0:01.3 Sentry on a peak.** 0:02.1 sensor lens, pink sky in the glass. 0:03.3 Lattice "Confirm Execute". 0:04.5 jet low over a slope. 0:05.9 canopy POV over desert.
- **0:07.5 drone swarm over a valley trail.** 0:08.7 blue Pulsar box in a pickup. 0:10.1 swarm dots over pink dusk mountains. 0:11.5 soldier in red light. 0:12.9 EagleEye thermal HUD. 0:15.4 map table. 0:17.0 drone in blue sky. 0:18.6 Lattice markers over green hills.
- 0:20.0 CH-53K rotor. 0:21.4 sling load. 0:22.8 hand opening a rugged case. 0:24.8 soldier on a rugged laptop. 0:26.4 sub underwater. 0:28.5 Roadrunner launch with flag. 0:29.5 missile POV. 0:30.2 rocket trail into clouds.
- 0:32.2 sensor container on a trailer at dusk. 0:33.6 ops room. 0:34.8 Lattice "Change Disposition: Hostile". **0:36.6 Fury underside "US AIR FORCE".** 0:38.1 dark jet over desert.

**`edit_montage`** · "anduril edit montage" · 0:18 · 1280×720 · clean, low resolution
- 0:00–0:03.4 Anduril logo on black. 0:03.4 Fury take-off at dusk. 0:04.3 Lattice globe. 0:05.2 sub. 0:06.2 Omen at night, green lights. 0:09.0 dark aircraft front-on. 0:09.9 black jet with a flare. 0:10.8 EagleEye POV with rifle. 0:11.7 waveform UI. 0:12.5 controller "Select Any Target". 0:13.3 thermal HUD. 0:14.2 Ghost helicopters over hills. 0:15.0–0:18.2 landing-gear close-up, tyre smoke.

**`drones`** · "anduril drones" · 0:17 · vertical 720×1280
- 0:00 Roadrunner on its pad in a red-rock canyon. 0:01.6 nose close-up. 0:03.6 white Nest box. 0:04.5 lid opening. 0:05.3 rising in smoke. 0:06.2 launch, blurred. 0:08.0–0:14.0 flying in grey sky. **0:14.0 intercept, red debris.**

**`fact`** · "anduril fact" · 0:39 · 1916×1080 24 fps · CG of Arsenal-1
- 0:00 factory aerial at sunset. 0:03.5 truck and forklift. **0:09.7 top-down robotic stations with glowing rings.** 0:12.2 wider grid. 0:13.5 hull rings with a US flag. 0:16.8 worker in a hard hat. 0:18.8 sub hull with flag and banner. 0:19.9 sail section. 0:21.7 hull on a transporter. **0:24.5 sub on a barge at sunset.** 0:29.2 sub underwater. 0:35.5 end card.

**`nightvision`** · "anduril night vision demo" · 0:45 · 1916×1080 30 fps · clean
- 0:00–0:03.8 teal night vision over soldiers' shoulders, compass bottom-left. 0:03.8 aim reticle on a person. 0:05.2–0:08.2 reticle ring on a container wall.
- 0:09.8–0:17.2 black-and-white edge-outline view: containers, a person highlighted red.
- 0:18.8–0:26.2 an SUV with a person, Ghost-X camera inset bottom-right.
- **0:27.8–0:41.2 colour thermal (teal and yellow)**: containers, SUV, figures; "Threat Defeated" at 0:39.8.
- 0:42.8 Anduril reticle graphic on white. 0:44.2 "EagleEye — family of warfighter augments" card.
- Audio: radio chatter 0:00–0:19.8 (see section 1).

**`bolt`** · "Introducing Bolt & Bolt-M" · 2:13 · 4K AV1 23.976 · title cards and some captions, music only
- 0:00.8 FPV over desert at sunrise. 0:03.2 drone low over scrub. 0:04.1 drone in hazy sky. 0:05.0 top-down, tiny drone. 0:07.9–0:16.6 "Bolt-M" card. 0:16.6–0:21.4 "DEPLOY" card.
- 0:21.4 soldier in tall grass ("Man-Packable"). 0:26.6–0:31.8 hands assembling (caption). 0:31.8 controller ("Launch From Anywhere"). 0:35.2 hand launch. 0:36.8 "TRACK" card.
- **Clean flights: 0:41.2 (green hills, 3.3 s), 0:47.6 (mesa), 0:48.8 (fast pass), 0:50.4 (low over flats), 0:52.5 (dark ridge at dusk), 0:54.8 (valley, 3.6 s), 0:58.3 (blue sky).** 0:44.5 controller ("Autonomous Waypoint Flight").
- 1:00.6 valley road. 1:02.4 "Select Any Target". 1:06.3 top-down target ring on a car ("Follow"). 1:12.9 "Engage". 1:15.7 vehicle raising dust. 1:18.3 drone over hills (clean). 1:21.8–1:31 top-down vehicle (caption). 1:31.0 "STRIKE" card.
- 1:36.5 top-down drone. 1:39.5 crouched operator ("Attack From Any Angle"). 1:43.9 HUD over landscape. 1:45.1 drone underside ("Initiate Autonomous Strike"). 1:50.9 thumb on the controller. **1:51.7 dive POV.** 1:54.5 drone in sky. 1:56.5 top-down. 1:58.1 pickup in the desert. 1:59.2 impact dust. **1:59.8 inside the cab, the windscreen shatters. 2:00.5–2:07.7 wide fireball over the pickup.** 2:07.8 end card.

**`bluechip`** · "BlueChip Rebuilding American Computer Manufacturing" · 1:57 · 4K AV1 · clean
- 0:00 laptop factory wide. 0:02.7–0:04.8 Palmer talking. 0:06.1–0:16.6 WWII archive, pillarboxed. 0:16.6 ENIAC. 0:18.6–0:49.9 Palmer talking, medium and wide at "Station 03".
- 0:50.8 tan rugged laptop lid, gloved hand. 0:53.9–0:56.2 laptop on a blue surface. 0:58.2 technician. 1:00.4 woman holding a panel. 1:02.7 gloved hands, ribbon cable. 1:03.9–1:05.5 workers at benches. 1:07.9 Palmer at a station in gloves. **1:12.2 Palmer close (5.4 s).**
- 1:17.6 laptop on a rugged case in woods. 1:21.7–1:22.8 Palmer holding a panel. 1:24.1 laptop with strap outdoors. 1:26.8 opening it in the woods. 1:28.5 carrying it. 1:30.1–1:32.5 Palmer with the laptop. 1:34.3–1:41.3 assembly close-ups. 1:44.2–1:54.3 macro of engraved "DESIGNED IN CALIFORNIA / BUILT IN". 1:54.3 end card.

**`edit1`** · "anduril edit" · 0:54 · 1916×1078 24 fps · burned serif captions on most shots
- 0:00 Omen at night ("american industrial"). 0:02.1 "GENIUS" card. 0:03.0 factory. 0:08.6 sub at sunset. 0:18.5–0:19.9 WWII men and a bomber ("more guns,"). 0:20.2 "PLANES" card.
- **Clean shots: 0:21.3 Fury, sepia, low. 0:22.7 swarm over a ridge. 0:23.4 Fury in the hangar with flag. 0:29.1 robot arms. 0:33.9 soldier in red light. 0:35.4 Sentry. 0:37.5 quadcopter. 0:41.1 Palmer in the workshop (0.7 s).**
- 0:24.1 missile trail. 0:24.8 welding sparks with a logo. 0:27.0 top-down factory rows. 0:27.7 clean room. 0:28.4 sub sail with flag. 0:29.8 Barracuda. 0:31.9 drone in blue. 0:32.4–0:33.9 "THE WILL." cards. 0:39.0 framed card. 0:39.7 swarm in pink sky. 0:40.4 sling load. 0:41.8 framed card: Fury head-on. 0:42.5 crew loading a missile. 0:43.2 thermal containers. 0:44.7–0:54.1 "arsenal of democracy." end.
- Audio (FDR): "American industrial genius, unmatched throughout all the world" 0:00–0:05.9; "We must have more ships" 0:15.4; "more guns" 0:18.5; "more planes" 0:20.0; "We have the men" 0:24.3; "the skill" 0:26.0; "the wealth" 0:27.4; "and above all, the will" 0:29.9–0:32.9; "We must be the great arsenal of democracy" 0:44.1–0:49.9.

**`edit2`** · "anduril edit 2" · 1:30 · 1916×1080 30 fps · Sourcery "Anduril HQ Tour, Dec 2025", big name supers
- 0:00 host Molly O'Shea by a sub. 0:03.2 lobby ANDURIL sign. 0:03.4 big outdoor letters. 0:03.6 campus aerial. Name supers: 0:04.5 Brian Schimpf, 0:05.2 Trae Stephens, 0:06.5 Matt Grimm, **0:07.3 and 0:08.0 Palmer Luckey** (by a Roadrunner).
- 0:08.8–0:09.3 fin details. 0:09.3 POV in clouds. 0:10.1 nose cone in a hangar (3.7 s). 0:13.8 host and exec by sub 9882 under a US flag. 0:17.6 campus aerial "Building A". 0:21.6 lab. 0:24.0 CMM machine. 0:26.6 by the sub (7.2 s). 0:33.8 MRZR vehicle.
- 0:37.3–0:47.1 Trae Stephens interview (green jacket). 0:47.1 mountain aerial. 0:49.4 soldier with radio and laptop. 0:50.6 sensor on a tripod. **0:52.1 Roadrunner exhaust flame.** 0:55.0 tower from above. 0:57.4 robot arm. 0:59.4 Brian Schimpf (glasses, 5.6 s). 1:05.1 Lattice laptop map. 1:05.8 drone in sky (4.8 s). 1:12.6 host seated.
- **1:16.4 Palmer and host by a robot (3.2 s). 1:19.6 Palmer laughing, close (4.1 s).** 1:23.6 end card.
- Speech: Building A tour 0:06.6–0:35.4; Trae Stephens "pariah of Silicon Valley" 0:36.8–0:52.7; "Apple for defense" 0:52.7; Schimpf "constantly inventing new products… artistry and meritocracy" 0:59.7–1:14.4; host "what would war look like on the moon?" 1:14.8.

### News and documentaries

**`min60_auto`** · 60 Minutes (US) · 13:21 · 1080p 29.97 · "60 MINUTES" bug top-left throughout
- Palmer in a pink and purple 80s-pattern shirt. Reporter in black.
- 0:00–0:56.6 anchor on set, "The Future of Warfare" wall graphic. 0:56.6 stopwatch.
- Interview throughout: 1:02.5, 1:09.5, 1:13.0 (10.7 s), 2:25.8 (10 s), 2:47.9 (9.7 s), 3:23.8, 5:09–5:27, 5:46.1 (12.6 s), 6:27.1 (12.7 s), 7:00–7:35, 8:11.9 (12 s), 8:24 (13.6 s), 9:19.9, 11:49.7, 12:25–12:55.
- **Studio portraits on black: leaning on a Roadrunner 1:23.7 (6.6 s); lying on a table under a Ghost 1:30.3 (6.5 s).**
- Roadrunner: Nest box in badlands 1:36.8; NST-100 close 1:39.0; launch from a hill 1:44.9; over scrub 1:46.3 (6.5 s); in clouds 1:52.9 (8.7 s).
- Soldier in night-vision goggles 2:01.6; soldiers with kit 2:04.1–2:06.3; Pulsar in a pickup 2:07.9; desert aerial 2:11.9; swarm at dusk 2:14.9; **heli-drone silhouette at sunset 2:17.1 (8.8 s)**; fixed-wing VTOL on white sky 2:57.5 (6.7 s).
- Bolt: flights 3:04.2–3:13.8 (dive POV 3:09); pickup in dust 3:15.2; impact 3:16.5; windscreen 3:16.8; **fireball 3:17.5 (4.3 s)**.
- **Lattice wall screen with Palmer and the reporter from behind 3:42.6 (17.1 s)**, 4:14.2, 4:47.2. HQ conference room 3:59.6 (14.6 s), 4:36.9, 6:56.3. Two-shots at the screen 4:23.3 (13.6 s), 4:41.9. Drones over ridges 4:52.0–4:59.9. HQ interior from above 5:35.8 (10.3 s).
- **ANDURIL sign outside 6:07.4 (7.9 s). Prime-contractor logo card 6:39.8 (6.1 s).** Old vehicle factory 6:45.9–6:54.6.
- **Family photo in Star Trek shirts 7:39.0. Young Palmer at a cluttered bench, "Oculus" sign 7:43.5 (7.9 s). In a DK1 7:51.4 (6.2 s). On stage, arm up, giant "oculus" logo 7:57.6 (5 s).** "oculus from FACEBOOK" display 8:02.6. **Magazine covers 8:06.5 (5.4 s). Zuckerberg under a giant Oculus Go 8:37.6 (5.8 s).**
- **Palmer walking outside, pointing up 9:10.2 (7.6 s).** Lobby model 9:30.3; at the Dive-LD model 9:37–9:56; **laughing 10:01.2 (3.5 s)**; campus aerial 10:04.7 (7.2 s); workshop walk 10:11.9; CNC 10:14.7; **floor sign "NO OPEN TOE SHOES BEYOND THIS POINT" 10:16.9 (3.8 s)**.
- **Humvee: gets in 10:20.6 (6.6 s), passenger view 10:27.3, on the street 10:29.1 (8.5 s).** Dock, black hoodie 10:37.6; on a RIB 10:39.9, 10:53.2. **Dive-LD surfacing, top-down 10:45–11:13**, far 11:13.6, underwater 11:15–11:28, logo on the hull 11:28.8 (5.5 s).
- Hangar door 11:34.3. **Fury in the hangar: side 11:37.4, front with flag and banner 11:39.4–11:43.4, 3/4 from above 11:46.5, front 11:59.0 (9 s), side with tunnel 12:08.1.** Fury skeleton 12:14.3. **Fury frame under a huge US flag 12:18.5 (6.8 s).** Stopwatch 13:07.
- Quotes: "world police to… world gun store" 1:02.7; "smart weapons and dumb weapons" 3:37.3; "welcomed with open arms?… everyone else thought that I was nuts" 6:25.7–6:30.8; "$9,000" 8:14.6; "not a one-hit wonder" 9:24.1; "James Bond… wacky gadget man" 9:47.2–9:58.4.

**`wsj`** · "Can Palmer Luckey Reinvent the U.S. Defense Industry" · 7:43 · 1080p 23.976 · "WSJ" bug top-right throughout
- **Roadrunner 0:00–0:16**: Nest on a hill 0:00; "TILT THIS WAY" door 0:00.8; rising 0:01.5; launch from above 0:02.3–0:02.8; launch smoke 0:05.4; cockpit POV 0:07.0 (4.6 s); **intercept 0:11.6 (1.8 s)**; landed upright 0:13.4.
- Quadcopter 0:14.9; red Dive-LD top-down 0:16.1, close 0:16.9; Sentry on a hillside 0:17.9; Roadrunner in clouds 0:20.6; HQ building 0:22.1; lobby 0:24.1; factory with a US flag 0:25.5; microscope 0:26.6; machinist 0:27.6; sensor lens 0:28.3; Ghost 0:28.9–0:37.9 (low over a field 0:34.6); Lattice radar UI 0:30.0; sensor turret with flag 0:37.9; **"$8.48 BILLION" card 0:41.0**; soldier in goggles 0:48.4; Chris Brose 0:49.4.
- **Fury in the factory**: underside 1:02.9; "Fury (AAV)" 1:04.7; **Palmer in front of it 1:08.8 (7.1 s, name super) and 1:20.5 (5.7 s)**; nose 1:15.9; side 1:17.9; tail "AI 0001" 1:19.2.
- Palmer photos 1:26.1, 1:28.2. **Kickstarter 2012 clip 1:31.3; soldering 1:32.5; sketches 1:34.0; "Facebook Buys Oculus for $2 Billion" 1:35.5 (7.2 s); "2017 Facebook fires Palmer Luckey" 1:42.7, 1:44.3.**
- Kevin Chlan 1:47.7, 2:09.5, 2:26.8, 2:36.8. Lattice laptop 1:51.8. **Lattice graphic 1:55.3 (11 s).** Drone at desert sunset 2:06.3; red sub underwater 2:07.3; **Sentry at sunset 2:08.2**; Lattice map UI 2:12.0 (14.8 s), purple cone 2:31.3, "Execute Task" 2:34.9.
- Experts 2:41.7, 3:06.6, 3:35.9, 4:02.2, 4:25.7, 4:36.9. Route map 3:00.3; red sub at sea 3:01.9, 3:32.5, 4:30.1. Moneyball film clips 3:49.7–4:00.8 (skip). Warships 4:12.8; MQ-9 4:19.3–4:22.1; drone pilots 4:23.9; Sentry 4:31.6; sensor dome 4:34.7. **Prime-consolidation chart 4:54.8 (25.5 s).**
- **Palmer interview (beige shirt, dark set with a model jet) 5:20.3, 5:28.1 (33.5 s), 6:01.6 (26.6 s), 6:44.6–end (58.5 s).** "COST-PLUS CONTRACTS" 5:24.9; F-35 6:28.3, 6:31.4; Sentry 6:35.8 (8.8 s).

**`ted`** · TED, Vancouver, April 2025 · 15:16 · 1080p 29.97
- Palmer in a black and yellow water-lily shirt, khaki shorts, flip-flops, glasses. Blue-curtain stage with a Roadrunner on it.
- 0:00 TED intro. **0:02.2–0:13.6 full body beside the Roadrunner** (super "PALMER LUCKEY" from ~0:07, then "APRIL 2025 VANCOUVER BC"). **0:13.6 Taiwan invasion map (20.1 s).** 0:33.6 "RECORDED AT TED" wide. 0:38.8 full body (16.3 s).
- 0:55.1 medium close. 1:02.1 medium with the Roadrunner (22 s). 1:24.1 close (67 s). 2:31.2 wide with audience (9.9 s). **2:41.2 magazine-covers slide (6.4 s).** 2:47.6 wide. 2:54.0 medium with Roadrunner (84 s). 4:17.9 wide with a product slide. 4:27.9 close. 4:51.1 wide stage (27.5 s).
- 5:18.6 dark aircraft. 5:23.7 sub. **5:27.9 EagleEye helmet close (1 s).** 5:28.9 soldier wearing it. 5:30.0 Ghost. **5:31.3 Roadrunner spotlit, jet on the screen (15.9 s).** 5:47.2 full body (52.6 s). **6:39.8 China slide (7.4 s).** 6:56.6 close. 7:19.8 wide with the Arsenal slide. **7:39.6 full body with the giant red TED letters (87 s; also near 2:10 and 4:50).** 9:06.8 close. 9:24.9 medium (72.5 s).
- 10:37.3–15:16 Q&A with the host: two-shots 12:30, 14:10; host singles 12:50, 15:10.
- Quotes: 2:32.3 "why a guy in a Hawaiian shirt and flip-flops is up here talking about potential World War III"; 2:38.5 "My name is Palmer Luckey"; 2:57.8 "or build something that actually mattered".

**`circuit`** · Bloomberg "The Circuit with Emily Chang" · 29:12 · 1080p 23.976 · small Bloomberg bug top-right · times within 3 s
- 0:03–0:45 Mark V patrol boat from the air, US flag, wake. 0:51 Palmer close with a name super. 0:57 and 1:27 wide two-shot on a glass terrace (shorts and flip-flops). 1:03 Anduril vehicle in a hangar. 1:09 launcher. 1:15 Roadrunner launch from below. 1:21 walking the campus. 1:39 Pulsar. 1:45 sensor head. 1:51 container explosion. 1:57 tank in snow. 2:03 missile launch. **2:09 Pentagon satellite graphic.** 2:15 title card. 2:21–2:45 archive. 2:51 Robert Noyce photo.
- **2:57–4:57 the red Autopia car**: getting in 2:57; parked 3:03; **driving at camera 3:15–3:21**; Disneyland archive 3:27–3:33; hood POV 3:39, 4:15, 4:21, 4:39; getting out 3:45; street at sunset 4:09, 4:51. 4:27–4:33 fast-rope onto a ship. **5:03 palm trees at sunset.**
- **5:15 young Palmer with a prototype. 5:21 at a desk with a Rift. 5:27 press photographers. 5:33 Zuckerberg in a Rift. 5:51 CNET headline. 5:57 CNBC headline.** 6:03 Palmer on stage (photo).
- **6:09–7:15 beach house**: lawn 6:09; Emily at the door 6:15; exterior 6:21; teal shag staircase 6:27; aquarium interior 6:33; Palmer inside 6:45–6:51; anime figurines 6:57; glass room 7:09.
- 7:21 old VR-helmet drawing. 7:27 Army driving simulator. 7:51 desert explosion. **8:09 Pentagon aerial.** 8:15 Transamerica building. 8:21 cubicle office. **8:33 Pentagon graphic with Boeing and Northrop logos.** 8:39–8:45 acquisition charts. 8:51 "Valley of Death". **9:03 Musk and Thiel. 9:09 NBC SpaceX headline. 9:15 Thiel holding cash.**
- **9:45–10:15 Costa Mesa campus aerials** (logo on glass 9:51). 10:21–10:39 terrace talk. **10:45 drones in the factory. 10:51 factory floor with sensor towers. 10:57 Sentry in the desert with solar panels**, 11:03 with a truck. 11:09 drone over desert. **11:15 half-scale Fury model.** 11:21–11:27 sensor turrets. 11:33 Pulsar display. 12:21 hands typing. 12:33 hallway walk. **12:45 Ghost over green hills.** 12:57 Roadrunner launch from above. 13:03 Roadrunner POV.
- 13:27–13:51 Ukraine. 13:57 quadcopter. 14:03 armoured column. **14:15 five quadcopters in blue sky.** 14:21 Replicator headline. 14:27 Skydio drone. 14:39 Bilal Zuberi. **14:45 HoloLens headline. 14:51 protest sign. 14:57 Google body bags.**
- 15:21 thermal aerial. 15:27 Lattice browser UI. 15:39 three F-16s. 16:09–16:15 "LATTICE" laptop graphics. 16:21–17:09 Emily with an engineer at a laptop. 16:33 Lattice map. 17:39 fixed-wing drone. 17:45 green target brackets. **17:57 Google headline.** 18:03 Ghost low over desert. 18:09 "Area Search" graphic. 19:15 fixed-wing drone. 20:09 F-16. **20:21–20:45 Chinese warships.** 21:03 Chinese factory workers. **21:45 shipbuilding chart.** 21:51 sailors in red light. 22:33 VC chart. 22:39–22:45 HQ aerials. **22:51–23:09 Palmer and Emily walking the campus.**
- **23:15–23:57 on the boat**: machine gun against the sun 23:15, with flag 23:21–23:27, red-lit interior 23:51. 24:03 docked by a mansion. **24:15 Palmer at the helm. 24:21 two Black Hawks (framed photo).** 24:33 hand on the throttles. 24:39 Palmer smiling. **24:45–25:27 boat at speed.** 25:57 gun over the wake. **26:21–28:39 deck interview** (arms crossed; hand on chin 27:57). 28:09 US flag against the sun. 28:45–29:09 credits.
- Quotes: 1:35.0 "I am a little bit of a caricature, but it's because I just haven't changed"; 5:43.0 "I got kicked out of Silicon Valley because I made a $9,000 political donation"; 10:22.0 "tell them that their career is meaningless"; 22:52.0 "We are living on borrowed time"; 24:15.0 "Got a UH-60 Black Hawk, a 1985 ex-Marine Corps Humvee".

**`min60_putin`** · 60 Minutes Australia · 47:53 · 1080p 25 fps · "60 MINUTES" bug bottom-left throughout · times within 3 s
- One sit-down interview, no cutaway footage. Palmer in a mint shirt with red hibiscus.
- Two Palmer angles: wide (US flag left, black Anduril banner, warm bookshelves) and close-up. Reverse on Adam Hegarty.
- Moments: laughing 0:39; hand raised 1:21; hands to chest 2:27–2:33; fist 2:45; arm out 2:51, 4:57; **face-palm 5:57**; arms wide 6:27, 7:39, 8:57; both hands up 9:27; **both hands up, shrug 10:39**; fist 10:45; arm extended 12:51; arms wide 13:03; pointing 13:09; fist 15:21; hands up 18:33; **arms straight out 20:27**; hands spread 21:09; **hand to camera 21:15**; laughing 23:15–23:21; shrug 24:51; hands up 29:15–29:27; **both arms wide, the biggest 32:27**; pointing forward 38:39; thumbs up 41:09; **finger up 42:57**; both fists 44:15; fist 47:27.
- Quotes: 0:35.0 "If I go to the Pentagon, I'll wear a suit"; 5:50.8 "in 556 days"; 23:44.8 "the first billion was definitely easier than the second"; 25:12.4 "iPhone fixer… minimum wage job at a boatyard"; 27:40.7 "Why would I go sit on a beach when I could be working on Anduril?"; 27:57.8 "are you an arms dealer?".

### Interviews, podcasts and vlogs

**`jakepaul`** · "Day with Jake Paul, Anti Fund & Palmer Luckey, Anduril" · 9:07 · 2560×1440 AV1 30 fps
- Captions burned only at 0:00–0:08, 1:03 and 8:56. Many 0.2 s whip-pan transitions.
- Cold open: lobby 0:00; two-shot by the Fury model 0:00.6; **Palmer close, laughing 0:02.7**; two-shot 0:05.8; Palmer close with a Roadrunner 0:07.8 (7.8 s).
- Inserts: Roadrunner launch 0:15.7; Nest POV 0:16.3; POV over desert 0:16.8; exec by the Dive-LD 0:18.2; **Jake in the EagleEye helmet 0:22.4**; Lattice touchscreen 0:24.3; **Fury taxiing 0:24.8; Fury in flight 0:25.4; gear 0:26.0**; helmets on a table 0:28.8; lobby Fury model 0:31.5; Omen cards 0:33.3–0:34.2; 60 Minutes inserts 0:35.2–0:36.3.
- Jake outside 0:38.3 (7.9 s); walking in 0:46.2; Fury model 0:48.0. **Palmer leads up the stairs 0:50.8; gesturing 0:51.9; both arms up 0:54.2.** Handshake 1:01.6; two-shot by the railing 1:03.3.
- Lobby takes among missiles: two-shot 1:05.3 (24 s); Palmer looking up 1:29.4 (24.6 s); 1:54.0; hand raised 1:58.9; **close, arms crossed 2:21.2 (8.5 s)**; gesturing 2:30.4 (31.7 s); pointing at a missile 3:04.8; **arm out 3:06.6 (14.3 s)**; by the Roadrunner 3:20.9–3:30.7; **close with Roadrunner 3:57.9 (29 s)**; arms crossed wide 4:38.1; two-shot 4:42.0; 4:52.4 (31 s); arm out 5:26.4. Partner 2:13.9, 3:43.1, 6:30.9, 8:54.1.
- **Fury inserts 5:37.0–5:47** (nose at dusk, runway POV, gear, dark wing). Three-shots by the Ghost display 5:48.6 (19.6 s), 6:08.2 (22 s). EagleEye table 7:01.9; Jake puts one on 7:10.0–7:11.2. Two-shot 7:15.9 (23 s). **Palmer, hands to chest 7:45.7 (21 s). Palmer, the Meta answer 8:14.3 (39 s).** Walks off 8:56.9. End card 8:59.8.
- Quotes: 0:00.0 and 6:39.8 "Almost everything in here is deployed in combat right now"; 0:02.7 and 4:37.9 "I'd be in prison by the end of the week"; 1:14.5 "The fighter jets and submarines and missiles are all running that same brain"; 2:22.9 "we had the guts to do what was popular"; 3:29.5 "90% fewer parts"; 4:04.1 "designing tanks that can be made by car factories"; 5:26.6 "one of our huge wins"; 5:35.4 "the first autonomous fighter jet that the United States is actually deploying"; 6:14.1 "the name of the company is Anduril Industries. The acronym for that is AI"; 6:44.2 "I'm already living in the future"; 7:01.4 "turns soldiers into superheroes"; **8:18.6–8:45.1 "we're working with Meta… I've ended up working with Meta again"**.

**`secretlab`** · "I Visited A Secret Tech Lab" · 4:41 · 1080p 23.976 · the short cut of the same visit
- White subtitles bottom-centre on almost every shot, green name straps. Ends on the Anti Fund logo.
- "COSTA MESA CALIFORNIA" title 0:00.4; ANDURIL sign 0:02.8; "DANGER RESTRICTED AREA" gate 0:05.8; Jake outside 0:07.1; Rolls-Royce 0:08.8; handshake 0:11.6; lobby Barracuda and Fury display 0:19.8; Fury model 0:24.0; stock Palmer close-up 0:25.1; Trae Stephens 0:26.1; Fury placard 0:44.5.
- EagleEye promo 0:51.1; helmet on a stand 0:54.4–0:56.1; night view 0:57.2; white tail-sitter 0:58.3; building 1:01.6–1:02.9.
- **Palmer, arm out 1:12.0.** Sentry towers 1:14.1–1:26.1; Lattice map 1:17.7; Border Patrol room 1:19.6. Altius-600 1:29.5–1:38.3; Palmer waving 1:37.1.
- **Container explosions 1:40.8–1:46.0.** Barracuda on its stand 1:48.8, in flight 1:50.4. Palmer arm out 1:56.9. Thermal intercepts 1:58.7–2:01.2. "Roadrunner" card 2:05.3; POV 2:07.7; **air fireball 2:11.5**; Palmer points up 2:15.3; "Roadrunner-M" card 2:22.1.
- Dive-LD underwater 2:27.8–2:34.7. Three-shot laughing 2:36.2 (11.4 s). **"This guy is Tony Stark" 2:47.6–2:51.8.**
- **Fury**: hangar 2:47.5; runway at dusk 2:52.9; nose 2:53.7; runway POV 2:54.5; take-off 2:56.3; "FURY-1" card 2:57.8; sunset silhouette 2:59.4; flight and gear 3:02.8–3:05.8.
- Jake's question 3:08.2; **Palmer "That's a difficult question to answer" 3:12.5**; shadow silhouettes 3:18.4–3:19.7; Palmer close 3:23.0 (8.7 s). EagleEye promo 3:31.7–3:53.8; Palmer arms out 3:43.1. Jake tries EagleEye 3:57–4:35. End logo 4:35.5.
- Quotes: 1:09.4 "this is a Mark 5 Anduril Sentry tower"; 1:43.8 "Barracuda 100… about 50% more boom and 10 times the range"; 2:02.8 "this is Roadrunner, a vertical takeoff and landing microfighter"; 2:54.0 "the first autonomous fighter jet"; 3:23 "they have to remain accountable to human decision making"; 3:33.6 "superhuman vision, superhuman hearing".

**`zuck_fired`** · "How Mark Zuckerberg Fired Palmer Luckey From Facebook" · 15:24 · 1080p 23.976 · Shawn Ryan Show
- "COMING UP" burned bottom-left 0:00–0:26. Vigilance Elite logo 0:26.4. Nothing else burned in.
- Palmer in a lime-green shirt, chinos and flip-flops in a brown leather chair.
- Angles: front medium close (green wall, shelves); side profile against a red logo and a backlit bar; wide two-shot with a US flag (4:26.4, 9:50, 10:30, 11:10); **Palmer wide in the chair 3:12.6, 12:07.6**; host 1:09.4, 3:52, 9:30, 14:48.
- Gestures: big two-hand 3:10, 5:10, 7:30–7:50, 8:30; laughing 0:00–0:15, 8:50; finger up 5:50; hand on chin 1:50; **shrug, palms up 14:30**.
- Quotes: 0:00.0–0:09.6 cold open of "…in the end Mark didn't acquire me, I acquired them"; 0:51.9 full version; **1:08.2 "I acquired them"**; 2:25.0 "I was the VR guy… I've sold my company for billions of dollars"; 5:41.6 "I gave them $9,000. They ran one single billboard"; 7:30.5 "It was literally fabricated"; 10:10.9 "This is literally fake news… Facebook told me I couldn't publish it"; 10:44.4 Ted Cruz "why did you fire Palmer Luckey?"; 13:30.4 "Okay Meta, when was Palmer Luckey fired?".
- Avoid 8:07–9:37 (a tangent on Israel).

**`rogan`** · "Palmer Luckey tells Joe about the deadliest weapon he's ever seen" · 4:00 · 1080p 29.97 · a fan meme edit
- Palmer in a tan suede jacket, headphones, red curtain. Clean takes: 0:00.0 (5.3 s), 0:42.5 (9.0 s), 1:15.5 (12.7 s), 2:06.6 (10.1 s), 2:19.2, 2:29.7, 2:31.0, 2:46.8 (5.7 s), 3:36.4 (6.5 s). Joe Rogan 2:05.7, 2:32.4, 2:39.8, 2:42.7.
- Meme and stock inserts fill the rest (Putin and Xi 0:11.6, Ukraine map 0:41.5, and so on). Not usable.
- Quotes: 0:00.0 "I work in the weapons industry"; 0:19.8 "their most powerful weapon is not any bomb or missile or drone"; 0:24.6 "It's their ability to control people's minds".

**`china`** · "What the U.S. Must Do to Outcompete China" · 14:15 · 1080p 29.97 · the same Rogan session, uncut
- JRE logo 0:00–0:02.7. Then one angle of Palmer for the whole clip. Rogan cutaways 1:06.6 and ~8:10. End card ~14:10.
- Quotes: 3:22.7 "How did the United States win World War Two?"; 6:43.9 "China has 300 times more naval shipbuilding capacity"; 8:05.4 "It's not imminent, but it's coming"; **10:38.0 "I have plenty of money… I could retire. I'm not doing any of this for the money"**; 11:11.6 "stop being the world police"; 11:17.4 "become the world's gun store".

**`billionaires`** · "Palmer Luckey's Opinion on Billionaires" · 6:54 · 1080p 23.976 · Moonshots with Peter Diamandis
- "MOONSHOTS" watermark bottom-right on every frame.
- Palmer medium close 0:00, 1:03.7 (hand on chin), 1:37.1 (43.7 s), 2:22.4 (laughing), 3:19.5 (39.5 s), 4:18.9, 5:03.5, 5:23.0, 6:00.9; wide 5:53.5. Host on the other shots. End card 6:48.8.
- Quotes: 0:00 "the B Boys Club… sold a company for at least a billion dollars"; **1:10.8 "are you going to be Batman? Or are you going to be you?"**; 1:44.6 "I was a proven founder, I had started a multi-billion dollar company"; 4:10.6 "I don't think there's anyone else who's going to more faithfully execute on that than me".

**`headset_demo`** · "palmer demo video headset" · 1:00 · vertical 1080×1920 30 fps · a repost
- Layout: tweet header at y 320–600; picture window 1080×770 at y 632–1402 (`crop=1080:770:0:632`, soft); bold captions below. See `checks/headset_demo_layout.jpg`.
- Palmer on Rogan wearing the EagleEye helmet 0:00–0:06. **EagleEye POV 0:07–0:22**: white wireframe 0:07, then teal and yellow HUD with soldiers behind a container, minimap, "Ghost-X" feed panel 0:09–0:21. Palmer with the helmet 0:23–0:59: hands on the helmet 0:37, arm out 0:39–0:45, excited 0:51–0:57.
- Quotes: 0:28.2 "one combined hive mind"; **0:53.4–1:00.2 "It's so crazy that I was born at the right time to actually get to build all this"**.

**`driving`** · "palmer real life driving vid" · 1:17 · square 1080×1080 30 fps · phone video, nothing burned in
- Palmer flying a Jetson ONE (white single-seat aircraft with a black cage) over a grass field.
- **Waves at the camera 0:00–0:05.6.** Pickup and trailer 0:05.6–0:10. Two men pull off the red float pads 0:10–0:15.9. Seated, being briefed 0:15.9–0:22.6. Helmet on, idling 0:22.6–0:31.9. **Lift-off 0:31.9–0:37.** In the air, side-on 0:39–0:54. **Close pass 0:55–0:57.** Flying away 0:59–1:03. **Against clear sky 1:05–1:15.** Distant landing 1:15–1:17.
- Audio is wind. No soundbite.

### Tony Stark and film

**`ironman_cave`** · Iron Man (2008), cave forging scene · 0:52 · 4K AV1 23.976 · 2.39:1 letterboxed, very dark, nothing burned in
- Tony with the glowing arc reactor 0:00–0:05. **Hammering 0:06.8–0:09.8.** Forge sparks and candles 0:11–0:12.8. **Tony close, sweaty 0:14.2–0:15.8.** Molten-metal bucket 0:17.2. Standing in a shaft of light 0:18.8–0:20.2. **Pouring molten metal 0:21.8.** Arc reactor in the dark 0:23.2. Tony close 0:24.8. Yinsen at the bench 0:26.2. **Mark I helmet steaming 0:27.8–0:30.8.**
- **0:32.2–0:51.6 full-frame mask in darkness with glowing white eyes, slow push.**

**`ironman_mk2`** · Iron Man (2008), deleted scene · 0:51 · 1080p 30 fps · an unfinished workprint
- Timecode and "Shoot Date 05/01/07" burned in the top bar, edge codes in the bottom bar. The picture between y 140 and 940 is clean (`crop=1920:800:0:140`). See `checks/ironman_mk2_burnin.jpg`.
- 0:00–0:04 a VFX slate burned inside the picture over the holographic keyboard: avoid.
- Tony at the blue hologram monitors 0:05–0:15, 0:29. Tony close in the dark 0:09–0:17. Workshop wide 0:19–0:27. **CNC machining: lathe 0:31, mill with coolant spray 0:33–0:41.** Workshop robots 0:43–0:45. **Robot gripper close-ups 0:47–0:51.**
- Lines: 0:15.7 "Shall we start machining the parts?"; 0:24.5 "Not bad for a bunch of ones and zeros."

**`socialnet`** · The Social Network, "I'm Coming Back For Everything" · 3:29 · 1080p 23.976 · 2.39:1 letterboxed
- "SCENE CITY" logo bottom-left on every frame. Subscribe pop-ups 0:28.3–0:32.6. End screen 3:04.2–3:28.5.
- Lawyer's office 0:00–0:31. Eduardo marching through the office 0:32.6 (9.6 s). Mark at his desk 0:45.2, 1:30.1, 1:45.2, 1:53.4, 2:09.3, 2:16.3, 2:29.8. Eduardo close 0:59.4 (30.7 s), 1:41.3, 1:57.2, **2:20.2 (6.2 s)**, 2:28.5. Sean Parker 1:42.5, 1:46.2, 1:58.8, 2:13.3, 2:49.8. Wide office 2:33.1 (11.6 s). Eduardo walks out 2:57.5.
- Lines: 1:19.7 "Point zero three percent"; 2:21.3 "You better lawyer up, asshole. Because I'm not coming back for 30%"; **2:25.6–2:27.9 "I'm coming back for everything."**

---

## 4. Style references: what each one does

These are other people's edits. They are for look and technique, not footage. Dense sheets are in `sheets/dense/`.

**`pinterest_ref`** · 0:13 · 736×414 · a cold blue-black, black-and-white intelligence montage
- About 46 shots in 12.6 s. Cuts every 1–4 frames.
- Viewfinder circles and crosshairs over stills (0:00, 0:05.1).
- Negative (inverted) flash frames: 0:00.3, 0:04.0–0:04.1, 0:11.1.
- Light-leak flash frames between cuts: 0:03.5–0:03.6, 0:08.3.
- Whip-blur frames: 0:01.0, 0:03.2–0:03.4, 0:04.8. Single black frames: 0:02.8, 0:11.8.
- Slow push and rotation on a still element (the seal, 0:01.2–0:02.0).
- Pixel-sorted edges on buildings (0:00.3–0:00.5).
- Subjects: surveillance cameras, press photos with face-tracking boxes, helicopter, crowds, CCTV with "REC" and timestamp, jet silhouette, declassified documents, tracking lines, drone view with target box, satellite with lens flare, dossier, fingerprint card, satellites over Earth, soldiers in silhouette. Fade to black 0:12.6.
- Grade: monochrome, crushed blacks, blown whites, slight blue cast, scratches and dust.

**`ref_1scene`** · 0:34 · 736×414 · the *Parasyte: The Grey* opening titles
- One continuous 29.7 s piece. Desaturated teal-grey, heavy vignette, paper grain.
- Each face is built from rectangular tiles (eye strips, mouth strips, cheek blocks) taken from the same face at different scales and offsets. Photo and pencil sketch are mixed.
- The tiles slide, swap and re-scale in stepped moves, so the face is always slightly wrong.
- Extreme close-ups (eyes 0:01.5–0:02, lips 0:02.5–0:03.5) alternate with medium portraits.
- The next person arrives by their tiles replacing the last person's (0:08–0:09, 0:16–0:17, 0:24–0:25).
- Small name credits beside each face. The last face twists into tendrils 0:29–0:30. Title card with a flare 0:30.5–0:34.
- Material for a Palmer version: `Palmer_Luckey_10_best_closeups` mixed with `Tony_Stark_RDJ_10_best_closeups`.

**`jet`** · 0:30 · vertical 1080×1920 24 fps · a CGI F-22 piece
- Palette: white and grey studio, black, and a red gradient. Red accents only on intakes and engine.
- Split-panel slide, two panels moving against each other (0:01.2–0:01.6). Rotation with heavy motion blur (0:02.4–0:02.8). Jet framed in an inset card (0:03.0–0:03.6). White flash (0:04.2). Mirrored top-down jet (0:04.4–0:05.4).
- Turbine close-ups with a blueprint inset card (0:07.0–0:08.4). Tiny jet crossing a red gradient (0:10.0–0:11.4). Red ring burst (0:12.2–0:12.8). Three stacked panels (0:17.0–0:17.4). Jet with a halo burst behind (0:20.0–0:21.0). Top view with red afterburners (0:21.2–0:22.0).
- Pixel-sort glitch (0:24.0, 0:24.6). Jet on white with HUD corner marks and red sketch text, held (0:24.8–0:27.6). Black to the end.
- Use: the look for a Fury section.

**`furyssv`** · 0:32 · 1720×1080 20 fps · a Matrix-style VFX edit (the name is the creator's handle, not the Anduril Fury)
- Green digital-rain tunnel 0:00–0:01.2; code walls 0:03.2–0:03.6; particle fields 0:04–0:05.2; a mech in green light 0:05.4–0:06.2; HUD lines 0:06.8–0:07.4; CRT TVs 0:09.6–0:11.2; man lighting a cigarette 0:15.2–0:16.8; neon cans floating 0:18.0–0:18.6; motorbike in a cyberpunk street 0:19.0–0:20.8; warp tunnel 0:21.0–0:21.4.
- **Glowing ring to eye match cut 0:22.8–0:24.4**, then iris 0:24.6, galaxy in the iris 0:25.0, technical-drawing eye with measurement lines 0:25.8–0:26.2.
- Thermal silhouette in a HUD frame 0:28.0; spark burst 0:28.4; white flash 0:28.6; **black-and-white reaching hands 0:29.0–0:29.4**; white flowers 0:29.6.

**`shock_vfx`** · 0:21 · 1916×1080 25 fps · a spec reel for Northrop Grumman's bomber
- Light arc on a planet edge with logos 0:00.3–0:01.2. **Hangar reveal: bomber silhouette under rows of downlights, slow symmetric push 0:02.0–0:03.8.**
- A light streak opens into a circuit-board flythrough that becomes a city 0:04.0–0:06.7. Edge-light sweep along a wing 0:08.0–0:09.0. Archive photos of engineers in cards 0:09.2–0:09.5.
- **Blueprint sketch to cyan wireframe flythrough 0:09.8–0:11.3.** Flight-manual pages 0:11.8–0:12.3. CAD lines drawing themselves 0:12.7–0:13.3. Three-view blueprint 0:15.0. Cutaway drawing 0:15.2.
- Real bomber over clouds with white web lines 0:15.7–0:16.2. Clay render of the nose 0:16.3–0:17.0. Scribble lines forming the shape 0:17.2. **Head-on over the desert 0:18.5–0:19.2.** End logo 0:19.3.
- Use: "blueprint, wireframe, render, real" product reveals.

---

## 5. Photos

139 images in four folders. Contact sheets with file names are in `sheets/imgsheets/`. Each folder's `sources.txt` lists size, licence, author and source for every image.

| Folder | Count | What |
|---|---|---|
| `final_palmer` | 89 | Palmer across both eras, plus products and 2 Tony Stark images |
| `Palmer_Luckey_10_best_closeups` | 10 | Sharp face close-ups, 1258–2000 px wide |
| `Tony_Stark_RDJ_10_best_closeups` | 10 | Robert Downey Jr. as Tony Stark, 1000–1600 px wide |
| `Tony_Stark_Iron_Man_ALL_photos` | 30 | Posters and stills: Mark I cave build (03), arms out in the desert (04), workshop repulsor test (01), hall of armours (08), helmet posters (16, 19–21), flying (15, 26) |

**`final_palmer`, by use**
- **Full body, flip-flops, on the TED stage: 32.**
- Official Anduril portrait: 01.
- "U.S. Department of War" backdrop (DIB fireside, Aug 2026): 04, 18–24.
- Space Systems Command with an ANDURIL slide: 41–43.
- Collision 2019: 01–06, 16, 17, and `63_luckey_DF2_4755` (blue palm-tree shirt).
- CES 2026: 01, 07, 09–15.
- Web Summit 2018: 10, 11, 28, 36, 47–54. Web Summit 2015: 41, 55–60.
- Oculus era: holding Touch 02, 13, 16, 35, 36, 44; holding or wearing the Rift 25–31; DK1 at SVVR 2014: 46; SVVR 07, 33, 45; Evolve 2012: 03; GDC 2016: 08, 34, 37, 38; Virtuix Omni 39, 40.
- Products: Altius 61; Arsenal factory renders 62, 73; Sentry at night 63; Fury in the hangar 64; Ghost-X 65; Lattice grid 66; Roadrunner 67; Sentry by day 68; Fury at Paris 69, 72.

**Licences:** the Anduril portrait is Anduril's copyright. The Marvel images are Marvel and Disney's copyright, marked editorial and reference use only. Most Palmer photos are CC BY or CC0 and need an author credit. Check `sources.txt` before a photo goes into a published cut.

---

## 6. Formats

| Key | Size and rate | Length | Codec | Burned in | Crop or note |
|---|---|---|---|---|---|
| anduril_16 | 1916×1080 24 | 0:16 | H.264 | none | |
| anduril_87 | 1916×1080 59.94 | 0:09 | H.264 | end card | |
| fight_unfair | 1920×1080 23.976 | 0:31 | H.264 | end card | |
| montage2 | 1916×1080 23.976 | 0:39 | H.264 | none | |
| edit_montage | 1280×720 30 | 0:18 | H.264 | none | low resolution |
| drones | 720×1280 30 | 0:17 | H.264 | none | vertical |
| fact | 1916×1080 24 | 0:39 | H.264 | end card | CG |
| nightvision | 1916×1080 30 | 0:45 | H.264 | HUD is part of the picture | |
| bolt | 3840×2160 23.976 | 2:13 | **AV1** | title cards, some captions | |
| bluechip | 3840×2160 23.976 | 1:57 | **AV1** | none | |
| edit1 | 1916×1078 24 | 0:54 | H.264 | serif captions | 8 clean shots |
| edit2 | 1916×1080 30 | 1:30 | H.264 | name supers | |
| min60_auto | 1920×1080 29.97 | 13:21 | H.264 | bug top-left | zoom ~110% |
| wsj | 1920×1080 23.976 | 7:43 | H.264 | bug top-right | |
| ted | 1920×1080 29.97 | 15:16 | H.264 | supers at the start | |
| circuit | 1920×1080 23.976 | 29:12 | H.264 | small bug top-right | |
| min60_putin | 1920×1080 25 | 47:53 | H.264 | bug bottom-left | |
| jakepaul | 2560×1440 30 | 9:07 | **AV1** | captions at 0:00–0:08, 1:03, 8:56 | |
| secretlab | 1920×1080 23.976 | 4:41 | H.264 | subtitles, name straps | |
| zuck_fired | 1920×1080 23.976 | 15:24 | H.264 | "COMING UP" 0:00–0:26 | |
| rogan | 1920×1080 29.97 | 4:00 | H.264 | meme inserts | |
| china | 1920×1080 29.97 | 14:15 | H.264 | none | one angle |
| billionaires | 1920×1080 23.976 | 6:54 | H.264 | watermark bottom-right | |
| headset_demo | 1080×1920 30 | 1:00 | H.264 | tweet header, captions | `crop=1080:770:0:632` |
| driving | 1080×1080 30 | 1:17 | H.264 | none | square |
| ironman_cave | 3840×2160 23.976 | 0:52 | **AV1** | none | 2.39:1 letterbox |
| ironman_mk2 | 1920×1080 30 | 0:51 | H.264 | timecode in the bars; slate 0:00–0:04 | `crop=1920:800:0:140` |
| socialnet | 1920×1080 23.976 | 3:29 | H.264 | logo bottom-left, pop-ups | 2.39:1 letterbox |
| pinterest_ref | 736×414 30 | 0:13 | H.264 | | reference |
| ref_1scene | 736×414 23.976 | 0:34 | H.264 | | reference |
| jet | 1080×1920 24 | 0:30 | H.264 | | reference, vertical |
| furyssv | 1720×1080 20 | 0:32 | H.264 | | reference |
| shock_vfx | 1916×1080 25 | 0:21 | H.264 | logos | reference |
| vo | mp3 | 1:20 | | | 29 lines, `vo_lines.tsv` |
| geo_doc | | | | | **broken, re-upload** |

Frame rates run from 20 to 59.94, so every clip gets conformed to the edit's rate when it is cut in.

---

## 7. Still open

- `geo_doc` needs a re-upload.
- The hook line "Tony Stark, except Tony Stark got out of building weapons and I moved into it" has no clip.
- The gaps in `CATALOGUE.md` section 2 stand: no $61B card, no iPhone repair, no garage, no Lamborghini, no Lord of the Rings sword, no Founders Fund logo, no Meta and Anduril announcement.
