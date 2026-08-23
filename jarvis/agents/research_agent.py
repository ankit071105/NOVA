"""
This one works out of the box -- arXiv's API is public, no key needed.
Pulls a recent cs.AI / cs.CL paper and has Groq write a plain-English pitch.
"""
import arxiv

from jarvis.agents.base import AgentResult
from jarvis.core.llm import ask


def fetch() -> AgentResult:
    search = arxiv.Search(
        query="cat:cs.AI OR cat:cs.CL",
        max_results=5,
        sort_by=arxiv.SortCriterion.SubmittedDate,
    )
    client = arxiv.Client()
    results = list(client.results(search))
    if not results:
        return AgentResult(name="research", summary="No new papers found today.")

    paper = results[0]
    summary = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Is AI research paper ko ek software engineering student ko samjhao "
            "2-4 sentences mein -- kyun important hai, simple language mein."
        ),
        user_prompt=f"Title: {paper.title}\nAbstract: {paper.summary[:800]}",
    )
    items = [{"title": paper.title, "url": paper.entry_id, "abstract": paper.summary}]
    return AgentResult(name="research", summary=summary, items=items)


def handle_followup(query: str, items: list) -> AgentResult:
    context = items[0] if items else {}
    answer = ask(
        system_prompt="Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Paper ke baare mein sawaal ka jawab do 1-3 sentences mein.",
        user_prompt=f"Paper: {context}\n\nUser asked: {query}",
    )
    return AgentResult(name="research", summary=answer, items=items)
