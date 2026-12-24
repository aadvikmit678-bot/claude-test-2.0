# Cal AI edit: footage review

The next edit is 16:9 (1920x1080), horizontal only. It is about **Alfie Dickens**, the man who scaled Cal AI's influencer
program, and is told over the ElevenLabs voiceover (`00`, 84 s). The video is more about Alfie than about Zach, so it
needs as many clips of Alfie as the folder has.

The user's Drive folder has 23 files (7.2 GB). Every file was downloaded, transcribed with word timings (`tx/`) and
watched: sheets of every short clip at 1 or 2 frames a second, frames every 8 to 20 s of the long videos, shot lists of
the CNBC, MrBeast and day-in-the-life videos, and, for the main interview (`01`), a label for every 0.25 s of what is on
screen (`notes/onscreen01.json`, made by `scripts/onscreen01.py`). Times are exact where they come from word timings,
that labelling, a shot list or a checked frame. A "~" marks a sample time, a few seconds either way.

The raw files are in `calai-src/raw/` under their Drive names, with short names in `calai-src/k/`. Both stay local and
out of git. The repo is public, so the Drive links are not in it either.

## Files

| Key | What | Length | Format |
|---|---|---|---|
| 00 | The voiceover: the script (ElevenLabs, voice "Stalberts") | 1:24 | mp3 |
| **01** | **"Meet The Marketing Genius Behind Cal AI"**: the Superwall podcast. Joseph Choi interviews Alfie over two webcams | 35:16 | 1920x1080, 60 fps |
| 02 | Alfie's Instagram: "Spend a random Wednesday night with us" | 0:41 | 360x640, vertical |
| 03 | Alfie's Instagram: "My 5-9 after my 9-5" | 1:02 | 360x640, vertical |
| 04 | Alfie's Instagram: "My day as a 23 year old working from home" | 1:11 | 360x640, vertical |
| 05 | Alfie's Instagram: his story, told to camera in a Cal AI hoodie | 1:25 | 720x1280, vertical |
| 06 | Alfie's Instagram: "Come on a family walk with us in Wayzata" | 0:37 | 720x1280, vertical |
| 07 | "The 17-Year-Old Who Built a $1.12M/Month AI App": Zach on a podcast (host in a Whop hoodie) | 38:43 | 3840x2160, 23.976 fps |
| 08 | "Cal AI 19 year old Founder day in the life": Zach's Miami vlog | 15:34 | 1920x1080, 30 fps |
| 09 | "Going Viral Is the Easy Part": Zach on stage at TechCrunch Disrupt 2026 | 8:59 | 1920x1080, 59.94 fps |
| 10 | "How I Built A $1.4 Million/Month AI App At Age 18": CNBC Make It | 9:15 | 1920x1080, 23.976 fps |
| 11 | "I raised $5M to build an ai company to compete with Open AI": Zach launches Persona | 1:24 | 3840x2160, 30 fps |
| 12 | "I Spent 24 Hours With iOS Millionaires": Starter Story visits the Cal AI founders in New York | 6:27 | 3840x2160, 23.976 fps |
| 13 | "Sponsoring a MrBeast video for my app": Zach's vlog | 8:59 | 1920x1080, 30 fps |
| 14–20 | Instagram reels: Cal AI creator ads (reels 01, 02, 03, 05, 06, 07, 08 of the folder) | 0:09–0:57 | vertical |
| 21 | Instagram reel 09: Cal AI's own app animation, logo included | 0:10 | **1916x1080, horizontal** |
| 22 | Instagram reel 10: an edited talking-head reel about AI marketing, not Cal AI | 0:36 | vertical |

Horizontal: 01, 07–13, 21. Vertical: 02–06, 14–20, 22. In a 16:9 frame the vertical clips need a layout (side by side,
in a phone, or on a fill). 02–04 are 360x640, which is very soft at 1080p.

## The script, line by line

VO times come from the voiceover's word timings. The best fit is listed first for each line.

