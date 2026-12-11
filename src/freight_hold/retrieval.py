from pathlib import Path
import csv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .ingestion import extract_file
from .privacy import mask_personal_data

def current_procedure_names(register_path: Path) -> set[str]:
    if not register_path.exists():
        return set()
    current = set()
    with register_path.open(encoding="utf-8-sig", errors="replace", newline="") as f:
        for row in csv.DictReader(f):
            status = (row.get("status") or row.get("Status") or "").strip().lower()
            if status in {"current", "active", "approved"}:
                name = row.get("filename") or row.get("file") or row.get("document")
                if name: current.add(Path(name).name)
    return current

def load_knowledge(company_dir: Path) -> list[dict]:
    proc_dir = company_dir / "procedures"
    case_dir = company_dir / "closed_cases"
    register = proc_dir / "PROCEDURE_REGISTER.csv"
    current = current_procedure_names(register)
    docs = []
    for path in proc_dir.glob("*.pdf"):
        if current and path.name not in current:
            continue
        for item in extract_file(path):
            if item["text"].strip():
                docs.append({"kind": "current_procedure", "source": path.name, "text": mask_personal_data(item["text"])})
    for path in case_dir.glob("*.pdf"):
        for item in extract_file(path):
            if item["text"].strip():
                docs.append({"kind": "historical_case", "source": path.name, "text": mask_personal_data(item["text"])})
    return docs

def retrieve(query: str, docs: list[dict], top_k: int = 5, mode: str = "semantic") -> list[dict]:
    if not docs:
        return []
    texts = [d["text"] for d in docs]
    if mode == "keyword":
        terms = {t.lower() for t in query.split() if len(t) > 2}
        scored = []
        for doc in docs:
            words = set(doc["text"].lower().split())
            score = len(terms & words) / max(len(terms), 1)
            if score:
                scored.append((score, doc))
    else:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1,2))
        try:
            matrix = vectorizer.fit_transform(texts + [query])
            scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
            scored = [(float(score), docs[i]) for i, score in enumerate(scores) if score > 0]
        except ValueError:
            return []
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{**doc, "score": round(score, 4)} for score, doc in scored[:top_k]]

def citation_for(doc: dict) -> dict:
    # PDF page-level and section-level citation requires layout-aware extraction.
    return {"document": doc["source"], "section": "verify in source PDF", "page": None,
            "kind": doc["kind"], "link": None, "citation_status": "page_and_section_not_resolved"}
