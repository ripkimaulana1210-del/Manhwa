#!/usr/bin/env bash
# ManhwaAI quick-start script (Linux/macOS).
# Starts the FastAPI backend and the Next.js frontend.
set -e

echo "==> Installing backend deps (in venv)..."
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
echo "==> Starting backend on :8000 ..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACK_PID=$!

cd ../frontend
echo "==> Installing frontend deps..."
npm install
echo "==> Starting frontend on :3000 ..."
npm run dev &
FRONT_PID=$!

trap "kill $BACK_PID $FRONT_PID" EXIT
wait
