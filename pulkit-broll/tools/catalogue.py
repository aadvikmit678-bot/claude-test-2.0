"""Write CATALOGUE.md from library.json. usage: python3 -I tools/catalogue.py"""
import json
d = json.load(open("library.json")); C = d["clips"]
groups = [("Work and office", {"work","office","start","focus","thinking","editing","setup","pov"}),
          ("Calls and clients", {"calls","clients","sales","business","meetings"}),
          ("Team and strategy", {"team","strategy","planning","leadership","hq","numbers","goals"}),
          ("Creator and studio", {"creator","podcast","bts","content","studio"}),
          ("Late nights", {"late-night","grind","night"}),
          ("Travel (Japan and city)", {"travel","japan","city","autumn"}),
          ("Gym, cars, lifestyle", {"gym","discipline","car","drive","lifestyle","luxury","calm","nature","fun"}),
          ("Talking to camera (mouth moves: use only when the text is his own words)", {"talking","on-camera"})]
seen = set(); out = ["# Pulkit B-roll catalogue", "",
  "Source: Frame.io share **B roll + Text vid assets** (https://f.io/rcEbOQEn), 62 files, about 27.5 min, gone through frame by frame on 21 Dec 2026.",
  "Each row is one cut-ready moment in `footage/lib/<id>.mp4` (1080x1920, 30 fps, SDR Rec.709, no sound). `in`/`out` are seconds in the source file.",
  "Quality: **A** lead shots, **B** good, **C** filler. *low-res* = 360-540p WhatsApp copy, soft at full screen. person = someone is clearly in frame (usually Pulkit, but I have not confirmed who is who in every clip).", ""]
for title, tags in groups:
    rows = [c for c in C if c["id"] not in seen and set(c["tags"]) & tags]
    if not rows: continue
    out += [f"## {title}", "", "| id | len | q | person | what's in it | source (in-out) |", "|---|---|---|---|---|---|"]
    for c in rows:
        seen.add(c["id"])
        out.append(f"| `{c['id']}` | {c['out']-c['in']:.1f}s | {c['q']}{' *low-res*' if c.get('lowres') else ''} | {'yes' if c['person'] else '-'} | {c['desc']} | {c['src']} {c['in']}-{c['out']} |")
    out.append("")
out += ["## Not used", ""] + [f"- `{k}`: {v}" for k, v in d["rejected"].items()]
open("CATALOGUE.md", "w").write("\n".join(out) + "\n"); print(len(seen), "of", len(C), "clips catalogued")
