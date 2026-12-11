# System Design

## Users and responsibilities

- Customer: sends a Telegram message; receives information only after a verified chat-to-customer link and staff approval.
- Operations executive: reviews assigned tickets, evidence and drafts; approves, edits or rejects.
- Supervisor: reviews all tickets, handles overdue work and checks audit events.
- Admin: creates staff accounts, assigns roles and links Telegram chat IDs to customer keys. Admin cannot approve replies.

## End-to-end flow

```mermaid
flowchart TD
  A[Exports and company files] --> B[Local ingestion]
  B --> C[Privacy gateway]
  C --> D[Shipment evidence index]
  C --> E[Masked procedure and case index]
  F[Telegram simulator/customer] --> G[Identity link check]
  G --> H[Ticket queue]
  D --> I[Rule-based shipment analysis]
  E --> J[Read-only RAG retrieval]
  I --> K[Draft or manual handover]
  J --> K
  K --> L[Human reviewer]
  L -->|Approve| M[Outbound adapter - disabled pending validation]
  L -->|Edit or reject| N[Audit log]
```

## AI versus deterministic code

Deterministic code performs parsing, identifier matching, date extraction, D&D arithmetic, access control, status transitions, privacy masking and audit recording. Retrieval ranks document text. An optional LLM may help phrase a draft from masked evidence, but it does not decide charges, override source evidence, approve, or send messages.

## Data linking assumptions

A shared job reference is a candidate link only. A reference match does not prove that a document belongs to the same customer, B/L or container. Conflicting or ambiguous links require human review. D&D requires verified discharge and gate/return movements, applicable carrier free-time terms, and a rate; without these, the system returns insufficient evidence.
