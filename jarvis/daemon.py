"""Entry point: fullscreen UI on main thread, voice loop in background."""
import logging
import threading
import time
from logging.handlers import RotatingFileHandler

from config.settings import LOG_FILE
from jarvis.core.wakeword import wait_for_wake_word
from jarvis.core.orchestrator import run_briefing
from jarvis.core.state import ui_state
from jarvis.ui import run_ui


def setup_logging():
    handler = RotatingFileHandler(LOG_FILE, maxBytes=2_000_000, backupCount=3)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)
    root.addHandler(logging.StreamHandler())


def voice_loop():
    log = logging.getLogger("jarvis.daemon")
    while ui_state.running:
        try:
            wait_for_wake_word()
            if not ui_state.running:
                break
            run_briefing()
        except Exception as e:
            log.exception("Unhandled error in voice loop, retrying in 10s: %s", e)
            time.sleep(10)


def main():
    setup_logging()
    logging.getLogger("jarvis.daemon").info("Jarvis starting up.")
    threading.Thread(target=voice_loop, daemon=True).start()
    run_ui()


if __name__ == "__main__":
    main()
