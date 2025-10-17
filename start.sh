#!/usr/bin/env bash
set -euo pipefail

export PYTHONUNBUFFERED=1
export PYTHONDONTWRITEBYTECODE=1

# Create storage dirs if missing
mkdir -p /app/storage/uploads /app/storage/results || true

exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --log-level info
