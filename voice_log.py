import glob
import os
import re
import subprocess
import wave
from datetime import UTC, datetime, timedelta

from fit_tool.fit_file import FitFile
from fit_tool.profile.messages.record_message import RecordMessage


def parse_fit_file(fit_path):
    fit_file = FitFile.from_file(fit_path)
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


def natural_sort_key(s):
    return [
        int(text) if text.isdigit() else text.lower() for text in re.split(r"(\d+)", s)
    ]


def scan_wav_files(folder_path="."):
    raw_files = glob.glob(os.path.join(folder_path, "*.wav"))
    wav_files = sorted(raw_files, key=lambda x: natural_sort_key(os.path.basename(x)))
    results = []
    for w in wav_files:
        st = os.stat(w)
        mtime = datetime.fromtimestamp(st.st_mtime, tz=UTC)
        with wave.open(w, "rb") as wf:
            duration = wf.getnframes() / float(wf.getframerate())
        start_time = mtime - timedelta(seconds=duration)

        match = re.search(r"\d+", os.path.basename(w))
        nr = match.group(0) if match else os.path.basename(w)

        results.append(
            {
                "name": os.path.basename(w),
                "nr": nr,
                "path": w,
                "mtime": mtime,
                "start_time": start_time,
                "duration": duration,
            }
        )
    return results


def transcribe_file(wav_path):
    try:
        res = subprocess.run(
            ["mw", "transcribe", wav_path], capture_output=True, text=True, check=True
        )
        lines = res.stdout.strip().splitlines()
        content_lines = [l for l in lines if not l.startswith("Transcribing ")]
        return " ".join(content_lines).strip()
    except Exception as e:
        return f"[Transcription error: {e}]"


def match_wav_to_fit(wav_notes, fit_data):
    matched = []
    unmatched = []
    for note in wav_notes:
        mtime = note["mtime"]
        best_fit = None
        best_distance = float("inf")
        for fit_name, (records, start_fit, end_fit) in fit_data.items():
            if start_fit <= mtime <= end_fit:
                closest = min(records, key=lambda r: abs((r[0] - mtime).total_seconds()))
                distance = abs((closest[0] - mtime).total_seconds())
                if distance < best_distance:
                    best_distance = distance
                    best_fit = fit_name
        if best_fit:
            matched.append((note, best_fit))
        else:
            unmatched.append(note)
    return matched, unmatched
