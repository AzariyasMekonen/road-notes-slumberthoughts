#!/usr/bin/env bash
set -e

FLAG_VAL="${CHALLENGE_FLAG:-${FLAG:-${ADWA_FLAG:-AdwaCTF{placeholder_flag}}}}"

export CHALLENGE_FLAG="$FLAG_VAL"
python3 /app/build.py

export PORT="${PORT:-8080}"
echo "[+] Starting Road Notes on port ${PORT}..."
exec python3 /app/serve.py
