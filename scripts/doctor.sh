#!/usr/bin/env bash
# NFTAI Quick Doctor for macOS / Linux / WSL
# Usage:
#   bash scripts/doctor.sh
#   NFTAI_API_KEY="sk-..." bash scripts/doctor.sh --live

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
  exec python3 "${SCRIPT_DIR}/doctor.py" "$@"
elif command -v python >/dev/null 2>&1; then
  exec python "${SCRIPT_DIR}/doctor.py" "$@"
fi

echo "[WARN] python3 not found; running lightweight curl fallback..."
echo "ANTHROPIC_BASE_URL=${ANTHROPIC_BASE_URL:-(unset)}"
echo "OPENAI_BASE_URL=${OPENAI_BASE_URL:-(unset)}"
echo "GOOGLE_GEMINI_BASE_URL=${GOOGLE_GEMINI_BASE_URL:-(unset)}"

if [[ -z "${NFTAI_API_KEY:-}" ]]; then
  echo "[WARN] Set NFTAI_API_KEY to test https://api.nftai.fun/v1/models"
  exit 0
fi

curl --fail-with-body --max-time 20 -A "nftai-starter-doctor/1.0" \
  -H "Authorization: Bearer ${NFTAI_API_KEY}" \
  https://api.nftai.fun/v1/models | head -c 400
echo ""
