#!/usr/bin/env bash
set -e

PLIST_PATH="$HOME/Library/LaunchAgents/com.jarvis.daemon.plist"

if [ ! -f "$PLIST_PATH" ]; then
    echo "Not installed yet. Run ./scripts/install.sh first."
    exit 1
fi

# unload first in case it's already loaded, then load fresh
launchctl unload "$PLIST_PATH" 2>/dev/null || true
launchctl load "$PLIST_PATH"

echo "Jarvis daemon started. It will now also auto-start on every future login."
echo "Say: 'Jarvis, tell me about today'"
echo "Logs: tail -f $HOME/.jarvis/logs/jarvis.log"
