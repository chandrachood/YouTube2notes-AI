import datetime
import io
import logging
import os
import re
from logging import StreamHandler
from urllib.parse import parse_qs, urlparse

import requests
from bs4 import BeautifulSoup
from flask import Flask, make_response, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFProtect
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from werkzeug.middleware.proxy_fix import ProxyFix
from youtube_transcript_api import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
    YouTubeTranscriptApiException,
)

from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Handle forwarded headers from Cloud Run / reverse proxies.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
csrf = CSRFProtect(app)

# Configure logging for containerized environments.
if not app.debug:
    app.logger.setLevel(logging.INFO)
    if not app.logger.handlers:
        stream_handler = StreamHandler()
        stream_handler.setLevel(logging.INFO)
        app.logger.addHandler(stream_handler)
    app.logger.info("YouTube Transcription startup")

VALID_VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
AI_PROMPT_TEMPLATE = (
    "Please create detailed study notes with actionable steps from this YouTube "
    "video transcript titled '{video_title}'."
)


def host_matches(hostname, domain):
    return hostname == domain or hostname.endswith(f".{domain}")


def build_ai_prompt(video_title):
    safe_title = (video_title or "YouTube Video").strip()
    return AI_PROMPT_TEMPLATE.format(video_title=safe_title)


def get_youtube_video_id(url):
    """Extract a valid YouTube video ID from common YouTube URL formats."""
    if not url:
        return None

    normalized_url = url.strip()
    if not normalized_url:
        return None
    if "://" not in normalized_url:
        normalized_url = f"https://{normalized_url}"

    parsed_url = urlparse(normalized_url)
    hostname = (parsed_url.hostname or "").lower()
    path_parts = [part for part in parsed_url.path.split("/") if part]

    video_id = None
    if host_matches(hostname, "youtu.be"):
        if path_parts:
            video_id = path_parts[0]
    elif host_matches(hostname, "youtube.com") or host_matches(
        hostname, "youtube-nocookie.com"
    ):
        if parsed_url.path == "/watch":
            video_id = parse_qs(parsed_url.query).get("v", [None])[0]
        elif path_parts and path_parts[0] in {"embed", "v", "shorts", "live"}:
            if len(path_parts) > 1:
                video_id = path_parts[1]

    if video_id and VALID_VIDEO_ID_PATTERN.fullmatch(video_id):
        return video_id
    return None


def get_transcript(video_id):
    """Get transcript text and return (transcript, error_message)."""
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript_text = " ".join(item["text"] for item in transcript_list).strip()
        if not transcript_text:
            return None, "Transcript is empty for this video."
        return transcript_text, None
    except TranscriptsDisabled:
        return None, "Transcripts are disabled for this video."
    except NoTranscriptFound:
        return None, "No transcript was found for this video."
    except VideoUnavailable:
        return None, "This video is unavailable."
    except (RequestBlocked, IpBlocked):
        app.logger.exception("Transcript request blocked for video id %s", video_id)
        return None, "Transcript retrieval is temporarily blocked. Please try again later."
    except YouTubeTranscriptApiException as exc:
        app.logger.exception("Transcript API error for video id %s: %s", video_id, exc)
        return None, "Could not retrieve transcript for this video."
    except Exception as exc:
        app.logger.exception("Unexpected transcript error for video id %s: %s", video_id, exc)
        return None, "An unexpected error occurred while retrieving the transcript."


def get_video_title(video_id):
    """Get the title of a YouTube video."""
    try:
        url = f"https://www.youtube.com/watch?v={video_id}"
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/121.0.0.0 Safari/537.36"
            )
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return og_title["content"].strip()

        title_tag = soup.find("title")
        if title_tag:
            return title_tag.text.replace(" - YouTube", "").strip()
        return "YouTube Video"
    except Exception as exc:
        app.logger.warning("Error retrieving title for %s: %s", video_id, exc)
        return "YouTube Video"


def sanitize_filename(value, max_length=120):
    """Sanitize user text to a safe filename segment."""
    sanitized = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._")
    if not sanitized:
        sanitized = "youtube_transcript"
    return sanitized[:max_length]


def render_ai_redirect(ai_platform, ai_url):
    transcript = request.form.get("transcript")
    video_title = request.form.get("video_title", "YouTube Video")

    if not transcript:
        return redirect(url_for("index"))

    return render_template(
        "redirect.html",
        video_title=video_title,
        transcript=transcript,
        prompt=build_ai_prompt(video_title),
        ai_platform=ai_platform,
        ai_url=ai_url,
    )


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; "
        "img-src 'self' https: data:; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "font-src 'self' https://cdn.jsdelivr.net data:; "
        "frame-src https://www.youtube.com https://www.youtube-nocookie.com; "
        "object-src 'none'; base-uri 'self'; frame-ancestors 'self';",
    )
    if request.is_secure:
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
        )
    return response


@app.route("/healthz", methods=["GET"])
def healthz():
    return {"status": "ok"}, 200


@app.route("/", methods=["GET", "POST"])
def index():
    transcript = None
    video_id = None
    error = None
    video_title = None

    if request.method == "POST":
        youtube_url = (request.form.get("youtube_url") or "").strip()
        if youtube_url:
            video_id = get_youtube_video_id(youtube_url)
            if video_id:
                transcript, error = get_transcript(video_id)
                if transcript:
                    video_title = get_video_title(video_id)
            else:
                error = "Invalid YouTube URL. Please enter a valid URL."
        else:
            error = "Please enter a YouTube URL."

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return render_template(
        "index.html",
        transcript=transcript,
        video_id=video_id,
        error=error,
        timestamp=timestamp,
        video_title=video_title,
    )


@app.route("/send-to-chatgpt", methods=["POST"])
def send_to_chatgpt():
    return render_ai_redirect("ChatGPT", "https://chatgpt.com/")


@app.route("/send-to-gemini", methods=["POST"])
def send_to_gemini():
    return render_ai_redirect("Google Gemini", "https://gemini.google.com/")


@app.route("/send-to-deepseek", methods=["POST"])
def send_to_deepseek():
    return render_ai_redirect("DeepSeek", "https://chat.deepseek.com/")


@app.route("/download-pdf", methods=["POST"])
def download_pdf():
    transcript = request.form.get("transcript")
    video_title = request.form.get("video_title", "YouTube Transcript")

    if not transcript:
        return redirect(url_for("index"))

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    p.setFont("Helvetica-Bold", 16)
    p.drawString(72, height - 72, f"Transcript: {video_title}")

    p.setFont("Helvetica", 10)
    p.drawString(72, height - 100, f"Generated on: {request.form.get('timestamp', '')}")
    p.setFont("Helvetica", 10)

    y_position = height - 130
    line_height = 14
    max_width = width - 144
    words = transcript.split()
    current_line = ""

    for word in words:
        test_line = current_line + " " + word if current_line else word
        line_width = p.stringWidth(test_line, "Helvetica", 10)

        if line_width <= max_width:
            current_line = test_line
        else:
            p.drawString(72, y_position, current_line)
            y_position -= line_height
            current_line = word

            if y_position < 72:
                p.showPage()
                p.setFont("Helvetica", 10)
                y_position = height - 72

    if current_line:
        p.drawString(72, y_position, current_line)

    p.save()

    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.mimetype = "application/pdf"
    safe_filename = sanitize_filename(video_title)
    response.headers["Content-Disposition"] = (
        f'attachment; filename="{safe_filename}_transcript.pdf"'
    )
    return response


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
