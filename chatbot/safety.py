import re


SAFETY_NOTICE = (
    "Aushadhi is informational only and does not replace advice from a doctor or pharmacist."
)

_TREATMENT_PATTERNS = (
    r"\bhow much\b",
    r"\bhow many\b",
    r"\bwhat dose\b",
    r"\bdosage for me\b",
    r"\bshould i (?:take|use|start|stop)\b",
    r"\bcan i (?:take|use|start|stop)\b",
    r"\bshould (?:i|we) stop\b",
    r"\bcan this (?:treat|cure)\b",
    r"\bwhat should i take\b",
    r"\bis it safe for me\b",
    r"\bcan i take .* with\b",
    r"\binteraction(?:s)? with\b",
    r"\bwhat if i (?:missed|took too much|overdosed)\b",
)


def is_treatment_request(question):
    question = str(question or "").lower()
    return any(re.search(pattern, question) for pattern in _TREATMENT_PATTERNS)


def safe_refusal():
    return (
        "I can’t recommend whether to start, stop, or take a medicine, or provide a personal dose. "
        "Please ask a doctor or pharmacist for advice tailored to you. " + SAFETY_NOTICE
    )

