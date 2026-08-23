#!/usr/bin/env bash

PLIST_PATH="$HOME/Library/LaunchAgents/com.jarvis.daemon.plist"

if [ -f "$PLIST_PATH" ]; then
    launchctl unload "$PLIST_PATH" 2>/dev/null || true
    rm "$PLIST_PATH"
    echo "Jarvis auto-start removed. The project folder itself is untouched."
else
    echo "Nothing to uninstall -- no service was registered."
fi