| # | VO | Line | Footage |
|---|---|---|---|
| 1 | 0:00.0–2.3 | This is the smartest kid in Silicon Valley. | 09 @1:35–1:50: Zach on stage with the lower third "ZACH YADEGARI, Founder, Cal AI" (checked at 1:40). 10 @1:09.5 (4.2 s): the wide sofa shot with his name. 07 @0:00–0:30: "How much money do you make?" "$1 million every month." "And how old are you?" "I'm 17." |
| 2 | 0:03.0–10.0 | At 19, he just raised $10 million for his new AI startup, months after selling his last one for over $100 million. | The new startup: 11 @0:00–0:16 Zach introduces Persona at a desk; 11 @0:16.7–0:34 the Persona Band (on the wrist, "Listening", 0:25). The sale: 01 @0:26–0:29 Zach's post "Cal AI has been acquired by MyFitnessPal" (checked 0:27.2; again at 4:20). 12 @0:00–0:22 Starter Story's intro: "they sold it for multiple millions". *Amounts: see "Checking the script".* |
| 3 | 0:10.9–15.1 | While people his age were sitting in classrooms, he was out there driving fucking Lambos. | Classrooms: 10 @0:10.6 (1.5 s) school books on his desk, a high school yearbook among them; 10 @0:21.1 (2.5 s) young Zach at a laptop. Lambos, all from 10: 0:00.0 (2.7 s) the rear, with a "CAL AI" licence plate; 0:02.7 (1.4 s) the car in the driveway; 0:04.1 (2.0 s) Zach at the wheel; 0:06.0 and 0:06.8 open-top on the road; 1:28.4 (2.5 s); 1:30.8, 1:32.7 driving, hands on the wheel; 1:47.1 (2.1 s) from the front; 8:00.8 (2.9 s); 8:16.6 (4.3 s) Zach driving; 8:46.5 (4.2 s). 10 @0:40.5 (5.9 s): the title card beside the car (title burned in). The "make it" logo is in the top right of every shot. |
| 4 | 0:15.7–19.0 | His name is Zach Yadegari, the teenager behind Cal AI. | 09 @1:35–1:50 the lower third. 10 @0:25–0:33, his own words: "My name is Zach Yadegari. I'm 18 years old and the co-founder and CEO of Cal AI." |
| 5 | 0:19.7–24.4 | Everyone knows Zach, but barely anyone knows the guy who actually built the machine behind it. | Zach in front of an audience and cameras: 09 wides at ~0:15, ~1:25, ~5:25; 13 @4:41.7 (86 s) the MrBeast shoot. Then the turn to Alfie: 01 split screen (e.g. 14:56–16:13). |
| 6 | 0:24.9–27.8 | Two years ago, this guy was fixing chairs at a soccer stadium. | 05 @0:25–0:28: his three Allianz Field photos, inside his vertical video (the entrance with the "Allianz Field" sign; Alfie in a Minnesota United rain jacket; rows of seats; checked 25.4, 26.4, 27.4). 01 @0:07–0:09 and @4:25–4:30: his LinkedIn, "Stadium Operations, Minnesota United FC, Feb 2024 – Aug 2024 … Operating and planning events at the Allianz Field" (checked 0:08.2, 4:28). 01 @4:38.36–4:39.26, clean: Alfie says "just kind of like fixing chairs". 05 @0:21.0–0:28.6, in his own words: "So I took a part-time job at Minnesota United, and was a stadium ops guy. So basically I was fixing chairs, you know, putting gates out on the game day." |
| 7 | 0:28.3–32.9 | Then he built the influencer machine that took Cal AI to $60 million a year. | 01 @0:26–0:29: Zach's post with "And we broke $60M in ARR along the way" boxed in red (checked 0:27.2). 01 @4:14.0–4:16.8, Alfie: "At the peak, it was like 60 million a year" (on screen: the split screen, then the post). The creator ads 14–20. |
| 8 | 0:33.3–34.7 | His name is Alfie Dickens. | 01 @0:09.75–0:11.50: Alfie smiling, with the name "Alfie Dickens" and an arrow burned in (checked 0:10.5). Clean: 01 @18:46–18:56 a big smile (checked 18:50); @14:28–14:35 a smile (checked 14:30); @8:12 a thumbs up. |
| 9 | 0:35.5–36.9 | So how did he actually do it? | Alfie thinking, clean: 01 @24:28–24:40; @12:18–12:32. |
| 10 | 0:37.3–40.4 | There was no genius growth hack, just pure brute force. | 01 @0:32–0:35: the host, "…an insane amount of brute force" (captioned). Alfie explaining with his hands, clean: 01 @16:58–17:28 (checked 17:00; a finger raised at 17:24). |
| 11 | 0:41.1–46.1 | 25 assistants sending 100 cold emails each, every single day for two years. | 01 @0:35.0–0:36.5: a dashboard, "Total Assistants 25", the rest blurred (checked 0:35.6). 01 @0:37–0:40.5: counters, "306 / 975 / 1,643 / 2,172 Contacted". 01 @0:30–0:31.5: a yellow spreadsheet. 01 @34:35.3–34:48.0, clean: Alfie on the team growing from five assistants, a hundred a day each. 01 @34:48–35:16: the slide "Cal AI influencer outreach funnel: 2,000 outreach per day (25 assistants x 100 each)". |
| 12 | 0:46.8–51.1 | 220,000 creators contacted and only 2,000 actually signed. | 01 @0:41–0:47: a counter, "Total number of attendees with profile", running 16,123 → 71,402 → 126,682 → 181,961 → 214,207 (checked 0:45.6). 01 @0:28.7–0:31.1, Alfie: "We reached out to about 220,000 influencers" (captioned; on screen 0:28.8–0:29.8, then the split screen). |
| 13 | 0:51.6–52.1 | One percent. | 01 @0:47.0–0:51.8: the host, "if you reach out to a thousand influencers, you might sign ten. Sometimes one." (captioned). |
| 14–15 | 0:52.8–57.0 | But the outreach wasn't the real game. The real game was what he did with the ones who said yes. | 01 @6:48–7:05, clean: "I wrote like a script that I would kind of say on every single call … it's all about building relationships" (checked 6:55). 01 @8:07–8:53: relationships with creators; a thumbs up at 8:12, a hand on his neck at 8:20. |
| 16 | 0:57.6–60.2 | Every creator swore they could get him a million views. | The creators: 19 (0:00–0:20), 20 (0:00–0:10), 15, 16. 01 @9:37.8–9:59.5, clean: Alfie on minimum view clauses, "minimising risk for us". |
| 17 | 1:00.6–05.3 | So instead of arguing, Alfie just agreed and put 800,000 in the contract as the guarantee. | 01 @0:58.5–1:04.0, Alfie: "Let's maybe just put a minimum view clause on it of 800,000 because you can easily get a million." (captioned, checked 1:01.1). The slides: 01 @1:04–1:15 "Minimum view clause negotiation trick", and @9:59.5–11:08.5 "How to use minimum view clauses". |
| 18–19 | 1:06.0–11.8 | And everyone thinks influencer marketing gets worse the more you saturate a niche. For Cal AI, it got more profitable. | 01 @12:32–13:28: the table "Early stage / Later (brand awareness built)" (checked 13:00). 01 @14:26.0–14:56.2, clean: "we are kind of taking over the fitness space … we were trying to take over for sure. And we ended up doing so", smiling (wave at 14:52). 01 @16:41.4–16:51.4, clean: "we paid them like twenty thousand for the month and they did a hundred and twenty thousand of signups". 10 @6:41.7 (5.3 s): "Most of the money from scaling Cal AI was put toward influencer marketing" (burned in). |
| 20 | 1:12.2–15.9 | Because by the time the seventh creator posted, the audience was already sold. | 01 @13:50–14:00: the graphic "What is the rule of 7?" (checked 13:55). 01 @12:46.6, Alfie (over the table slide): "the rule of marketing is you usually see it seven times before you actually buy". The creator ads 14–18 back to back; each ends on Cal AI's result screen. |
| 21–22 | 1:16.3–21.3 | They weren't thinking, what the fuck is this? They were waiting for their favorite creator to finally use it. | 01 @21:18.8–23:53.5: Jesse from the Mormon Wives show, her TikTok on the interview's screen, scanning with Cal AI at ~22:04–22:12 (checked 22:08), both webcams at the right. 19 (Tarynn scans strawberries, 0:18–0:33), 20 (the scan at 0:11). 01 @23:49, the host: "oh I wonder if this creator is gonna finally use Cal AI". |
| 23–24 | 1:21.6–23.6 | That's not marketing anymore. That's a trend. | 01 @23:37.1–23:39.4, Alfie: "a goal for us at Cal AI was to turn Cal AI into a trend" (over a HYROX TikTok). 01 @25:56–28:28: HYROX trend TikToks. Alfie, clean: 01 @19:31.5–19:52.5 smiling (checked 19:36), or the air quotes at 20:36. |

