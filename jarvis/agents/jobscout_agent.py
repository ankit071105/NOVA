"""
# TODO: real integration
Set PWP_JOBHUNT_PATH in config/settings.py to your existing PWP_jobhunt repo,
then replace _fetch_dummy_jobs() with an import + call into that pipeline's
scraper/scorer, filtered to entry-level + remote-global roles. Since that
pipeline already scores with Groq, you can likely call its output file
(e.g. today's digest JSON) directly instead of re-running the scrape here.
"""
from jarvis.agents.base import AgentResult, ProposedAction
from jarvis.core.llm import ask


def _fetch_dummy_jobs():
    return [
        {"company": "Vercel", "role": "New Grad Software Engineer", "location": "Remote (Global)"},
        {"company": "Deutsche Bank", "role": "Analyst - Software Engineering", "location": "Bangalore"},
        {"company": "Recruit CRM", "role": "SDE 1", "location": "Remote (India)"},
    ]


def fetch() -> AgentResult:
    jobs = _fetch_dummy_jobs()
    lines = [f"- {j['role']} at {j['company']}, {j['location']}" for j in jobs]
    summary = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Naye job postings ka summary do 2-3 sentences mein."
        ),
        user_prompt="\n".join(lines),
    )
    return AgentResult(name="jobscout", summary=summary, items=jobs)


def handle_followup(query: str, items: list) -> AgentResult:
    context = "\n".join(str(j) for j in items)
    answer = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Jobs ke baare mein sawaal ka jawab do. Agar apply karne ko bole toh "
            "pehle approval maango."
        ),
        user_prompt=f"Jobs:\n{context}\n\nUser asked: {query}",
    )
    proposed = []
    if "apply" in query.lower():
        proposed.append(ProposedAction(
            kind="apply_to_job",
            description=answer,
            payload={"query": query},
        ))
    return AgentResult(name="jobscout", summary=answer, items=items, proposed_actions=proposed)
