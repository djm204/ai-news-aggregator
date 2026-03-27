#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m'

log()  { echo -e "${CYAN}[run]${NC} $*"; }
ok()   { echo -e "${GREEN}[run]${NC} $*"; }
fail() { echo -e "${RED}[run]${NC} $*" >&2; }

cleanup() {
    log "Shutting down..."
    kill "$BACKEND_PID" 2>/dev/null || true
    kill "$FRONTEND_PID" 2>/dev/null || true
    wait "$BACKEND_PID" 2>/dev/null || true
    wait "$FRONTEND_PID" 2>/dev/null || true
    ok "Stopped."
}
trap cleanup EXIT INT TERM

# ---------- Preflight checks ----------

if ! command -v uv &>/dev/null; then
    fail "uv not found. Install: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

if ! command -v node &>/dev/null; then
    fail "node not found. Install Node.js >= 18."
    exit 1
fi

# ---------- Backend setup ----------

log "Setting up backend..."
cd "$BACKEND_DIR"

if [ ! -d .venv ]; then
    uv venv
fi

uv pip install -e ".[dev]" --quiet

# Load .env from project root if present
if [ -f "$ROOT_DIR/.env" ]; then
    log "Loading .env"
    set -a
    # shellcheck disable=SC1091
    source "$ROOT_DIR/.env"
    set +a
fi

log "Starting backend on http://localhost:8000"
uv run uvicorn daily_ai_aggregator.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload \
    --log-level info &
BACKEND_PID=$!

# ---------- Frontend setup ----------

log "Setting up frontend..."
cd "$FRONTEND_DIR"

if [ ! -d node_modules ]; then
    npm install --silent
fi

log "Starting frontend on http://localhost:5173"
npx vite --host 0.0.0.0 --port 5173 &
FRONTEND_PID=$!

# ---------- Wait ----------

ok "Stack is running:"
ok "  Frontend  → http://localhost:5173"
ok "  Backend   → http://localhost:8000"
ok "  API docs  → http://localhost:8000/docs"
ok ""
ok "Press Ctrl+C to stop."

wait
