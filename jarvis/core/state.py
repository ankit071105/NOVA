"""Thread-safe shared state between daemon logic and the fullscreen UI."""
import threading

IDLE = "idle"
LISTENING = "listening"
THINKING = "thinking"
SPEAKING = "speaking"


class UIState:
    def __init__(self):
        self._lock = threading.Lock()
        self._mode = IDLE
        self._caption = ""
        self._level = 0.0
        self._running = True

    @property
    def mode(self):
        with self._lock:
            return self._mode

    @property
    def caption(self):
        with self._lock:
            return self._caption

    @property
    def level(self):
        with self._lock:
            return self._level

    @property
    def running(self):
        with self._lock:
            return self._running

    def set(self, mode=None, caption=None, level=None):
        with self._lock:
            if mode is not None:
                self._mode = mode
            if caption is not None:
                self._caption = caption
            if level is not None:
                self._level = max(0.0, min(1.0, level))

    def stop(self):
        with self._lock:
            self._running = False


ui_state = UIState()
