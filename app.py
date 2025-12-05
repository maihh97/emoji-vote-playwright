
from flask import Flask, jsonify, request, send_from_directory

# Serve static files from /static and expose them at /static/*
app = Flask(__name__, static_folder="static", static_url_path="/static")

# In-memory store (simple for demo; swap to a DB/file for persistence across restarts)
VOTES = {"thumbs": 0, "heart": 0, "lol": 0}


def normalize(key: str) -> str:
    """Map emoji or alias to canonical keys: thumbs, heart, lol."""
    mapping = {
        "thumbs": "thumbs", "👍": "thumbs",
        "heart": "heart",   "😍": "heart",
        "lol":   "lol",     "😂": "lol",
    }
    return mapping.get((key or "").strip(), "")


@app.get("/healthz")
def healthz():
    """Simple health check."""
    return jsonify({"status": "ok"}), 200


@app.route("/")
def root():
    """Serve the single-page app."""
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/votes")
def get_votes():
    """Return current counters."""
    return jsonify(VOTES), 200


@app.post("/api/vote")
def vote():
    """
    Increment the chosen counter.
    Request body: {"choice": "thumbs" | "heart" | "lol" | "👍" | "😍" | "😂"}
    """
    data = request.get_json(silent=True) or {}
    choice = normalize(data.get("choice"))
    if choice not in VOTES:
        return jsonify({"error": "unknown choice"}), 400

    VOTES[choice] += 1
    return jsonify(VOTES), 200


@app.post("/api/reset")
def reset_votes():
    """Reset all counters to zero (handy for Playwright tests)."""
    VOTES.update({"thumbs": 0, "heart": 0, "lol": 0})
    return jsonify(VOTES), 200


if __name__ == "__main__":
    # Dev server
    app.run(host="127.0.0.1", port=5000, debug=True)