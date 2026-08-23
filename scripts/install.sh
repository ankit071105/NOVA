#!/usr/bin/env bash
set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo "== Jarvis install =="

# 1. Check for python3.11+
if ! command -v python3 &> /dev/null; then
    echo "python3 not found. Install it first: brew install python@3.11"
    exit 1
fi

# 2. Create venv
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate

# 3. Install deps
echo "Installing dependencies (this can take a few minutes, faster-whisper pulls torch)..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# 4. Groq API key
if [ ! -f ".env" ]; then
    echo ""
    echo "Get a free Groq API key at https://console.groq.com/keys"
    read -p "Paste your Groq API key: " GROQ_KEY
    echo "GROQ_API_KEY=$GROQ_KEY" > .env
    echo ".env created."
else
    echo ".env already exists, skipping key prompt."
fi

# 5. Create log dir
mkdir -p "$HOME/.jarvis/logs"

# 6. Register launchd service
PYTHON_PATH="$PROJECT_ROOT/venv/bin/python"
PLIST_DIR="$HOME/Library/LaunchAgents"
PLIST_PATH="$PLIST_DIR/com.jarvis.daemon.plist"
mkdir -p "$PLIST_DIR"

sed -e "s|__PYTHON_PATH__|$PYTHON_PATH|g" \
    -e "s|__PROJECT_ROOT__|$PROJECT_ROOT|g" \
    -e "s|__HOME__|$HOME|g" \
    "config/com.jarvis.daemon.plist.template" > "$PLIST_PATH"

echo ""
echo "Installed. launchd will auto-start Jarvis on every login from now on."
echo "Run ./scripts/start.sh once now to load it immediately."
