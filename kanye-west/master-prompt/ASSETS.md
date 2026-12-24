# What is in this folder, and where the film uses it

Three pictures show everything at a glance: `assets/overview-1-stills.jpg`, `assets/overview-2-clips.jpg`, `assets/overview-3-clips.jpg`.

All clips run at 30 frames a second, without words, lens or flashes, in the film's grade. Channel marks are cropped out (one exception, noted). They come from the films in your Drive.

| Folder | |
|---|---|
| `MASTER-PROMPT.md` | the prompt |
| `look/` | one strip of consecutive frames per effect, numbered as in the prompt, and the film itself in small |
| `kit/` | the effects as code: `fx.py` (look), `scenes.py` (scenes), `sound.py`, `example_opening.py`, `make_ground.py`, `pick_frames.py`, `check.py`; fonts and colours in `style.json` |
| `data/` | every move with its value per frame, and the exact place of the words |
| `source/` | the scripts that drew the film, to read |
| `assets/` | below |

## assets/backgrounds

Grounds and overlays. Good for any video.

| File | What | In the film | Size |
|---|---|---|---|
| `crowd-dark-loop.mp4` | concert crowd with raised hands, black and white, dim, out of focus, lit in the middle, grain in it, loops | 0:00-0:03 | 1920x1080, 204 frames |
| `crowd-dark-still.png` | the same as a still, without grain |  | 1920x1080 |
| `crowd-source.mp4` | the footage it was made from, 17 frames |  | 1920x1080, 17 frames |
| `spot-dark.png` | the same light without the crowd |  | 1920x1080 |
| `globe-faint.mp4` | one person on top of a globe, very dim, black and white | 0:11 | 1920x1080, 40 frames |
| `page-pale.png` | pale page, a little bluer and darker at the sides | 0:20, 0:52, 0:55, 0:59 | 1920x1080 |
| `wall-white.png` | grey-white wall | 0:24, 0:27, 0:29 | 1920x1080 |
| `paper-warm.png` | warm paper with fibres and a few specks | 0:32, 0:34 | 1920x1080 |
| `paper-blue.png` | the same paper in blue | 0:34 | 1920x1080 |
| `overlay-dot-mesh.png` | fine dot mesh, set to multiply | 0:22, 0:31, 1:24 | 1920x1080 |
| `overlay-grain-1.png` | grain tile 640x640, set to overlay at 4 to 8 %, change and shift it every frame |  | 640x640 |
| `overlay-grain-2.png` | second tile |  | 640x640 |
| `overlay-grain-3.png` | third tile |  | 640x640 |
| `overlay-grain-4.png` | fourth tile |  | 640x640 |

## assets/photos

Portraits, 1920x1080, one grade. `faces.json` says where the face is.

| File | What | In the film | Size |
|---|---|---|---|
| `shades.jpg` | black sunglasses, gold chain: the first frame of the film | 0:00.0 | 1920x1080 |
| `white.jpg` | white shirt, frowning, plain ground | 0:00.1 | 1920x1080 |
| `red.jpg` | red hoodie, laughing | 0:00.2 | 1920x1080 |
| `grammy.jpg` | white suit at a microphone, Grammys | 0:00.3 | 1920x1080 |
| `hood.jpg` | black hood, looking aside | 0:00.4 | 1920x1080 |
| `shutter.jpg` | shutter shades, yellow shirt | 0:00.5 | 1920x1080 |
| `stern.jpg` | black and white, stern | 0:00.6 | 1920x1080 |
| `blue.jpg` | blue hoodie | 0:00.8 | 1920x1080 |
| `smile2.jpg` | sunglasses, smiling, night | 0:00.8 | 1920x1080 |
| `tux.jpg` | tuxedo, laughing, red studio | 0:01.0 | 1920x1080 |
| `heart808.jpg` | grey suit, glasses | 0:01.0 | 1920x1080 |
| `blond.jpg` | blond hair, chain | 0:01.2 | 1920x1080 |
| `pablo.jpg` | red shirt, shouting for joy | 0:01.3 | 1920x1080 |
| `fast.jpg` | black shirt before a blue wall | 0:01.4 | 1920x1080 |
| `stare.jpg` | denim jacket, straight look | 0:01.5 | 1920x1080 |
| `vma.jpg` | with the award at the 2009 VMAs | 0:02 | 1920x1080 |
| `pink-polo.jpg` | in the pink polo | 0:18.8 | 1920x1080 |

