---
name: queryquest-campus-helpdesk
description: Triage support queries, classify intent and sentiment, draft CampusBot AI answers with auto-escalation tickets, enrich requester emails/organizations with Agensi tools, and operate QueryQuest HelpDeskTicketingSystem REST/WebSocket APIs. Use when handling campus or IT/admin support tickets, building FAQ/knowledge-base responses, or automating helpdesk workflows.
license: MIT
compatibility: Works standalone in any AI agent (Claude Code, Codex, Cursor) using Python 3.9+ standard library scripts, or connected to a live QueryQuest HelpDeskTicketingSystem backend.
metadata:
  author: Gowtham
  version: "1.0.0"
  category: support-automation
  pricing_tier: free
---

# QueryQuest Campus Helpdesk Skill

Turn any AI agent into an end-to-end campus and organizational helpdesk operator modeled on **QueryQuest (HelpDeskTicketingSystem)**.

This skill works in **two modes**:
1. **Standalone Agentic Mode (Zero Setup):** Triage support requests, classify intent and sentiment, score confidence, draft structured answers, auto-escalate low-confidence queries (`confidenceScore < 0.60`) into ready-to-submit tickets, and enrich/verify external requesters using Agensi tools.
2. **Connected Backend Mode:** Authenticate with a live QueryQuest Spring Boot backend (`http://localhost:8080` or your deployed URL) via JWT to create/search/assign tickets, query CampusBot AI, manage FAQs/announcements, and pull admin analytics.

---

## Workflow 1: Autonomous Ticket Triage & CampusBot Response

When a user, student, or employee submits a question or issue:

1. **Load the Triage Rubric & Seed FAQs:**
   - Read [references/triage-rubric.md](references/triage-rubric.md) for the exact department taxonomy, priority rules, sentiment labels, and confidence threshold.
   - Optionally check [assets/faq-seed-template.json](assets/faq-seed-template.json) for standard campus FAQ answers.

2. **Run Deterministic Pre-Triage (Optional CLI Helper):**
   Execute the pure-stdlib helper script to get baseline intent, department, priority, sentiment, and a structured ticket draft:
   ```bash
   python scripts/triage_ticket.py --query "My semester fee payment failed twice and exam hall ticket is blocked" --email "student@university.edu"
   ```
   Or pipe JSON via stdin for batch triage:
   ```bash
   python scripts/triage_ticket.py --stdin < assets/ticket-template.json
   ```

3. **Apply CampusBot Structured Decision Logic:**
   Produce a structured response matching the QueryQuest `AIResponse` contract:
   - `answer`: Clear, Markdown-formatted response.
   - `confidenceScore` (`0.0` to `1.0`):
     - `0.80 – 1.00`: Standard policy/FAQ or clear general guidance.
     - `0.60 – 0.79`: Partial guidance; suggest follow-up verification.
     - `< 0.60`: Requires private account records, manual action, or specialist intervention — **auto-escalate to a support ticket**.
   - `intent`: e.g., `ATTENDANCE`, `FEES`, `EXAM_SCHEDULE`, `HOSTEL`, `BUS_PASS`, `IT_SUPPORT`, `PLACEMENT`, `SCHOLARSHIP`, `FACILITIES`, `HR`, `GENERAL`.
   - `sentiment`: `POSITIVE`, `NEUTRAL`, `FRUSTRATED`, or `URGENT`.
   - `suggestedDepartment`: Exactly one of `IT Support`, `Maintenance`, `HR`, `Administration`, `Finance`, `Operations`.
   - `suggestedPriority`: `LOW`, `MEDIUM`, `HIGH`, or `CRITICAL`.
   - `suggestedFAQs`: 2–3 relevant follow-up questions.
   - `ticketCreated` / `ticketDraft`: Included whenever `confidenceScore < 0.60` (or when the requester explicitly asks to open a ticket).

---

## Workflow 2: Requester Verification & Enrichment via Agensi Tools

When handling external inquiries, vendor/partner tickets, or suspicious registrations, combine this skill with Agensi's hosted tools (no separate API keys required; users approve per-call usage):

1. **Email Verification:** Before onboarding a new user or escalating an external ticket, call an Agensi email verification tool to check deliverability and flag disposable/invalid addresses.
2. **Company / Organization Enrichment:** For vendor, placement, or external partner requests, call an Agensi company enrichment tool on the sender's domain to gather organization size, tech stack, mail/domain security (SPF/DKIM/DMARC), and official contacts.
3. **Public Support Reputation Check:** When auditing support quality alongside internal feedback ratings, optionally call Agensi's Trustpilot or Google Reviews tools to summarize recurring customer pain points and draft new FAQ entries.

