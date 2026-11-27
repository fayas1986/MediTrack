# Multi-architecture Python slim image (works on Windows, macOS Intel/Apple Silicon, Linux amd64/arm64)
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_DEBUG=False \
    DJANGO_ALLOWED_HOSTS="*" \
    SQLITE_PATH=/app/data/db.sqlite3 \
    SEED_DEMO_DATA=true \
    GUNICORN_WORKERS=3

WORKDIR /app

# Install Python dependencies first for layer caching
COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project source
COPY . /app/

# Normalize shell script line endings (Windows CRLF -> Unix LF) and prepare data/static dirs
RUN sed -i 's/\r$//' /app/docker/entrypoint.sh \
    && chmod +x /app/docker/entrypoint.sh \
    && mkdir -p /app/data /app/staticfiles \
    && python manage.py collectstatic --noinput

# Run as non-root user for container security
RUN useradd --create-home --shell /bin/sh appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/login/', timeout=4)" || exit 1

ENTRYPOINT ["/app/docker/entrypoint.sh"]