## assets/photos/square

Square portraits, 670x670, for the object burst.

| File | What | In the film | Size |
|---|---|---|---|
| `portrait-22.jpg` | black shirt before a tree | 0:32.6 | 670x670 |
| `portrait-15.jpg` | smiling, dark ground | 0:32.8 | 670x670 |
| `portrait-12.jpg` | camouflage hoodie | 0:33.1 | 670x670 |
| `portrait-17.jpg` | blond hair, brown jacket | 0:33.4 | 670x670 |
| `portrait-13.jpg` | arms up in a crowd | 0:34.5 | 670x670 |
| `portrait-23.jpg` | white shirt, dark ground | 0:34.8 | 670x670 |

## assets/photos/spare

Good portraits that were prepared but not used on the card.

| File | What | Size |
|---|---|---|
| `suit.jpg` | dark suit | 1920x1080 |
| `grey.jpg` | grey hoodie, beige coat | 1920x1080 |
| `teal.jpg` | white jacket, with John Legend | 1920x1080 |
| `young.jpg` | young, laughing | 1920x1080 |
| `gold.jpg` | white sunglasses, red jacket | 1920x1080 |
| `leather.jpg` | leather jacket, black and white | 1920x1080 |

## assets/cutouts

People on a transparent ground.

| File | What | In the film | Size |
|---|---|---|---|
| `white.png` | white shirt |  | 1920x1080 |
| `stern.png` | black and white, stern |  | 1920x1080 |
| `blue.png` | blue hoodie |  | 1920x1080 |
| `blond.png` | blond hair |  | 1920x1080 |
| `suit.png` | dark suit |  | 1920x1080 |
| `stare.png` | denim jacket |  | 1920x1080 |
| `young.png` | young, laughing |  | 1920x1080 |
| `grey.png` | grey hoodie |  | 1920x1080 |
| `leather.png` | leather jacket, black and white |  | 1920x1080 |
| `studio-him.webm` | moving: at the microphone, from clips/back-in-2002/studio.mp4 | 0:16 | 930x700, 38 frames |
| `corridor-him.webm` | moving: walking away, from corridor.mp4 | 0:17 | 1360x1052, 23 frames |

## assets/cutouts/shoes

Shoes on a transparent ground, for the object burst.

| File | What | Size |
|---|---|---|
| `campus-00s-core-black.png` | campus 00s core black | 1184x521 |
| `forum-low-white-royal-blue.png` | forum low white royal blue | 1180x555 |
| `gazelle-indoor-collegiate-green.png` | gazelle indoor collegiate green | 1182x499 |
| `handball-spezial-light-blue.png` | handball spezial light blue | 1183x523 |
| `nmd-r1-core-black-lush-red.png` | nmd r1 core black lush red | 1178x539 |
| `samba-og-cloud-white-core-black.png` | samba og cloud white core black | 1187x502 |
| `samba-og-collegiate-green.png` | samba og collegiate green | 1187x504 |
| `superstar-cloud-white-core-black.png` | superstar cloud white core black | 1174x484 |
| `yeezy-boost-350-low-turtledove.png` | yeezy boost 350 low turtledove | 1179x595 |
| `yeezy-boost-350-v2-core-black-red.png` | yeezy boost 350 v2 core black red | 1185x557 |
| `yeezy-boost-350-v2-semi-frozen-yellow.png` | yeezy boost 350 v2 semi frozen yellow | 1185x566 |
| `yeezy-boost-350-v2-zebra.png` | yeezy boost 350 v2 zebra | 1181x573 |
| `yeezy-boost-700-magnet.png` | yeezy boost 700 magnet | 1180x588 |
| `yeezy-boost-750-triple-black.png` | yeezy boost 750 triple black | 1176x773 |
| `yeezy-slide-pure.png` | yeezy slide pure | 1178x463 |
| `yeezy-wave-runner-700-solid-grey.png` | yeezy wave runner 700 solid grey | 1185x603 |

