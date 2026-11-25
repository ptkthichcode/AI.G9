#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate

if ! command -v tesseract >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    brew install tesseract tesseract-lang
  else
    echo "Cần cài Tesseract (brew install tesseract tesseract-lang) để đọc PDF scan." >&2
  fi
fi

if [ ! -f .venv/.deps_ok ]; then
  pip install -q -r requirements.txt
  pip install -q fastapi "uvicorn[standard]" motor pymongo python-multipart
  touch .venv/.deps_ok
fi

[ -f .env ] || cp .env.example .env

mkdir -p .streamlit
if [ ! -f .streamlit/config.toml ]; then
  cat > .streamlit/config.toml <<'EOF'
[theme]
base = "light"
primaryColor = "#4F46E5"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F8FAFC"
textColor = "#0F172A"

[client]
toolbarMode = "minimal"

[browser]
gatherUsageStats = false
EOF
fi

lsof -ti:8000 | xargs kill 2>/dev/null || true
lsof -ti:8501 | xargs kill 2>/dev/null || true

uvicorn backend.app.main:app --port 8000 &
BACK=$!
trap 'kill $BACK 2>/dev/null' EXIT INT TERM

sleep 2
streamlit run frontend/app.py --server.port 8501
