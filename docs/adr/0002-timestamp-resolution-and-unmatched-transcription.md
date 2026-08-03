# Timestamp Resolution and Unmatched Audio Transcription

## Context
Garmin `.wav` files contain no embedded header timestamps and filesystem modification dates can be reset during file transfers. Additionally, voice notes may be recorded before or after an activity FIT file track.

## Decision
1. **Timestamp Strategy**: Use browser `file.lastModified` metadata as the default timestamp, providing an interactive UI table for users to view, edit, or offset timestamps prior to processing.
2. **Unmatched Audio Handling**: All uploaded `.wav` audio files will be transcribed via Modal Labs regardless of GPS coordinate match status. Notes outside FIT activity boundaries will still produce complete CSV rows with empty/UNKNOWN location attributes.
