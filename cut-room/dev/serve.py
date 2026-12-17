#!/usr/bin/env python3
"""Serve the Cut room page locally with its media, for a look before publishing.

    python3 cut-room/tools/build.py --dev
    python3 cut-room/dev/serve.py --blobs BLOBS.json --seed SEED.js [--port 8765]

BLOBS.json maps an asset id to a local file ({"<id>": "/path/to/file.mp4"}); the page asks for /_blob/<id>, as it
does when published. SEED.js sets window.__SEED for dev/mock.js. Byte ranges are served, so videos seek.
"""
import argparse
import json
import mimetypes
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))


class H(BaseHTTPRequestHandler):
    blobs = {}
    seed = None

    def log_message(self, *a):
        pass

    def send_file(self, path, ctype=None):
        if not os.path.isfile(path):
            self.send_error(404)
            return
        size = os.path.getsize(path)
        ctype = ctype or mimetypes.guess_type(path)[0] or "application/octet-stream"
        start, end = 0, size - 1
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 16, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                left -= len(chunk)

    def do_GET(self):
        path = self.path.split("?")[0].split("#")[0]
        if path in ("/", "/index.html"):
            return self.send_file(os.path.join(HERE, "index.html"), "text/html; charset=utf-8")
        if path == "/mock.js":
            return self.send_file(os.path.join(HERE, "mock.js"), "text/javascript; charset=utf-8")
        if path == "/seed.js":
            if self.seed and os.path.isfile(self.seed):
                return self.send_file(self.seed, "text/javascript; charset=utf-8")
            body = b"window.__SEED = {};"
            self.send_response(200)
            self.send_header("Content-Type", "text/javascript")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/_blob/"):
            f = self.blobs.get(path[len("/_blob/"):])
            return self.send_file(f) if f else self.send_error(404)
        self.send_error(404)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blobs")
    ap.add_argument("--seed")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    if a.blobs:
        H.blobs = json.load(open(a.blobs))
    H.seed = a.seed
    print(f"http://127.0.0.1:{a.port}/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
