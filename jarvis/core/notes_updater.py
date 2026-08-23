"""
End-of-briefing note capture.

Asks what happened today with work and placement, listens, then uses the LLM
to merge what you said into the existing notes -- carrying forward anything
still open, dropping anything you said is done, and folding in relevant signals
from today's email.

Old versions are archived to notes/archive/ before each rewrite, so nothing is
ever lost if the LLM mis-hears something.
"""
import logging
import shutil
from datetime import datetime
from pathlib import Path

from jarvis.core.llm import ask
from jarvis.core.speaker import speak
from jarvis.core.listener import listen

log = logging.getLogger("jarvis.notes_updater")

NOTES_DIR = Path(__file__).resolve().parents[2] / "notes"
ARCHIVE_DIR = NOTES_DIR / "archive"

MERGE_SYSTEM = """You maintain Ankit's running notes file. Write the notes in Hinglish (Roman script). You are given:
1. The CURRENT notes file
2. What Ankit just said happened today (transcribed speech, may be imperfect)
3. Optional CONTEXT from today's emails

Rewrite the notes file so it reflects reality as of today. Rules:
- Keep the same markdown structure and section headings as the current file.
- Move finished items OUT (delete them) -- if he says something is done, submitted,
  completed, or over, remove it rather than keeping it around.
- Carry forward anything still open or upcoming that he did NOT say was finished.
- Add anything new he mentioned, phrased cleanly and specifically.
- Use email context only to fill in concrete details (dates, company names,
  confirmations). Do not invent anything not supported by his speech or the email.
- If his speech is unclear or empty for a topic, leave that part of the notes as-is.
- Output ONLY the raw markdown file contents. No preamble, no code fences,
  no explanation.
"""


def _archive(path: Path):
    if not path.exists():
        return
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    shutil.copy2(path, ARCHIVE_DIR / f"{path.stem}_{stamp}.md")


def _merge_and_write(path: Path, spoken: str, email_context: str, label: str) -> bool:
    """Returns True if the file was updated."""
    if not spoken.strip():
        return False

    current = path.read_text() if path.exists() else f"# {label}\n"

    prompt = (
        f"CURRENT NOTES FILE:\n{current}\n\n"
        f"WHAT ANKIT SAID ABOUT {label.upper()} TODAY:\n{spoken}\n"
    )
    if email_context:
        prompt += f"\nCONTEXT FROM TODAY'S EMAILS:\n{email_context}\n"

    try:
        updated = ask(system_prompt=MERGE_SYSTEM, user_prompt=prompt, max_tokens=1200)
    except Exception as e:
        log.error("Note merge failed for %s: %s", label, e)
        return False

    updated = updated.strip()
    # strip stray code fences if the model adds them anyway
    if updated.startswith("```"):
        updated = "\n".join(
            line for line in updated.splitlines() if not line.strip().startswith("```")
        ).strip()

    if len(updated) < 20:
        log.warning("Merged notes for %s looked empty, keeping old file.", label)
        return False

    _archive(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(updated + "\n")
    log.info("Notes updated: %s", path)
    return True


def _email_context(results: dict) -> str:
    gmail = results.get("gmail")
    if not gmail or not gmail.items:
        return ""
    lines = []
    for e in gmail.items[:10]:
        if isinstance(e, dict):
            lines.append(f"- From {e.get('from','')}: {e.get('subject','')} - {e.get('snippet','')}")
    return "\n".join(lines)


def run_note_capture(results: dict):
    """Called at the end of the briefing, after Q&A."""
    ctx = _email_context(results)

    speak("Jaane se pehle batao, aaj kaam mein kya hua? "
          "Kya complete kiya, kya pending hai?")
    work_said = listen(timeout_seconds=15)

    speak("Aur placement ka kya scene hai? Koi drive, exam, result, ya kuch scheduled?")
    placement_said = listen(timeout_seconds=15)

    if not work_said.strip() and not placement_said.strip():
        speak("Kuch note karne ko nahi hai. Kal milte hain.")
        return

    speak("Note kar raha hoon.")

    work_ok = _merge_and_write(NOTES_DIR / "work.md", work_said, ctx, "Intern work")
    plac_ok = _merge_and_write(NOTES_DIR / "placement.md", placement_said, ctx, "Placement")

    parts = []
    if work_ok:
        parts.append("work")
    if plac_ok:
        parts.append("placement")

    if parts:
        speak(f"{' aur '.join(parts)} ke notes update kar diye. Kal ready milenge.")
    else:
        speak("Notes update nahi kar paya, par kuch data loss nahi hua.")
