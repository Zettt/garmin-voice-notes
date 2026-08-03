import json
import logging
from typing import Annotated

from fastapi import FastAPI, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, Response

from service import (
    build_csv_log,
    match_notes_to_fit,
    parse_fit_bytes,
    parse_wav_bytes,
    transcribe_audio_modal,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("voice_notes")

app = FastAPI(
    title="Garmin Voice Notes Processing Service",
    description="Correlate Garmin voice notes with FIT activity GPS data and cloud transcription.",
)


@app.post("/api/process")
async def process_files(
    wav_files: list[UploadFile],
    fit_file: UploadFile | None = None,
    metadata_json: Annotated[str | None, Form()] = None,
    cached_transcriptions_json: Annotated[str | None, Form()] = None,
    skip_transcription: Annotated[bool, Form()] = False,
):
    """
    Process FIT and WAV files completely in RAM, transcribe voice notes via Modal,
    and return downloadable CSV stream. Zero persistent disk storage used.
    Skips Modal transcription calls for files present in cached_transcriptions_json.
    """
    if not wav_files:
        raise HTTPException(status_code=400, detail="No WAV files uploaded.")

    # Parse metadata overrides (filename -> last_modified_iso)
    meta_map = {}
    if metadata_json:
        try:
            meta_map = json.loads(metadata_json)
        except Exception:
            logger.warning("Failed to parse metadata_json, using defaults")

    # Parse cached transcriptions map (filename -> text)
    cached_map = {}
    if cached_transcriptions_json:
        try:
            cached_map = json.loads(cached_transcriptions_json)
        except Exception:
            logger.warning("Failed to parse cached_transcriptions_json")

    # 1. Parse FIT activity file (if provided)
    fit_records = []
    fit_filename = "UNKNOWN.fit"
    if fit_file and fit_file.filename:
        fit_filename = fit_file.filename
        fit_bytes = await fit_file.read()
        if fit_bytes:
            try:
                fit_records = parse_fit_bytes(fit_bytes)
            except Exception as e:
                logger.error(f"Error parsing FIT file: {e}")

    # 2. Parse WAV files in RAM
    wav_notes = []
    transcriptions = {}

    for w_file in wav_files:
        if not w_file.filename:
            continue
        w_bytes = await w_file.read()
        if not w_bytes:
            continue

        # Get custom timestamp from metadata or fallback to default
        custom_iso = meta_map.get(w_file.filename)
        note = parse_wav_bytes(
            filename=w_file.filename,
            wav_bytes=w_bytes,
            last_modified_iso=custom_iso,
        )
        wav_notes.append(note)

        # Check client cache first to skip Modal re-transcription when tweaking time offsets
        if w_file.filename in cached_map and cached_map[w_file.filename]:
            transcriptions[w_file.filename] = cached_map[w_file.filename]
        elif skip_transcription:
            transcriptions[w_file.filename] = ""
        else:
            transcription_text = transcribe_audio_modal(w_bytes)
            transcriptions[w_file.filename] = transcription_text

    # 3. Match notes to FIT records
    matched, unmatched = match_notes_to_fit(wav_notes, fit_records, fit_filename)

    # 4. Build CSV response stream in memory
    csv_content = build_csv_log(
        fit_name=fit_filename,
        matched=matched,
        unmatched=unmatched,
        transcriptions=transcriptions,
    )

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=garmin_voice_notes.csv",
            "Cache-Control": "no-store, no-cache, must-revalidate",
        },
    )


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    """Serve single-page Web UI."""
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()
