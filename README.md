# Garmin Voice Notes Web App & Transcription Service

A privacy-focused, 100% in-memory web application that matches Garmin voice notes (`.wav`) with GPS activity tracks (`.fit`), transcribes speech via Modal Labs GPU cloud functions, and outputs a correlated CSV log.

## Features

- **100% In-Memory Processing**: Zero disk writes. Files are read, matched, transcribed, and returned entirely in RAM.
- **Modal Labs Cloud Transcription**: Calls Whisper GPU functions on Modal without needing local CLI tools.
- **Browser Timestamp Alignment**: Interactive Web UI extracts initial file dates and allows batch time offsets (+1h, -1h, custom) before processing.
- **Unmatched Audio Support**: Guarantees transcription for all uploaded audio notes, even if recorded outside activity GPS boundaries.
- **Docker Containerized**: Built for 12-factor cloud container deployments.

## Modal Labs Cloud Function Setup

You do **not** need to manually build or configure Docker containers on Modal Labs. Modal builds and manages GPU containers automatically from a Python script (`modal_app.py`).

### Deploying the Cloud Function to Modal Labs

1. **Authenticate Modal CLI** (one-time setup):
   ```bash
   uv run modal setup
   ```
   *(Or generate tokens at [https://modal.com/settings/tokens](https://modal.com/settings/tokens))*

2. **Deploy the Transcription Function**:
   ```bash
   uv run modal deploy modal_app.py
   ```

Modal will automatically provision an Nvidia GPU container (`T4` or `A10G`), install FFmpeg and `faster-whisper`, pre-download the `large-v3-turbo` model weights into the cloud image, and publish your cloud function under the app name `voice-notes-transcriber`.

---

## Web App Quick Start

### 1. Environment Setup

Copy `.env.example` to `.env` and fill in your Modal Labs API credentials:

```bash
cp .env.example .env
```

Set your Modal authentication tokens in `.env`:
```env
MODAL_TOKEN_ID=ak-xxxxxxxxxxxxxxxxxxxx
MODAL_TOKEN_SECRET=as-xxxxxxxxxxxxxxxxxxxx
MODAL_APP_NAME=voice-notes-transcriber
MODAL_FUNCTION_NAME=transcribe
```

### 2. Run with Docker Compose

```bash
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

### 3. Run Locally with `uv`

```bash
uv sync
PYTHONPATH=. uv run uvicorn server:app --reload --port 8000
```

## Running Tests

```bash
PYTHONPATH=. uv run pytest tests/
```

## Architecture & Decisions

- **[CONTEXT.md](file:///Users/zettt/Code/Exercise/Garmin%20Voice%20Notes/CONTEXT.md)**: Project domain glossary
- **[ADR 0001](file:///Users/zettt/Code/Exercise/Garmin%20Voice%20Notes/docs/adr/0001-fastapi-modal-python-sdk.md)**: FastAPI & Native Modal Python SDK
- **[ADR 0002](file:///Users/zettt/Code/Exercise/Garmin%20Voice%20Notes/docs/adr/0002-timestamp-resolution-and-unmatched-transcription.md)**: Timestamp Determination & Unmatched Audio
- **[ADR 0003](file:///Users/zettt/Code/Exercise/Garmin%20Voice%20Notes/docs/adr/0003-container-environment-configuration.md)**: 12-Factor Container Environment Configuration
