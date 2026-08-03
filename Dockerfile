FROM python:3.13-slim

# Install uv package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copy dependency files
COPY pyproject.toml README.md ./

# Install dependencies using uv
RUN uv pip install --system -e .

# Copy application source
COPY service.py server.py ./
COPY templates/ ./templates/

# Expose server port
EXPOSE 8000

# Run FastAPI web app via Uvicorn
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
