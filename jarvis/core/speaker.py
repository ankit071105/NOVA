"""
Speaks text out loud using edge-tts (free, offline-ish -- needs internet for
the TTS call itself but no API key). Same engine as the old JARVIS project.
"""
import asyncio
import subprocess
import tempfile
import os
import logging

import edge_tts

from config.settings import TTS_VOICE
from jarvis.core.state import ui_state, SPEAKING, IDLE

log = logging.getLogger("jarvis.speaker")

_SILENCE_PATH = os.path.join(tempfile.gettempdir(), "jarvis_silence.wav")


def _ensure_silence_file():
    """0.4s of silence -- played first so the output device is awake."""
    if os.path.exists(_SILENCE_PATH):
        return
    import struct
    sr, dur = 22050, 0.4
    n = int(sr * dur)
    with open(_SILENCE_PATH, "wb") as f:
        data_len = n * 2
        f.write(b"RIFF" + struct.pack("<I", 36 + data_len) + b"WAVE")
        f.write(b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, sr, sr * 2, 2, 16))
        f.write(b"data" + struct.pack("<I", data_len))
        f.write(b"\x00" * data_len)


async def _synthesize(text: str, out_path: str):
    communicate = edge_tts.Communicate(text, TTS_VOICE)
    await communicate.save(out_path)


def speak(text: str):
    """Blocking: synthesize then play through macOS `afplay`."""
    if not text.strip():
        return
    log.info("SPEAK: %s", text)
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        out_path = f.name
    try:
        asyncio.run(_synthesize(text, out_path))

        # wake the audio device so the first syllable isn't swallowed
        _ensure_silence_file()
        subprocess.run(["afplay", _SILENCE_PATH], check=False)

        ui_state.set(mode=SPEAKING, caption=text)
        import threading, random, time
        stop = threading.Event()

        def _pulse():
            while not stop.is_set():
                ui_state.set(level=random.uniform(0.35, 0.95))
                time.sleep(0.06)

        th = threading.Thread(target=_pulse, daemon=True)
        th.start()
        subprocess.run(["afplay", out_path], check=False)
        stop.set()
        ui_state.set(level=0.0)
    finally:
        if os.path.exists(out_path):
            os.remove(out_path)
