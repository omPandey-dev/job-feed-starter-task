"""Vercel serverless entrypoint. Defines a top-level Flask `app` (required by
Vercel's Python/Flask builder).

Routing note: depending on how Vercel delivers the rewritten request, Flask may
see the real path (`/`, `/jobs`) or a function-prefixed one (`/api`,
`/api/index`, `/api/index/jobs`). A catch-all normalizes the prefix so the right
handler runs either way. Data loading is lazy and errors are returned as text so
problems are visible in the browser.
"""
import os
import sys
import traceback

from flask import Flask, Response, jsonify, request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

app = Flask(__name__)
_CACHE = {}


def _jobs_data():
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
                "jobs.json not in bundle. ROOT=%s contents=%s" % (ROOT, sorted(os.listdir(ROOT)))
            )
    return _CACHE["data"]


def _as_bool(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def _serve_jobs():
    try:
        from jobfeed.feed import search
        return jsonify(
            search(
                _jobs_data(),
                city=request.args.get("city") or None,
                role_contains=request.args.get("q") or None,
                fresher_only=_as_bool(request.args.get("fresher_only")),
            )
        )
    except Exception:
        return Response("JOBS ERROR\n\n" + traceback.format_exc(), status=500, mimetype="text/plain")


def _serve_index():
    try:
        with open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8") as f:
            return Response(f.read(), mimetype="text/html")
    except Exception:
        return Response("INDEX ERROR\n\n" + traceback.format_exc(), status=500, mimetype="text/plain")


def _normalize(path):
    """Strip any function prefix Vercel may prepend, so '/api/index/jobs' -> '/jobs'."""
    for prefix in ("/api/index", "/api"):
        if path == prefix:
            return "/"
        if path.startswith(prefix + "/"):
            return path[len(prefix):]
    return path


@app.get("/")
def index():
    return _serve_index()


@app.get("/jobs")
def jobs():
    return _serve_jobs()


@app.get("/favicon.ico")
def favicon():
    return ("", 204)


@app.route("/<path:anypath>")
def fallback(anypath):
    path = _normalize("/" + anypath).rstrip("/") or "/"
    if path == "/":
        return _serve_index()
    if path == "/jobs":
        return _serve_jobs()
    if path == "/favicon.ico":
        return ("", 204)
    return Response("Not Found (path seen: %s)" % request.path, status=404, mimetype="text/plain")
