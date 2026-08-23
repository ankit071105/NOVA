"""
Central config. Reads from .env in project root.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = "openai/gpt-oss-120b"

# Audio
WAKE_WORD_MODEL = os.getenv("WAKE_WORD_MODEL", "jarvis")
LISTEN_TIMEOUT_SECONDS = 8          # how long to wait for a reply after each section
SAMPLE_RATE = 16000

# Voice
TTS_VOICE = "en-IN-PrabhatNeural"       # change to any edge-tts voice you like

# Logging
LOG_DIR = Path.home() / ".jarvis" / "logs"
LOG_FILE = LOG_DIR / "jarvis.log"

# --- Data source paths: fill these in as you wire real agents ---
GMAIL_CREDENTIALS_PATH = ROOT / "config" / "credentials.json"
REPO_PATHS = []                      # e.g. ["/Users/ankit/fastpeer-business-app"]
PREPDECK_PATH = ""                   # path to your PrepDeck data file/DB
PWP_JOBHUNT_PATH = ""                # path to your PWP_jobhunt project

LOG_DIR.mkdir(parents=True, exist_ok=True)