## assets/clips/opening

The walls of nine (960x540) and the two full shots. Graded, no words, no effects.

| File | What | In the film | Size |
|---|---|---|---|
| `hands.mp4` | orange jacket before clouds, hands to the lens; taller than 16:9, hang it from its top edge | 0:05.0 | 1920x1442, 16 frames |
| `lean.mp4` | the same, leaning into the lens | 0:05.5 | 1920x1080, 18 frames |
| `spiral.mp4` | shoes laid out in a spiral, from above | 0:06 | 960x540, 54 frames |
| `trees.mp4` | him before trees | 0:06 | 960x540, 80 frames |
| `car.mp4` | him beside a car | 0:06 | 960x540, 80 frames |
| `close.mp4` | his face, close | 0:06 | 960x540, 80 frames |
| `hands10.mp4` | him talking with his hands, before bushes | 0:06 | 960x540, 80 frames |
| `rows.mp4` | white shoes in rows | 0:06 | 960x540, 80 frames |
| `desk10.mp4` | him at a desk, looking down | 0:06 | 960x540, 80 frames |
| `pine.mp4` | him before pines | 0:07 | 960x540, 80 frames |
| `sea.mp4` | a car park full of shoes | 0:07 | 960x540, 60 frames |
| `wall10.mp4` | him along a wall | 0:07 | 960x540, 80 frames |
| `smile.mp4` | him smiling before books | 0:07 | 960x540, 80 frames |
| `shoes.mp4` | shoes in the sun | 0:07, 0:09 | 960x540, 80 frames |
| `laugh.mp4` | him laughing outside | 0:07 | 960x540, 80 frames |
| `booth.mp4` | him at a studio microphone, red light | 0:08 | 960x540, 80 frames |
| `keys26.mp4` | a performer bent over, black and white | 0:08 | 960x540, 40 frames |
| `vma.mp4` | him in red on a white stage, dancers | 0:08 | 960x540, 80 frames |
| `heart.mp4` | him at the microphone, red and yellow light | 0:08 | 960x540, 60 frames |
| `flames.mp4` | him in white in a burning corridor | 0:08 | 960x540, 80 frames |
| `spot26.mp4` | him in a spotlight, black and white | 0:08 | 960x540, 50 frames |
| `robes.mp4` | figures in white robes on a stage | 0:08 | 960x540, 80 frames |
| `neon.mp4` | red stage light; there is an abc mark at the bottom right, keep it outside the crop | 0:08 | 960x540, 80 frames |
| `season5.mp4` | a runway in the dark | 0:09 | 960x540, 60 frames |
| `season1.mp4` | models in rows, blue light | 0:09 | 960x540, 80 frames |
| `garden.mp4` | a show at Madison Square Garden | 0:09 | 960x540, 40 frames |
| `knit.mp4` | a shoe, close | 0:09 | 960x540, 30 frames |
| `hoods.mp4` | him among models | 0:09 | 960x540, 62 frames |
| `hall.mp4` | models in a green hall | 0:09 | 960x540, 80 frames |
| `bwshow.mp4` | a show, black and white | 0:09 | 960x540, 45 frames |
| `wave39.mp4` | a fan's silhouette before blue light | 0:10 | 960x540, 30 frames |
| `planet.mp4` | a stadium with a planet as its stage | 0:10 | 960x540, 34 frames |
| `gold39.mp4` | golden sparks, a hand in front | 0:10 | 960x540, 32 frames |
| `phone39.mp4` | fans with phones, black and white | 0:10 | 960x540, 46 frames |
| `arms39.mp4` | a fan among moving arms, black and white | 0:10 | 960x540, 40 frames |
| `hands39.mp4` | a fan's silhouette, yellow light | 0:10 | 960x540, 33 frames |
| `fire.mp4` | fireworks in the stadium | 0:10 | 960x540, 34 frames |
| `globe39.mp4` | the globe stage from far away | 0:10 | 960x540, 42 frames |

