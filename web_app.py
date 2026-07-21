"""Web UI for turning pasted ChatGPT/Claude notes into a single MP3 file."""

from datetime import datetime
from pathlib import Path
import os
import re
import secrets

from flask import Flask, Response, jsonify, render_template, request, send_from_directory

from chat_to_audio import clean_chatgpt_text, split_text
from speech import VOICES, build_mp3

APP_DIR = Path(__file__).parent
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", APP_DIR / "audio_output"))
MAX_CHARS = 3500

# Set APP_PASSWORD to require a password. Left unset (the local default) the app is open.
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")

app = Flask(__name__)


@app.before_request
def require_password():
    """Guard every route with basic auth when APP_PASSWORD is set."""
    if not APP_PASSWORD:
        return None

    auth = request.authorization
    if auth and secrets.compare_digest(auth.password or "", APP_PASSWORD):
        return None

    return Response(
        "Login required.",
        401,
        {"WWW-Authenticate": 'Basic realm="Notes to Audio"'},
    )


def safe_name(raw_name: str) -> str:
    """Turn a user-supplied title into a filename that is safe on Windows."""
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", raw_name).strip("_")
    return cleaned[:60] or "notes"


@app.get("/")
def index():
    voices = [(key, label) for key, (_, label) in VOICES.items()]
    return render_template("index.html", voices=voices)


@app.post("/convert")
def convert():
    data = request.get_json(silent=True) or {}
    raw_text = (data.get("text") or "").strip()

    if not raw_text:
        return jsonify(error="Paste some text first."), 400

    cleaned = clean_chatgpt_text(raw_text, skip_code=bool(data.get("skip_code")))
    if not cleaned:
        return jsonify(error="No readable text found after cleaning."), 400

    chunks = split_text(cleaned, max_chars=MAX_CHARS)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"{safe_name(data.get('name') or 'notes')}_{stamp}.mp3"

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    try:
        build_mp3(
            chunks=chunks,
            voice_key=data.get("voice") or "",
            slow=bool(data.get("slow")),
            output_file=OUTPUT_DIR / file_name,
        )
    except Exception as error:  # network failures, blocked requests, synthesis errors
        return jsonify(error=f"Could not create audio: {error}"), 500

    return jsonify(
        file_name=file_name,
        url=f"/audio/{file_name}",
        download_url=f"/download/{file_name}",
        parts=len(chunks),
        characters=len(cleaned),
    )


@app.get("/audio/<path:file_name>")
def audio(file_name: str):
    """Serve audio for in-page playback, which needs inline range requests."""
    return send_from_directory(OUTPUT_DIR, file_name)


@app.get("/download/<path:file_name>")
def download(file_name: str):
    """Serve audio as a file save.

    Mobile browsers ignore the HTML download attribute and just play the file
    inline, so force a save with a Content-Disposition attachment header.
    """
    return send_from_directory(OUTPUT_DIR, file_name, as_attachment=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"\n  Open http://127.0.0.1:{port} in your browser\n")
    app.run(host="0.0.0.0", port=port, debug=bool(os.environ.get("FLASK_DEBUG", "1") == "1"))
