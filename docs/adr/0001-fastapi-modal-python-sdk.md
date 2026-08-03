# FastAPI with Native Modal Python SDK Integration

We decided to build the web backend with Python (FastAPI) and call Modal Labs transcription using the native `modal` Python SDK (`modal.Function.lookup`). This avoids duplicating FIT file binary parsing into JS, leverages official Modal authentication and payload handling, and provides a unified single-language backend.
