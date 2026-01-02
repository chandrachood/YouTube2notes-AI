# How to Push Code to Google Cloud Run

This guide explains how to deploy the YouTube Transcription app to Google Cloud Run. These commands allow anyone with the correct permissions to deploy the code.

## Prerequisites

1.  **Install Google Cloud SDK**: Download and install the `gcloud` CLI from [cloud.google.com/sdk](https://cloud.google.com/sdk/docs/install).
2.  **Authenticate**:
    ```bash
    gcloud auth login
    ```
3.  **Set Your Project**:
    Replace `YOUR_PROJECT_ID` with your actual Google Cloud Project ID (e.g., `gen-lang-client-0871420115`).
    ```bash
    gcloud config set project YOUR_PROJECT_ID
    ```
4.  **Enable Required APIs** (One-time setup):
    ```bash
    gcloud services enable run.googleapis.com cloudbuild.googleapis.com
    ```

## Deployment Steps

### 1. Generate a Secure Secret Key
Cloud Run requires a secure `SECRET_KEY` for the Flask session. Generate one using Python:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```
*Copy the output string.*

### 2. Run the Deployment Command
Run the following command from the root directory of the project.

**Replace the placeholders:**
*   `YOUR_PROJECT_ID`: Your Google Cloud Project ID.
*   `YOUR_GENERATED_SECRET_KEY`: The string you copied in step 1.

```bash
gcloud run deploy youtube-transcription \
  --source . \
  --project YOUR_PROJECT_ID \
  --allow-unauthenticated \
  --region us-central1 \
  --set-env-vars "FLASK_DEBUG=False,SECRET_KEY=YOUR_GENERATED_SECRET_KEY"
```

### 3. Verify Deployment
*   The command will output a **Service URL** (e.g., `https://youtube-transcription-xyz-uc.a.run.app`).
*   Visit this URL to test the live application.

## Troubleshooting
*   **Artifact Registry prompt**: If asked to create an Artifact Registry repository (e.g., `[us-central1-docker.pkg.dev/...]`), type `y` (yes).
*   **Permissions**: Ensure your Google account has the `Cloud Run Admin` and `Service Account User` roles on the project.
