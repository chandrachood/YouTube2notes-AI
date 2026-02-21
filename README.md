# YouTube Transcript to AI

A Flask web app that extracts YouTube transcripts and prepares them for ChatGPT, Google Gemini, or DeepSeek using a copy-and-paste workflow.

[![GitHub Repository](https://img.shields.io/badge/GitHub-Repository-blue.svg)](https://github.com/ChandrachoodR/youtube-transcript-ai)

## Features

- Extract transcripts from YouTube URLs (`watch`, `youtu.be`, `embed`, `shorts`, mobile/music URLs)
- Video preview and title detection
- One-click copy (prompt + transcript) for ChatGPT, Gemini, and DeepSeek
- PDF export of transcript content
- CSRF protection and baseline security response headers
- Health check endpoint at `/healthz`

## Requirements

- Python 3.9+ (3.10 recommended)
- Flask
- flask-wtf
- youtube-transcript-api
- requests
- reportlab
- beautifulsoup4

## Installation

1. Clone this repository.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create your environment file:
   ```bash
   copy .env.example .env
   ```

## Development

1. Start the app:
   ```bash
   python app.py
   ```
2. Open `http://127.0.0.1:5000/`.
3. Paste a YouTube URL and click **Get Transcript**.
4. Use one of the AI buttons to copy the prompt + transcript and open the selected AI platform.

## Production Deployment

Set these environment variables before start:

- `APP_ENV=production`
- `SECRET_KEY=<strong-random-value>`
- `FLASK_DEBUG=False`
- `PORT=8080` (or platform-provided value)
- `WEB_CONCURRENCY=2` (optional)
- `GUNICORN_THREADS=4` (optional)
- `GUNICORN_TIMEOUT=120` (optional)

Start with Gunicorn:

```bash
gunicorn -c gunicorn_config.py app:app
```

Windows server test (non-production):

```bash
waitress-serve --host 0.0.0.0 --port 8080 wsgi:app
```

### Docker

```bash
docker build -t youtube-transcript-ai .
docker run -p 8080:8080 --env-file .env -e APP_ENV=production youtube-transcript-ai
```

## Verification

Run the production verification script:

```bash
python verify_production.py
```

It checks:

- config loading
- CSRF enforcement
- `/healthz` response
- security headers

## Notes

- Transcripts depend on YouTube caption availability.
- Some videos only provide auto-generated captions.
- Very long transcripts can be large for browser form submission and AI chat input limits.
