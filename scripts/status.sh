#!/usr/bin/env bash

echo "== launchd status =="
launchctl list | grep com.jarvis.daemon || echo "Not running."

echo ""
echo "== last 20 log lines =="
LOG_FILE="$HOME/.jarvis/logs/jarvis.log"
if [ -f "$LOG_FILE" ]; then
    tail -n 20 "$LOG_FILE"
else
    echo "No log file yet at $LOG_FILE"
fi
