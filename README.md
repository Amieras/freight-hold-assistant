# Freight Hold Assistant

A project I’m working on to make it easier for freight-forwarding staff to understand why a shipment is being held or delayed. It helps them check the related documents, find useful information from company procedures and past cases, and prepare replies to customers for staff to review before sending.

- **Author:** [Add your full name]
- **Scenario:** Selat Bestari Logistics Sdn Bhd (fictional), Port Klang, Malaysia
- **Project:** Capstone 2 — Why is my container held?

> This repository contains application code and documentation only. The assignment exports, emails, PDFs, scans, Excel tracker, company files, legacy image, tokens and indexes are intentionally excluded. All source data must remain local and must never be committed to this public repository.

## Problem

Operations staff need to investigate a shipment across legacy exports, emails, scanned documents, an Excel tracker, customs/permit references and company procedures. The legacy status code may say `HLD` or `QRY`, but it does not explain why. Manual investigation is slow and can produce incomplete or conflicting answers. Customers also ask about demurrage and detention (D&D), where correct arithmetic depends on verified movement dates and applicable tariff terms.

## What the project is trying to solve

1. Retrieve evidence associated with a job, B/L or container reference.
2. Explain likely hold causes only when the source evidence supports them.
3. Build a traceable timeline and show missing or conflicting evidence.
4. Calculate D&D using deterministic code, never model-generated arithmetic.
5. Search current procedures and historical closed cases separately.
6. Turn customer messages into tickets and require human review before any customer communication.
7. Protect personal data before indexing, prompting and logging.

## Implementation status — read before relying on it

This is a submission-oriented teaching prototype, not a production-ready freight platform. The following components are present in code: local ingestion for text/CSV/XLSX/email/PDF, optional local Tesseract OCR fallback, pattern-based privacy masking, TF-IDF retrieval and keyword retrieval, rule-based shipment evidence matching, illustrative D&D calculation helper, password hashing, signed tokens, server-side role checks, ticket records, approval/rejection states, audit events and a read-only staff knowledge endpoint.

**Not complete or not yet validated:** page/section-level PDF citations and deep links; robust OCR for rotated/poor-quality scans and image redaction; reliable multi-document bundle separation; full field-level mismatch engine; validated attribution of D&D days to parties; Telegram polling and outbound send; durable exactly-once queue; scheduled reminder worker wiring; full load testing; full unseen-data evaluation; provider-specific token/cost measurements; production-grade privacy assurance. Outbound Telegram sending is deliberately disabled. The README does not claim that these items are completed.

## Architecture

```mermaid
flowchart TD
  A[Permitted local exports] --> B[Parser and optional local OCR]
  C[Company procedures and closed cases] --> B
  B --> D[Privacy gateway]
  D --> E[Shipment evidence analysis]
  D --> F[Current procedure and historical case retrieval]
  G[Telegram message] --> H[Customer link check and ticket]
  E --> I[Evidence-supported draft or manual handover]
  F --> I
  I --> J[Human review and approval]
  J --> K[Audit log]
  J -. disabled until validated .-> L[Outbound Telegram adapter]
```

## How to run

### Requirements

- Python 3.11 or later
- Tesseract OCR and Poppler are optional local dependencies for scanned PDFs.
- The assignment simulator is separate and must be started using the supplied course instructions.

### Install

```bash
git clone https://github.com/YOUR-USERNAME/freight-hold-assistant.git
cd freight-hold-assistant
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
cp .env.example .env
```

Set a strong random `APP_SECRET_KEY` in `.env`. Keep `.env` private.

### Local data placement

Place the permitted assignment data locally in:
- `data/exports/`
- `data/company_files/procedures/`
- `data/company_files/closed_cases/`

Do not copy `freight-forwarder-image.tar` into this repository. Do not commit any files under `data/`, even if fictional.

### Start API and UI

```bash
uvicorn freight_hold.api:app --app-dir src --reload
```

In another terminal:

```bash
streamlit run frontend/streamlit_app.py
```

API docs: http://127.0.0.1:8000/docs

Create the first admin once:

```bash
curl -X POST http://127.0.0.1:8000/auth/bootstrap \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"CHANGE-THIS-TO-A-LONG-UNIQUE-PASSWORD","role":"admin"}'
```

The bootstrap endpoint closes after the first account is created. Then sign in at the API or Streamlit UI. Admin creates staff accounts and links Telegram chat IDs to customer keys.

## Main functions

### Shipment retrieval

`GET /shipments/{identifier}` searches local permitted exports for the identifier and returns candidate evidence, a cautious rule-based finding, date candidates and limitations. It does not treat a shared job reference as proof that all records belong to the same customer, B/L or container.

### D&D

The `estimate_dd()` helper performs deterministic elapsed-day and over-free-time arithmetic. It returns insufficient evidence when gate-out/movement data is missing. It is an estimate only until the carrier tariff, free-time convention, movement milestones, return date and charge currency are verified. Responsibility attribution is not inferred.

### Procedures and closed cases

The retrieval module filters procedure PDFs using `PROCEDURE_REGISTER.csv` when a current register is available, and keeps closed cases labelled as historical examples. It supports TF-IDF semantic-like ranking and a keyword baseline. The current prototype does not yet resolve accurate page/section citations; those must be added before claiming full section 4.2 compliance.

