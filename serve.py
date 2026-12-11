#!/usr/bin/env python3
"""Static HTTP server for ./dist with directory listings disabled and custom 404."""

from __future__ import annotations

import hashlib
import http.server
import os
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
POSTCARD_FILE = ROOT / ".build_postcard.html"

ARCHIVE_SLUG_HASHES = frozenset({
    "ca9a1adea9c10619b672c0997a477141e5304d4a8a4ab3e07a97078cde5332c1",
    "1c82381e3f0a92329b8e20c05e7b6200d5c5c4e82d5deb1327fef68f76b0f2c6",
    "393539f048662d915212660704b791cc4dfa8988e4e7b241d834638eacc370d4",
    "be073ccaaec194fa40b46cc9ad76367800988e4b773f48660d21f1a105b7fd51",
    "7ee7311249b8408d20bd6fe0788313e997cdcc6b9feb759f4053426839978af9",
    "9ed78df77123d3cf716dd68d5adda80c71bb0c3329ca1946b7e9d7b83b49f162",
    "692ef3853acded2f561c02e21ce9c68fb13c671718bf4cf20823ef49c7ea3737",
    "7de1c10a9bac4fc9f0c11b925715c201bec4823a18998254cd136f4368f14cde",
    "2521169a2eaaf20a5711d15fa9b7b3b82dd480e0eb7a1a24bd2501540e43997f",
    "a823a21c2b9cb4f73b8f9f33c4dc2525a320f8f47a63b234cc00cc0b9d130482",
})


class StaticChallengeHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST_DIR), **kwargs)

    def _clean_path(self) -> str:
        return unquote(self.path.split("?", 1)[0].split("#", 1)[0])

    def _match_archive_slug(self, raw_path: str) -> tuple[str | None, bool]:
        if not raw_path.startswith("/archive/"):
            return None, False
        rest = raw_path[len("/archive/"):]
        has_slash = rest.endswith("/")
        slug = rest[:-1] if has_slash else rest
        if not slug or "/" in slug:
            return None, False
        digest = hashlib.sha256(slug.encode("utf-8")).hexdigest()
        if digest in ARCHIVE_SLUG_HASHES:
            return slug, has_slash
        return None, False

    def do_GET(self):
        raw_path = self._clean_path()
        slug, has_slash = self._match_archive_slug(raw_path)
        if slug is not None:
            if not has_slash:
                self.send_response(301)
                self.send_header("Location", f"/archive/{slug}/")
                self.end_headers()
                return
            if POSTCARD_FILE.is_file():
                body = POSTCARD_FILE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        super().do_GET()

    def send_error(self, code, message=None, explain=None):
        if code == 404:
            not_found = DIST_DIR / "404.html"
            if not_found.is_file():
                body = not_found.read_bytes()
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        super().send_error(code, message, explain)

    def list_directory(self, path):
        self.send_error(404)
        return None

    def translate_path(self, path):
        raw_path = unquote(path.split("?", 1)[0].split("#", 1)[0])
        return super().translate_path(raw_path)


def main() -> None:
    if not DIST_DIR.exists():
        raise SystemExit("dist/ does not exist. Run build.py first.")
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8080"))
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    with http.server.ThreadingHTTPServer((host, port), StaticChallengeHandler) as httpd:
        print(f"Serving {DIST_DIR} on http://{host}:{port}/", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
