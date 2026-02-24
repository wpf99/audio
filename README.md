# GuitarKaraoke

Remove (approximate) guitar from audio using Demucs, with a simple local web UI.

This project works by separating stems with Demucs and then remixing the non-guitar stems (drums + bass + vocals).

## Requirements

- Python 3.12 recommended
- `ffmpeg` available in PATH
- `pipx` for installing Demucs

## Quick Start (macOS/Linux)

```bash
cd /path/to/GuitarKaraoke
bash setup.sh
python3 web_app.py
```

Open `http://localhost:8000`.

## Docker (Production)

Build:

```bash
docker build -t guitarkaraoke:latest .
```

Run:

```bash
docker run --rm -p 8000:8000 \
  -e PORT=8000 \
  -e GUNICORN_WORKERS=1 \
  -e GUNICORN_THREADS=2 \
  -e GUNICORN_TIMEOUT=1800 \
  -v "$(pwd)/uploads:/app/uploads" \
  -v "$(pwd)/outputs:/app/outputs" \
  guitarkaraoke:latest
```

## CLI Usage

```bash
python3 remove_guitar.py /path/to/input.mp3 /path/to/output.mp3
python3 remove_guitar.py /path/to/input.mp3 /path/to/output.mp3 --other-level 0.5
```

## How It Works

Demucs produces stems like `drums.wav`, `bass.wav`, `vocals.wav`, and `other.wav`.
We mix drums+bass+vocals to reduce guitar presence.

## Notes

- This is an approximation. If guitar is baked into vocals or other stems, it will remain.
- Large files can take a while to process, depending on CPU.

## License

Apache-2.0. See `LICENSE`.
