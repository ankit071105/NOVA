"""
Reads your placement notes from <project>/notes/placement.md
Edit that file anytime -- Jarvis reads it fresh on every briefing.
"""
from pathlib import Path

from jarvis.agents.base import AgentResult
from jarvis.core.llm import ask

NOTES_PATH = Path(__file__).resolve().parents[2] / "notes" / "placement.md"


def _read_notes() -> str:
    if not NOTES_PATH.exists():
        NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
        NOTES_PATH.write_text("# Placement\n\n(nothing yet)\n")
        return ""
    return NOTES_PATH.read_text().strip()


def fetch() -> AgentResult:
    notes = _read_notes()
    if not notes:
        return AgentResult(name="placement", summary="No placement updates tracked right now.")

    summary = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Ye Ankit ke apne placement applications hain -- 'tumhara' use karo. "
            "2-4 sentences mein batao."
        ),
        user_prompt=notes,
    )
    return AgentResult(name="placement", summary=summary, items=[notes])


def handle_followup(query: str, items: list) -> AgentResult:
    context = "\n".join(str(i) for i in items)
    answer = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Placement ke baare mein sawaal ka jawab do 1-3 sentences mein."
        ),
        user_prompt=f"His placement notes:\n{context}\n\nHe asked: {query}",
    )
    return AgentResult(name="placement", summary=answer, items=items)
