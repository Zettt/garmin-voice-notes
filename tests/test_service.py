import os
from datetime import UTC, datetime
from service import build_csv_log, match_notes_to_fit, parse_fit_bytes, parse_wav_bytes


def test_parse_fit_bytes():
    fit_path = "data/23741156734_ACTIVITY.fit"
    if not os.path.exists(fit_path):
        return
    with open(fit_path, "rb") as f:
        content = f.read()

    records = parse_fit_bytes(content)
    assert len(records) > 0
    assert isinstance(records[0][0], datetime)
    assert isinstance(records[0][1], float)
    assert isinstance(records[0][2], float)


def test_parse_wav_bytes():
    wav_path = "data/VoiceNotes16.wav"
    if not os.path.exists(wav_path):
        return
    with open(wav_path, "rb") as f:
        content = f.read()

    note = parse_wav_bytes("VoiceNotes16.wav", content, "2026-07-25T15:47:06Z")
    assert note["name"] == "VoiceNotes16.wav"
    assert note["nr"] == 16
    assert note["duration"] > 0
    assert note["mtime"].year == 2026


def test_match_notes_to_fit_and_unmatched_csv():
    fit_start = datetime(2026, 7, 25, 12, 0, 0, tzinfo=UTC)
    fit_end = datetime(2026, 7, 25, 14, 0, 0, tzinfo=UTC)
    records = [(fit_start, 52.5200, 13.4050), (fit_end, 52.5300, 13.4150)]

    matched_note = {
        "name": "VoiceNotes01.wav",
        "nr": 1,
        "mtime": datetime(2026, 7, 25, 13, 0, 0, tzinfo=UTC),
    }
    unmatched_note = {
        "name": "VoiceNotes02.wav",
        "nr": 2,
        "mtime": datetime(2026, 7, 25, 15, 0, 0, tzinfo=UTC),
    }

    matched, unmatched = match_notes_to_fit(
        [matched_note, unmatched_note], records, "activity.fit"
    )
    assert len(matched) == 1
    assert len(unmatched) == 1

    transcriptions = {
        "VoiceNotes01.wav": "Running fast",
        "VoiceNotes02.wav": "Post-workout note without commas",
    }
    csv_str = build_csv_log("activity.fit", matched, unmatched, transcriptions)

    assert 'activity.fit,1,2026-07-25 13:00:00,52.520000,13.405000,"Running fast"' in csv_str
    assert 'UNKNOWN,2,2026-07-25 15:00:00,,,"Post-workout note without commas"' in csv_str
