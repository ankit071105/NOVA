"""
Real Gmail integration. Reads today's emails via Gmail API.
handle_followup's "reply" action still goes through the approval gate before
core/actions.py actually sends anything.
"""
import base64
import logging
from email.mime.text import MIMEText

from jarvis.agents.base import AgentResult, ProposedAction
from jarvis.core.llm import ask
from jarvis.core.gmail_auth import get_gmail_service

log = logging.getLogger("jarvis.gmail_agent")


def _fetch_real_emails(max_results: int = 10):
    service = get_gmail_service()
    resp = service.users().messages().list(
        userId="me", q="newer_than:1d", maxResults=max_results
    ).execute()
    message_refs = resp.get("messages", [])

    emails = []
    for ref in message_refs:
        msg = service.users().messages().get(
            userId="me", id=ref["id"], format="metadata",
            metadataHeaders=["From", "Subject"]
        ).execute()
        headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
        emails.append({
            "id": ref["id"],
            "thread_id": msg.get("threadId"),
            "from": headers.get("From", "unknown"),
            "subject": headers.get("Subject", "(no subject)"),
            "snippet": msg.get("snippet", ""),
        })
    return emails


def fetch() -> AgentResult:
    emails = _fetch_real_emails()

    if not emails:
        return AgentResult(name="gmail", summary="No new emails today.")

    bullet_lines = "\n".join(f"- From {e['from']}: {e['subject']} - {e['snippet']}" for e in emails)
    summary = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Aaj ke emails ka summary do 2-3 sentences mein."
        ),
        user_prompt=bullet_lines,
    )
    return AgentResult(name="gmail", summary=summary, items=emails)


def _send_reply(service, thread_id: str, to_addr: str, subject: str, body: str):
    message = MIMEText(body)
    message["to"] = to_addr
    message["subject"] = subject if subject.startswith("Re:") else f"Re: {subject}"
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    service.users().messages().send(
        userId="me", body={"raw": raw, "threadId": thread_id}
    ).execute()


def handle_followup(query: str, items: list) -> AgentResult:
    context = "\n".join(f"- From {e['from']}: {e['subject']} - {e['snippet']}" for e in items)
    answer = ask(
        system_prompt=(
            "Tum RUDRA ho -- Ankit ka personal AI assistant. Hinglish mein baat karo (Hindi-English mix, jaise Indian log casually baat karte hain). Roman script use karo, Devanagari nahi. Natural bolo jaise dost baat karta hai -- 'bhai', 'yaar', 'dekho', 'matlab' jaisi cheezein natural lagti hain toh use karo, forced mat karo. Sentences complete karo, beech mein mat chodo. No markdown, no bullet points -- ye bola ja raha hai. "
            "Emails ke baare mein uska sawaal ka jawab do 1-3 sentences mein. "
            "Agar reply karne ko bole toh draft suggest karo aur approval maango."
        ),
        user_prompt=f"Emails:\n{context}\n\nUser asked: {query}",
    )
    proposed = []
    if "reply" in query.lower() and items:
        target = items[0]
        proposed.append(ProposedAction(
            kind="send_email_reply",
            description=answer,
            payload={
                "thread_id": target["thread_id"],
                "to": target["from"],
                "subject": target["subject"],
                "body": answer,
            },
        ))
    return AgentResult(name="gmail", summary=answer, items=items, proposed_actions=proposed)
