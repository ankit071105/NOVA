"""
Records a short window of audio and transcribes it locally with
faster-whisper. Used for: (1) mid-briefing follow-ups, (2) approval yes/no/edit.

Returns "" (empty string) if nothing intelligible was said -- callers treat
that as silence and move on.
"""
import logging
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

from config.settings import SAMPLE_RATE, LISTEN_TIMEOUT_SECONDS
from jarvis.core.state import ui_state, LISTENING, THINKING

log = logging.getLogger("jarvis.listener")

_model = None


def _get_model():
    global _model
    if _model is None:
        # "base.en" is a good speed/accuracy tradeoff on M-series Macs (CPU).
        # Bump to "small.en" if you want better accuracy and don't mind ~2x latency.
        _model = WhisperModel("base.en", device="cpu", compute_type="int8")
    return _model


def listen(timeout_seconds: float = LISTEN_TIMEOUT_SECONDS) -> str:
    """Blocking record for `timeout_seconds`, then transcribe. Returns "" on silence."""
    log.info("Listening for %.1fs...", timeout_seconds)
    ui_state.set(mode=LISTENING, caption="Listening...")
    frames = sd.rec(
        int(timeout_seconds * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
    )
    sd.wait()
    audio = frames.flatten()

    # Cheap silence gate before wasting whisper compute
    if np.abs(audio).mean() < 0.003:
        log.info("Silence detected, skipping transcription.")
        return ""

    ui_state.set(mode=THINKING, caption="Transcribing...")
    model = _get_model()
    segments, _ = model.transcribe(audio, language="en", vad_filter=True)
    text = " ".join(seg.text.strip() for seg in segments).strip()
    log.info("Heard: %s", text)
    ui_state.set(caption=f"You: {text}" if text else "")
    return text
