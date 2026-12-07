"""Vercel serverless entrypoint. Self-contained Flask app exposed as `app`.

Loading is lazy and every route traps errors and returns them as text, so any
deployment problem (a file not bundled, say) is visible in the browser instead
of a generic 500.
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


def _jobs():
    if "data" not in _CACHE:
        from jobfeed.feed import load  # lazy: import errors surface per-request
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
        return Response("JOBS ERROR\n\n" + traceback.format_exc(), status=500, mimetype="text/plain")


@app.get("/")
def index():
    try:
        with open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8") as f:
            return Response(f.read(), mimetype="text/html")
    except Exception:
        return Response("INDEX ERROR\n\n" + traceback.format_exc(), status=500, mimetype="text/plain")


@app.get("/favicon.ico")
def favicon():
    return ("", 204)
