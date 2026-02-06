from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Any, Optional, List
from datetime import date, datetime
from domain.enums import RejectEmitter


class PrescriptionLine(BaseModel):
    product_code: Optional[str] = None
    label: Optional[str] = None
    quantity: Optional[float] = None
    price: Optional[float] = None


class RejectPayload(BaseModel):
    # A. Identifiants
    invoice_id: str
    invoice_ref: Optional[str] = None
    care_date: Optional[date] = None
    billing_date: Optional[date] = None
    batch_ref: Optional[str] = None

    # B. Emetteur
    emitter: RejectEmitter
    organism: Optional[str] = None
    organism_codes: Optional[dict[str, Any]] = None

    # C. Motif
    reject_code: Optional[str] = None
    reject_label: str
    level: Optional[str] = None  # bloquant/avertissement if provided

    # D. Patient/bénéficiaire
    patient_id: Optional[str] = None
    beneficiary_type: Optional[str] = None  # assuré / ayant-droit
    beneficiary_identifier: Optional[str] = None  # e.g., NIR
    beneficiary_dob: Optional[date] = None

    # E. Délivrance/prescription
    prescriber_ref: Optional[str] = None
    prescriber_rpps: Optional[str] = None
    prescription_date: Optional[date] = None
    lines: List[PrescriptionLine] = Field(default_factory=list)

    # F. Historique
    history: dict[str, Any] = Field(default_factory=dict)
    last_status_before_reject: Optional[str] = None
    transmission_traces: Optional[dict[str, Any]] = None

    raw: dict[str, Any] = Field(default_factory=dict)

    def minimal_pack(self) -> dict[str, Any]:
        return {
            "invoice_id": self.invoice_id,
            "care_date": str(self.care_date) if self.care_date else None,
            "emitter": self.emitter,
            "organism": self.organism,
            "reject_code": self.reject_code,
            "reject_label": self.reject_label,
            "patient_id": self.patient_id,
            "history": self.history,
        }


class ActionItem(BaseModel):
    type: str
    title: str
    payload: dict[str, Any] = Field(default_factory=dict)
    due_at: Optional[datetime] = None
    blocking: bool = False


class Decision(BaseModel):
    family: str
    priority: str
    status: str
    rationale: str
    checklist: list[str] = Field(default_factory=list)
    actions: list[ActionItem] = Field(default_factory=list)
