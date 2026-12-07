"""Vercel serverless entrypoint. Self-contained Flask app exposed as `app`."""
import os
import sys

from flask import Flask, jsonify, request, send_from_directory

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from jobfeed.feed import load, search  # noqa: E402

WEB = os.path.join(ROOT, "web")


def _load_jobs():
    for candidate in (
        os.path.join(ROOT, "data", "jobs.json"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "jobs.json"),
        "data/jobs.json",
    ):
        if os.path.exists(candidate):
            return load(candidate)
    raise FileNotFoundError("data/jobs.json was not found in the deployment bundle")


app = Flask(__name__, static_folder=WEB, static_url_path="")
JOBS = _load_jobs()


def _as_bool(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


@app.get("/jobs")
def jobs():
    return jsonify(
        search(
            JOBS,
            city=request.args.get("city") or None,
            role_contains=request.args.get("q") or None,
            fresher_only=_as_bool(request.args.get("fresher_only")),
        )
    )


@app.get("/")
def index():
    return send_from_directory(WEB, "index.html")