See [references/agensi-tools-guide.md](references/agensi-tools-guide.md) for the complete mapping and upload-time tool selection instructions.

---

## Workflow 3: Live QueryQuest Backend Operations

When the user provides a running QueryQuest HelpDeskTicketingSystem server URL and credentials:

1. **Read the API Specification:** See [references/api-reference.md](references/api-reference.md) for exact endpoints, payload constraints, RBAC rules (`USER` vs `ADMIN`), and STOMP WebSocket topics (`/ws`, `/app/ticket/{ticketId}/send`, `/topic/ticket/{ticketId}`).
2. **Use the Pure-Stdlib API Client:**
   - Check backend health:
     ```bash
     python scripts/helpdesk_client.py --base-url http://localhost:8080 health
     ```
   - Ask CampusBot AI:
     ```bash
     python scripts/helpdesk_client.py --base-url http://localhost:8080 ask-ai --question "What is the minimum attendance requirement?" --session-id "sess-001"
     ```
   - List tickets (requires JWT token passed via `--token` or `--token-file`):
     ```bash
     python scripts/helpdesk_client.py --base-url http://localhost:8080 --token "<JWT>" list-tickets --status OPEN --page 0 --size 10
     ```
   - Create a ticket (`USER` role):
     ```bash
     python scripts/helpdesk_client.py --base-url http://localhost:8080 --token "<JWT>" create-ticket --title "VPN access issue" --description "Cannot connect to campus VPN from lab" --priority HIGH --department-id 1
     ```
   - Update ticket status (`ADMIN` for all statuses; `USER` can only set `CLOSED` on own tickets):
     ```bash
     python scripts/helpdesk_client.py --base-url http://localhost:8080 --token "<JWT>" update-status --ticket-id 42 --status RESOLVED
     ```
   - Fetch Admin Analytics (`ADMIN` role):
     ```bash
     python scripts/helpdesk_client.py --base-url http://localhost:8080 --token "<JWT>" analytics
     ```

---

## Workflow 4: SLA Analytics, FAQ Curation & Ticket Escalation Rules

When analyzing helpdesk performance or curating knowledge base content:
- Enforce the QueryQuest ticket state flow: `OPEN` -> `IN_PROGRESS` (auto-transitioned on admin assignment) -> `RESOLVED` -> `CLOSED`.
- Respect role boundaries strictly:
  - `USER`: Creates tickets, views own tickets, closes own tickets, posts messages on own non-closed tickets, submits feedback, queries CampusBot.
  - `ADMIN`: Views all tickets, filters across departments/priorities, assigns tickets to `ADMIN` handlers, updates any status, manages departments/FAQs/announcements/users, views `/api/admin/analytics` and `/api/ai/logs`.
- Turn high-frequency low-confidence AI queries (`mostAskedQuestions` from `/api/admin/analytics`) into new FAQ entries (`POST /api/faqs`) to raise `aiResolutionPercentage`.

---

## Security & Operational Guardrails

- **Never hardcode secrets:** Do not embed passwords, JWT secrets, database credentials, or third-party API keys in prompts, tickets, or scripts.
- **Validate ticket payloads:** Enforce `title` (5–200 chars), `description` (>= 10 chars), valid `priority` (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), and valid `departmentId` before calling the backend.
- **Respect closed tickets:** Never attempt to post messages to a ticket with status `CLOSED` (rejected by backend `MessageService`).
- **Keep attachments safe:** Only reference files under approved paths and within the 10 MB upload limit.

---

## Package Contents

- `scripts/triage_ticket.py` — Standalone deterministic ticket triage, sentiment/intent scoring, and auto-escalation ticket builder (Python 3 stdlib only).
- `scripts/helpdesk_client.py` — Zero-dependency REST CLI for QueryQuest HelpDeskTicketingSystem endpoints.
- `references/triage-rubric.md` — Department mapping, priority matrix, confidence threshold (`0.60`), and JSON output schema.
- `references/api-reference.md` — Complete REST & STOMP WebSocket API reference matching the Spring Boot controllers.
- `references/agensi-tools-guide.md` — Guide to pairing this skill with Agensi's hosted tools (email verification, company enrichment, reviews).
- `assets/ticket-template.json` — Standard ticket creation and triage response templates.
- `assets/faq-seed-template.json` — Starter departments and campus FAQ dataset.