The voiceover transcript shows "Then, Then he built" at 0:28.3. Only one "Then" can be heard. The second is a transcription
artifact.

## Alfie on camera

He sits at a light wood-panelled wall, lit by daylight from the left. He wears a white cap with a black script logo and a
dark grey Cal AI T-shirt. The framing is head and shoulders on his own webcam, slightly high and static.

### 01, alone in full frame, clean: 9 min 23 s

After the opening (from 1:52), every shot of him alone is free of captions and graphics.

| In–out | Length | What he says, how he looks |
|---|---|---|
| 4:30.0–4:33.8 | 3.8 s | "I was doing part-time work at Minnesota…" |
| 4:37.5–4:54.0 | 16.5 s | "just kind of like fixing chairs" (4:38.4–4:39.3); then working for influencers on commission |
| 4:57.2–5:42.8 | 45.5 s | Jake from Cal AI called about one of his creators; they talked football; he asked if they were hiring; a two-week trial. "stadium ops guy" at 5:38.9 |
| 6:12.8–6:17.2 | 4.5 s | "it's a good question … working with Jake and Zach" |
| 6:19.8–6:26.5 | 6.8 s | the game plan; Cal AI's "golden moment", the photo feature (6:24.6) |
| 6:30.2–7:27.2 | 57.0 s | creators who show the app without pushing it; his call script (6:48–7:05); "just try and sneak our app in there" |
| 8:07.0–8:53.5 | 46.5 s | the secret sauce: seamless integrations, the photo feature, relationships; a thumbs up at 8:12, a hand on his neck at 8:20; "we're basically friends at this point" |
| 9:37.8–9:59.5 | 21.8 s | minimum view clauses are normal now; "it was just like minimising risk for us" |
| 12:18.2–12:32.0 | 13.8 s | influencer marketing changed: agents drive up the prices |
| 14:26.0–14:56.2 | 30.2 s | "we are kind of taking over the fitness space"; smiling; a wave at 14:52 |
| 16:13.0–17:28.2 | 75.2 s | goals of 50, then 100 signings a month ("three a day"); a creator paid $20k brought in $120k in signups (16:41.4–16:51.4); a second creator in the same niche flopped; hands at 17:00, a finger raised at 17:24 |
| 18:41.5–19:12.5 | 31.0 s | the McDonald's drive-through guy, made to scan fries with Cal AI; a big smile at 18:50 |
| 19:31.5–19:52.5 | 21.0 s | comedy views don't convert; smiling at 19:36 |
| 19:58.2–20:12.8 | 14.5 s | recipe and food videos didn't work |
| 20:17.0–20:44.2 | 27.2 s | people watching food videos don't want to think about calories; air quotes at 20:36 |
| 20:47.0–20:51.8 | 4.8 s | "To this day probably like big creators that do kind of like day…" |
| 20:55.0–21:18.8 | 23.8 s | day-in-the-life creators scan their breakfast; "one of the Mormon wives, Jesse" |
| 24:23.8–25:19.8 | 56.0 s | critics of the AI's accuracy, and why the photo feature still matters; a hand over his face at the start |
| 31:59.8–32:50.0 | 50.2 s | landing Jesse through her manager; getting creators into group chats. He leans out of frame at 32:43–32:45 |
| 34:35.2–34:48.0 | 12.8 s | the outreach team: five assistants at the start, a hundred a day each, then more |

