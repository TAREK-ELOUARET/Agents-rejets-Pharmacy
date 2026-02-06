import re

# Basic masking for identifiers (NIR / DOB etc.) — extend as needed.
def mask_identifier(value: str | None) -> str | None:
    if not value:
        return value
    v = str(value)
    # Keep last 2 chars
    if len(v) <= 2:
        return "*" * len(v)
    return "*" * (len(v) - 2) + v[-2:]


def redact_text(text: str | None) -> str | None:
    if not text:
        return text
    t = text
    # Rough patterns, to refine with real field mapping.
    t = re.sub(r"\b\d{13,15}\b", "[REDACTED_ID]", t)
    t = re.sub(r"\b\d{2}/\d{2}/\d{4}\b", "[REDACTED_DATE]", t)
    return t
