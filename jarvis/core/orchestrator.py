"""
Reports all 5 sections straight through without interruption, then opens a
single Q&A session at the end where the user can ask about anything.
"""
import logging
from concurrent.futures import ThreadPoolExecutor

from jarvis.agents import gmail_agent, work_agent, placement_agent, jobscout_agent, research_agent
from jarvis.core.speaker import speak
from jarvis.core.listener import listen
from jarvis.core import actions
from jarvis.core.state import ui_state, THINKING
from jarvis.core.notes_updater import run_note_capture

log = logging.getLogger("jarvis.orchestrator")

AGENTS = {
    "gmail": gmail_agent,
    "work": work_agent,
    "placement": placement_agent,
    "jobscout": jobscout_agent,
    "research": research_agent,
}

SECTION_ORDER = ["gmail", "work", "placement", "jobscout", "research"]

SECTION_INTROS = {
    "gmail": "Pehle inbox dekhte hain.",
    "work": "Ab tumhara kaam.",
    "placement": "Placement ki khabar.",
    "jobscout": "Naye job postings.",
    "research": "Aur aaj ka research paper.",
}

MAX_QA_TURNS = 10


def _fetch_all() -> dict:
    ui_state.set(mode=THINKING, caption="Gathering your updates...")
    results = {}
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = {pool.submit(AGENTS[name].fetch): name for name in SECTION_ORDER}
        for future in futures:
            name = futures[future]
            try:
                results[name] = future.result()
            except Exception as e:
                log.error("Agent '%s' failed: %s", name, e)
                results[name] = None
    return results


def _handle_approval(agent_module, action, items) -> bool:
    speak(f"{action.description} Haan bolo, na bolo, ya batao kya change karna hai.")
    reply = listen(timeout_seconds=8)
    reply_lower = reply.lower().strip()

    if not reply_lower or any(w in reply_lower.split() for w in ("no", "nahi", "nahin", "mat")):
        speak("Theek hai, nahi karta.")
        return False

    if reply_lower.startswith(("yes", "haan", "han", "ha", "theek", "ok", "sure")):
        ok = actions.execute(action.kind, action.payload)
        speak("Ho gaya." if ok else "Kuch gadbad ho gayi, nahi kar paya.")
        return True

    result = agent_module.handle_followup(f"Change this: {reply}", items)
    speak(result.summary)
    if result.proposed_actions:
        return _handle_approval(agent_module, result.proposed_actions[0], items)
    return False


def _route_question(question: str, results: dict) -> str:
    """Figure out which agent a question is about, ask it, return the answer."""
    q = question.lower()
    keyword_map = {
        "gmail": ["email", "inbox", "mail", "message", "sender", "reply"],
        "work": ["work", "task", "intern", "commit", "code", "bug", "ticket"],
        "placement": ["placement", "drive", "interview", "application", "company", "campus"],
        "jobscout": ["job", "posting", "opening", "role", "position", "hiring", "apply"],
        "research": ["research", "paper", "arxiv", "study", "publication"],
    }

    best, best_score = None, 0
    for name, keywords in keyword_map.items():
        score = sum(1 for kw in keywords if kw in q)
        if score > best_score:
            best, best_score = name, score

    if best is None or results.get(best) is None:
        best = "gmail" if results.get("gmail") else next(
            (n for n in SECTION_ORDER if results.get(n)), None
        )
        if best is None:
            return "Uske baare mein mere paas abhi data nahi hai."

    agent_module = AGENTS[best]
    result = agent_module.handle_followup(question, results[best].items)

    if result.proposed_actions:
        speak(result.summary)
        _handle_approval(agent_module, result.proposed_actions[0], results[best].items)
        return ""

    return result.summary


def run_briefing():
    speak("Namaste Ankit. Ruko, sab kuch nikaal raha hoon.")
    results = _fetch_all()

    # Phase 1: report everything straight through, no interruptions
    for name in SECTION_ORDER:
        result = results.get(name)
        speak(SECTION_INTROS[name])
        if result is None:
            speak(f"{name} ka update abhi nahi mil paya, skip kar raha hoon.")
        else:
            speak(result.summary)

    # Phase 2: open Q&A
    speak("Ye tha pura briefing. Kuch poochna hai?")

    turns = 0
    while turns < MAX_QA_TURNS:
        question = listen(timeout_seconds=8)

        if not question:
            run_note_capture(results)
            return

        q_lower = question.lower().strip()
        if any(word in q_lower for word in ("no thanks", "nothing", "that's all", "i'm good",
                                              "im good", "goodbye", "bye", "bas", "kuch nahi",
                                              "nahi bhai", "theek hai", "bye bye")):
            run_note_capture(results)
            return

        answer = _route_question(question, results)
        if answer:
            speak(answer)
        turns += 1

    run_note_capture(results)
