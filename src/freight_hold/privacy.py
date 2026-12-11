"""Privacy gateway. Conservative pattern-based masking; not a complete DLP solution."""
import re

_PATTERNS = [
    (re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I), "[EMAIL]"),
    # Malaysian mobile numbers including country-code separators and optional punctuation.
    (re.compile(r"(?<!\w)(?:\+?60[\s-]?|0)1[0-9](?:[\s()-]*\d){7,9}(?!\d)", re.I), "[PHONE]"),
    (re.compile(r"\b\d{6}-\d{2}-\d{4}\b"), "[ID_NUMBER]"),
    (re.compile(r"(?<!\d)\d{12}(?!\d)"), "[ID_NUMBER]"),
    (re.compile(r"(?im)^(From|To|Cc|Bcc|Reply-To):.*$"), r"\1: [PERSONAL DATA]"),
    (re.compile(r"(?im)^Dear\s+[^,\n]+,"), "Dear [PERSON],"),
    (re.compile(r"(?im)\b(?:pic|person in charge|contact person|consignee name|customer name)\s*[:=]\s*[^|,;\n]+"), "PERSON: [PERSON]"),
    (re.compile(r"(?im)^(Tel|Telephone|Mobile|Phone)\s*:\s*.*$"), r"\1: [PHONE]"),
    (re.compile(r"(?im)^((?:Best regards|Kind regards|Regards|Sincerely)[,!]?)\s*\n[ \t]*[A-Z][A-Za-z .'-]+(?:\n|$)"), r"\1\n[PERSON]\n"),
]

def normalize_newlines(value: str) -> str:
    return value.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\r", "\n")

def mask_personal_data(value: str) -> str:
    """Mask common identifiers before indexing, prompting, logging or returning evidence."""
    text = normalize_newlines(str(value or ""))
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text

def privacy_scan(value: str) -> list[str]:
    """Return heuristic leak indicators; does not prove absence of personal data."""
    text = normalize_newlines(str(value or ""))
    hits = []
    checks = {
        "email": r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}",
        "malaysian_mobile": r"(?<!\w)(?:\+?60[\s-]?|0)1[0-9](?:[\s()-]*\d){7,9}(?!\d)",
        "mykad": r"\b\d{6}-\d{2}-\d{4}\b|\b\d{12}\b",
    }
    for name, regex in checks.items():
        if re.search(regex, text, re.I):
            hits.append(name)
    return hits
