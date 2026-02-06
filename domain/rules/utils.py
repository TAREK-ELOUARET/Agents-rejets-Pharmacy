import re

def normalize_text(s: str) -> str:
    t = (s or "").lower()
    t = re.sub(r"\s+", " ", t).strip()
    return t
