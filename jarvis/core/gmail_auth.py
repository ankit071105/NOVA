"""
Handles Gmail OAuth. First run opens a browser for one-time consent; after
that, the token is cached at ~/.jarvis/gmail_token.json and silently
refreshed -- no browser needed again unless you revoke access.
"""
import logging
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config.settings import GMAIL_CREDENTIALS_PATH

log = logging.getLogger("jarvis.gmail_auth")

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly",
          "https://www.googleapis.com/auth/gmail.send"]

TOKEN_PATH = Path.home() / ".jarvis" / "gmail_token.json"


def get_gmail_service():
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            log.info("Refreshing expired Gmail token...")
            creds.refresh(Request())
        else:
            if not GMAIL_CREDENTIALS_PATH.exists():
                raise RuntimeError(
                    f"Gmail credentials.json not found at {GMAIL_CREDENTIALS_PATH}. "
                    "Download it from Google Cloud Console and place it there."
                )
            log.info("Starting one-time Gmail OAuth consent flow (browser will open)...")
            flow = InstalledAppFlow.from_client_secrets_file(
                str(GMAIL_CREDENTIALS_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0)

        TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_PATH.write_text(creds.to_json())
        log.info("Gmail token saved to %s", TOKEN_PATH)

    return build("gmail", "v1", credentials=creds)