### 01, the opening (0:00–1:52), with captions burned in

| In–out | On screen |
|---|---|
| 0:02.75–0:04.75 | "just kind of like fixing chairs." |
| 0:09.75–0:11.50 | the name "Alfie Dickens" with an arrow, no caption |
| 0:28.75–0:29.75 | "we've reached out to about" |
| 0:58.75–1:04.25 | "Let's maybe just put a" / "minimum view clause on it of" / "800,000" / "because you can easily get a million." |

The opening is a narrated hook that the voiceover follows closely, almost line for line. Its graphics, in order: his LinkedIn (0:00–0:02, 0:07–0:09), Jake
Castillo's X profile (0:11–0:14), the Cal AI App Store card (0:15–0:17), a DM to Jake Castillo (0:17–0:20), Cal AI's
social profiles (0:21–0:25), Zach's acquisition post (0:26–0:29), a spreadsheet (0:30–0:31), the 25 assistants (0:35–0:36),
the "Contacted" counters (0:37–0:40), the counter to 214,207 (0:41–0:47), a TikTok screen with both webcams (0:52–0:55)
the clause slide (1:04–1:15) and "What we'll cover" (1:24–1:47). The host's sponsor reads follow (Superwall, Rork), 1:52–3:01.

### 01, split screen: 8 min

