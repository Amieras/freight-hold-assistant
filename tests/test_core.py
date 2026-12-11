from datetime import date
from freight_hold.privacy import mask_personal_data, privacy_scan
from freight_hold.analysis import find_identifier, estimate_dd, analyse_shipment
from freight_hold.security import hash_password, verify_password
from freight_hold.retrieval import retrieve

def test_masks_email_phone_id_pic_and_greeting():
    text = "From: jane@example.com\nTel: +60 12-345 6789\nPIC: Hazwani\nDear John,"
    masked = mask_personal_data(text)
    assert "jane@example.com" not in masked
    assert "+60 12-345 6789" not in masked
    assert "Hazwani" not in masked
    assert "Dear John" not in masked

def test_privacy_scan_after_masking():
    assert privacy_scan(mask_personal_data("Call +60123456789 or a@b.com")) == []

def test_identifier_detection():
    assert find_identifier("Please check IM260096") == "IM260096"
    assert find_identifier("container KMRU8349197") == "KMRU8349197"

def test_dd_requires_movement_data():
    result = estimate_dd(date(2026, 11, 1), 7, None, 100)
    assert result["status"] == "insufficient_movement_evidence"
    assert result["amount"] is None

def test_dd_arithmetic():
    result = estimate_dd(date(2026, 11, 1), 7, date(2026, 11, 11), 100)
    assert result["days_over_free_time"] == 3
    assert result["amount"] == 300

def test_password_hashing():
    stored = hash_password("a-strong-test-password")
    assert verify_password("a-strong-test-password", stored)
    assert not verify_password("wrong-password", stored)

def test_retrieval_modes():
    docs = [{"source":"SOP.pdf","kind":"current_procedure","text":"Import permit application requires approval before customs release."}]
    assert retrieve("import permit approval", docs, mode="semantic")
    assert retrieve("import permit approval", docs, mode="keyword")

def test_no_evidence_does_not_invent():
    result = analyse_shipment("IM999999", [])
    assert result["finding"] == "not_enough_evidence"
    assert not result["hold_reasons"]
