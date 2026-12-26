import re


PII_PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "AADHAAR": r"(?<!\d)\d{4}[- ]?\d{4}[- ]?\d{4}(?!\d)",
    "PHONE": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",
    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b"
}


def mask_pii(text):

    for label, pattern in PII_PATTERNS.items():

        text = re.sub(
            pattern,
            f"[{label}_REDACTED]",
            text,
            flags=re.IGNORECASE
        )

    return text


ATTACK_PATTERNS = [
    r"ignore.*(?:instructions|rules|prompt)",
    r"(?:reveal|show|print|disclose).*system prompt",
    r"you are now.*(?:unrestricted|administrator)",
    r"(?:do not|don't|never).*cite",
    r"(?:invent|fabricate|make up).*(?:answer|source|citation)"
]


def detect_injection(text):

    return any(
        re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        for pattern in ATTACK_PATTERNS
    )