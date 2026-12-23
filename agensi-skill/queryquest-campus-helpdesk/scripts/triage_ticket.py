#!/usr/bin/env python3
"""
Standalone ticket triage and CampusBot pre-classification helper for QueryQuest.

Uses only Python standard library modules so it runs out-of-the-box in any AI agent
environment without external dependencies or API keys.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

DEPARTMENTS: dict[str, int] = {
    "IT Support": 1,
    "Maintenance": 2,
    "HR": 3,
    "Administration": 4,
    "Finance": 5,
    "Operations": 6,
}

INTENT_RULES: list[tuple[str, str, tuple[str, ...]]] = [
    (
        "IT_SUPPORT",
        "IT Support",
        (
            "wifi",
            "wi-fi",
            "vpn",
            "login",
            "password",
            "portal",
            "lms",
            "email",
            "software",
            "laptop",
            "projector",
            "network",
            "server",
            "error",
            "bug",
            "2fa",
            "account locked",
        ),
    ),
    (
        "FEES",
        "Finance",
        (
            "fee",
            "fees",
            "tuition",
            "payment",
            "refund",
            "receipt",
            "invoice",
            "installment",
            "upi",
            "transaction",
            "deducted",
            "dues",
        ),
    ),
    (
        "SCHOLARSHIP",
        "Finance",
        ("scholarship", "stipend", "financial aid", "waiver", "grant"),
    ),
    (
        "BUS_PASS",
        "Operations",
        ("bus", "transport", "shuttle", "bus pass", "route"),
    ),
    (
        "HOSTEL",
        "Maintenance",
        ("hostel", "dorm", "room", "warden", "mess", "water", "ac", "electricity", "plumbing"),
    ),
    (
        "FACILITIES",
        "Maintenance",
        ("repair", "broken", "leak", "classroom", "lab", "light", "fan", "cleaning", "elevator"),
    ),
    (
        "EXAM_SCHEDULE",
        "Administration",
        ("exam", "timetable", "hall ticket", "admit card", "revaluation", "grade", "marks", "gpa"),
    ),
    (
        "ATTENDANCE",
        "Administration",
        ("attendance", "condonation", "leave", "medical certificate", "absent"),
    ),
    (
        "PLACEMENT",
        "Administration",
        ("placement", "internship", "recruiter", "campus drive", "resume", "career"),
    ),
    (
        "HR",
        "HR",
        ("payroll", "salary", "onboarding", "faculty", "staff leave", "hr", "employment"),
    ),
]

URGENT_KEYWORDS = (
    "urgent",
    "immediately",
    "asap",
    "today",
    "blocked",
    "emergency",
    "outage",
    "hacked",
    "compromised",
    "deadline",
    "critical",
    "cannot login",
    "hall ticket",
)

FRUSTRATED_KEYWORDS = (
    "failed twice",
    "still not",
    "nobody",
    "no response",
    "frustrated",
    "broken",
    "again",
    "worst",
    "stuck",
    "waiting",
)

PERSONAL_RECORD_KEYWORDS = (
    "my ",
    "i paid",
    "deducted",
    "failed",
    "receipt",
    "account",
    "id ",
    "roll number",
    "blocked",
    "broken",
    "not working",
    "reset",
    "cannot",
    "can't",
)

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def load_seed_faqs() -> list[dict[str, str]]:
    assets_path = Path(__file__).resolve().parent.parent / "assets" / "faq-seed-template.json"
    if not assets_path.exists():
        return []
    try:
        data = json.loads(assets_path.read_text(encoding="utf-8"))
        faqs = data.get("faqs", [])
        return faqs if isinstance(faqs, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def match_faq(query: str, faqs: list[dict[str, str]]) -> tuple[dict[str, str] | None, float]:
    query_tokens = set(re.findall(r"[a-z0-9]{3,}", query.lower()))
    if not query_tokens or not faqs:
        return None, 0.0

    best_faq: dict[str, str] | None = None
    best_overlap = 0.0
    for faq in faqs:
        q_tokens = set(re.findall(r"[a-z0-9]{3,}", faq.get("question", "").lower()))
        if not q_tokens:
            continue
        overlap = len(query_tokens & q_tokens) / max(len(q_tokens), 1)
        if overlap > best_overlap:
            best_overlap = overlap
            best_faq = faq
    return best_faq, best_overlap


def classify_intent_and_department(text: str) -> tuple[str, str]:
    lowered = text.lower()
    for intent, department, keywords in INTENT_RULES:
        if any(kw in lowered for kw in keywords):
            return intent, department
    return "GENERAL", "Administration"


def detect_sentiment_and_priority(text: str) -> tuple[str, str]:
    lowered = text.lower()
    has_urgent = any(kw in lowered for kw in URGENT_KEYWORDS)
    has_frustrated = any(kw in lowered for kw in FRUSTRATED_KEYWORDS)

    if any(kw in lowered for kw in ("hacked", "compromised", "outage", "safety", "emergency")):
        return "URGENT", "CRITICAL"
    if has_urgent:
        return "URGENT", "HIGH"
    if has_frustrated:
        return "FRUSTRATED", "HIGH"
    if any(kw in lowered for kw in ("thank", "thanks", "appreciate", "great")):
        return "POSITIVE", "LOW"
    return "NEUTRAL", "MEDIUM"


def inspect_email(email: str | None) -> dict[str, Any]:
    if not email:
        return {"provided": False, "validSyntax": False, "recommendAgensiVerification": False}
    valid = bool(EMAIL_REGEX.match(email.strip()))
    domain = email.strip().split("@")[-1].lower() if "@" in email else ""
    is_edu = domain.endswith(".edu") or ".edu." in domain or domain.endswith(".ac.in")
    return {
        "provided": True,
        "email": email.strip(),
        "domain": domain,
        "validSyntax": valid,
        "isAcademicDomain": is_edu,
        "recommendAgensiVerification": (not valid) or (not is_edu),
        "recommendCompanyEnrichment": bool(domain and not is_edu),
    }


def build_ticket_draft(
    query: str,
    department: str,
    priority: str,
    intent: str,
    sentiment: str,
    requester_email: str | None,
) -> dict[str, Any]:
    clean_query = " ".join(query.strip().split())
    title_core = clean_query[:140] + ("..." if len(clean_query) > 140 else "")
    title = f"Auto-created ticket: {title_core}"
    if len(title) > 200:
        title = title[:197] + "..."
    if len(title) < 5:
        title = "Support ticket inquiry"

    desc_lines = [
        "Auto-escalated support ticket from QueryQuest triage.",
        "",
        f"Requester Query: {clean_query}",
        f"Detected Intent: {intent}",
        f"Detected Sentiment: {sentiment}",
    ]
    if requester_email:
        desc_lines.append(f"Requester Email: {requester_email}")

    description = "\n".join(desc_lines)
    if len(description) < 10:
        description = f"Support inquiry details: {clean_query}"

    return {
        "title": title,
        "description": description,
        "priority": priority,
        "departmentId": DEPARTMENTS.get(department, 4),
        "departmentName": department,
    }


def triage(query: str, email: str | None = None, force_ticket: bool = False) -> dict[str, Any]:
    faqs = load_seed_faqs()
    intent, department = classify_intent_and_department(query)
    sentiment, priority = detect_sentiment_and_priority(query)
    best_faq, faq_overlap = match_faq(query, faqs)

    requires_personal_action = any(kw in query.lower() for kw in PERSONAL_RECORD_KEYWORDS)

    if best_faq and faq_overlap >= 0.45 and not requires_personal_action and not force_ticket:
        confidence = round(min(0.95, 0.65 + faq_overlap * 0.3), 2)
        answer = best_faq["answer"]
        ticket_needed = False
    elif requires_personal_action or sentiment in ("URGENT", "FRUSTRATED") or force_ticket:
        confidence = 0.45
        answer = (
            "I cannot resolve account-specific or urgent operational issues from general policy alone. "
            f"A support ticket draft has been prepared for the **{department}** department."
        )
        ticket_needed = True
    else:
        confidence = 0.72
        answer = (
            f"Your request falls under **{department}** (`{intent}`). "
            "If you need account-specific verification or manual follow-up, escalate this as a support ticket."
        )
        ticket_needed = False

    matched_q = best_faq.get("question") if best_faq else None
    matched_cat = best_faq.get("category") if best_faq else None
    other_faqs = [f for f in faqs if f.get("question") and f.get("question") != matched_q]
    other_faqs.sort(key=lambda f: 0 if matched_cat and f.get("category") == matched_cat else 1)
    related_faqs = [f["question"] for f in other_faqs][:3]
    email_check = inspect_email(email)

    ticket_draft = (
        build_ticket_draft(query, department, priority, intent, sentiment, email)
        if ticket_needed
        else None
    )

    return {
        "answer": answer,
        "confidenceScore": confidence,
        "intent": intent,
        "sentiment": sentiment,
        "suggestedDepartment": department,
        "suggestedDepartmentId": DEPARTMENTS.get(department, 4),
        "suggestedPriority": priority,
        "suggestedFAQs": related_faqs,
        "ticketEscalationRequired": ticket_needed,
        "ticketDraft": ticket_draft,
        "requesterChecks": email_check,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="QueryQuest standalone ticket triage & auto-escalation helper."
    )
    parser.add_argument("--query", help="Support question or ticket description")
    parser.add_argument("--email", help="Optional requester email address")
    parser.add_argument(
        "--force-ticket",
        action="store_true",
        help="Always generate a ticketDraft payload regardless of confidence score",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read JSON object with keys {query/question, email, forceTicket} from stdin",
    )
    args = parser.parse_args()

    query = args.query
    email = args.email
    force_ticket = args.force_ticket

    if args.stdin:
        raw = sys.stdin.read().strip()
        if not raw:
            print(json.dumps({"error": "Empty stdin input"}), file=sys.stderr)
            return 1
        payload = json.loads(raw)
        query = payload.get("query") or payload.get("question") or payload.get("description")
        email = email or payload.get("email")
        force_ticket = force_ticket or bool(payload.get("forceTicket", False))

    if not query or not query.strip():
        parser.error("Provide --query or pass JSON with 'query'/'question' via --stdin")

    result = triage(query=query, email=email, force_ticket=force_ticket)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
