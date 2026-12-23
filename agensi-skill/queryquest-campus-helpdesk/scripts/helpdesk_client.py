#!/usr/bin/env python3
"""
Zero-dependency REST CLI client for QueryQuest HelpDeskTicketingSystem.

Uses only Python standard library modules (urllib, json, argparse).
Does not store credentials or read unrelated environment variables.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


def read_token(args: argparse.Namespace) -> str | None:
    if getattr(args, "token", None):
        return args.token.strip()
    token_file = getattr(args, "token_file", None)
    if token_file:
        return Path(token_file).read_text(encoding="utf-8").strip()
    return None


def request_json(
    base_url: str,
    method: str,
    path: str,
    token: str | None = None,
    payload: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
    extra_headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    url = base_url.rstrip("/") + path
    if params:
        clean_params = {k: v for k, v in params.items() if v is not None}
        if clean_params:
            url += "?" + urllib.parse.urlencode(clean_params)

    headers = {"Accept": "application/json"}
    data: bytes | None = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if extra_headers:
        headers.update(extra_headers)

    req = urllib.request.Request(url=url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else {"status": resp.status}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(err_body)
        except json.JSONDecodeError:
            parsed = {"raw": err_body}
        return {"error": True, "status": exc.code, "details": parsed}
    except urllib.error.URLError as exc:
        return {"error": True, "message": str(exc.reason)}


def validate_ticket_args(title: str, description: str, priority: str) -> None:
    if not (5 <= len(title) <= 200):
        raise ValueError("Title must be between 5 and 200 characters.")
    if len(description) < 10:
        raise ValueError("Description must be at least 10 characters.")
    if priority not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
        raise ValueError("Priority must be one of LOW, MEDIUM, HIGH, CRITICAL.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CLI client for QueryQuest HelpDeskTicketingSystem API."
    )
    parser.add_argument(
        "--base-url",
        default="http://localhost:8080",
        help="Backend base URL (default: http://localhost:8080)",
    )
    parser.add_argument("--token", help="JWT Bearer token for authenticated endpoints")
    parser.add_argument("--token-file", help="Path to a file containing the JWT Bearer token")

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("health", help="Check CampusBot AI health (/api/ai/health)")
    sub.add_parser("list-departments", help="List departments (/api/departments)")

    login_p = sub.add_parser("login", help="Authenticate and retrieve JWT (/api/auth/login)")
    login_p.add_argument("--email", required=True)
    login_p.add_argument("--password", required=True)

    ai_p = sub.add_parser("ask-ai", help="Query CampusBot AI (/api/ai/ask)")
    ai_p.add_argument("--question", required=True)
    ai_p.add_argument("--context", default=None)
    ai_p.add_argument("--session-id", default=None)

    list_t = sub.add_parser("list-tickets", help="Search/list tickets (/api/tickets)")
    list_t.add_argument("--keyword", default=None)
    list_t.add_argument("--status", choices=["OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED"], default=None)
    list_t.add_argument("--priority", choices=["LOW", "MEDIUM", "HIGH", "CRITICAL"], default=None)
    list_t.add_argument("--department-id", type=int, default=None)
    list_t.add_argument("--page", type=int, default=0)
    list_t.add_argument("--size", type=int, default=10)

    create_t = sub.add_parser("create-ticket", help="Create a support ticket (USER role)")
    create_t.add_argument("--title", required=True)
    create_t.add_argument("--description", required=True)
    create_t.add_argument("--priority", choices=["LOW", "MEDIUM", "HIGH", "CRITICAL"], default="MEDIUM")
    create_t.add_argument("--department-id", type=int, required=True)

    status_t = sub.add_parser("update-status", help="Update ticket status")
    status_t.add_argument("--ticket-id", type=int, required=True)
    status_t.add_argument("--status", choices=["OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED"], required=True)

    assign_t = sub.add_parser("assign-ticket", help="Assign ticket to ADMIN staff (ADMIN role)")
    assign_t.add_argument("--ticket-id", type=int, required=True)
    assign_t.add_argument("--assigned-to-id", type=int, required=True)

    faqs_p = sub.add_parser("list-faqs", help="List or search FAQs (/api/faqs)")
    faqs_p.add_argument("--search", default=None)
    faqs_p.add_argument("--category", default=None)

    sub.add_parser("analytics", help="Fetch admin analytics (/api/admin/analytics)")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    token = read_token(args)

    if args.command == "health":
        res = request_json(args.base_url, "GET", "/api/ai/health")
    elif args.command == "list-departments":
        res = request_json(args.base_url, "GET", "/api/departments")
    elif args.command == "login":
        res = request_json(
            args.base_url,
            "POST",
            "/api/auth/login",
            payload={"email": args.email, "password": args.password},
        )
    elif args.command == "ask-ai":
        headers = {"X-Session-ID": args.session_id} if args.session_id else None
        payload: dict[str, Any] = {"question": args.question}
        if args.context:
            payload["context"] = args.context
        res = request_json(
            args.base_url,
            "POST",
            "/api/ai/ask",
            token=token,
            payload=payload,
            extra_headers=headers,
        )
    elif args.command == "list-tickets":
        res = request_json(
            args.base_url,
            "GET",
            "/api/tickets",
            token=token,
            params={
                "keyword": args.keyword,
                "status": args.status,
                "priority": args.priority,
                "departmentId": args.department_id,
                "page": args.page,
                "size": args.size,
            },
        )
    elif args.command == "create-ticket":
        validate_ticket_args(args.title, args.description, args.priority)
        res = request_json(
            args.base_url,
            "POST",
            "/api/tickets",
            token=token,
            payload={
                "title": args.title,
                "description": args.description,
                "priority": args.priority,
                "departmentId": args.department_id,
            },
        )
    elif args.command == "update-status":
        res = request_json(
            args.base_url,
            "PATCH",
            f"/api/tickets/{args.ticket_id}/status",
            token=token,
            payload={"status": args.status},
        )
    elif args.command == "assign-ticket":
        res = request_json(
            args.base_url,
            "PATCH",
            f"/api/tickets/{args.ticket_id}/assign",
            token=token,
            payload={"assignedToId": args.assigned_to_id},
        )
    elif args.command == "list-faqs":
        res = request_json(
            args.base_url,
            "GET",
            "/api/faqs",
            params={"search": args.search, "category": args.category},
        )
    elif args.command == "analytics":
        res = request_json(args.base_url, "GET", "/api/admin/analytics", token=token)
    else:
        parser.error(f"Unsupported command: {args.command}")
        return 1

    print(json.dumps(res, indent=2))
    return 1 if res.get("error") else 0


if __name__ == "__main__":
    raise SystemExit(main())
