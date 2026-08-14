# Garmin Voice Notes

Web-based processing service to correlate Garmin FIT activity GPS logs with voice note WAV recordings and cloud transcription.

## Language

**Activity Log (.fit)**:
Binary FIT file recorded by Garmin device containing timestamped GPS latitude/longitude records.
_Avoid_: GPS trace, tracklog

**Marker Event (.fit)**:
An `EventMessage` within a FIT file representing a course point marker or user-created event stamp (`event=10`, `event_type=3`).
_Avoid_: Waypoint message, lap record

**Voice Note (.wav)**:
Audio recording file produced by Garmin smartwatch during an activity.
_Avoid_: Audio file, recording

**Voice Note Log (.csv)**:
Correlated output tabular file matching voice notes to activity GPS coordinates and transcription text.
_Avoid_: Result table, transcript output

**Transcription Service**:
Cloud-hosted Whisper GPU function on Modal Labs transcribing voice note audio bytes.
_Avoid_: Local CLI transcriber, Whisper CLI

