from flask import Flask, render_template, request, redirect, url_for, make_response, send_file
from flask_wtf.csrf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix
from youtube_transcript_api import YouTubeTranscriptApi
import re
import urllib.parse
import io
import datetime
import requests
import os
import logging
from logging import StreamHandler
from bs4 import BeautifulSoup
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Apply ProxyFix to handle HTTPS headers from Cloud Run / Load Balancer
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

csrf = CSRFProtect(app)

# Configure logging
if not app.debug:
    # Use StreamHandler (stdout) for Cloud Run / Container environments
    stream_handler = StreamHandler()
    stream_handler.setLevel(logging.INFO)
    app.logger.addHandler(stream_handler)

    app.logger.setLevel(logging.INFO)
    app.logger.info('YouTube Transcription startup')

def get_youtube_video_id(url):
    """Extract the video ID from a YouTube URL."""
    # Regular expressions to match different YouTube URL formats
    youtube_regex = (
        r'(https?://)?(www\.)?'
        r'(youtube|youtu|youtube-nocookie)\.(com|be)/'
        r'(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})')
    
    match = re.match(youtube_regex, url)
    if match:
        return match.group(6)
    return None

def get_transcript(video_id):
    """Get the transcript of a YouTube video."""
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript_text = ' '.join([item['text'] for item in transcript_list])
        return transcript_text
    except Exception as e:
        app.logger.error(f"Error retrieving transcript for {video_id}: {str(e)}")
        return f"Error retrieving transcript: {str(e)}"

def get_video_title(video_id):
    """Get the title of a YouTube video."""
    try:
        url = f"https://www.youtube.com/watch?v={video_id}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.text.replace(' - YouTube', '')
        return "YouTube Video"
    except Exception as e:
        app.logger.error(f"Error retrieving title for {video_id}: {str(e)}")
        return "YouTube Video"

@app.route('/', methods=['GET', 'POST'])
def index():
    transcript = None
    video_id = None
    error = None
    video_title = None
    
    if request.method == 'POST':
        youtube_url = request.form.get('youtube_url')
        if youtube_url:
            video_id = get_youtube_video_id(youtube_url)
            if video_id:
                transcript = get_transcript(video_id)
                if transcript.startswith("Error"):
                    error = transcript
                    transcript = None
                else:
                    # Get the video title
                    video_title = get_video_title(video_id)
            else:
                error = "Invalid YouTube URL. Please enter a valid URL."
    
    # Get current timestamp for PDF generation
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return render_template('index.html', 
                          transcript=transcript, 
                          video_id=video_id, 
                          error=error,
                          timestamp=timestamp,
                          video_title=video_title)

@app.route('/send-to-chatgpt', methods=['POST'])
def send_to_chatgpt():
    transcript = request.form.get('transcript')
    video_title = request.form.get('video_title', 'YouTube Video')
    video_id = request.form.get('video_id', '')
    
    if not transcript:
        return redirect(url_for('index'))
        
    # Create a prompt for ChatGPT
    prompt = f"Please make detailed study notes with actional steps from this YouTube video transcript titled '{video_title}':\n\n{transcript}"
    
    # Encode the prompt for URL
    encoded_prompt = urllib.parse.quote(prompt)
    
    # Create a URL that opens ChatGPT with the pre-filled prompt and reference
    # Using the Glasp-style URL format with model and reference parameters
    chatgpt_url = f"https://chat.openai.com/chat?model=gpt-4o&ref=youtube-transcript-app&prompt={encoded_prompt}"
    
    # If we have a video ID, add it as a source parameter
    if video_id:
        youtube_url = f"https://www.youtube.com/watch?v={video_id}"
        encoded_source = urllib.parse.quote(youtube_url)
        chatgpt_url += f"&source={encoded_source}"
    
    # Instead of redirecting, render a template that shows the transcript with copy buttons
    return render_template('redirect.html', 
                           video_title=video_title, 
                           transcript=transcript, 
                           ai_platform="ChatGPT",
                           ai_url="https://chat.openai.com/")

@app.route('/send-to-gemini', methods=['POST'])
def send_to_gemini():
    transcript = request.form.get('transcript')
    video_title = request.form.get('video_title', 'YouTube Video')
    video_id = request.form.get('video_id', '')
    
    if not transcript:
        return redirect(url_for('index'))
        
    # Create a prompt for Gemini
    prompt = f"Please make detailed study notes with actional steps from this YouTube video transcript titled '{video_title}':\n\n{transcript}"
    
    # Render the redirect template with Gemini-specific information
    return render_template('redirect.html', 
                           video_title=video_title, 
                           transcript=transcript, 
                           ai_platform="Google Gemini",
                           ai_url="https://gemini.google.com/")

@app.route('/send-to-deepseek', methods=['POST'])
def send_to_deepseek():
    transcript = request.form.get('transcript')
    video_title = request.form.get('video_title', 'YouTube Video')
    video_id = request.form.get('video_id', '')
    
    if not transcript:
        return redirect(url_for('index'))
        
    # Create a prompt for DeepSeek
    prompt = f"Please make detailed study notes with actional steps from this YouTube video transcript titled '{video_title}':\n\n{transcript}"
    
    # Render the redirect template with DeepSeek-specific information
    return render_template('redirect.html', 
                           video_title=video_title, 
                           transcript=transcript, 
                           ai_platform="DeepSeek",
                           ai_url="https://chat.deepseek.com/")

@app.route('/download-pdf', methods=['POST'])
def download_pdf():
    transcript = request.form.get('transcript')
    video_title = request.form.get('video_title', 'YouTube Transcript')
    
    if not transcript:
        return redirect(url_for('index'))
    
    # Create a PDF in memory
    buffer = io.BytesIO()
    
    # Create a simpler PDF document directly with canvas for better performance
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Set font for title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(72, height - 72, f"Transcript: {video_title}")
    
    # Add timestamp
    p.setFont("Helvetica", 10)
    p.drawString(72, height - 100, f"Generated on: {request.form.get('timestamp', '')}")
    
    # Add transcript content - with simplified formatting
    p.setFont("Helvetica", 10)
    
    # Split transcript into chunks to avoid processing the entire text at once
    y_position = height - 130
    line_height = 14
    max_width = width - 144  # 72 points margin on each side
    
    # Process transcript in smaller chunks for better performance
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
            
            # Check if we need a new page
            if y_position < 72:
                p.showPage()
                p.setFont("Helvetica", 10)
                y_position = height - 72
    
    # Draw the last line if there's any content left
    if current_line:
        p.drawString(72, y_position, current_line)
    
    p.save()
    
    # Prepare the response
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.mimetype = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename={video_title.replace(" ", "_")}_transcript.pdf'
    
    return response

if __name__ == '__main__':
    app.run()
