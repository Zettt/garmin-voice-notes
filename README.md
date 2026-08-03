# Garmin Voice Notes

A CLI tool that matches Garmin voice notes (`.wav`) with GPS activity data (`.fit`) and produces a CSV log with transcriptions and coordinates.

## What it does

When you record voice notes on a Garmin watch during an activity, the device saves them as `.wav` files alongside `.fit` activity files — but without any GPS metadata. This tool:

1. Parses `.fit` files to extract GPS records (timestamp, latitude, longitude)
2. Scans `.wav` voice notes and calculates their start times
3. Matches each voice note to the closest GPS record by timestamp
4. Transcribes the audio using `mw transcribe`
5. Outputs a CSV with: activity file, note number, timestamp, coordinates, and transcription

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) for dependency management
- `mw` CLI tool with `transcribe` support (for audio transcription)

## Installation

```bash
uv sync
```

## Usage

Place your `.fit` and `.wav` files in a directory, then run:

```bash
# Auto-discover .fit file in current directory
uv run voice_log.py

# Specify a .fit file explicitly
uv run voice_log.py activity.fit

# Use a different directory
uv run voice_log.py --dir /path/to/files

# Skip transcription (GPS data only)
uv run voice_log.py --no-transcribe
```

The tool outputs CSV to stdout:

```csv
fit_file,note_nr,timestamp,latitude,longitude,transcription
26789012345.fit,1,2026-08-03 10:15:32,48.123456,11.567890,Meet point is the big oak tree...
26789012345.fit,2,2026-08-03 10:22:17,48.124012,11.568234,Taking the trail to the right...
```

## How matching works

The tool matches voice notes to activities by comparing the file modification time of each `.wav` with the GPS timestamps in `.fit` files. If a voice note falls within an activity's time range, it's assigned to that activity and linked to the closest GPS record.

Unmatched notes (e.g., recorded outside an activity) are included with `UNKNOWN` as the activity file.

## Project structure

```
voice_log.py    # Main CLI tool
pyproject.toml  # Project config and dependencies
```
