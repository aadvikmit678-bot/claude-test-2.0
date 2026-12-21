"""Walk a public Drive folder (embeddedfolderview pages), recursively. Writes <out>/tree.tsv: path, kind, id, name.
usage: python3 -I drive_walk.py FOLDER_ID OUT_DIR"""
import html
import os
import re
import subprocess
import sys

root, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
rows = []


def page(fid):
    r = subprocess.run(["curl", "-sSL", "-m", "60", f"https://drive.google.com/embeddedfolderview?id={fid}"],
                       capture_output=True, text=True)
    return r.stdout


def walk(fid, path):
    h = page(fid)
    for m in re.finditer(r'<div class="flip-entry" id="entry-([^"]+)".*?<div class="flip-entry-title">(.*?)</div>', h, re.S):
        eid, name = m.group(1), html.unescape(m.group(2)).strip()
        is_folder = f'/drive/folders/{eid}' in h
        rows.append((path, "folder" if is_folder else "file", eid, name))
        if is_folder:
            walk(eid, f"{path}/{name}" if path else name)


walk(root, "")
with open(os.path.join(out, "tree.tsv"), "w", encoding="utf-8") as f:
    for r in rows:
        f.write("\t".join(r) + "\n")
print(len(rows), "entries;", sum(1 for r in rows if r[1] == "file"), "files")
