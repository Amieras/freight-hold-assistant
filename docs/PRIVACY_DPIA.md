# Privacy Design Note and DPIA (teaching prototype)

## Scope and data map

The supplied scenario includes personal data in party-master exports, Telegram chat mappings, customer and staff email headers/signatures, free-text tracker remarks, closed-case PDFs, scanned documents and ID-card images. Shipment identifiers and commercial records can also become identifying when combined.

## Privacy gateway implemented

- Pattern masking for common email addresses, Malaysian mobile numbers, MyKad-like identifiers, email headers, greeting names, PIC/contact fields and telephone fields.
- Masking is applied before ticket message storage, before document indexing, and before optional LLM context is assembled.
- OCR is local-only when Tesseract and Poppler are installed. OCR output is passed through the same text masker.
- The prototype does not provide reliable face/signature/ID-card image redaction. Image pixels are not sent to the optional cloud model by this application. Scanned documents with identity images must be excluded from cloud processing and manually reviewed or redacted with a separately validated image redaction workflow.

## What the model must never see

Raw party master data, unmasked contact details, ID numbers, identity-card images, signatures, unmasked OCR, raw email headers, secrets, Telegram bot tokens, or unrelated customer records. The optional LLM adapter is disabled by default. Before enabling it, perform a new privacy review and leak test with the intended provider and retention settings.

## Data minimisation and cross-border transfers

The application should send only the masked question and the minimum relevant evidence snippets. If an overseas cloud model is enabled, masked business content may still be transferred outside Malaysia. A transfer impact assessment, contract review, provider retention review, purpose limitation and documented lawful basis are required before production use. Telegram is also an overseas service; customers must be informed and only minimum ticket content should be exchanged. This prototype does not establish legal compliance.

## Re-identification

The prototype masks names and contact fields but does not implement a secure reversible token vault. Staff should consult the authorised source system for identity confirmation. Do not add a re-identification vault without encryption, strict role controls and audit.

## Retention, deletion, access and breach response

SQLite stores accounts, ticket records and audit events locally. Production retention periods and deletion jobs are not implemented. Define a retention schedule, delete expired ticket content and backups, restrict file-system access, and log access to personal data. On suspected breach: contain access, preserve evidence, assess affected data and individuals, notify the organisation's privacy lead, and follow applicable notification duties and timelines after checking current official guidance.

## DPIA summary

- Purpose: reduce manual effort in evidence gathering and customer-response drafting.
- Necessity: use only export/document records needed for a specific shipment.
- Risks: false linkage, incomplete masking, prompt injection, cross-border processing, excessive retention, wrong-recipient disclosure and inaccurate operational advice.
- Controls: local ingestion, pattern masking, least privilege, customer-chat linking, human approval, audit log, conservative no-evidence handover.
- Residual risk: high for image-based PII and uncertain entity resolution; not suitable for production or autonomous customer communication.

## Legal references to verify before submission

- Malaysia Personal Data Protection Act 2010 (Act 709), including Personal Data Protection (Amendment) Act 2024.
- Current Personal Data Protection Commissioner guidance on data breach notification, data protection officer, cross-border transfers and DPIA.
- Official legislation and Commissioner materials should be checked for the applicable commencement dates and current requirements. This note is educational, not legal advice.