His webcam is in a box at the left (x 40–913, y 292–787, 874x496 px) on navy, with the host's box on the right. Filling
the frame from his box means 2.2x enlargement, which is soft. Some stretches carry the host's question in a blue box at the
bottom. Stretches of 6 s or longer: 3:38–3:55, 3:59–4:15, 5:43–6:13, 7:27–7:41, 7:44–7:52, 7:57–8:07, 8:53–9:10,
9:14–9:38, 11:08–12:18, 13:29–13:50, 14:00–14:26, 14:56–16:13, 17:28–17:40, 23:53–24:24, 25:20–25:54, 33:44–34:35.

During the TikTok screen recordings (21:19–23:53, 25:55–32:00) both webcams sit small in a column at the right.

### 01, slides with his round portrait: 4.6 min

| In–out | Slide |
|---|---|
| 3:11–3:38 | "Cal AI influencer program at peak": joined month 1–2 with ~20–30 creators; scaled to 200+ active creators; each creator posting 4 videos a month |
| 9:59–11:08 | "How to use minimum view clauses": creator claims they can hit 1M views; set the clause at 70–80% of what they promised; frame it as "for your comfort, not our safety"; they can't argue, they set the expectation |
| 12:32–13:28 | the table: early stage / later (brand awareness built). CPM target: as low as possible / could spend more. Why: first exposure, won't buy yet / seen it 7+ times, ready to buy. Result: low / higher conversion per view |
| 17:40–18:36 | "Cal AI content niches ranked by ROI": best, fitness vlog; good, bodybuilders, women's fitness, weight loss; hard, mom influencers; weak, comedy and viral niches |
| 34:48–35:16 | "Cal AI influencer outreach funnel": 2,000 outreach per day (25 assistants x 100 each) |

The slides at 1:04–1:47 carry the host's portrait instead.

### His own posts

| Key | What, in order | Sound |
|---|---|---|
| 02 | Night at his desk; "Gym time" (driving); "3 sets of annoy Symone" (gym); "Some back"; "Quick Gatorade and walk into a pole stop"; "Dinner at the in-laws"; "Home sweet home" (Alfie, thumbs up, 0:32); "Dessert and bake off"; "Good night" (Symone) | music |
| 03 | "My 5-9 after my 9-5 (Really my 6-10 after my 8-6 but that's less cool)": desk at night; 6:05 pm finish work; 6:07 pm "Get ready for Jim"; drive to the gym; 6:10 pm "Work on that chest"; 6:49 pm "Walk with R Kid"; 7:22 pm "Start Dinna"; 7:25 pm shower; 7:40 pm dinner; 8 pm "Finish the night with work" | music |
| 04 | "My day as a 23 year old working from home": 7:50 am walk; 8:20 am breakfast; 8:35 am "Say bye to Symone"; 8:40 am start work at his home desk; 4:45 pm "Last hour of work outside" (laptop on the porch, a pumpkin); 5:56 pm back day; 7:45–8:02 pm dinner; 8:10 pm "And chill…" | music |
| 05 | To camera in a black Cal AI hoodie. 0:05–0:08 his App Store Connect screen ($5.30M). 0:25–0:28 his Allianz Field photos. His words: "And that's how I went from being unemployed, living at my girlfriend's parents house, to helping build a business that now does $5.3 million a month. I moved to the US from England to play football in college … So I took a part-time job at Minnesota United, and was a stadium ops guy. So basically I was fixing chairs … I get this random call and it's the co-founder of a new app called Cal AI … landed me a trial week at Cal AI" | speech |
| 06 | Family walk in Wayzata: the lake boardwalk, a coffee shop, a dog, Symone with the baby in a stroller; Alfie in sunglasses at 0:01, 0:10, 0:23–0:26 | music |

Captions are burned into 02–04 and into the first seconds of 06. 06 shows the baby's face. 02–04 show Symone and her
parents' home.

### His quotes, word-timed (01)

