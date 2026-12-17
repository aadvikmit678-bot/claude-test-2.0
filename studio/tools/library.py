#!/usr/bin/env python3
"""Moves the studio library between this repo and the studio page's database.

The repo keeps a copy of everything worth keeping: studio/presets/<id>.json (+ media/), studio/seed/*.json.
The page's database is what the person edits. Claude carries data between the two with the artifact tools.

  library.py files [--cut FILE]                       list the local files that belong in the page as uploads (JSON: key -> path)
  library.py state --assets MAP.json                   print the whole library as {collection: {id: document}}
  library.py ops --assets MAP.json --out DIR [--only presets,rules]
                                                       write db_write batches (ops_01.json ...), at most 40 documents each
  library.py docs --assets MAP.json --out DIR [--only presets] [--slug SLUG]
                                                       write one JSON file per document, and _calls.json for db_write_files
  library.py pull EXPORT_DIR                           read exported collections (presets.jsonl ...) and update studio/presets/*.json

MAP.json maps a key from `files` to what the upload returned: {"demo:preset-id": {"id": "...", "url": "/_blob/..."}}.
Run with: python3 -I studio/tools/library.py ...
"""
import argparse
import datetime
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .../studio
REPO = os.path.dirname(ROOT)
PRESETS = os.path.join(ROOT, "presets")
SEED = os.path.join(ROOT, "seed")


def load_presets():
    return [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(PRESETS, "*.json")))]


