#!/usr/bin/env python3
"""Turn a preset folder into the document the Cut room board stores for it.

    python3 preset_doc.py .claude/skills/edit-presets/presets/three-strips --media media.json > doc.json

The folder holds preset.json (the card: what, how, next, refs, beats, numbers, lessons, inputs, files) and PRESET.md
(the full write-up, stored on the board as `doc`). media.json holds what was uploaded to the board for it:

    {"preview": "<asset id>", "poster": "<asset id>", "sheet": "<asset id>", "w": 720, "h": 1280,
     "versions": [{"label": "Zuckerberg (Palmer edit)", "preview": "<asset id>", "poster": "<asset id>", "note": "..."}]}

Write the result with ArtifactData: set presets/<id> for a new preset; for one that is already on the board, read it
first and update only the fields you changed, so the user's own edits on the board are kept.
"""
import argparse
import json
import os
import sys
import time

KEEP = ("title", "kind", "category", "status", "what", "how", "next", "say", "format", "fps", "source", "refs", "beats",
        "numbers", "lessons", "inputs", "files", "match")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--media", help="JSON file with the uploaded asset ids")
    ap.add_argument("--added-at", type=int, help="milliseconds; defaults to now")
    a = ap.parse_args()
    p = json.load(open(os.path.join(a.folder, "preset.json")))
    doc = {k: p[k] for k in KEEP if k in p}
    doc.setdefault("status", "ready")
    doc.setdefault("say", "apply preset " + p["id"])
    for k in ("next", "refs", "beats", "numbers", "lessons", "inputs", "files"):
        doc.setdefault(k, [])
    md = os.path.join(a.folder, "PRESET.md")
    if os.path.isfile(md):
        doc["doc"] = open(md).read()
    m = json.load(open(a.media)) if a.media else {}
    for k in ("preview", "poster", "sheet", "w", "h"):
        if m.get(k):
            doc[k] = m[k]
    if m.get("versions"):
        doc["versions"] = m["versions"]
    doc["built"] = True
    doc["addedAt"] = a.added_at or int(time.time() * 1000)
    json.dump(doc, sys.stdout, indent=1, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
