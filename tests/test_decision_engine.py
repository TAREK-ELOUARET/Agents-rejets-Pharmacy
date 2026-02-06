from domain.models import RejectPayload
from domain.enums import RejectEmitter, RejectFamily
from domain.decision_engine import decide

def test_droits_classification():
    rej = RejectPayload(
        invoice_id="F1",
        emitter=RejectEmitter.RO,
        reject_label="Droits non ouverts carte vitale à mettre à jour",
        raw={}
    )
    d = decide(rej)
    assert d.family == RejectFamily.DROITS_FILIATION

def test_tech_classification():
    rej = RejectPayload(
        invoice_id="F2",
        emitter=RejectEmitter.RO,
        reject_label="Accusé non reçu lot 123",
        raw={}
    )
    d = decide(rej)
    assert d.family in (RejectFamily.TECHNIQUE, RejectFamily.UNKNOWN)