### Tickets and human review

Inbound ticket creation stores a masked message. Unlinked senders are marked for manual handling and receive no shipment information. Draft generation, approval and rejection are separate server-side operations. The outbound send endpoint is disabled until Telegram identity, provider response handling and idempotency are validated.

### Roles

- Operations: assigned/unassigned tickets and review actions.
- Supervisor: all tickets and audit review.
- Admin: users and Telegram customer links; cannot approve replies.

### Staff chatbot

`POST /assistant/ask` is read-only and searches procedures and closed cases. It does not approve or send messages. Ticket-aware chatbot responses and role-scoped status summaries remain to be completed.

## Privacy and PDPA

The assignment files include personal data in party masters, email headers/signatures, tracker remarks, closed cases and scanned images. This prototype applies heuristic text masking to common emails, Malaysian mobile numbers, MyKad-like numbers, contact/PIC fields and email names. Masking is applied before indexing and ticket storage, and optional model context is masked.

Pattern masking is not a complete privacy gateway. It cannot reliably detect every person's name, handwriting, signature or ID-card image. Image redaction is not implemented. The optional cloud model is disabled by default. Do not enable cloud processing until a provider-specific transfer impact assessment, retention review and leak test are completed. See [Privacy Design Note and DPIA](docs/PRIVACY_DPIA.md).

## Security, load and AI harness

See [Security, Load and Harness Notes](docs/SECURITY_LOAD_HARNESS.md). Passwords are hashed; bearer tokens are signed; role checks occur on the API. Customer text and retrieved documents are untrusted. Production rate limiting, durable queues, exactly-once Telegram processing, complete audit coverage and a scheduled reminder worker are not yet implemented.

## Evaluation

Run the included smoke tests:

```bash
pytest -q
```

The included tests are a small unit-test suite, not a full evaluation of the provided unseen shipment data. Use the test plan and metrics in [Evaluation](docs/EVALUATION.md). Do not claim an accuracy percentage or zero privacy leaks without running and recording the full evaluation.

## Time saved

The baseline workflow estimate and measurement template are in [Cost and Time Saved](docs/COST_AND_TIME.md). The 28-minute baseline is illustrative, not a measured company figure. Measure the after-time on the running prototype, including human review, before reporting a time-saving percentage.

## Cost estimate

The LLM provider is disabled by default. Measure tokens and use the selected provider's current official pricing before completing a cost estimate. See [Cost and Time Saved](docs/COST_AND_TIME.md).

## Assumptions, risks and limitations

- The data is fictional but must be treated as real personal data.
- No direct database access is used. Only permitted exports and company files may be read.
- Job-reference matching alone is insufficient to prove entity linkage.
- D&D calculations need verified tariff and movement evidence.
- OCR quality and image PII detection are not guaranteed.
- Closed cases are historical examples, not operational rules.
- AI output is advisory and requires human review.
- This prototype is not legal advice and does not establish PDPA compliance.

## Improvement plan

Prioritise image redaction and stronger privacy tests, robust entity resolution, page-aware citations, mismatch detection, verified D&D responsibility, Telegram polling/outbound delivery with idempotency, persistent reminders, load tests and a held-out evaluation set. Improve company processes by recording structured hold reasons, timestamps, responsible parties, permit status and supporting document references at source.

## AI assistance

AI tools were used to assist with code structure, documentation and test scaffolding. The author must review, run, understand and be able to explain every submitted component and disclose AI assistance according to course requirements.

## Licence

MIT. See [LICENSE](LICENSE).

## API endpoint reference

| Endpoint | Purpose |
|---|---|
| `GET /health` | Service health |
| `POST /auth/bootstrap` | Create first admin once |
| `POST /auth/login` | Staff login |
| `POST /users` | Admin creates staff account |
| `POST /admin/link-chat` | Admin links Telegram chat ID to customer key |
| `POST /tickets/intake` | Ticket intake endpoint for simulator adapter |
| `GET /tickets` | Role-scoped ticket list |
| `POST /tickets/{id}/draft` | Generate evidence-supported draft or manual handover |
| `POST /tickets/{id}/approve` | Approve/edit a draft |
| `POST /tickets/{id}/reject` | Reject a draft |
| `POST /tickets/{id}/send` | Disabled until outbound Telegram integration is validated |
| `GET /shipments/{identifier}` | Shipment evidence search |
| `POST /assistant/ask` | Read-only procedure/case retrieval |
| `GET /audit` | Supervisor/admin audit view |

## Before public GitHub upload

1. Replace `[Add your full name]` in `README.md` and the copyright name in `LICENSE`.
2. Create a public repository named `freight-hold-assistant`.
3. Replace the demo video placeholder only after recording a privacy-safe demo.
4. Fill in `SUBMISSION_TEMPLATE.txt` with your full name and actual repository URL, then rename it to the filename format required by your lecturer (for example `yourname_capstone2.txt`).
5. Run the local tests and follow `GITHUB_GUIDE.md` from the assignment pack. Do not upload the assignment ZIP or any source data.
