# Using Agensi Hosted Tools with QueryQuest Campus Helpdesk

Agensi provides 4,500+ hosted tools that run on Agensi's keys—buyers of this skill do **not** need their own third-party API accounts and simply approve per-call usage.

When uploading this skill on `agensi.io/sell` (or `agensi.io/dashboard/submit`), select the applicable tools from `agensi.io/tools` to unlock the enhanced workflows below.

---

## Recommended Agensi Tool Categories to Attach on Upload

### 1. Email Verification (Recommended)
- **Use case:** Validate student, staff, or external vendor email addresses before creating accounts, sending password reset links, or escalating high-priority tickets.
- **What to check:**
  - Deliverable vs. undeliverable mailbox status
  - Disposable / temporary email domain detection
  - Role-based inbox flags (`info@`, `support@`)

### 2. Company & Domain Enrichment (Recommended for B2B / Vendor / Placement Tickets)
- **Use case:** When a ticket or inquiry arrives from an external company (e.g., placement recruiter, campus software vendor, maintenance contractor), enrich the sender's domain automatically.
- **What to gather:**
  - Organization profile, tech stack, and public contact pages (`company_website_enricher`)
  - Team / department contacts (`company_team_finder`)
  - Email domain security health: SPF, DKIM, DMARC (`email_domain_security_checker`)

### 3. Email Finder & Lookup (Optional)
- **Use case:** Locate verified department or vendor escalation contacts when an inbound ticket lacks a point of contact.

### 4. Trustpilot & Google Reviews (Optional)
- **Use case:** Pull external reviews for an institution, campus service, or IT vendor to correlate public feedback with internal QueryQuest ratings (`/api/feedbacks/ratings`) and auto-generate proactive FAQ entries.

---

## Agent Execution Pattern

1. Run `python scripts/triage_ticket.py` first to classify the ticket locally at zero API cost.
2. Only invoke paid/per-call Agensi tools when the request involves:
   - Unverified or suspicious external email addresses,
   - Unknown external organizations/vendors requiring enrichment, or
   - Reputation/review audits requested by an administrator.
3. Combine the enriched context into the `description` field before creating a ticket (`POST /api/tickets`) or returning the final triage report.