| In–out | Quote | On screen |
|---|---|---|
| 0:00.5–0:04.5 | "This is my first ever job. I was a stadium ops guy, just kind of like fixing chairs." | LinkedIn, then Alfie (captioned) |
| 0:28.7–0:31.1 | "We reached out to about 220,000 influencers." | Alfie (captioned), then the split screen |
| 0:58.5–1:04.0 | "Let's maybe just put a minimum view clause on it of 800,000 because you can easily get a million." | Alfie (captioned) |
| 4:14.0–4:16.8 | "At the peak, it was like 60 million a year." | split screen, then Zach's post |
| 4:25.3–4:39.3 | "This is my first ever job … I was a stadium ops guy, just kind of like fixing chairs." | LinkedIn and Alfie (clean 4:30.0–4:33.8 and from 4:37.5) |
| 6:48.0–7:05.0 | "I wrote like a script … it's all about building relationships really" | Alfie, clean |
| 10:15.8–10:21.2 | "let's maybe just put a minimum view clause on it of 800,000 because you can easily get a million" | slide |
| 12:46.6–12:51.0 | "the rule of marketing is you usually see it seven times before you actually buy it" | slide |
| 14:42.8–14:48.3 | "we were trying to take over for sure. And we ended up doing so" | Alfie, clean |
| 16:41.4–16:51.4 | "we paid them like twenty thousand for the month and they did a hundred and twenty thousand of signups" | Alfie, clean |
| 22:21.5–22:27.3 | "we always try to get the app inside the first 15 seconds" | Jesse's TikTok |
| 23:37.1–23:50.2 | "a goal for us at Cal AI was to turn Cal AI into a trend … it's like a trend to do so" | HYROX TikTok |
| 34:49.4–35:00.4 | "now we have about 25 marketing assistants … So that's 2000 influencers every single day" | slide |

## Checking the script

- **"At 19, he just raised $10 million"**: nothing in the folder says $10M. The title of 11 says $5M, and the video names
  no amount. 09 confirms he is 19 and launched Persona.
- **"selling his last one for over $100 million"**: not in the folder. 09's host: MyFitnessPal acquired it "for I believe
  millions, no one would actually give me the actual number". 12: "sold it for multiple millions"; at the end of 2024
  they turned down "low eight figure" offers (5:37–6:08).
- **"$60 million a year"**: Zach's post, "we broke $60M in ARR" (01 @0:27). Alfie, "At the peak, it was like 60 million a
  year" (01 @4:14). 09's host says $30M in annual revenue.
- **"Two years ago … fixing chairs at a soccer stadium"**: his words in 01 and 05. His LinkedIn: Stadium Operations at
  Minnesota United FC, part-time, Feb–Aug 2024; Head of Growth at Cal AI from Jul 2024.
- **"25 assistants sending 100 cold emails each, every single day"**: Alfie, 01 @34:29–35:05. He adds that they don't
  always hit 100: "sometimes 60, 70, or even 50 or 40". He says "reach out"; "cold emails" is the host's word.
- **"220,000 contacted … only 2,000 signed … One percent"**: 220,000 is Alfie's (0:28.7). "A couple thousand" signed and
  "sign 10, sometimes 1" in a thousand are the host's narration (0:43–0:52). Alfie himself says 200+ creators at a time and
  50 to 100 signings a month.
- **"put 800,000 in the contract"**: his example (01 @0:58, @10:15). Elsewhere he would set it at 700,000.
- **"the seventh creator"**: his rule of seven counts exposures, not creators (01 @12:46).
- **"he built the influencer machine"**: Alfie "helped grow the influencer marketing program up from scratch", joining a
  month or two in with 20–30 creators (01 @3:09–3:38). At Disrupt, Zach credits his co-founder Blake Anderson as "the
  pioneer of this influencer marketing playbook" (09 @7:45–8:38).
