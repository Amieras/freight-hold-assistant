# Project Overview — Freight Hold Assistant

## Project name

**Freight Hold Assistant: Evidence-Based Shipment Investigation and Customer Response Support**

## What is this project?

This project is a prototype designed for a fictional freight-forwarding company, Selat Bestari Logistics Sdn Bhd, operating in Port Klang, Malaysia.

It aims to help operations staff investigate shipment holds and delays by bringing together information from permitted legacy exports, customer emails, shipment documents, an operations tracker and company procedures.

Instead of checking every source manually, staff can search using a job number, Bill of Lading (B/L) number or container number and review the available evidence in one place.

## The problem

The legacy system mainly stores a shipment status such as `HLD` or `QRY`. It does not explain the actual reason behind that status.

Operations staff have to manually check:
- legacy job and container reports;
- customs and permit references;
- emails from customers, carriers and authorities;
- invoices, packing lists, Bills of Lading and declarations;
- scanned PDF documents;
- the operations Excel tracker;
- company procedures and previously closed cases.

This takes time and can lead to missed evidence, incorrect assumptions and repeated customer follow-ups.

Customers also ask why they were charged demurrage and detention (D&D). This requires accurate movement dates, free-time terms and tariff information. A calculation should not be guessed when evidence is missing.

## What are we trying to solve?

The main goal is to create one assistant that supports two connected tasks:

1. **Shipment investigation:** identify possible hold reasons, present a timeline and show the evidence behind the result.
2. **Procedure and case assistance:** help staff find the correct current procedure and relevant historical cases, with citations.

The project also explores a controlled customer-message workflow where AI can help prepare a response, but a staff member remains responsible for reviewing and approving it.

## What the system is designed to do

- Read permitted text exports, CSV files, Excel tracker rows, emails and PDFs.
- Use local OCR as an optional fallback for scanned PDFs.
- Search shipment records by job, B/L or container reference.
- Highlight possible causes such as permit approval pending, customs queries, duty payment, document mismatch, delivery-order issues or vessel/port delays when the source text supports them.
- Show source files and date candidates instead of presenting unsupported explanations as facts.
- Calculate D&D arithmetic in deterministic code when required movement and tariff data is available.
- Retrieve current company procedures and keep closed cases labelled as historical examples.
- Create customer-message tickets and mark unlinked or unsupported requests for manual handling.
- Require human approval before any customer reply is sent.
- Apply text-based privacy masking before indexing and optional AI processing.
- Enforce staff roles on the server and record key workflow actions.

## Why use AI and normal code together?

Not every part of this workflow should be handled by an AI model.

**Normal code is used for:**
- reading and parsing files;
- finding identifiers;
- calculating D&D days and amounts;
- checking role permissions;
- masking common personal identifiers;
- storing tickets and audit events;
- enforcing approval states.

**Retrieval and AI are used for:**
- finding relevant procedure and case text;
- helping staff understand unstructured evidence;
- optionally drafting a response from masked, limited context.

The model should not invent shipment causes, calculate charges, decide responsibility, override official procedures, approve a response or send messages.

## How did we approach testing?

The project includes a small automated test suite for:
- masking common emails, Malaysian phone numbers, identity-number patterns and PIC fields;
- checking that masked test strings no longer match basic leak patterns;
- identifying job and container references;
- D&D arithmetic and missing movement evidence;
- password hashing and verification;
- retrieval using TF-IDF and keyword matching;
- returning an insufficient-evidence result when there are no matching records.

These are smoke tests only. A full assignment evaluation must also be run against the local teaching dataset, including unseen shipment references, conflicting evidence, scanned PDFs, document mismatches, current versus superseded procedures, Telegram identity checks, approval enforcement, load and privacy leak tests. Results must be measured and recorded rather than assumed.

## Expected outcome

The expected outcome is a system that reduces repeated manual searching, gives staff a clearer evidence trail, makes missing information visible and supports more consistent customer communication.

It should also reduce the risk of:
- replying to the wrong customer;
- treating an old case as a current rule;
- using a superseded procedure;
- calculating D&D without movement evidence;
- exposing personal data to an AI model;
- sending a customer response without human approval.

## What has been achieved in this prototype

The codebase provides a foundation with local file ingestion, optional OCR fallback, heuristic privacy masking, shipment evidence search, rule-based cause hints, a D&D calculation helper, TF-IDF and keyword retrieval, staff authentication, role checks, ticket creation, draft/approval/rejection states, audit events and a read-only knowledge search endpoint.

Some assignment requirements still need integration and validation, including reliable page-level citations, image redaction, document bundle separation, robust mismatch analysis, verified D&D responsibility attribution, full Telegram polling and outbound delivery, persistent reminders, load testing and a full evaluation report. These are documented honestly in the main README and supporting notes.

## Project goal

The goal is not to replace the operations team. It is to help them find relevant information faster, understand why a shipment may be delayed, and prepare a better-supported response while keeping final decisions with a human reviewer.

## Conclusion

Freight Hold Assistant explores how document processing, retrieval and carefully limited AI assistance can improve a freight-forwarding workflow. The most important part is not simply generating an answer. It is showing where the answer came from, being clear when the evidence is incomplete, protecting personal data and keeping people responsible for customer-facing decisions.
