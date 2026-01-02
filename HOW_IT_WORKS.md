# How It Works: YouTube Transcription App

This document explains the internal logic, architecture, and workflow of the YouTube Transcription application.

## 1. Usage Overview

The application is a lightweight web tool designed to:
1.  **Extract text** from YouTube videos.
2.  **Format** the text for readability.
3.  **Bridge** the content to AI tools (ChatGPT, Gemini, DeepSeek) for summarization and study notes.
4.  **Export** the content as a PDF.

## 2. Technical Architecture

The application is built using **Python** with the **Flask** web framework. It operates as a server-side rendered application using Jinja2 templates.

### Core Dependencies
*   **Flask**: Web server and routing.
*   **YouTube Transcript API** (`youtube_transcript_api`): Fetches closed captions/transcripts from YouTube's internal APIs.
*   **BeautifulSoup4** (`bs4`): Scrapes video titles from YouTube video pages.
*   **ReportLab**: Generates PDF documents programmatically.

## 3. Detailed Logic Flow

### A. Video Processing (The "GET" & "POST" on `/`)
When a user submits a URL:
1.  **Validation & ID Extraction**:
    *   The app uses a robust **Regex** pattern (`get_youtube_video_id` function) to parse the video ID from various YouTube URL formats (standard, short URL `youtu.be`, embeds, etc.).
2.  **Transcript Retrieval**:
    *   It calls `YouTubeTranscriptApi.get_transcript(video_id)`.
    *   This library acts as a browser, fetching the hidden transcript JSON data that YouTube serves to its player.
    *   *Note*: If a video has no captions, this step returns an error which is displayed to the user.
3.  **Title Retrieval**:
    *   The app performs a standard HTTP GET request to the YouTube URL.
    *   `BeautifulSoup` parses the HTML to find the `<title>` tag, cleanly extracting the video's name.

### B. AI "Integration" (The Redirect Flow)
The app does **not** use paid API keys for ChatGPT, Gemini, or DeepSeek. Instead, it uses a user-centric "Copy & Paste" workflow to keep the app free and private.
*   **Routes**: `/send-to-chatgpt`, `/send-to-gemini`, `/send-to-deepseek`.
*   **Logic**:
    1.  The backend constructs a **Prompt**: *"Please summarize this YouTube video transcript titled '[Title]' and create study notes from it..."*
    2.  It renders `redirect.html` instead of immediately redirecting.
    3.  This page presents the user with the pre-formatted prompt and transcript, making it easy to copy the massive text block.
    4.  It provides a button to open the respective AI platform in a new tab.

### C. PDF Generation (`/download-pdf`)
The PDF generation is done entirely in-memory using `io.BytesIO` buffers, ensuring no files are stored on the server (stateless).
*   **Logic**:
    *   It initializes a formatted Canvas using **ReportLab**.
    *   **Text Wrapping**: Since PDFs don't automatically wrap text, the app creates a loop to measure string width. It splits the long transcript string into lines that fit within the 8.5x11 inch page margins.
    *   **Pagination**: It tracks the Y-coordinate. When the text reaches the bottom margin, it calls `p.showPage()` to create a new page and resets the cursor to the top.
    *   The resulting binary stream is sent to the browser with `Content-Disposition: attachment`, triggering a download.

## 4. Visual Workflow

```mermaid
graph TD
    User[User] -->|Submits URL| App[Flask App]
    App -->|Extract ID| ID_Parser[Regex Logic]
    ID_Parser -->|Video ID| API[YouTube Transcript API]
    ID_Parser -->|Video ID| Scraper[BeautifulSoup Scraper]
    
    API -->|Raw Text| App
    Scraper -->|Video Title| App
    
    App -->|Render| UI[Results Page]
    
    UI -->|Click 'Download PDF'| PDF[PDF Generator]
    PDF -->|Stream Bytes| User
    
    UI -->|Click 'Ask AI'| Redirect[Redirect Page]
    Redirect -->|Copy Text + Open URL| AI_Web[ChatGPT / Gemini / DeepSeek]
```
