"""Loopback-only editor and preview. Source files are never writable through HTTP."""
import argparse
import json
import re
import shutil
import tempfile
import uuid
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from build import ROOT, configuration, render

PREFIX = "/suzuka_kossy/"


def prepare(root):
    site = root / PREFIX.strip("/")
    render(ROOT, site, configuration())
    shutil.copytree(ROOT / "dev", site / "dev")
    return site


class PreviewHandler(SimpleHTTPRequestHandler):
    def list_directory(self, path):
        self.send_error(404)
        return None

    def allowed_host(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def do_GET(self):
        if not self.allowed_host():
            return self.send_error(403)
        path = urlsplit(self.path).path
        if path == "/":
            self.send_response(302)
            self.send_header("Location", PREFIX)
            self.end_headers()
        elif path == PREFIX + "dev/settings":
            self.respond(200, configuration())
        elif self.headers.get("Range") and Path(self.translate_path(path)).suffix.lower() in (".mp4",".webm",".wav",".mp3",".pdf"):
            self.send_range(path)
        else:
            super().do_GET()

    def send_range(self, path):
        file = Path(self.translate_path(path))
        if not file.is_file():
            return self.send_error(404)
        size = file.stat().st_size
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers["Range"])
        if not match or not any(match.groups()):
            return super().do_GET()
        first, last = match.groups()
        start = int(first) if first else max(0, size-int(last))
        end = min(int(last), size-1) if first and last else size-1
        if not 0 <= start <= end:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.end_headers()
            return
        self.send_response(206)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Type", self.guess_type(str(file)))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end-start+1))
        self.end_headers()
        with file.open("rb") as stream:
            stream.seek(start)
            remaining = end-start+1
            while remaining:
                chunk = stream.read(min(65536,remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def respond(self, status, obj):
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if (not self.allowed_host() or self.headers.get("Origin") != "http://" + self.headers["Host"]
                or self.path != PREFIX + "dev/preview"):
            return self.send_error(403)
        length = int(self.headers.get("Content-Length", 0))
        if not (0 < length <= 500000):
            return self.send_error(413)
        try:
            data = json.loads(self.rfile.read(length))
            folder = uuid.uuid4().hex
            dest = Path(self.directory) / "draft" / folder / PREFIX.strip("/")
            render(ROOT, dest, data)
            self.respond(200, {"url": "/draft/" + folder + PREFIX})
        except (ValueError, TypeError, KeyError, AttributeError, OSError) as exc:
            self.respond(400, {"error": str(exc)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8027)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        prepare(Path(tmp))
        handler = partial(PreviewHandler,directory=tmp)
        with ThreadingHTTPServer(("127.0.0.1", args.port),handler) as server:
            print(f"http://127.0.0.1:{server.server_port}{PREFIX}", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