- About Alfie: 23 (04's caption), from England, came to the US to play college football (05), married (05, "my wife's
  dad"; 01 @26:32, "my wife").

## File by file

### 01 · "Meet The Marketing Genius Behind Cal AI" (Superwall podcast)

- 35:16, 1920x1080, 60 fps. A remote recording: Alfie's webcam and the host Joseph Choi's (white wall, window).
- On screen: Alfie alone 9.6 min (9.4 min of it clean), split screen 8.0 min, slides 4.6 min, screen recordings and
  graphics 12.1 min, the host alone 1.0 min (`notes/onscreen01.json`).
- Burned in: captions on every shot of the opening (0:00–1:52), the name card at 0:09.75, the host's questions in blue boxes
  on the split screen (4:12, 6:04, 8:04, 9:32, 11:56, 16:12, 17:32, 26:04, 27:40, 34:28), "LINK IN THE DESCRIPTION" on the
  host's sponsor shots.
- Sponsor reads by the host: Superwall and Rork (1:52–3:01), SpyTok (32:51–33:42).
- Screen recordings: Zach's X profile (3:56), Zach's post (4:20), the LinkedIn (4:25–4:30), Cal AI on a phone (6:28,
  7:56), the rule of 7 (13:50–14:00), a comedy creator at the Statue of Liberty (~19:24), a food video (~19:56), a
  vlogger's window view (~20:52), Jesse's TikToks (21:19–23:53, again ~28:36–29:00), HYROX TikToks (~23:32–23:48,
  25:56–28:28), Love Island creators' TikTok grids (29:08–31:56).
- Topics: his first job and how he joined (3:09–5:43), the playbook and relationships (5:43–9:00), minimum view clauses
  (9:00–11:48), ROI and the rule of seven (11:48–15:00), signing goals and niches (15:00–21:20), the best content, day-in-the-
  life creators (20:28–23:00), trends and HYROX (23:00–28:00), Love Island and Jesse (29:00–32:40), the outreach team
  (34:00–35:16).

### 07 · "The 17-Year-Old Who Built a $1.12M/Month AI App" (Zach on a podcast)

- 38:43, 3840x2160, 23.976 fps. A dark studio with two angles: Zach in a black quarter-zip at a mic, and the host in a Whop
  hoodie. Ad cards: Whop "Now Hiring" (15:30–15:55); a Shopify read in another room (31:06–31:57).
- 0:00–0:30, the hook: "How much money do you make?" "Make $1 million every month." "And how old are you?" "I'm 17."
- His first website at 13, sold at 16 for $100,000 (4:10–5:45); still in high school, a math test tomorrow (11:03).
- The influencer system (18:48–38:39): one in 100 influencers replies (19:09); CPM against RPM (19:39–21:00); paying up
  front for four videos (21:03); from $100 to $100,000 a month per influencer (21:51); the app shown without its name
  (22:37); the minimum view clause (33:08.6); "in the first 15 seconds just show the product" (35:04.5).

### 08 · "Cal AI 19 year old Founder day in the life" (Zach in Miami)

- 15:34, 1920x1080, 30 fps, a wide action camera. Yellow subtitles burned in at ~9:15 and ~12:15. 97 shots.
- "Where's the Lambo?" and then the Tesla (0:20). The Tesla Model S on self-drive: the screen 0:32.5–0:43.3, Zach driving
  0:43.3–1:03.5. A house tour with friends from 1:33.8, a mansion with a race car on the wall (4:31.6–4:36.2), the office
  (5:14.7–5:25.8), a Brickell balcony view (6:18.7–6:36.4), his revenue dashboard 6:44.2–7:08.1 ("Last 24 hours, 192k …
  total sales for the last 30 days, 4.46 million"), a steak dinner (7:43.3–7:50.9), the Museum of Ice Cream Miami
  (8:01.6–12:25), Pucci's Pizza (12:32.0–12:48.0), Brickell at night (13:24.7–14:34.9), his desk at night
  (14:45.1–15:34.0).

### 09 · "Going Viral Is the Easy Part" (TechCrunch Disrupt 2026)

- 8:59, 1920x1080, 59.94 fps. Builders Stage: Zach in a denim jacket, the host in a striped dress. Title card 0:00–0:10,
  "How to Create Viral Growth and Capitalize On It". Lower third 1:35–1:50. Wides at ~0:15, ~1:25, ~1:55, ~5:25, ~7:15,
  ~8:05.
- The host's intro (0:10–1:09): Cal AI hit $30M in annual revenue, was acquired by MyFitnessPal, he left to launch Persona,
  he is 19. The first thousand customers came from one influencer's story post (1:25–1:55). Revenue by month: $30K, $100K,
  $300K, $500K, $1M by month six (5:52–6:50). Blake Anderson pioneered the influencer playbook (7:45–8:38).

### 10 · "How I Built A $1.4 Million/Month AI App At Age 18" (CNBC Make It)

- 9:15, 1920x1080, 23.976 fps, 156 shots. The "make it" logo in the top right throughout, with burned-in captions.
- The Lamborghini: see script line 3. Also: the P&L, "Cal AI profit & loss: January – June 2025", gross profit
  $8,164,325.57, net operating income $1,643,260.96 (0:56.4, 3.4 s; again 4:24.7); the four co-founders in a photo with name
  labels (3:26.4, 3.8 s); "The app now has 30 employees" over a "Hard work over hope" banner (3:22.7); "It's been downloaded
  8.3 million times" (3:33.4); "Running Cal AI" beside the car (3:41.3); "Zach sold his gaming website, Totally Science,
  when he was 16 years old for about $100,000" (6:10.9); "Most of the money from scaling Cal AI was put toward influencer
  marketing" (6:41.7); "Zach is a freshman at the University of Miami's business school" (7:16.3); the pink sofa interview
  throughout; the gym (~2:00); his gaming PC (~1:45); a grocery store (~3:35, 8:23.4).

### 11 · "I raised $5M to build an ai company to compete with Open AI" (Persona)

- 1:24, 3840x2160, 30 fps. Italic captions burned in throughout.
- Zach at a desk in a striped polo (0:00–0:16, 0:34–1:00, 1:08–1:15); the Persona Band on white (0:16.7–0:34; on the wrist,
  "Listening", 0:25; "Ready to speak", 0:28.5); phone overlays: a text to "Mac" about pre-orders, an Uber from the airport,
  DoorDash.

### 12 · "I Spent 24 Hours With iOS Millionaires" (Starter Story)

- 6:27, 3840x2160, 23.976 fps. The "Starter Story" logo in the top right, with titles burned in. Times are keyframes.
- Pat Walls with Zach and Blake Anderson in New York: four at a table (0:00), Sensor Tower numbers, 1M downloads, $2M (0:13),
  the two in a garden (0:18), "The real story" (0:22), arriving at their office (0:30), the sofa (0:41.9–0:48.5,
  1:26.7–3:00), "Meet the team" and a FaceTime with Henry and Jake (3:16–4:28), walking in New York (4:45), Elizabeth
  Street Garden (4:50–6:03), "Cal AI Revenue Growth", $1M in 2024 to $35M in 2025 (5:16.1), "Managing team conflict"
  (6:20.8).
- Blake: "co-founder slash investor slash advisor at Cal AI" (1:22). Zach: the first month 30K, the second over 100, a
  million a month within eight months (2:19).

### 13 · "Sponsoring a MrBeast video for my app"

- 8:59, 1920x1080, 30 fps, 62 shots. Some white capital subtitles burned in, plus black text cards (1:23.9, 2:54.1, 8:58.0).
- A morning talk at home (0:00–0:27); JFK (0:32–0:40); the plane (0:40.6, 5.1 s); a Tesla and Chick-fil-A (0:56–1:06);
  MrBeast's studio: the fan-art wall (1:40.3, 9.1 s), the warehouses, the parking lot with RVs (2:30.6); the gym set where
  the sponsored segment is filmed (4:30.5–6:22; one take of 86 s at 4:41.7); talking heads at home (2:55.7, 6:24.5) and in
  the Tesla (7:13.8–8:02); the flight home at night (8:10–8:58).
- His words: "spent half a million dollars for? Just a handshake?" (3:12–3:40). The contestant: "I've been using this app
  called Cal AI" (4:45–5:10). Zach comes on set (5:10–6:20).

### 14–22 · Instagram reels

| Key | What | Burned in |
|---|---|---|
| 14 | McDonald's vs real food: "Why eat fast food…" (650 calories), steak, shrimp and asparagus, scanned with Cal AI, "Only 450 calories with 35g of protein" | captions |
| 15 | "How'd you get shredded?" (a lifter, 0:00–0:02), five plates "Eating healthy", "And tracking my calories with Cal AI" | captions |
| 16 | "On a cut? But craving chips?" Doritos, then Quest chips, scanned: "Only 140 cals with 18g of protein" | captions |
| 17 | "Struggling with cravings on a cut?" Grocery swaps (Doritos, Ben & Jerry's, Maynards against lighter ones), scanned: "Fast, Simple, Accurate!" | captions |
| 18 | Gym, then beef, asparagus and risotto scanned with Cal AI (450) | none |
| 19 | Creator Tarynn: "Nutrition Tracking With CalAI", strawberries scanned, "use code TARYNN to save" | captions, speech |
| 20 | A creator in her car: holiday PR boxes, a Cal AI scan (0:11–0:12), followers "June 664, Now 37.4K" (0:17) | captions, speech |
| 21 | Cal AI's app animation: logo (0:00–0:01, 0:08.5–0:10), a meal scanned, logged meals, the week calendar, 2,581 calories. Horizontal and clean | none |
| 22 | A marketer's reel about posting AI workflows; typewriter captions, cutaways. Not Cal AI: possibly a style reference | captions, speech |

## What the folder doesn't have

- No 16:9 footage of Alfie outside his webcam interview. His own clips are vertical, and three of them are 360x640.
- No video of him at the stadium: only the three photos inside 05.
- Nothing of the 25 assistants or the outreach work, and no contract.
- No shot of Alfie with Zach or the other founders. He is not in 12's team visit.
- Jesse's TikTok and the HYROX and Love Island creator videos exist only as screen recordings inside 01, with the webcams
  beside them.
