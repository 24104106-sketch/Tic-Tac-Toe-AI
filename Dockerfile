# Multi-stage Dockerfile for Minimax Arena
# Stage 1: Build & wheels
FROM python:3.12-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends gcc && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Final runtime image
FROM python:3.12-slim AS runtime

# Create non-root user
RUN groupadd -g 1000 arena && \
    useradd -u 1000 -g arena -s /bin/bash -m arena

WORKDIR /app

# Copy python packages from builder
COPY --from=builder /root/.local /home/arena/.local
ENV PATH=/home/arena/.local/bin:$PATH
ENV PYTHONPATH=/app/src:/app

# Copy application source
COPY src/ /app/src/
COPY web/ /app/web/
COPY data/ /app/data/
COPY logs/ /app/logs/

# Adjust permissions
RUN chown -R arena:arena /app

USER arena

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; sys_exit = 0 if urllib.request.urlopen('http://localhost:5000/health').getcode() == 200 else 1; exit(sys_exit)"

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "web.app:app"]
