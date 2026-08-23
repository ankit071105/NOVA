"""
Always-on, fully offline wake word listener using openWakeWord.

openWakeWord ships generic pretrained models (alexa, hey_jarvis, etc).
"hey_jarvis" already exists as a pretrained model -- perfect fit, no
custom training needed.
"""
import logging
import numpy as np
import sounddevice as sd
from openwakeword.model import Model
from openwakeword.utils import download_models
from jarvis.core.state import ui_state, IDLE

log = logging.getLogger("jarvis.wakeword")

CHUNK_SAMPLES = 1280  # openWakeWord's expected frame size at 16kHz

_downloaded = False


def _ensure_models():
    global _downloaded
    if not _downloaded:
        log.info("Downloading wake word model files (first run only)...")
        download_models()
        _downloaded = True


def wait_for_wake_word(threshold: float = 0.35):
    """Blocks until 'hey jarvis' is detected, then returns."""
    _ensure_models()
    log.info("Loading wake word model...")
    # Force onnx (not tflite) -- tflite-runtime has no wheel for newer Python
    # versions on macOS, onnxruntime does and is bundled as a dependency.
    oww = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")

    log.info("Listening for wake word ('Jarvis')...")
    ui_state.set(mode=IDLE, caption="Say 'Hey Jarvis'")
    with sd.InputStream(samplerate=16000, channels=1, dtype="int16",
                         blocksize=CHUNK_SAMPLES) as stream:
        frame_count = 0
        window_max_score = 0.0
        window_max_level = 0
        while True:
            audio_chunk, _ = stream.read(CHUNK_SAMPLES)
            audio_chunk = audio_chunk.flatten().astype(np.int16)
            predictions = oww.predict(audio_chunk)

            score = 0.0
            for key, value in predictions.items():
                if "jarvis" in key.lower():
                    score = max(score, value)

            ui_state.set(level=min(1.0, float(np.abs(audio_chunk).max()) / 12000.0))
            window_max_score = max(window_max_score, score)
            window_max_level = max(window_max_level, int(np.abs(audio_chunk).max()))

            frame_count += 1
            if frame_count % 50 == 0:  # every ~4 seconds, report the PEAK seen in that window
                log.info("Peak in last window -- audio level: %d, hey_jarvis score: %.4f",
                          window_max_level, window_max_score)
                window_max_score = 0.0
                window_max_level = 0

            if score > threshold:
                log.info("Wake word detected (score=%.2f)", score)
                return