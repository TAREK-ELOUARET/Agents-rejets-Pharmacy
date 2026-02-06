import hashlib
import json

def compute_fingerprint(invoice_id: str, emitter: str, organism: str | None, reject_code: str | None, reject_label: str, normalized_payload: dict) -> str:
    base = {
        "invoice_id": invoice_id,
        "emitter": emitter,
        "organism": organism or "",
        "reject_code": reject_code or "",
        "reject_label": (reject_label or "").strip().lower(),
        # include a stable subset for "changed or not"
        "key_fields": {
            "patient_id": normalized_payload.get("patient_id"),
            "beneficiary_type": normalized_payload.get("beneficiary_type"),
            "prescriber_rpps": normalized_payload.get("prescriber_rpps"),
        }
    }
    raw = json.dumps(base, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:64]
