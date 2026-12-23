# QueryQuest Helpdesk Triage Rubric & AI Contract

This rubric defines the exact classification taxonomy, structured output schema, and escalation rules derived from `GroqAIService.java`, `Ticket.java`, and `database.sql`.

---

## 1. Departments (`suggestedDepartment`)

Use the exact canonical department names seeded in QueryQuest:

| Default ID | Department Name | Typical Scope |
|---|---|---|
| 1 | `IT Support` | Wi-Fi, VPN, student portal login, email accounts, LMS, lab software, hardware |
| 2 | `Maintenance` | Hostel rooms, electrical/plumbing, AC, classroom projectors, campus facilities |
| 3 | `HR` | Staff onboarding, leave, payroll inquiries, faculty/staff records |
| 4 | `Administration` | Admissions, ID cards, bonafide certificates, exam timetables, attendance condonation, transcripts |
| 5 | `Finance` | Semester fee payments, receipts, refunds, scholarships, fee installments |
| 6 | `Operations` | Bus pass, campus transport, library access, security, cafeteria, event logistics |

---

## 2. Priority Matrix (`suggestedPriority`)

| Priority | When to Assign | Target Response SLA |
|---|---|---|
| `CRITICAL` | Campus-wide outage, account compromise/security breach, blocked exam entry today, urgent safety/facility hazard | Immediate (< 30 min) |
| `HIGH` | Payment deducted without receipt, deadline within 24–48h, broken portal blocking submission, urgent IT/hostel failure | < 4 hours |
| `MEDIUM` | Standard administrative requests, bus pass/ID replacement, course registration help, non-blocking software issue | < 24 hours |
| `LOW` | General policy questions, syllabus/schedule inquiries, feature suggestions, informational requests | < 48 hours |

---

## 3. Ticket Lifecycle (`Ticket.Status`)

```
OPEN ──(admin assigns to ADMIN)──▶ IN_PROGRESS ──▶ RESOLVED ──▶ CLOSED
  │                                                   ▲
  └──────────(user closes own ticket)─────────────────┴──────────┘
```

- `USER` role can create tickets (`OPEN`) and transition **their own** ticket to `CLOSED`.
- `ADMIN` role can transition tickets to any valid status (`OPEN`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`) and assign tickets to another `ADMIN` user.
- Messages **cannot** be posted to a `CLOSED` ticket.

---

## 4. Intent & Sentiment Taxonomy

### Intents
`ATTENDANCE`, `FEES`, `EXAM_SCHEDULE`, `HOSTEL`, `BUS_PASS`, `IT_SUPPORT`, `PLACEMENT`, `SCHOLARSHIP`, `FACILITIES`, `HR`, `GENERAL`

### Sentiments
- `POSITIVE`: appreciative, polite, satisfied
- `NEUTRAL`: informational or matter-of-fact inquiry
- `FRUSTRATED`: repeated failure, delay, dissatisfaction
- `URGENT`: time-sensitive deadline, exam/payment block, safety/security concern

---

## 5. Structured CampusBot Output Schema

Every AI triage evaluation should conform to this JSON structure:

```json
{
  "answer": "Markdown-formatted helpful response",
  "confidenceScore": 0.85,
  "intent": "ATTENDANCE",
  "sentiment": "NEUTRAL",
  "suggestedFAQs": [
    "Where can I find the exam timetable?",
    "How do I submit medical condonation documents?"
  ],
  "suggestedDepartment": "Administration",
  "suggestedPriority": "MEDIUM",
  "ticketCreated": false,
  "ticketDraft": null
}
```

### Auto-Escalation Rule (`confidenceScore < 0.60`)
Whenever `confidenceScore < 0.60` (e.g., requires personal student records, fee ledger lookup, manual approval, or physical repair):
1. State clearly in `answer` that the issue requires staff review and a support ticket should be opened.
2. Generate `ticketDraft` with:
   - `title`: concise summary (5–200 chars; prefix `"Auto-created ticket: "` if auto-escalated)
   - `description`: structured summary containing the requester's query, detected intent/sentiment, and diagnostic context (>= 10 chars)
   - `departmentId` & `suggestedDepartment`
   - `priority`: `LOW` | `MEDIUM` | `HIGH` | `CRITICAL`