## assets/clips/back-in-2002

The cards of the white page, and two shots with their mattes.

| File | What | In the film | Size |
|---|---|---|---|
| `card-ml.jpg` | left card: grey jacket | 0:14.7 | 844x735 |
| `card-tr.jpg` | top right: orange shirt, arms up | 0:14.7 | 1049x706 |
| `card-bl.jpg` | bottom left: in the street | 0:14.8 | 1232x908 |
| `card-tc.jpg` | top: at the keyboard | 0:14.9 | 845x691 |
| `card-tl.jpg` | top left: striped sweater, hat | 0:15.0 | 1344x928 |
| `card-mr.jpg` | right: at the microphone, the card that flies off | 0:15.1 | 420x360 |
| `card-bc.jpg` | bottom: hand before the lens | 0:15.2 | 1497x1037 |
| `card-br.jpg` | bottom right: at home | 0:15.4 | 812x648 |
| `studio.mp4` | at the microphone in his home studio, 2002 | 0:16 | 930x700, 38 frames |
| `studio-matte.mp4` | white where he, the microphone and the pop filter are |  | 930x700, 38 frames |
| `corridor.mp4` | walking down an office corridor, from behind | 0:17 | 1360x1052, 23 frames |
| `corridor-matte.mp4` | white where he is |  | 1360x1052, 23 frames |

## assets/clips/pink-polo

Full shots, 1920x1080.

| File | What | In the film | Size |
|---|---|---|---|
| `stage.mp4` | in the pink polo on stage | 0:18.1 | 1920x1080, 24 frames |
| `roc.mp4` | the three founders of Roc-A-Fella, pink hats and ties | 0:19.3 | 1920x1080, 18 frames |
| `guys.mp4` | Freeway and Beanie Sigel | 0:19.8 | 1920x1080, 14 frames |
| `desk.mp4` | him at the mixing desk | 0:20.2 | 1920x1080, 40 frames |
| `him.mp4` | both fingers at his temples | 0:21.2 | 1920x1080, 24 frames |

## assets/clips/album



| File | What | In the film | Size |
|---|---|---|---|
| `press-play.mp4` | a finger presses play | 0:21.9 | 1920x1080, 20 frames |
| `bear-waves.mp4` | the Dropout Bear waves | 0:22.4 | 1920x1080, 14 frames |

## assets/clips/college-dropout

Clips for the grid, the scrambled word and the two picture walls.

