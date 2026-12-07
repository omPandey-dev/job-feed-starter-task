"""HTTP server for the fresher job feed.

    GET /jobs?city=Pune&q=analyst[&fresher_only=false]  -> JSON, newest first
    GET /                                                -> the web page

Run:  python app.py   (listens on http://localhost:5050)
"""
import os
from flask import Flask, jsonify, request, send_from_directory

from jobfeed.feed import load, search

BASE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(BASE, "web")

app = Flask(__name__, static_folder=WEB, static_url_path="")

JOBS = load(os.path.join(BASE, "data", "jobs.json"))


def _as_bool(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


@app.get("/jobs")
def jobs():
    results = search(
        JOBS,
        city=request.args.get("city") or None,
        role_contains=request.args.get("q") or None,
        fresher_only=_as_bool(request.args.get("fresher_only")),
    )
    return jsonify(results)


@app.get("/")
def index():
    return send_from_directory(WEB, "index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5050)), debug=True)
