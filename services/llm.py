from __future__ import annotations
from core.config import settings
from domain.models import RejectPayload
from domain.enums import RejectFamily, Priority
import logging

log = logging.getLogger(__name__)

def llm_classify(rej: RejectPayload) -> tuple[str, str] | None:
    """Optional helper to classify when rules are insufficient.

    Returns (family, priority) or None if disabled.
    Implement OpenAI call when needed.
    """
    if settings.llm_mode in ("off", "", None):
        return None

    if settings.llm_mode == "mock":
        # naive heuristic: keep to prevent breaking changes
        txt = (rej.reject_label or "").lower()
        if "doublon" in txt or "accus" in txt or "lot" in txt:
            return (RejectFamily.TECHNIQUE, Priority.P4_INCIDENT_TECH)
        return None

    if settings.llm_mode == "openai":
        # Placeholder; implement safely with tool calling & strict output schema
        log.warning("LLM_MODE=openai but OpenAI call not implemented yet. Returning None.")
        return None

    return None
