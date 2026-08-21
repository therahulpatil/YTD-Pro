# =========================================================
# Production-Grade Dockerfile for YTD-Pro
# =========================================================
FROM python:3.11-slim

# Set environment variables for Python & Application
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DOWNLOAD_DIR=/app/downloads \
    PORT=5000

# Install system dependencies (FFmpeg for video/audio stream merging & curl for healthcheck)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        ffmpeg \
        curl \
        ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Create a non-root system user for security
RUN useradd -u 1000 -m -s /bin/bash appuser

# Set working directory
WORKDIR /app

# Create downloads directory & grant permissions to non-root appuser
RUN mkdir -p /app/downloads && \
    chown -R appuser:appuser /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY --chown=appuser:appuser . .

# Switch to non-root user
USER appuser

# Expose application port
EXPOSE 5000

# Container Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/ || exit 1

# Production WSGI Server Startup Command (Gunicorn)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--threads", "4", "app:app"]
