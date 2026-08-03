import csv
import io
import logging
from datetime import UTC, datetime
from fit_tool.fit_file import FitFile

# Suppress verbose warnings from fit_tool
logging.getLogger("fit_tool").setLevel(logging.ERROR)
logger = logging.getLogger("voice_notes")


def parse_fit_bytes(fit_bytes: bytes) -> list[tuple[datetime, float, float]]:
    """Parse raw .FIT bytes in memory and extract GPS records."""
    fit_file = FitFile.from_bytes(fit_bytes)
    records = []
    for record in fit_file.records:
        message = record.message
        if hasattr(message, "name") and message.name == "record":
            time_val = getattr(message, "timestamp", None)
            lat_val = getattr(message, "position_lat", None)
            lon_val = getattr(message, "position_long", None)
            if time_val is None and hasattr(message, "get_value"):
                time_val = message.get_value("timestamp")
                lat_val = message.get_value("position_lat")
                lon_val = message.get_value("position_long")
            if time_val is not None and lat_val is not None and lon_val is not None:
                if isinstance(time_val, (int, float)):
                    if time_val > 1e11:
                        time_val = datetime.fromtimestamp(time_val / 1000.0, tz=UTC)
                    else:
                        time_val = datetime.fromtimestamp(time_val, tz=UTC)
                lat_deg = lat_val * (180.0 / (2**31)) if abs(lat_val) > 90 else lat_val
                lon_deg = lon_val * (180.0 / (2**31)) if abs(lon_val) > 180 else lon_val
                records.append((time_val, lat_deg, lon_deg))
    return records


def parse_wav_bytes(
    filename: str, wav_bytes: bytes, last_modified_iso: str | None = None
) -> dict:
    """Extract audio duration and derive note start timestamp in memory."""
    import wave

    with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        duration_sec = frames / float(rate) if rate > 0 else 0.0

    import re
    match = re.search(r"\d+", filename)
    nr = int(match.group()) if match else 0

    if last_modified_iso:
        try:
            mtime = datetime.fromisoformat(last_modified_iso.replace("Z", "+00:00"))
        except Exception:
            mtime = datetime.now(UTC)
    else:
        mtime = datetime.now(UTC)

    return {
        "filename": filename,
        "name": filename,
        "nr": nr,
        "mtime": mtime,
        "duration": duration_sec,
    }


def transcribe_audio_modal(wav_bytes: bytes) -> str:
    """Invoke Modal cloud GPU function for Whisper transcription."""
    import os
    import modal

    app_name = os.environ.get("MODAL_APP_NAME", "voice-notes-transcriber")
    func_name = os.environ.get("MODAL_FUNCTION_NAME", "transcribe")

    try:
        remote_func = modal.Function.from_name(app_name, func_name)
        result = remote_func.remote(wav_bytes)
        return result
    except Exception as e:
        logger.error(f"Modal transcription failed: {e}")
        return f"[Transcription Failed: {e}]"


def match_notes_to_fit(
    wav_notes: list[dict], records: list[tuple[datetime, float, float]], fit_name: str
) -> tuple[list, list]:
    """Match voice notes to closest GPS record in FIT track."""
    if not records:
        return [], wav_notes

    fit_times = [r[0] for r in records]
    start_fit = min(fit_times)
    end_fit = max(fit_times)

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
    """
    Build CSV output string in memory.
    Guarantees that every transcription text field is enclosed in double quotes.
    """
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["fit_file", "note_nr", "timestamp", "latitude", "longitude", "transcription"]
    )

    def format_row(fit, nr, time_str, lat, lon, text):
        escaped_text = text.replace('"', '""')
        return f'{fit},{nr},{time_str},{lat},{lon},"{escaped_text}"\n'

    for note, f_name, closest in matched:
        nr = note["nr"]
        mtime = note["mtime"]
        time_str = mtime.strftime("%Y-%m-%d %H:%M:%S")
        lat, lon = closest[1], closest[2]
        transcription = transcriptions.get(note["name"], "")
        output.write(
            format_row(f_name, nr, time_str, f"{lat:.6f}", f"{lon:.6f}", transcription)
        )

    for note in unmatched:
        nr = note["nr"]
        mtime = note["mtime"]
        time_str = mtime.strftime("%Y-%m-%d %H:%M:%S")
        transcription = transcriptions.get(note["name"], "")
        output.write(format_row("UNKNOWN", nr, time_str, "", "", transcription))

    return output.getvalue()