| File | What | In the film | Size |
|---|---|---|---|
| `bleachers.mp4` | the Dropout Bear on the bleachers | 0:22.9 | 1920x1078, 44 frames |
| `bear.mp4` | the bear, close | 0:24.1 | 960x540, 14 frames |
| `beat.mp4` | him at the keyboard | 0:24.2 | 960x540, 14 frames |
| `tvshow.mp4` | live on television, 2004 | 0:24.4 | 1920x1080, 14 frames |
| `itproducer.mp4` | a magazine page about him | 0:24.5 | 1920x1078, 14 frames |
| `plaque.mp4` | the album plaque, with the bear | 0:24.7 | 1280x960, 43 frames |
| `no-chaka.mp4` | a woman listens, does not look | 0:27 | 640x912, 56 frames |
| `no-office.mp4` | two men in an office | 0:27 | 1000x626, 56 frames |
| `no-sway.mp4` | a radio interview | 0:27 | 800x394, 56 frames |
| `no-think.mp4` | him, black and white, thinking | 0:27 | 1000x442, 56 frames |
| `no-kimmel.mp4` | a talk show | 0:27 | 900x416, 56 frames |
| `no-zane.mp4` | him in a radio studio | 0:27 | 900x482, 56 frames |
| `no-fifty.mp4` | 50 Cent with a microphone | 0:27 | 640x702, 56 frames |
| `no-tmz.mp4` | an argument in a newsroom | 0:27 | 700x316, 56 frames |
| `no-label.mp4` | him in the label's office | 0:27 | 700x492, 56 frames |
| `power.mp4` | a painted stare between columns | 0:28.8 | 1280x720, 30 frames |
| `big-grammy.mp4` | two Grammys in the air | 0:29 | 640x836, 48 frames |
| `big-yeezus.mp4` | on stage with robed figures | 0:29 | 1000x562, 56 frames |
| `big-sign.mp4` | a sign: I told you so | 0:29 | 800x480, 50 frames |
| `big-globe.mp4` | the globe stage | 0:29 | 1100x582, 40 frames |
| `big-sparks.mp4` | sparks on a stage | 0:29 | 700x394, 56 frames |
| `big-lasers.mp4` | red lasers over a crowd | 0:29 | 700x370, 56 frames |
| `big-suit.mp4` | white suit at a microphone | 0:29 | 640x786, 56 frames |
| `big-donda.mp4` | one figure on a white floor | 0:29 | 900x494, 56 frames |
| `big-pablo.mp4` | the floating stage | 0:29 | 900x506, 56 frames |

## assets/clips/nike

Three plain clips under one line of text.

| File | What | In the film | Size |
|---|---|---|---|
| `hot97.mp4` | he leans into a microphone | 0:31.1 | 1920x1080, 13 frames |
| `radio1.mp4` | he pulls a face | 0:31.5 | 1920x1080, 10 frames |
| `yeezus-stage.mp4` | alone on a stage | 0:31.8 | 1920x1080, 25 frames |

## assets/clips/and-he-does

Full shots, the tilted wall of interviews (w-) and the wall of brands (b-).

