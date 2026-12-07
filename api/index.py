"""Vercel serverless entrypoint. Exposes a WSGI callable `app`.

Nothing that can fail is run unguarded at import time: if Flask itself can't be
imported (e.g. requirements didn't install), `app` falls back to a tiny raw-WSGI
app that returns the traceback as text, so the browser shows the real cause
instead of an opaque "could not import" 500.
"""
import os
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    from flask import Flask, Response, jsonify, request
    _IMPORT_ERROR = None
except Exception:
    _IMPORT_ERROR = traceback.format_exc()


def _text_wsgi(body, status="500 Internal Server Error"):
    data = body.encode("utf-8")

    def _app(environ, start_response):
        start_response(status, [("Content-Type", "text/plain; charset=utf-8"),
                                ("Content-Length", str(len(data)))])
        return [data]

    return _app


if _IMPORT_ERROR is not None:
    # Flask unavailable: serve the reason so it is visible in the browser.
    app = _text_wsgi("FLASK IMPORT FAILED\n\n" + _IMPORT_ERROR)
else:
    app = Flask(__name__)
    _CACHE = {}

    def _jobs():
        if "data" not in _CACHE:
            from jobfeed.feed import load
            for candidate in (
                os.path.join(ROOT, "data", "jobs.json"),
                os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "jobs.json"),
                "data/jobs.json",
            ):
                if os.path.exists(candidate):
                    _CACHE["data"] = load(candidate)
                    break
            else:
                raise FileNotFoundError(
                    "jobs.json not in bundle. ROOT=%s contents=%s"
                    % (ROOT, sorted(os.listdir(ROOT)))
                )
        return _CACHE["data"]

    def _as_bool(value, default=True):
        if value is None:
            return default
        return value.strip().lower() not in {"0", "false", "no", "off"}

    @app.get("/jobs")
    def jobs():
        try:
            from jobfeed.feed import search
            return jsonify(
                search(
                    _jobs(),
                    city=request.args.get("city") or None,
                    role_contains=request.args.get("q") or None,
                    fresher_only=_as_bool(request.args.get("fresher_only")),
                )
            )
        except Exception:
            return Response("JOBS ERROR\n\n" + traceback.format_exc(),
                            status=500, mimetype="text/plain")

    @app.get("/")
    def index():
        try:
            with open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8") as f:
                return Response(f.read(), mimetype="text/html")
        except Exception:
            return Response("INDEX ERROR\n\n" + traceback.format_exc(),
                            status=500, mimetype="text/plain")

    @app.get("/favicon.ico")
    def favicon():
        return ("", 204)
