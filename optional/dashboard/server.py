"""Local single-user dashboard. No persistent server-side audit history."""

import argparse
import json
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]

lock = BoundedSemaphore(2)
HTML = Path(__file__).with_name("dashboard.html")


def review(data):
    url = data["url"].strip()
    parts = urlsplit(url)
    if (
        parts.scheme not in ("https", "http")
        or not parts.hostname
        or parts.username is not None
        or parts.port not in (None, 80, 443)
        or len(url) > 2048
        or parts.fragment
        or any(c.isspace() for c in url)
    ):
        raise ValueError()
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "report"
        cmd = [ROOT / "seo", "review", url, "--out", output]
        if "html" in data:
            page = Path(tmp) / "page.html"
            page.write_text(data["html"])
            cmd.extend(["--file", page])
        subprocess.run(
            cmd,
            timeout=65,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return json.loads((output / "review.json").read_text())


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, value, page=False):
        raw = value if page else json.dumps(value).encode()
        self.send_response(code)
        self.send_header(
            "Content-Type", "text/html; charset=utf-8" if page else "application/json"
        )
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        )
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path != "/":
            return self.reply(404, {})
        self.reply(
            200,
            HTML.read_bytes().replace(b"const live=false", b"const live=true"),
            True,
        )

    def do_POST(self):
        allowed = {
            f"{host}:{self.server.server_port}" for host in ("localhost", "127.0.0.1")
        }
        host = self.headers.get("Host")
        if (
            self.path != "/review"
            or host not in allowed
            or self.headers.get("Origin") != "http://" + host
            or self.headers.get_content_type() != "application/json"
        ):
            return self.reply(
                403, {"error": "Open the local dashboard address printed at startup."}
            )
        if not lock.acquire(False):
            return self.reply(
                429, {"error": "Two reviews are running. Try again shortly."}
            )
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 4000000:
                raise ValueError()
            data = json.loads(self.rfile.read(length))
            self.reply(200, review(data))
        except (ValueError, TypeError, KeyError, AttributeError):
            self.reply(
                400,
                {
                    "error": "Enter a public HTTP or HTTPS address without login details or a fragment. Keep files under 3 MB."
                },
            )
        except (OSError, subprocess.SubprocessError):
            self.reply(
                422,
                {
                    "error": "Could not review this page. Check the public URL, try saved HTML or run ./seo doctor."
                },
            )
        finally:
            lock.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    httpd = ThreadingHTTPServer(("127.0.0.1", parser.parse_args().port), Handler)
    print(f"Open http://127.0.0.1:{httpd.server_port}/ • Ctrl+C to stop", flush=True)
    httpd.serve_forever()
