"""
The ONLY place actions actually execute. Agents can *propose* an action
(ProposedAction) but never call this directly -- the orchestrator's approval
node is the single gate that calls `execute()`, and only after the user says
yes out loud.

Add new action kinds here as you wire real agents in. Each executor is a
stub right now -- replace the body, keep the function signature.
"""
import logging

log = logging.getLogger("jarvis.actions")


def _send_email_reply(payload: dict):
    # TODO: real integration -- call Gmail API users().messages().send()
    log.info("[STUB] Would send email reply. payload=%s", payload)


def _apply_to_job(payload: dict):
    # TODO: real integration -- call into PWP_jobhunt's apply flow, or open
    # the application URL for a manual final step if full auto-apply isn't safe
    log.info("[STUB] Would apply to job. payload=%s", payload)


def _mark_task_done(payload: dict):
    # TODO: real integration -- update your task board (Notion/Trello API)
    log.info("[STUB] Would mark task done. payload=%s", payload)


REGISTRY = {
    "send_email_reply": _send_email_reply,
    "apply_to_job": _apply_to_job,
    "mark_task_done": _mark_task_done,
}


def execute(kind: str, payload: dict):
    if kind not in REGISTRY:
        log.warning("Unknown action kind '%s' -- refusing to execute.", kind)
        return False
    REGISTRY[kind](payload)
    return True
