# Container Environment Configuration

## Context
The application runs as a Docker container and communicates with Modal Labs using the Modal Python SDK, requiring authentication credentials (`MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET`) and function target configuration (`MODAL_FUNCTION_NAME`).

## Decision
Inject all Modal authentication credentials and runtime options via standard container environment variables (`.env` file or runtime `-e` flags) adhering to 12-factor application design. No credentials or config files will be baked into the image or volume-mounted.
