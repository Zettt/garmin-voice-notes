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
