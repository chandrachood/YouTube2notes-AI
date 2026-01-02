# Save to Google Drive Implementation Plan

This plan outlines the changes required to allow users to save transcripts directly to their Google Drive.

# Goal Description
Enable one-click saving of the generated transcript PDF to the user's Google Drive. This involves implementing an OAuth 2.0 authentication flow to securely access the user's Drive and uploading the file.

## User Review Required
> [!IMPORTANT]
> **Google Cloud Setup Required**
> - You must create a project in the [Google Cloud Console](https://console.cloud.google.com/).
> - Enable the **Google Drive API**.
> - Configure the **OAuth Consent Screen** (Test mode is fine for personal use).
> - Create **OAuth 2.0 Client IDs** (Web Application).
>   - Authorized Redirect URI: `http://127.0.0.1:5000/oauth2callback` (or your production URL).
> - Download the **`client_secret.json`** file and place it in the project root directory.

## Proposed Changes

### Dependencies
#### [MODIFY] [requirements.txt](file:///c:/AI%20and%20GenAI/Youtube%20Transcription/requirements.txt)
- Add `google-auth-oauthlib`
- Add `google-api-python-client`
- Add `flow` (usually part of google-auth-oauthlib but explicit check needed)

### Backend Logic
#### [MODIFY] [app.py](file:///c:/AI%20and%20GenAI/Youtube%20Transcription/app.py)
1.  **Refactor PDF Generation**: Extract the PDF creation logic from `download_pdf` into a helper function `generate_pdf_buffer(transcript, title, timestamp)` so it can be reused by the Drive uploader.
2.  **Add OAuth Routes**:
    -   `/authorize-drive`: Initiates the Google OAuth flow.
    -   `/oauth2callback`: Handles the redirect from Google, exchanges code for credentials, and stores them in the session.
3.  **Add Upload Route**:
    -   `/save-to-drive` (POST):
        -   Checks if user is authenticated. If not, redirects to `/authorize-drive`.
        -   If authenticated, generates the PDF in-memory.
        -   Uploads the PDF to the root of the user's Google Drive using the Drive API.
        -   Returns success/error message.

### Frontend
#### [MODIFY] [templates/index.html](file:///c:/AI%20and%20GenAI/Youtube%20Transcription/templates/index.html)
-   Add a "Save to Drive" button next to the existing "Download PDF" button.
-   Add a simple feedback area (or flash message) to show "File saved successfully".

## Verification Plan

### Manual Verification
1.  **Setup**: Place a valid `client_secret.json` in the root.
2.  **Auth Flow**: Click "Save to Drive" -> Verify redirect to Google -> Login/Grant Access -> Redirect back to App.
3.  **Upload**: Verify that a PDF named "[Video Title]_transcript.pdf" appears in the Google Drive root folder.
4.  **Content**: Download the file from Drive and verify it matches the downloaded PDF content.
