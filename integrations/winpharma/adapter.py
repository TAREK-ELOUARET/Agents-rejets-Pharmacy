from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Optional


class WinpharmaAdapter(ABC):
    """Adapter interface. Implement when API credentials are available."""

    @abstractmethod
    def get_invoice(self, invoice_id: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def update_invoice_fields(self, invoice_id: str, fields: dict[str, Any]) -> None:
        raise NotImplementedError

    @abstractmethod
    def set_invoice_status(self, invoice_id: str, status: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_patient(self, patient_id: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def list_rejected_invoices(self, since_iso: str) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    def get_transmission_traces(self, invoice_id: str) -> dict[str, Any]:
        raise NotImplementedError


class MockWinpharmaAdapter(WinpharmaAdapter):
    """Mock used for local tests."""
    def get_invoice(self, invoice_id: str) -> dict[str, Any]:
        return {"invoice_id": invoice_id, "status": "REJETE", "note": "mock"}

    def update_invoice_fields(self, invoice_id: str, fields: dict[str, Any]) -> None:
        return None

    def set_invoice_status(self, invoice_id: str, status: str) -> None:
        return None

    def get_patient(self, patient_id: str) -> dict[str, Any]:
        return {"patient_id": patient_id, "name": "REDACTED"}

    def list_rejected_invoices(self, since_iso: str) -> list[dict[str, Any]]:
        return []

    def get_transmission_traces(self, invoice_id: str) -> dict[str, Any]:
        return {"mock": True}
