from __future__ import annotations
from abc import ABC, abstractmethod
from core.config import settings
import logging

log = logging.getLogger(__name__)

class SmsProvider(ABC):
    @abstractmethod
    def send(self, to: str, body: str) -> None:
        raise NotImplementedError

class MockSmsProvider(SmsProvider):
    def send(self, to: str, body: str) -> None:
        log.info("[MOCK SMS] to=%s body=%s", to, body)

def get_sms_provider() -> SmsProvider:
    # Extend: twilio/messagebird, etc.
    return MockSmsProvider()
