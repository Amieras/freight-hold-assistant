# Evaluation Plan and Results

## Reproducible local checks

Run `pytest -q`. The included tests cover common PII masking, post-mask leak indicators, identifier detection, D&D arithmetic and missing-movement handling, password hashing, retrieval modes, and no-evidence behaviour.

## Test set design

The supplied raw exports and company files are intentionally not included in this public repository. For a complete evaluation, run against the local teaching data and record a masked test set with:
- held import due to permit/agency approval;
- customs query and duty/SST payment;
- document mismatch across B/L, invoice and packing list;
- export missed cut-off, K2 query, VGM, rolled cargo and empty shortage;
- conflicting records sharing a job reference;
- D&D with verified discharge, free-time, gate-out and return events;
- no movement evidence;
- superseded versus current procedure;
- relevant and irrelevant closed cases;
- unlinked sender and prompt-injection message.

## Metrics to report

Cause accuracy, evidence precision, timeline ordering, D&D amount error, mismatch precision/recall, citation page/section accuracy, correct manual handover rate, approval enforcement, privacy leak count, hallucination count, retrieval comparison and latency.

## Results status

No full-dataset benchmark is claimed in this repository. Unit tests are a small smoke-test suite and do not establish accuracy on the assignment's unseen evaluation cases. Fill in the measured metrics after running the system against the local dataset. Do not invent percentages or claim zero leaks without inspecting prompts, logs, OCR and image handling.
