from pathlib import Path
import csv
import email
from email import policy
from pypdf import PdfReader
import pandas as pd

TEXT_EXTENSIONS = {".txt", ".csv", ".eml", ".pdf", ".xlsx"}

def read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def ocr_pdf(path: Path) -> tuple[str, str]:
    """Optional OCR fallback. Requires local Tesseract; never sends images to a cloud OCR service."""
    try:
        from pdf2image import convert_from_path
        import pytesseract
        pages = convert_from_path(str(path), dpi=250)
        text = "\n".join(pytesseract.image_to_string(page) for page in pages)
        return text, "ocr"
    except Exception as exc:
        return "", f"ocr_unavailable:{type(exc).__name__}"

def read_eml(path: Path) -> str:
    msg = email.message_from_bytes(path.read_bytes(), policy=policy.default)
    parts = []
    for key in ("Subject", "From", "To", "Cc", "Date"):
        if msg.get(key):
            parts.append(f"{key}: {msg.get(key)}")
    body = []
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                try: body.append(part.get_content())
                except Exception: pass
    else:
        try: body.append(msg.get_content())
        except Exception: body.append(path.read_text(errors="replace"))
    parts.extend(body)
    return "\n".join(parts)

def extract_file(path: Path, allow_ocr: bool = True) -> list[dict]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        text = read_pdf(path)
        method = "text"
        if not text.strip() and allow_ocr:
            text, method = ocr_pdf(path)
        return [{"source": path.name, "text": text, "method": method}]
    if suffix == ".eml":
        return [{"source": path.name, "text": read_eml(path), "method": "email"}]
    if suffix == ".xlsx":
        records = []
        book = pd.ExcelFile(path)
        for sheet in book.sheet_names:
            df = pd.read_excel(path, sheet_name=sheet, dtype=str).fillna("")
            for idx, row in df.iterrows():
                text = f"[SHEET {sheet} ROW {idx + 2}] " + " | ".join(f"{k}: {v}" for k,v in row.items() if str(v).strip())
                if text.strip():
                    records.append({"source": path.name, "text": text, "method": "xlsx"})
        return records
    if suffix == ".csv":
        records = []
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            for idx, row in enumerate(csv.reader(f), start=1):
                records.append({"source": path.name, "text": " | ".join(row), "method": "csv", "row": idx})
        return records
    if suffix == ".txt":
        return [{"source": path.name, "text": line, "method": "text", "row": idx}
                for idx, line in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1)
                if line.strip()]
    return []

def collect_records(*directories: Path) -> list[dict]:
    records = []
    for directory in directories:
        if not directory.exists():
            continue
        for path in directory.rglob("*"):
            if path.is_file() and path.suffix.lower() in TEXT_EXTENSIONS:
                try:
                    records.extend(extract_file(path))
                except Exception as exc:
                    records.append({"source": path.name, "text": "", "method": f"read_error:{type(exc).__name__}"})
    return records
