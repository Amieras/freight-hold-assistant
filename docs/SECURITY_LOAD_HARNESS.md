# Security, Load and AI Harness Notes

## Security controls present
- Passwords use scrypt hashes; staff sign-in uses expiring HMAC-signed bearer tokens.
- Server-side role checks guard account management, chat linking, shipment lookup, ticket actions and audit views.
- Ticket intake masks the message before persistence.
- Unlinked Telegram chat IDs receive no shipment details and are placed into manual handling.
- Approval and outbound send are separate. The outbound send endpoint deliberately returns HTTP 501 until a real Telegram adapter is configured and validated.
- Customer content and retrieved documents are treated as untrusted data in the system prompt.

## Gaps
- Add rate limiting, CSRF protection if cookie sessions are introduced, account lockout, password reset, key rotation and production-grade secrets management.
- Add a durable background queue with idempotency keys for Telegram updates. The current intake endpoint does not yet guarantee exactly-once processing.
- Reminder email scheduling needs a persistent worker/scheduler and configured reviewer/supervisor addresses; only a reminder helper is supplied.
- Validate uploaded files by MIME signature, size, page count and malware scan before allowing uploads. The current ingestion reads configured local files only.
- Add full audit coverage and immutable log storage before production.

## Load management
The current prototype performs synchronous local file ingestion and TF-IDF retrieval. This is appropriate only for a small teaching dataset. For concurrent production use, move ingestion and model calls to a durable queue, cache parsed documents by content hash, add bounded retries/timeouts, and use idempotent message IDs.

## AI harness
- Prompt version: `prompts/system_prompt.md`, version 1.0.
- LLM provider disabled by default.
- Optional LLM calls have timeout/retry limits and receive masked, truncated context.
- Retrieval returns no match rather than fabricating a document.
- Structured API models validate request fields; generated answers remain subject to staff review.
- Add tracing with request IDs and token usage before enabling a model in production.