| File | What | In the film | Size |
|---|---|---|---|
| `grin.mp4` | he walks up and grins into the lens | 0:48.4 | 1920x1080, 36 frames |
| `pm.mp4` | an interview, in a cap | 0:49.4 | 1920x1080, 16 frames |
| `mask.mp4` | a black mask, a fist | 0:49.9 | 1920x1080, 12 frames |
| `arm.mp4` | in his showroom, arm out | 0:50.2 | 1920x1080, 12 frames |
| `bw.mp4` | black and white, both hands up | 0:50.5 | 1920x1080, 14 frames |
| `dare.mp4` | an interview, hand on his chest | 0:51.5 | 1920x1080, 22 frames |
| `street.mp4` | people pass an adidas store | 0:52.1 | 1920x1080, 14 frames |
| `news.mp4` | a news banner: adidas drops Kanye West | 0:53.5 | 1920x1080, 60 frames |
| `silver.mp4` | masked, silver leather | 0:54.4 | 1920x1080, 52 frames |
| `shop.mp4` | behind a shop counter, from a music video | 0:56.1 | 1280x960, 8 frames |
| `fold.mp4` | the same, folding | 0:56.3 | 1280x960, 8 frames |
| `stock.mp4` | the same, in the stock room | 0:56.4 | 1280x960, 10 frames |
| `field.mp4` | hundreds of shoes on tarmac | 0:57.0 | 1920x1080, 10 frames |
| `knit.mp4` | a shoe, close | 0:57.3 | 1920x1080, 5 frames |
| `sole.mp4` | a sole, from the side | 0:57.4 | 1920x1080, 5 frames |
| `rows.mp4` | shoes in rows, blue light | 0:57.5 | 1920x1080, 5 frames |
| `tread.mp4` | a tread, from below | 0:57.5 | 1920x1080, 5 frames |
| `white.mp4` | white shoes in rows | 0:57.6 | 1920x1080, 5 frames |
| `proto.mp4` | a prototype, close | 0:57.7 | 1920x1080, 5 frames |
| `circle.mp4` | the spiral of shoes, dark | 0:57.8 | 1920x1080, 26 frames |
| `walk.mp4` | he walks off, from behind | 0:58.2 | 1920x1080, 36 frames |
| `clap.mp4` | an awards audience claps | 1:00.1 | 1920x1080, 16 frames |
| `seats.mp4` | an audience sits still | 1:00.5 | 1920x1080, 18 frames |
| `rip.mp4` | he holds a tombstone prop; taller than 16:9 | 1:00.9 | 1920x1364, 50 frames |
| `water.mp4` | alone across the water, black and white | 1:03.1 | 1920x1080, 20 frames |
| `floor.mp4` | one red figure on the white floor of a stadium | 1:03.6 | 1920x1080, 38 frames |
| `w-bw.mp4` | interview, black and white | 0:50.8 | 1102x620, 44 frames |
| `w-bw2.mp4` | the same, another moment | 0:50.8 | 1102x620, 44 frames |
| `w-dc.mp4` | interview, yellow wall | 0:50.8 | 1600x900, 46 frames |
| `w-mask.mp4` | the black mask | 0:50.8 | 1102x620, 44 frames |
| `w-paps.mp4` | pushing through photographers | 0:50.8 | 1102x620, 44 frames |
| `w-pm.mp4` | interview over a screen | 0:50.8 | 1102x620, 44 frames |
| `w-split.mp4` | split screen interview | 0:50.8 | 1102x620, 44 frames |
| `w-split2.mp4` | the same, another moment | 0:50.8 | 1102x620, 44 frames |
| `w-tim.mp4` | podcast studio | 0:50.8 | 1102x620, 44 frames |
| `w-x1.mp4` | showroom, talking to the left | 0:50.8 | 1102x620, 44 frames |
| `w-x2.mp4` | showroom, hands folded | 0:50.8 | 1102x620, 44 frames |
| `w-x3.mp4` | showroom, from the side | 0:50.8 | 1102x620, 44 frames |
| `w-x4.mp4` | showroom, arm out | 0:50.8 | 1102x620, 44 frames |
| `w-x5.mp4` | showroom, looking down | 0:50.8 | 1102x620, 44 frames |
| `b-adi.mp4` | adidas on a tower | 1:01.8 | 1102x620, 44 frames |
| `b-ceo.mp4` | the former head of adidas | 1:01.8 | 1102x620, 44 frames |
| `b-coat.mp4` | a shop floor with coats | 1:01.8 | 1102x620, 44 frames |
| `b-foot.mp4` | a Foot Locker front | 1:01.8 | 1102x620, 44 frames |
| `b-front.mp4` | a shop front | 1:01.8 | 1102x620, 44 frames |
| `b-leaf.mp4` | the adidas trefoil | 1:01.8 | 1102x620, 24 frames |
| `b-list.mp4` | people waiting in front of a shop | 1:01.8 | 1102x620, 40 frames |
| `b-lv.mp4` | a runway audience, green carpet | 1:01.8 | 1102x620, 44 frames |
| `b-nike.mp4` | a lit swoosh | 1:01.8 | 1102x620, 44 frames |
| `b-sign.mp4` | adidas in lights | 1:01.8 | 1102x620, 44 frames |
| `b-store.mp4` | a shop window | 1:01.8 | 1102x620, 44 frames |
| `b-times.mp4` | signs at night | 1:01.8 | 1102x620, 26 frames |

## assets/sfx

All CC0 (free to use and to pass on): Freesound, Kenney and own. 48 kHz.

| File | What | Size |
|---|---|---|
| `shutter.wav` | camera shutter: split flashes, words that blink in, plain cuts | 0.4 s |
| `tick.wav` | dry tick: everything that flickers or counts | 0.1 s |
| `tick-dry.wav` | a shorter tick | 0.0 s |
| `key-click.wav` | a key: words typed or replaced | 0.0 s |
| `air-soft.wav` | soft air: a wall runs up | 1.5 s |
| `air-low.wav` | low air: the card falls back | 2.1 s |
| `air-quick.wav` | short air: a card shoots off, a swell | 0.3 s |
| `air-short.wav` | very short air | 0.3 s |
| `air-reversed.wav` | air that grows into a cut | 0.6 s |
| `low-soft-thud.wav` | soft thud, used rarely, in the middle of the film | 0.5 s |
| `low-hit.wav` | low hit, used rarely; never in an opening | 0.7 s |
| `glitch.wav` | broken signal, two frames | 0.8 s |

