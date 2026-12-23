# Agensi.io Submission Guide for QueryQuest Campus Helpdesk

This guide covers every requirement from Joeri Brons (`joeri@agensi.io`) and Agensi's creator checklist so you can publish your free skill immediately and scale it later.

---

## 1. What Was Built & Verified

- **Skill Directory:** `agensi-skill/queryquest-campus-helpdesk/`
- **Upload-Ready ZIP:** `agensi-skill/queryquest-campus-helpdesk.zip`
  - `SKILL.md` is at the **root** of the ZIP with valid YAML frontmatter (`name: queryquest-campus-helpdesk`, `description`, `license`, `compatibility`, `metadata`).
  - Includes `scripts/` (`triage_ticket.py`, `helpdesk_client.py`), `references/` (`api-reference.md`, `triage-rubric.md`, `agensi-tools-guide.md`), and `assets/` (`ticket-template.json`, `faq-seed-template.json`).
  - Pure Python 3 standard library scripts (no `node_modules`, no `.venv`, no binaries, no hardcoded secrets).
  - Package size is well under the **50 MB** and **1,000-file** limits.

To re-validate and rebuild the ZIP anytime after editing files:

```powershell
python agensi-skill/build_package.py
```

---

## 2. Step-by-Step Upload Checklist on Agensi.io

1. **Create Account & Enable Creator Mode**
   - Sign in on `https://www.agensi.io/sell` (or `https://www.agensi.io/dashboard`) and toggle on **Creator Mode**.
   - Since you are starting with a **free listing**, **no payout setup (Stripe or Zoneless)** is required yet.

2. **Upload the ZIP File**
   - Go to `https://www.agensi.io/dashboard/submit` (or via `/sell`).
   - Upload `agensi-skill/queryquest-campus-helpdesk.zip`.
   - Confirm pricing is set to **Free ($0)**.

3. **Select Agensi Tools on Upload (`https://www.agensi.io/tools`)**
   Joeri noted: *"You select the tools that apply when you upload: Agensi.io/tools."*
   Attach these tool categories so buyers can run end-to-end workflows without their own API keys:
   - **Email Verification** (validate student/vendor emails before account creation or escalation)
   - **Company / Website Enrichment** (enrich external partner, placement, or vendor domains & SPF/DKIM/DMARC checks)
   - **Email Finder / Lookup** *(optional)* (locate department or vendor escalation contacts)
   - **Trustpilot / Google Reviews** *(optional)* (audit external support reviews alongside internal ratings)

4. **Automated 8-Point Security Review**
   - Submitting triggers Agensi's automated security scan (structure, file types, secret scan, dangerous commands, prompt injection, env harvesting).
   - Once passed, your listing receives the **"Security scanned"** badge and goes live.

---

## 3. Listing Copy You Can Paste on Agensi.io

- **Title:** QueryQuest Campus Helpdesk & Ticket Triage Assistant
- **Tagline:** Turn any AI agent into a CampusBot helpdesk operator: triage support tickets, draft structured answers, auto-escalate low-confidence queries, verify/enrich requesters, and integrate with QueryQuest REST/WebSocket APIs.
- **Price:** Free (explore marketplace traction first; switch to paid anytime—minimum paid listing starts at $1, 70% creator share / 30% Agensi fee with Stripe or Zoneless USDC on Solana payouts after 14 days / $3.50 minimum).

---

## 4. Ideas to Expand Later (Paid v2 Roadmap)

- Add a **paid tier** or **skill pack** with:
  - Automated weekly SLA & sentiment report generator from `/api/admin/analytics` and `/api/ai/logs`.
  - Bulk CSV/JSON ticket migration & FAQ knowledge-base auto-builder from historical resolved tickets.
  - Multi-channel escalation templates (email + Slack/Teams + WebSocket STOMP listener script).
