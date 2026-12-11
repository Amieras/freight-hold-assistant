import re
from datetime import datetime, date
from .privacy import mask_personal_data

JOB_RE = re.compile(r"\b[A-Z]{1,4}\d{5,8}\b", re.I)
CONTAINER_RE = re.compile(r"\b[A-Z]{4}[- ]?\d{7}\b", re.I)
BL_RE = re.compile(r"\b[A-Z]{4,6}\d{6,10}\b", re.I)

def find_identifier(query: str) -> str | None:
    for pattern in (JOB_RE, CONTAINER_RE, BL_RE):
        match = pattern.search(query.upper())
        if match:
            return match.group(0).replace(" ", "").replace("-", "")
    return None

def shipment_records(identifier: str, records: list[dict]) -> list[dict]:
    key = identifier.upper().replace("-", "").replace(" ", "")
    matches = []
    for item in records:
        text = item.get("text", "")
        normalized = re.sub(r"[\s-]", "", text.upper())
        if key in normalized:
            matches.append({**item, "masked_text": mask_personal_data(text)})
    return matches

def extract_dates(text: str) -> list[str]:
    patterns = [
        r"\b\d{4}-\d{2}-\d{2}\b",
        r"\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b",
        r"\b\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\b",
    ]
    found = []
    for pattern in patterns:
        found.extend(re.findall(pattern, text))
    return list(dict.fromkeys(found))

def estimate_dd(discharge_date: date, free_days: int, gate_out_date: date | None,
                daily_rate: float) -> dict:
    """Illustrative calculation. Requires verified applicable tariff, free-time basis and movement dates."""
    if free_days < 0 or daily_rate < 0:
        raise ValueError("free_days and daily_rate must be non-negative")
    if gate_out_date is None:
        return {"status": "insufficient_movement_evidence", "days_over_free_time": None, "amount": None}
    elapsed = max((gate_out_date - discharge_date).days, 0)
    over = max(elapsed - free_days, 0)
    return {"status": "calculated_estimate", "elapsed_days": elapsed,
            "free_days": free_days, "days_over_free_time": over,
            "daily_rate": daily_rate, "amount": round(over * daily_rate, 2),
            "warning": "Confirm tariff, inclusive-day convention, charge currency and responsible-party evidence."}

def analyse_shipment(identifier: str, records: list[dict]) -> dict:
    matches = shipment_records(identifier, records)
    if not matches:
        return {"identifier": identifier, "finding": "not_enough_evidence",
                "hold_reasons": [], "timeline": [], "evidence": [],
                "message": "No matching export evidence was found."}
    combined = "\n".join(x["masked_text"] for x in matches).lower()
    categories = [
        ("permit_or_agency_approval", ("permit", "sirim", "mcmc", "approval pending", "approval not")),
        ("customs_query", ("customs query", "k1 query", "k2 query", "customs hold")),
        ("duty_or_tax_payment", ("duty not paid", "sst not paid", "payment pending")),
        ("document_mismatch", ("mismatch", "does not match", "amended bill")),
        ("delivery_order", ("delivery order", "do not released", "do pending")),
        ("vessel_or_port_delay", ("vessel delay", "congestion", "rolled cargo")),
        ("cutoff_or_export", ("missed cutoff", "cut-off missed", "vgm")),
    ]
    reasons = [{"reason": name, "evidence_terms": [term for term in terms if term in combined]}
               for name, terms in categories if any(term in combined for term in terms)]
    if len(reasons) == 1:
        finding = reasons[0]["reason"]
    elif len(reasons) > 1:
        finding = "multiple_possible_causes_human_review_required"
    else:
        finding = "not_enough_evidence"
    evidence = [{"source": x["source"], "method": x.get("method"), "snippet": x["masked_text"][:1200]}
                for x in matches]
    timeline = []
    for item in evidence:
        dates = extract_dates(item["snippet"])
        timeline.append({"date_candidates": dates, "source": item["source"], "detail": item["snippet"][:400]})
    return {"identifier": identifier, "finding": finding, "hold_reasons": reasons,
            "timeline": timeline, "evidence": evidence,
            "confidence": "rule_based_review_required",
            "limitation": "Identifier matches alone do not prove records refer to the same customer, B/L or container. Verify linkage and source context."}