## assets/sfx/finished-tracks

The film's own effect tracks, to compare density and level.

| File | What | Size |
|---|---|---|
| `opening.wav` | 0:00-0:12 | 12.0 s |
| `back-in-2002.wav` | 0:14.6-0:18.1 | 3.5 s |
| `pink-polo.wav` | 0:18.1-0:21.9 | 3.8 s |

## assets/thumbnails

35 pictures for the thumbnail wall at 0:03.3, 620 px high, with their titles in `titles.tsv`.

| File | Title | Line under it |
|---|---|---|
| `00-2009-mtv-video-music-awards.jpg` | 2009 MTV Video Music Awards | MTV |
| `01-2005-grammys-acceptance-speech.jpg` | 2005 Grammys Acceptance Speech | Recording Academy |
| `02-otis.jpg` | Otis | JAY-Z And Kanye West |
| `03-runaway-live.jpg` | Runaway Live | MTV |
| `04-yeezus-tour.jpg` | Yeezus Tour | Live |
| `05-through-the-wire.jpg` | Through The Wire | Kanye West |
| `06-kanye-west-on-sway-in-the-morning.jpg` | Kanye West On Sway In The Morning | SiriusXM |
| `07-stronger.jpg` | Stronger | Kanye West |
| `08-inside-the-yeezy-design-process.jpg` | Inside The Yeezy Design Process | Forbes |
| `09-ye-live.jpg` | Ye Live | 2026 |
| `10-yeezy-season-3.jpg` | Yeezy Season 3 | Madison Square Garden |
| `11-yeezy-season-1.jpg` | Yeezy Season 1 | The Show |
| `12-a-verse-on-the-porch.jpg` | A Verse On The Porch | Kanye West |
| `13-the-interview.jpg` | The Interview | Kanye West |
| `14-ye-live-in-jakarta.jpg` | Ye Live In Jakarta | 2026 |
| `15-kanye-west-on-hot-97.jpg` | Kanye West On Hot 97 | HOT 97 |
| `16-i-told-you-so.jpg` | I Told You So | The Red Carpet |
| `17-the-pink-polo.jpg` | The Pink Polo | Kanye West |
| `18-at-home.jpg` | At Home | Kanye West |
| `19-in-the-showroom.jpg` | In The Showroom | X17 |
| `20-ye-live-in-jakarta.jpg` | Ye Live In Jakarta | 2026 |
| `21-kanye-west-at-the-innovation-festival.jpg` | Kanye West At The Innovation Festival | Fast Company |
| `22-with-john-legend.jpg` | With John Legend | Kanye West |
| `23-the-grammys.jpg` | The Grammys | Kanye West |
| `24-fashion-week.jpg` | Fashion Week | Kanye West |
| `25-red-carpet.jpg` | Red Carpet | Kanye West |
| `26-808s--heartbreak.jpg` | 808s & Heartbreak | Kanye West |
| `27-best-rap-album.jpg` | Best Rap Album | The 2005 Grammys |
| `28-ye-live.jpg` | Ye Live | 2026 |
| `29-rolling-loud.jpg` | Rolling Loud | Live |
| `30-kanye-west-on-charlie-rose.jpg` | Kanye West On Charlie Rose | The Interview |
| `31-the-college-dropout.jpg` | The College Dropout | Kanye West |
| `32-ye-live-in-jakarta.jpg` | Ye Live In Jakarta | 2026 |
| `33-the-parking-lot-of-yeezys.jpg` | The Parking Lot Of Yeezys | Forbes |
| `34-ye-live.jpg` | Ye Live | 2026 |
