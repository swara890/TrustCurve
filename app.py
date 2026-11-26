#!/usr/bin/env python3
"""
app.py - TrustCurve web server (Python standard library only).

Run:   python3 app.py          then open http://localhost:8000
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import database
import engine
import regulator
import register

BASE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(BASE, "static")
PORT = int(os.environ.get("PORT", 8000))
MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
        ".js": "application/javascript; charset=utf-8", ".svg": "image/svg+xml", ".ico": "image/x-icon"}


def run_assessment(payload, today=None):
    """Glue code: gathers register, regulator and report evidence, then calls the engine."""
    entity = str(payload.get("entity", "")).strip()[:80]
    payload["entity"] = entity
    payload["promise"] = str(payload.get("promise", ""))[:1000]
    hits = register.find(entity)
    # keep only the fields the screen needs
    hits_small = [{k: h[k] for k in ("id", "scheme", "place", "year", "summary", "quality", "url")} for h in hits]
    reg = regulator.lookup(entity)
    summary = database.entity_summary(register.canonical_key(entity), today)
    result = engine.assess(payload, summary, hits_small, reg, today)
    result["packet"] = engine.build_packet(payload, result)
    return result


class Handler(BaseHTTPRequestHandler):
    server_version = "TrustCurve/1.0"

    # ---- helpers
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def _json_body(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length > 100_000:
            raise ValueError("Request too large.")
        return json.loads(self.rfile.read(length) or b"{}")

    def log_message(self, fmt, *args):  # quieter console
        sys.stderr.write("[TrustCurve] " + fmt % args + "\n")

    # ---- GET
    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        if url.path == "/api/register":
            return self._send(200, {"rows": register.load(), "stats": register.stats()})
        if url.path == "/api/reports":
            name = (q.get("entity", [""])[0]).strip()
            key = register.canonical_key(name) if name else None
            return self._send(200, {"reports": database.list_reports(key),
                                    "summary": database.entity_summary(key) if key else None,
                                    "types": database.REPORT_TYPES})
        if url.path == "/api/meta":
            return self._send(200, {"report_types": database.REPORT_TYPES, "event_labels": engine.EVENT_LABELS,
                                    "laws": regulator.laws(), "stages": engine.STAGES,
                                    "headlines": {k: v for k, v in engine.HEADLINES.items()}})
        return self._static(url.path)

    def _static(self, path):
        if path in ("", "/"):
            path = "/index.html"
        full = os.path.realpath(os.path.join(STATIC, path.lstrip("/")))
        if not full.startswith(os.path.realpath(STATIC) + os.sep) or not os.path.isfile(full):
            return self._send(404, "Not found", "text/plain; charset=utf-8")
        with open(full, "rb") as f:
            self._send(200, f.read(), MIME.get(os.path.splitext(full)[1], "application/octet-stream"))

    # ---- POST
    def do_POST(self):
        path = urlparse(self.path).path
        try:
            payload = self._json_body()
            if not isinstance(payload, dict):
                raise ValueError("Invalid request.")
            if path == "/api/assess":
                return self._send(200, run_assessment(payload))
            if path == "/api/report":
                name = str(payload.get("entity", "")).strip()
                rh = database.hash_reporter(self.client_address[0])
                ok, msg = database.add_report(register.canonical_key(name), name, payload.get("type"),
                                              str(payload.get("date", "")), payload.get("note", ""), rh)
                return self._send(200 if ok else 400, {"ok": ok, "message": msg})
            if path == "/api/appeal":
                ok, msg = database.add_appeal(payload.get("entity"), payload.get("message"))
                return self._send(200 if ok else 400, {"ok": ok, "message": msg})
            return self._send(404, {"error": "Unknown endpoint."})
        except ValueError as e:                      # friendly validation errors
            return self._send(400, {"error": str(e)})
        except Exception as e:                       # unexpected: do not leak details
            sys.stderr.write("[TrustCurve] ERROR %r\n" % e)
            return self._send(500, {"error": "Something went wrong. Please try again."})


def main():
    database.init()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print("TrustCurve running at http://localhost:%d  (press Ctrl+C to stop)" % PORT)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
