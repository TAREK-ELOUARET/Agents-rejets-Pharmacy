from __future__ import annotations
from domain.models import RejectPayload, Decision, ActionItem
from domain.enums import RejectFamily, Priority, RejectStatus, ActionType, RejectEmitter
from domain.rules.catalog import RULE_CATALOG
from domain.rules.utils import normalize_text


def decide(rej: RejectPayload) -> Decision:
    """Rule-first decision. LLM (optional) can enrich classification later."""
    label = normalize_text(rej.reject_label)
    code = (rej.reject_code or "").strip().upper()

    # Find best matching rule
    best = None
    for rule in RULE_CATALOG:
        if rule.matches(code=code, label=label, emitter=rej.emitter):
            best = rule
            break

    if best is None:
        # Default: unknown -> arbitrage
        return Decision(
            family=RejectFamily.UNKNOWN,
            priority=Priority.P3_ATTENTE_ORGANISME if rej.emitter == RejectEmitter.AMC else Priority.P2_ATTENTE_PATIENT,
            status=RejectStatus.BLOCKED_ARBITRATE,
            rationale="Aucune règle n'a matché ce rejet. Marqué 'À arbitrer' pour analyse humaine.",
            checklist=["Vérifier le libellé/codes et compléter le mapping de règles."],
            actions=[
                ActionItem(
                    type=ActionType.ALERT_PHARMACIST,
                    title="Alerte pharmacien: rejet non reconnu",
                    payload={"reason": "unknown_reject_rule"},
                    blocking=True,
                )
            ],
        )

    decision = best.apply(rej)
    return decision
