from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Optional
from domain.models import RejectPayload, Decision
from domain.enums import RejectEmitter


@dataclass(frozen=True)
class Rule:
    name: str
    family: str
    match: Callable[[str, str, RejectEmitter], bool]
    apply_fn: Callable[[RejectPayload], Decision]
    description: str = ""

    def matches(self, code: str, label: str, emitter: RejectEmitter) -> bool:
        return bool(self.match(code, label, emitter))

    def apply(self, rej: RejectPayload) -> Decision:
        return self.apply_fn(rej)