def load_seed(name):
    p = os.path.join(SEED, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-select_streams", "v:0", "-of", "json", path], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        st = (d.get("streams") or [{}])[0]
        return {"duration": round(float(d["format"]["duration"]), 3), "width": st.get("width"), "height": st.get("height")}
    except (ValueError, KeyError):
        return {}


def cmd_files(a):
    out = {}
    for p in load_presets():
        d = p.get("demo") or {}
        if d.get("file") and os.path.exists(os.path.join(PRESETS, d["file"])):
            out[f"demo:{p['id']}"] = os.path.join(PRESETS, d["file"])
        if d.get("poster") and os.path.exists(os.path.join(PRESETS, d["poster"])):
            out[f"poster:{p['id']}"] = os.path.join(PRESETS, d["poster"])
        if p.get("sheet") and os.path.exists(os.path.join(REPO, p["sheet"])):
            out[f"sheet:{p['id']}"] = os.path.join(REPO, p["sheet"])
    board = load_seed("palmer-board.json")
    # Reference reels are not listed here: they are other people's videos and are kept as links. One is fetched
    # into the page only when the person asks for that reel (see the studio skill).
    if board and a.cut and os.path.exists(a.cut):
        out[f"cut:{board['cut']['id']}"] = a.cut
    print(json.dumps(out, indent=1))
    return 0


def build_state(assets, stamp):
    def media(doc, prefix, key, local=None):
        m = assets.get(key)
        if m:
            doc[f"{prefix}Id"], doc[f"{prefix}Url"] = m.get("id"), m.get("url")
        return m

    state = {c: {} for c in ("projects", "lines", "refs", "clips", "presets", "rules", "cuts", "notes", "meta")}
    for p in load_presets():
        doc = {k: p.get(k) for k in ("name", "category", "status", "summary", "project", "usedAt", "ref", "recipe", "lessons", "code", "doc", "source", "madeFor") if p.get(k) is not None}
        doc.setdefault("recipe", {}); doc.setdefault("lessons", []); doc.setdefault("code", {})
        media(doc, "demo", f"demo:{p['id']}"); media(doc, "poster", f"poster:{p['id']}"); media(doc, "sheet", f"sheet:{p['id']}")
        doc["createdAt"] = doc["updatedAt"] = stamp
        state["presets"][p["id"]] = doc
    for r in load_seed("rules.json") or []:
        state["rules"][r["id"]] = {"text": r["text"], "scope": r["scope"], "on": r.get("on", True), "why": r.get("why", ""), "source": r.get("source", "seed"), "createdAt": stamp, "updatedAt": stamp}
    board = load_seed("palmer-board.json")
    if board:
        pr = dict(board["project"]); pid = pr.pop("id")
        state["projects"][pid] = {**pr, "createdAt": stamp, "updatedAt": stamp}
        for l in board["lines"]:
            l = dict(l); lid = l.pop("id")
            state["lines"][lid] = {**l, "createdAt": stamp, "updatedAt": stamp}
        for r in board["refs"]:
            r = dict(r); rid = r.pop("id"); r.pop("key", None)
            m = assets.get(f"ref:{rid}")
            doc = {**r, "status": "ready" if m else (r.get("status") or "link"), "createdAt": stamp, "updatedAt": stamp}
            if m:
                doc.update({"assetId": m.get("id"), "assetUrl": m.get("url"), **{k: v for k, v in (m.get("meta") or {}).items()}})
            state["refs"][rid] = doc
        for c in board["clips"]:
            c = dict(c); cid = c.pop("id")
            state["clips"][cid] = {**c, "createdAt": stamp, "updatedAt": stamp}
        cut = dict(board["cut"]); cid = cut.pop("id"); cut.pop("file", None)
        m = assets.get(f"cut:{cid}")
        if m:
            state["cuts"][cid] = {**cut, "assetId": m.get("id"), "assetUrl": m.get("url"), **(m.get("meta") or {}), "createdAt": stamp, "updatedAt": stamp}
            for n in board["notes"]:
                n = dict(n); nid = n.pop("id")
                state["notes"][nid] = {**n, "createdAt": stamp, "updatedAt": stamp}
    return state


def read_assets(path):
    assets = json.load(open(path, encoding="utf-8")) if path else {}
    for key, m in assets.items():  # add duration and size for videos when the local path is known
        if m.get("path") and key.split(":")[0] in ("ref", "cut") and "meta" not in m:
            m["meta"] = probe(m["path"])
    return assets


def cmd_state(a):
    print(json.dumps(build_state(read_assets(a.assets), a.stamp or datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")), ensure_ascii=False))
    return 0


def cmd_ops(a):
    state = build_state(read_assets(a.assets), a.stamp or datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    if a.slug:
        state["meta"]["app"] = {"slug": a.slug, "schema": 1}
    only = set(a.only.split(",")) if a.only else None
    ops = [{"op": "set", "path": f"{col}/{did}", "data": doc} for col, docs in state.items() if not only or col in only for did, doc in docs.items()]
    os.makedirs(a.out, exist_ok=True)
    batches, cur, size = [], [], 0
    for op in ops:  # keep each call small: at most 40 documents and about 60 kB
        n = len(json.dumps(op, ensure_ascii=False))
        if cur and (len(cur) >= 40 or size + n > 60000):
            batches.append(cur); cur, size = [], 0
        cur.append(op); size += n
    if cur:
        batches.append(cur)
    for i, b in enumerate(batches):
        json.dump(b, open(os.path.join(a.out, f"ops_{i + 1:02d}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"documents": len(ops), "batches": len(batches), "dir": os.path.abspath(a.out), "sizes": [len(json.dumps(b)) for b in batches]}))
    return 0


def cmd_docs(a):
    """One JSON file per document plus a manifest of db_write_files calls (at most 50 files each)."""
    state = build_state(read_assets(a.assets), a.stamp or datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    if a.slug:
        state["meta"]["app"] = {"slug": a.slug, "schema": 1}
    only = set(a.only.split(",")) if a.only else None
    os.makedirs(a.out, exist_ok=True)
    entries = []
    for col, docs in state.items():
        if only and col not in only:
            continue
        for did, doc in docs.items():
            fp = os.path.join(os.path.abspath(a.out), f"{col}__{did}.json")
            json.dump(doc, open(fp, "w", encoding="utf-8"), ensure_ascii=False)
            entries.append({"op": "set", "path": f"{col}/{did}", "file_path": fp})
    calls = [entries[i:i + 50] for i in range(0, len(entries), 50)]
    json.dump(calls, open(os.path.join(a.out, "_calls.json"), "w", encoding="utf-8"))
    print(json.dumps({"documents": len(entries), "calls": len(calls), "manifest": os.path.join(os.path.abspath(a.out), "_calls.json")}))
    return 0


def cmd_pull(a):
    """Bring presets edited in the page back into the repo."""
    path = next((p for p in (os.path.join(a.dir, "presets.jsonl"), os.path.join(a.dir, "presets.json")) if os.path.exists(p)), None)
    if not path:
        raise SystemExit("no presets.jsonl or presets.json in " + a.dir)
    text = open(path, encoding="utf-8").read().strip()
    try:
        rows = json.loads(text)
        rows = rows if isinstance(rows, list) else [rows]
    except ValueError:
        rows = [json.loads(line) for line in text.splitlines() if line.strip().startswith("{")]
    seen, changed = set(), 0
    for r in rows:
        body = r.get("data", r)
        pid = r.get("id") or body.get("id")
        if not pid:
            continue
        seen.add(pid)
        dst = os.path.join(PRESETS, pid + ".json")
        old = json.load(open(dst, encoding="utf-8")) if os.path.exists(dst) else {}
        keep = {k: old[k] for k in ("demo", "sheet") if k in old}  # local file pointers stay in the repo copy
        new = {"id": pid, **{k: v for k, v in body.items() if k not in ("id",)}, **keep}
        if new != old:
            json.dump(new, open(dst, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            changed += 1
    gone = [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(PRESETS, "*.json")) if os.path.basename(f)[:-5] not in seen]
    print(json.dumps({"presets_in_page": len(seen), "written": changed, "in_repo_but_not_in_page": gone}))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("files"); p.add_argument("--cut"); p.set_defaults(fn=cmd_files)
    p = sub.add_parser("state"); p.add_argument("--assets"); p.add_argument("--stamp"); p.set_defaults(fn=cmd_state)
    p = sub.add_parser("ops"); p.add_argument("--assets"); p.add_argument("--out", required=True); p.add_argument("--only"); p.add_argument("--slug"); p.add_argument("--stamp"); p.set_defaults(fn=cmd_ops)
    p = sub.add_parser("docs"); p.add_argument("--assets"); p.add_argument("--out", required=True); p.add_argument("--only"); p.add_argument("--slug"); p.add_argument("--stamp"); p.set_defaults(fn=cmd_docs)
    p = sub.add_parser("pull"); p.add_argument("dir"); p.set_defaults(fn=cmd_pull)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
