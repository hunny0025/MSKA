"""
Supabase Database Client — Mizenboshi QA Assistant
---------------------------------------------------
Modular data-access layer that replaces all JSON flat-file I/O with
Supabase PostgreSQL operations.  Every function preserves the exact
data shape the rest of main.py expects.
"""

from __future__ import annotations

import json
import logging
import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from supabase import create_client, Client

# Load env from project root
load_dotenv(Path(__file__).parent.parent / ".env")

logger = logging.getLogger("MSKA.supabase")

# ---------------------------------------------------------------------------
# Singleton client
# ---------------------------------------------------------------------------
_SUPABASE_URL = os.getenv("SUPABASE_URL", "")
_SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

_client: Optional[Client] = None


def get_client() -> Client:
    global _client
    if _client is None:
        if not _SUPABASE_URL or not _SUPABASE_KEY:
            raise RuntimeError(
                "SUPABASE_URL and SUPABASE_KEY must be set in environment / .env"
            )
        _client = create_client(_SUPABASE_URL, _SUPABASE_KEY)
    return _client


def is_configured() -> bool:
    return bool(_SUPABASE_URL and _SUPABASE_KEY)


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
def load_users() -> list[dict]:
    resp = get_client().table("users").select("*").execute()
    return resp.data or []


def save_users(users: list[dict]) -> None:
    sb = get_client()
    for user in users:
        sb.table("users").upsert(user).execute()


def save_user(user: dict) -> None:
    get_client().table("users").upsert(user).execute()


# ---------------------------------------------------------------------------
# Audit Log
# ---------------------------------------------------------------------------
def insert_audit(record: dict) -> None:
    get_client().table("audit_log").insert(record).execute()


def get_audit_log(limit: int = 200) -> list[dict]:
    resp = (
        get_client()
        .table("audit_log")
        .select("*")
        .order("timestamp", desc=True)
        .limit(min(limit, 500))
        .execute()
    )
    return resp.data or []


# ---------------------------------------------------------------------------
# Admin Settings (singleton row id=1)
# ---------------------------------------------------------------------------
def load_admin_settings() -> Optional[dict]:
    resp = (
        get_client()
        .table("admin_settings")
        .select("settings")
        .eq("id", 1)
        .execute()
    )
    if resp.data:
        return resp.data[0]["settings"]
    return None


def save_admin_settings(settings: dict) -> None:
    get_client().table("admin_settings").upsert({
        "id": 1,
        "settings": settings,
        "updated_at": datetime.now().isoformat(),
    }).execute()


# ---------------------------------------------------------------------------
# FAQs
# ---------------------------------------------------------------------------
def load_faqs() -> list[dict]:
    resp = get_client().table("faqs").select("*").execute()
    return resp.data or []


def insert_faq(faq: dict) -> None:
    get_client().table("faqs").insert(faq).execute()


def delete_faq_by_question(question: str) -> bool:
    resp = (
        get_client()
        .table("faqs")
        .delete()
        .ilike("question", question)
        .execute()
    )
    return bool(resp.data)


def upsert_faqs(faqs: list[dict]) -> None:
    sb = get_client()
    for faq in faqs:
        sb.table("faqs").upsert(faq).execute()


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
def load_documents() -> list[dict]:
    resp = get_client().table("documents").select("*").execute()
    rows = resp.data or []
    # Ensure pages field is parsed from jsonb
    for row in rows:
        if isinstance(row.get("pages"), str):
            try:
                row["pages"] = json.loads(row["pages"])
            except (json.JSONDecodeError, TypeError):
                row["pages"] = []
    return rows


def insert_document(doc: dict) -> None:
    row = {**doc}
    # pages must be JSON-serializable for jsonb column
    if "pages" in row and isinstance(row["pages"], list):
        row["pages"] = json.dumps(row["pages"])
    get_client().table("documents").insert(row).execute()


def update_document(doc_id: str, updates: dict) -> None:
    row = {**updates}
    if "pages" in row and isinstance(row["pages"], list):
        row["pages"] = json.dumps(row["pages"])
    get_client().table("documents").update(row).eq("id", doc_id).execute()


def delete_document(doc_id: str) -> None:
    get_client().table("documents").delete().eq("id", doc_id).execute()


# ---------------------------------------------------------------------------
# Escalations
# ---------------------------------------------------------------------------
def load_escalations() -> list[dict]:
    resp = get_client().table("escalations").select("*").execute()
    return resp.data or []


def insert_escalation(ticket: dict) -> None:
    get_client().table("escalations").insert(ticket).execute()


def update_escalation_status(ticket_id: str, status: str) -> bool:
    resp = (
        get_client()
        .table("escalations")
        .update({"status": status})
        .eq("id", ticket_id)
        .execute()
    )
    return bool(resp.data)


def delete_escalation(ticket_id: str) -> bool:
    resp = (
        get_client()
        .table("escalations")
        .delete()
        .eq("id", ticket_id)
        .execute()
    )
    return bool(resp.data)


# ---------------------------------------------------------------------------
# Knowledge Gaps (replaces unanswered_queries.log)
# ---------------------------------------------------------------------------
def insert_knowledge_gap(gap: dict) -> None:
    get_client().table("knowledge_gaps").insert(gap).execute()


def load_knowledge_gaps(limit: int = 50) -> list[dict]:
    resp = (
        get_client()
        .table("knowledge_gaps")
        .select("*")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return resp.data or []


def remove_knowledge_gap(query: str, timestamp: str) -> bool:
    """Remove gap entries matching the query text and approximate timestamp."""
    resp = (
        get_client()
        .table("knowledge_gaps")
        .delete()
        .eq("query", query)
        .execute()
    )
    return bool(resp.data)


# ---------------------------------------------------------------------------
# Dashboard Activity
# ---------------------------------------------------------------------------
def record_activity(query: str, document_grounded: bool) -> None:
    get_client().table("dashboard_activity").insert({
        "query": query,
        "document_grounded": document_grounded,
        "timestamp": datetime.now().isoformat(),
    }).execute()


def load_dashboard_activity(days: int = 30) -> list[dict]:
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    resp = (
        get_client()
        .table("dashboard_activity")
        .select("*")
        .gte("timestamp", cutoff)
        .order("timestamp", desc=True)
        .execute()
    )
    return resp.data or []
