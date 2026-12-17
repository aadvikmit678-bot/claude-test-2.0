#!/usr/bin/env python3
"""Assemble the Cut room page: src/shell.html + src/styles.css + src/*.js -> board.html.

The page is one file, published as an artifact (see the cut-room skill). Run from the repository root or anywhere:
    python3 cut-room/tools/build.py            # writes cut-room/board.html, checks the script's syntax with node
    python3 cut-room/tools/build.py --dev      # also writes cut-room/dev/index.html (the page inside the publish skeleton,
                                               # with dev/mock.js standing in for Claude's runtime) for a local look
"""
import glob
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")

# what the Artifact tool wraps a page in at publish time (its small reset), so the local copy lays out the same
SKELETON_HEAD = (
    '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>'
    ":root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}"
    "body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}"
    "</style></head><body>"
)


def main():
    css = open(os.path.join(SRC, "styles.css"), encoding="utf-8").read()
    parts = sorted(glob.glob(os.path.join(SRC, "[0-9]*.js")))
    js = "\n".join(open(p, encoding="utf-8").read() for p in parts)
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        # the page runs with React and htm as globals; declare them so the check sees only real syntax errors
        f.write(js)
        tmp = f.name
    r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
    os.unlink(tmp)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        raise SystemExit("the script does not parse")
    if "</script" in js.lower():
        raise SystemExit("the script contains a closing script tag")
    shell = open(os.path.join(SRC, "shell.html"), encoding="utf-8").read()
    page = shell.replace("/*__CSS__*/", css).replace("/*__JS__*/", js)
    out = os.path.join(ROOT, "board.html")
    open(out, "w", encoding="utf-8").write(page)
    print("wrote", out, f"({len(page) / 1024:.0f} KB, {len(parts)} script parts)")
    if "--dev" in sys.argv:
        dev = os.path.join(ROOT, "dev", "index.html")
        mock = '<script src="/seed.js"></script><script src="/mock.js"></script>'
        open(dev, "w", encoding="utf-8").write(SKELETON_HEAD + mock + page + "</body></html>")
        print("wrote", dev)


if __name__ == "__main__":
    main()
