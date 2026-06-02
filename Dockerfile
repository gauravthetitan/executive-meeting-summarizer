# Executive Meeting Summarizer — Dockerfile (placeholder)
# Phase 0: scaffolding only. Real build steps land in later phases.

FROM python:3.11-slim

WORKDIR /app

# Placeholder — no dependencies to install yet.
COPY requirements.txt ./
# RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
