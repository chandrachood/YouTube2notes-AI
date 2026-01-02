# YouTube Transcript to ChatGPT

A Flask web application that extracts transcripts from YouTube videos and sends them to multiple AI platforms (ChatGPT, Google Gemini, DeepSeek) for summarization and study notes generation.

[![GitHub Repository](https://img.shields.io/badge/GitHub-Repository-blue.svg)](https://github.com/ChandrachoodR/youtube-transcript-ai)

## Features

- Extract transcripts from any YouTube video using the video URL
- Preview the YouTube video within the application
- Send the transcript to ChatGPT with a pre-filled prompt for summarization and study notes
- Download transcripts as formatted PDF documents
- Clean, responsive user interface with loading indicators

## Requirements

- Python 3.6+
- Flask
- youtube-transcript-api
- requests
- reportlab (for PDF generation)
- beautifulsoup4 (for extracting video titles)

## Installation

1. Clone this repository or download the files
2. Create a virtual environment:
   ```
   python -m venv venv
   ```
3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
4. Install the required packages:
   ```
   pip install flask youtube-transcript-api requests
   ```

## Usage

### Development

1. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the Flask application:
   ```
   python app.py
   ```
4. Open your web browser and navigate to `http://127.0.0.1:5000/`
5. Enter a YouTube video URL and click "Get Transcript"
6. Review the extracted transcript
7. Click "Send to ChatGPT" to open ChatGPT in a new tab with the transcript pre-filled

### Production Deployment

For production deployment on Google Cloud Run or similar platforms:

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Run with Gunicorn (Linux/Unix):
   ```
   gunicorn --bind 0.0.0.0:8080 wsgi:app
   ```

   Or on Windows for testing:
   ```
   waitress-serve --host 0.0.0.0 --port 8080 wsgi:app
   ```

   Note: Google Cloud Run expects the app to listen on port 8080 by default.

## How It Works

1. The application extracts the video ID from the YouTube URL
2. It uses the YouTube Transcript API to fetch the transcript
3. When you click "Send to ChatGPT", it creates a URL with the transcript as a pre-filled prompt
4. The browser opens ChatGPT with this prompt, ready for summarization
5. Alternatively, you can download the transcript as a PDF document with the video title and timestamp

## Limitations

- The application requires the YouTube video to have captions/transcripts available
- Some videos may have disabled transcripts or only have auto-generated ones with lower accuracy
- The ChatGPT URL approach has limitations as ChatGPT may change its URL structure
- Very long transcripts might be truncated due to ChatGPT's input limitations

## Future Improvements

- Add support for OpenAI API integration for direct summarization
- Implement transcript cleaning and formatting options
- Add language selection for transcripts
- Include options to customize the ChatGPT prompt
