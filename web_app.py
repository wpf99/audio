#!/usr/bin/env python3
import os
import secrets
from pathlib import Path
from flask import Flask, render_template_string, request, send_from_directory

from karaoke import remove_vocals
from remove_guitar import remove_guitar


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)

PAGE_TEMPLATE = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <title>GuitarKaraoke</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 40px; }
      .card { max-width: 720px; padding: 24px; border: 1px solid #ddd; border-radius: 8px; }
      .row { margin-top: 18px; }
      audio { width: 100%; }
      .error { color: #b00020; }
    </style>
  </head>
  <body>
    <div class="card">
      <h2>GuitarKaraoke</h2>
      <p>Select a mode, upload audio, and preview the result.</p>
      <form method="post" enctype="multipart/form-data">
        <input type="file" name="audio_file" accept="audio/*" required>
        <div class="row">
          <label>
            Mode:
            <select name="mode">
              <option value="karaoke">Karaoke (No Vocals)</option>
              <option value="guitar_karaoke" selected>Guitar Karaoke (No Guitar)</option>
            </select>
          </label>
        </div>
        <div class="row">
          <label>
            Other stem level (for Guitar Karaoke, 0.0 - 1.0):
            <input type="number" name="other_level" min="0" max="1" step="0.1" value="0.0">
          </label>
        </div>
        <div class="row">
          <label>
            Output format:
            <select name="output_format">
              <option value="mp3" selected>MP3</option>
              <option value="wav">WAV</option>
            </select>
          </label>
        </div>
        <button type="submit">Process</button>
      </form>

      {% if error %}
        <div class="row error">{{ error }}</div>
      {% endif %}

      {% if original_url and output_url %}
        <div class="row">
          <strong>Original</strong>
          <audio controls src="{{ original_url }}"></audio>
        </div>
        <div class="row">
          <strong>{{ result_label }}</strong>
          <audio controls src="{{ output_url }}"></audio>
        </div>
      {% endif %}
    </div>
  </body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        audio_file = request.files.get("audio_file")
        if not audio_file:
            return render_template_string(PAGE_TEMPLATE, error="No file provided.")

        token = secrets.token_hex(4)
        safe_name = f"{token}_{Path(audio_file.filename).name}"
        upload_path = UPLOAD_DIR / safe_name
        audio_file.save(upload_path)

        mode = request.form.get("mode", "guitar_karaoke").lower()
        if mode not in {"karaoke", "guitar_karaoke"}:
            mode = "guitar_karaoke"

        output_format = request.form.get("output_format", "mp3").lower()
        if output_format not in {"mp3", "wav"}:
            output_format = "mp3"

        suffix = "karaoke" if mode == "karaoke" else "no_guitar"
        output_name = f"{upload_path.stem}_{suffix}.{output_format}"
        output_path = OUTPUT_DIR / output_name

        try:
            if mode == "karaoke":
                remove_vocals(upload_path, output_path, model="htdemucs")
                result_label = "Karaoke (No Vocals)"
            else:
                other_level_raw = request.form.get("other_level", "0.0")
                other_level = float(other_level_raw)
                other_level = max(0.0, min(1.0, other_level))
                remove_guitar(
                    upload_path,
                    output_path,
                    model="htdemucs",
                    other_level=other_level,
                )
                result_label = "Guitar Karaoke (No Guitar)"
        except Exception as exc:
            return render_template_string(PAGE_TEMPLATE, error=str(exc))

        original_url = f"/uploads/{upload_path.name}"
        output_url = f"/outputs/{output_name}"
        return render_template_string(
            PAGE_TEMPLATE,
            original_url=original_url,
            output_url=output_url,
            result_label=result_label,
        )

    return render_template_string(
        PAGE_TEMPLATE, original_url=None, output_url=None, result_label=None
    )


@app.route("/uploads/<path:filename>")
def get_upload(filename: str):
    return send_from_directory(UPLOAD_DIR, filename)


@app.route("/outputs/<path:filename>")
def get_output(filename: str):
    return send_from_directory(OUTPUT_DIR, filename)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
