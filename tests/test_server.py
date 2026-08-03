import json
import os
from fastapi.testclient import TestClient
from server import app

client = TestClient(app)


def test_index_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "Garmin Voice Notes" in response.text
    assert "100% In-Memory Processing" in response.text


def test_process_endpoint_unmatched_transcription():
    wav_path = "data/VoiceNotes16.wav"
    if not os.path.exists(wav_path):
        return

    with open(wav_path, "rb") as f:
        wav_bytes = f.read()

    files = [("wav_files", ("VoiceNotes16.wav", wav_bytes, "audio/wav"))]
    data = {"skip_transcription": "true"}

    response = client.post("/api/process", files=files, data=data)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    csv_text = response.text
    assert "fit_file,note_nr,timestamp,latitude,longitude,transcription" in csv_text
    assert "UNKNOWN,16" in csv_text


def test_cached_transcription_skips_modal():
    wav_path = "data/VoiceNotes16.wav"
    if not os.path.exists(wav_path):
        return

    with open(wav_path, "rb") as f:
        wav_bytes = f.read()

    files = [("wav_files", ("VoiceNotes16.wav", wav_bytes, "audio/wav"))]
    cached_map = {"VoiceNotes16.wav": "Cached transcription text"}
    data = {"cached_transcriptions_json": json.dumps(cached_map)}

    response = client.post("/api/process", files=files, data=data)
    assert response.status_code == 200
    csv_text = response.text
    assert "Cached transcription text" in csv_text


def test_standalone_wav_upload_without_fit():
    wav_path = "data/VoiceNotes16.wav"
    if not os.path.exists(wav_path):
        return

    with open(wav_path, "rb") as f:
        wav_bytes = f.read()

    # Post WAV files only with NO fit_file argument
    files = [("wav_files", ("VoiceNotes16.wav", wav_bytes, "audio/wav"))]
    cached_map = {"VoiceNotes16.wav": "Standalone voice note without GPS"}
    data = {"cached_transcriptions_json": json.dumps(cached_map)}

    response = client.post("/api/process", files=files, data=data)
    assert response.status_code == 200
    csv_text = response.text
    assert "UNKNOWN,16" in csv_text
    assert "Standalone voice note without GPS" in csv_text
