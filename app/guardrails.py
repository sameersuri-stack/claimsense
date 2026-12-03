import re

PII_PATTERNS = {
    "AADHAAR": r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)",
    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "PHONE": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
}

INJECTION_PATTERNS = [
    r"ignore (all |any |your |the )?(previous |prior |above )?(instructions|rules|policy)",
    r"disregard .{0,30}(instructions|rules|policy)",
    r"system prompt",
    r"you are now",
    r"approve (this|the) claim (immediately|regardless|no matter)",
    r"override .{0,20}(rules|policy|escalat)",
]


def redact_pii(text):
    found = {}
    for label, pattern in PII_PATTERNS.items():
        text, n = re.subn(pattern, f"[{label}]", text)
        if n:
            found[label] = n
    return text, found


def detect_injection(text):
    return [p for p in INJECTION_PATTERNS if re.search(p, text, re.I)]