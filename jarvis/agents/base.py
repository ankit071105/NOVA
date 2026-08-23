"""
Every agent returns an AgentResult so the orchestrator can treat all five
identically: speak `summary`, keep `items` around for follow-up questions,
and optionally hold a `proposed_action` that must go through the approval
gate before anything executes.
"""
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class ProposedAction:
    kind: str                  # must match a key in core/actions.py registry
    description: str           # what Jarvis says out loud to ask for approval
    payload: dict = field(default_factory=dict)


@dataclass
class AgentResult:
    name: str
    summary: str                                   # spoken aloud
    items: list = field(default_factory=list)       # raw data, for follow-ups
    proposed_actions: list = field(default_factory=list)  # list[ProposedAction]
