# Project Todo List

## Production Readiness
- [ ] **Security**: Disable `debug=True` in production.
- [ ] **Security**: Helper configuration via `.env` file (API keys, secrets).
- [ ] **Security**: Add CSRF protection to forms.
- [ ] **Server**: Create `gunicorn_config.py` for production server settings.
- [ ] **Logging**: Replace print statements with proper structured logging.
- [ ] **Robustness**: Improve `get_video_title` to handle scraping failures or use a better library.
- [ ] **Validation**: Add robust input validation for YouTube URLs.

## Scalability
- [ ] **Caching**: Implement `Flask-Caching` to cache transcripts and reduce API calls.
- [ ] **Performance**: Optimize PDF generation (stream response or background task).
- [ ] **Performance**: Switch to asynchronous calls for external APIs where possible.
