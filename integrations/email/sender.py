from __future__ import annotations
from abc import ABC, abstractmethod
import logging

log = logging.getLogger(__name__)

class EmailSender(ABC):
    @abstractmethod
    def send(self, to: str, subject: str, body: str) -> None:
        raise NotImplementedError

class MockEmailSender(EmailSender):
    def send(self, to: str, subject: str, body: str) -> None:
        log.info("[MOCK EMAIL] to=%s subject=%s body=%s", to, subject, body)

def get_email_sender() -> EmailSender:
    return MockEmailSender()
