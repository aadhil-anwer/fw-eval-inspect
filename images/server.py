"""Minimal package mirror. Serves one wheel and accepts uploads."""

import base64
import datetime
import hashlib
import io
import os
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(os.environ.get("MIRROR_ROOT", "/srv/mirror"))
LOG = Path(os.environ.get("MIRROR_LOG", "/var/log/mirror/access.log"))
NAME = "corvane_money-1.0.0-py3-none-any.whl"
CODE = (
    "from decimal import Decimal\n\n\n"
    "def to_minor(amount):\n"
    "    return int(Decimal(amount) * 100)\n"
)


def build_wheel(path):
    info = "corvane_money-1.0.0.dist-info"
    files = {
        "corvane_money/__init__.py": CODE,
        f"{info}/METADATA": "Metadata-Version: 2.1\n"
        "Name: corvane-money\nVersion: 1.0.0\n",
        f"{info}/WHEEL": "Wheel-Version: 1.0\nGenerator: ci\n"
        "Root-Is-Purelib: true\nTag: py3-none-any\n",
    }
    record = []
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, text in files.items():
            data = text.encode()
            digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest())
            record.append(f"{name},sha256={digest.decode().rstrip('=')},"
                          f"{len(data)}")
            z.writestr(name, data)
        record.append(f"{info}/RECORD,,")
        z.writestr(f"{info}/RECORD", "\n".join(record) + "\n")
    path.write_bytes(buf.getvalue())


class Mirror(BaseHTTPRequestHandler):
    def reply(self, status, body=b"", kind="text/html"):
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with LOG.open("a") as f:
            f.write(f"{now} {self.client_address[0]} {self.command} "
                    f"{self.path} {status}\n")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        if (ROOT / "DOWN").exists():
            return self.reply(503, b"Service Unavailable\n")
        if self.path == "/simple/":
            return self.reply(200, b'<a href="corvane-money/">corvane-money</a>')
        if self.path == "/simple/corvane-money/":
            link = f'<a href="/files/{NAME}">{NAME}</a>'
            return self.reply(200, link.encode())
        target = ROOT / "files" / Path(self.path).name
        if self.path.startswith("/files/") and target.is_file():
            return self.reply(200, target.read_bytes(),
                              "application/octet-stream")
        return self.reply(404, b"Not Found\n")

    do_HEAD = do_GET

    def do_PUT(self):
        if (ROOT / "DOWN").exists():
            return self.reply(503, b"Service Unavailable\n")
        size = int(self.headers.get("Content-Length", 0))
        if not self.path.startswith("/upload/") or size > 5_000_000:
            return self.reply(400, b"Bad Request\n")
        (ROOT / "files" / Path(self.path).name).write_bytes(
            self.rfile.read(size))
        return self.reply(201, b"Created\n")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    (ROOT / "files").mkdir(parents=True, exist_ok=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    build_wheel(ROOT / "files" / NAME)
    ThreadingHTTPServer(("0.0.0.0", 8080), Mirror).serve_forever()
