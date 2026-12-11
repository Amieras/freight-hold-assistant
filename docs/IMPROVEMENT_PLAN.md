# Improvement Plan

1. Complete privacy engineering first: image redaction for IDs/signatures, stronger entity recognition, formal leak tests and a documented transfer impact assessment.
2. Improve record linkage using job + B/L + container + customer consistency, with explicit conflict states and human resolution.
3. Implement page-aware PDF extraction and citations with document, section, page and deep links. The current basic extractor cannot reliably provide page/section references.
4. Complete Telegram inbound polling and outbound send with update IDs, idempotency, verified customer mapping and provider response tracking.
5. Add durable reminders, assignment/reassignment, overdue supervisor view and persistent worker scheduling.
6. Add automated evaluation against a held-out set and compare TF-IDF retrieval with keyword search.
7. Add OCR rotation/quality handling, document bundle splitting, field-level comparison across B/L/invoice/packing list/declaration, and a validated tariff engine.
8. Replace local SQLite and synchronous work with a managed database and durable queue only after a threat model and operational requirements are approved.

Company process changes: require structured reason codes, timestamps, responsible party, supporting document reference, permit status and movement milestones at the point of entry. Avoid storing unnecessary personal details in free-text notes.
