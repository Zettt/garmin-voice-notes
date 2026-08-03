import csv
import io
import logging
import os
import re
import wave
from datetime import UTC, datetime, timedelta

from fit_tool.fit_file import FitFile
from fit_tool.profile.messages.record_message import RecordMessage

logging.disable(logging.CRITICAL)


def parse_fit_bytes(fit_bytes: bytes) -> list[tuple[datetime, float, float]]:
    """Parse raw FIT file bytes entirely in memory and return sorted GPS records."""
    fit_file = FitFile.from_bytes(fit_bytes)
    records = []

    for record in fit_file.records:
        msg = record.message
        if isinstance(msg, RecordMessage):
            if (
                msg.position_lat is not None
                and msg.position_long is not None
                and msg.timestamp is not None
            ):
                ts_dt = datetime.fromtimestamp(msg.timestamp / 1000.0, tz=UTC)
                lat = msg.position_lat
                lon = msg.position_long
                records.append((ts_dt, lat, lon))

    records.sort(key=lambda x: x[0])
    return records


def natural_sort_key(s: str):
    return [
        int(text) if text.isdigit() else text.lower() for text in re.split(r"(\d+)", s)
    ]


def parse_wav_bytes(
    filename: str, wav_bytes: bytes, last_modified_iso: str | None = None
) -> dict:
    """Parse WAV audio bytes in memory to get audio duration and start timestamp."""
    with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
        nframes = wf.getnframes()
        framerate = wf.getframerate()
        duration = nframes / float(framerate) if framerate > 0 else 0.0

    if last_modified_iso:
        try:
            mtime = datetime.fromisoformat(last_modified_iso.replace("Z", "+00:00"))
            if mtime.tzinfo is None:
                mtime = mtime.replace(tzinfo=UTC)
        except Exception:
            mtime = datetime.now(UTC)
    else:
        mtime = datetime.now(UTC)

    start_time = mtime - timedelta(seconds=duration)

    match = re.search(r"\d+", filename)
    nr = match.group(0) if match else filename

    return {
        "name": filename,
        "nr": nr,
        "bytes": wav_bytes,
        "mtime": mtime,
        "start_time": start_time,
        "duration": duration,
    }


def transcribe_audio_modal(
    wav_bytes: bytes, app_name: str | None = None, func_name: str | None = None
) -> str:
    """Transcribe audio bytes using Modal cloud transcription function."""
    app_name = app_name or os.getenv("MODAL_APP_NAME", "voice-notes-transcriber")
    func_name = func_name or os.getenv("MODAL_FUNCTION_NAME", "transcribe")

    try:
        import modal

        fn = modal.Function.from_name(app_name, func_name)
        result = fn.remote(wav_bytes)
        return str(result).strip()
    except Exception as e:
        # Fallback error string if Modal call or credentials are unavailable
        return f"[Modal transcription unavailable: {e}]"


def match_notes_to_fit(
    wav_notes: list[dict],
    records: list[tuple[datetime, float, float]],
    fit_name: str,
) -> tuple[list, list]:
    """Match voice notes to FIT activity records based on timestamp."""
    if not records:
        return [], wav_notes

    start_fit = records[0][0]
    end_fit = records[-1][0]

    matched = []
    unmatched = []

    for note in wav_notes:
        mtime = note["mtime"]
        if start_fit <= mtime <= end_fit:
            closest = min(records, key=lambda r: abs((r[0] - mtime).total_seconds()))
            matched.append((note, fit_name, closest))
        else:
            unmatched.append(note)

    return matched, unmatched


def build_csv_log(
    fit_name: str, matched: list, unmatched: list, transcriptions: dict[str, str]
) -> str:
    """Build CSV output string in memory."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["fit_file", "note_nr", "timestamp", "latitude", "longitude", "transcription"]
    )

    for note, f_name, closest in matched:
        nr = note["nr"]
        mtime = note["mtime"]
        time_str = mtime.strftime("%Y-%m-%d %H:%M:%S")
        lat, lon = closest[1], closest[2]
        transcription = transcriptions.get(note["name"], "")
        writer.writerow(
            [f_name, nr, time_str, f"{lat:.6f}", f"{lon:.6f}", transcription]
        )

    for note in unmatched:
        nr = note["nr"]
        mtime = note["mtime"]
        time_str = mtime.strftime("%Y-%m-%d %H:%M:%S")
        transcription = transcriptions.get(note["name"], "")
        writer.writerow(["UNKNOWN", nr, time_str, "", "", transcription])

    return output.getvalue()
