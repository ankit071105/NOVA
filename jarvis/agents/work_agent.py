"""
Reads your work notes from <project>/notes/work.md
Edit that file anytime -- Jarvis reads it fresh on every briefing.
"""
import logging
from pathlib import Path

from jarvis.agents.base import AgentResult
from jarvis.core.llm import ask

log = logging.getLogger("jarvis.work_agent")

NOTES_PATH = Path(__file__).resolve().parents[2] / "notes" / "work.md"


def _read_notes() -> str:
    if not NOTES_PATH.exists():
        NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
        NOTES_PATH.write_text("# Intern work\n\n(nothing yet)\n")
        return ""
    return NOTES_PATH.read_text().strip()


def fetch() -> AgentResult:
    notes = _read_notes()
    if not notes:
        return AgentResult(name="work", summary="No work items tracked right now.")

    summary = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Ye Ankit ka apna kaam hai -- 'tum' ya 'tumhara' use karo, third person mat bolo. "
            "2-4 sentences mein batao."
        ),
        user_prompt=notes,
    )
    return AgentResult(name="work", summary=summary, items=[notes])


def handle_followup(query: str, items: list) -> AgentResult:
    context = "\n".join(str(i) for i in items)
    answer = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Ankit ke kaam ke baare mein sawaal ka jawab do 1-3 sentences mein."
        ),
        user_prompt=f"His work notes:\n{context}\n\nHe asked: {query}",
    )
    return AgentResult(name="work", summary=answer, items=items)
