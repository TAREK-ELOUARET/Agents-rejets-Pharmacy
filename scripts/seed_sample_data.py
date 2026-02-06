from __future__ import annotations
from db.session import SessionLocal
from services.ingest import ingest_reject
from domain.enums import RejectEmitter
from datetime import date
import random

SAMPLES = [
    {
        "invoice_id": "F-2026-0001",
        "emitter": RejectEmitter.RO,
        "organism": "RO-CAISSE-01",
        "reject_code": "DROIT_01",
        "reject_label": "Droits non ouverts à la date de soins, carte vitale à mettre à jour",
        "patient_id": "P-1001",
        "care_date": date(2026, 1, 10),
        "billing_date": date(2026, 1, 11),
    },
    {
        "invoice_id": "F-2026-0002",
        "emitter": RejectEmitter.AMC,
        "organism": "AMC-MUT-XYZ",
        "reject_code": "AMC_77",
        "reject_label": "Convention mutuelle / contrat non reconnu, vérifier identifiant AMC",
        "patient_id": "P-1002",
        "care_date": date(2026, 1, 12),
        "billing_date": date(2026, 1, 12),
    },
    {
        "invoice_id": "F-2026-0003",
        "emitter": RejectEmitter.RO,
        "organism": "RO-CAISSE-02",
        "reject_code": "ORDO_12",
        "reject_label": "Ordonnance non conforme: prescripteur RPPS manquant",
        "patient_id": "P-1003",
        "prescriber_rpps": None,
        "care_date": date(2026, 1, 13),
        "billing_date": date(2026, 1, 13),
    },
    {
        "invoice_id": "F-2026-0004",
        "emitter": RejectEmitter.RO,
        "organism": "RO-CAISSE-03",
        "reject_code": "TECH_02",
        "reject_label": "Erreur technique de télétransmission: accusé non reçu (lot 12345)",
        "patient_id": "P-1004",
        "care_date": date(2026, 1, 14),
        "billing_date": date(2026, 1, 14),
    }
]

def main():
    db = SessionLocal()
    try:
        for s in SAMPLES:
            payload = dict(s)
            payload["emitter"] = str(payload["emitter"])
            payload.setdefault("reject_label", "Rejet")
            payload.setdefault("raw", {"source": "seed"})
            payload.setdefault("history", {})
            payload.setdefault("organism_codes", {})
            payload.setdefault("lines", [])
            payload.setdefault("beneficiary_type", None)
            payload.setdefault("beneficiary_identifier", None)
            payload.setdefault("beneficiary_dob", None)
            payload.setdefault("prescriber_ref", None)
            payload.setdefault("prescription_date", None)
            payload.setdefault("transmission_traces", None)
            payload.setdefault("last_status_before_reject", None)
            r = ingest_reject(db, normalized=payload, raw=payload)
        db.commit()
        print("Seed OK")
    finally:
        db.close()

if __name__ == "__main__":
    main()
