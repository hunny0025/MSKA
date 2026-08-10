"""
Migrate existing JSON data to Supabase — One-time seed script
--------------------------------------------------------------
Run this once after creating the Supabase tables (schema.sql).
It reads all local JSON data files and inserts them into Supabase.

Usage:
    python migrate_to_supabase.py
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from supabase_client import get_client, is_configured

DATA_DIR = Path(__file__).parent


def load_json(filename: str) -> list | dict:
    path = DATA_DIR / filename
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def migrate_users():
    print("\n[MIGRATING] Users...")
    users = load_json("users.json")
    if not users:
        print("   [WARN] No users found, skipping.")
        return
    sb = get_client()
    for user in users:
        try:
            sb.table("users").upsert(user).execute()
            print(f"   [OK] {user['username']} ({user['role']})")
        except Exception as e:
            print(f"   [FAIL] {user['username']}: {e}")


def migrate_faqs():
    print("\n[MIGRATING] FAQs...")
    faqs = load_json("faqs.json")
    if not faqs:
        print("   [WARN] No FAQs found, skipping.")
        return
    sb = get_client()
    for faq in faqs:
        row = {**faq}
        # Ensure id exists
        if not row.get("id"):
            row["id"] = f"faq_{hash(row['question']) & 0xFFFFFFFF:08x}"
        try:
            sb.table("faqs").upsert(row).execute()
            print(f"   [OK] {row['question'][:60]}...")
        except Exception as e:
            print(f"   [FAIL] {row.get('question', '?')[:40]}: {e}")


def migrate_documents():
    print("\n[MIGRATING] Documents...")
    docs = load_json("documents.json")
    if not docs:
        print("   [WARN] No documents found, skipping.")
        return
    sb = get_client()
    for doc in docs:
        row = {**doc}
        # Serialize pages as JSON string for jsonb column
        if "pages" in row and isinstance(row["pages"], list):
            row["pages"] = json.dumps(row["pages"])
        try:
            sb.table("documents").upsert(row).execute()
            print(f"   [OK] {row['name'][:60]}")
        except Exception as e:
            print(f"   [FAIL] {row.get('name', '?')[:40]}: {e}")


def migrate_escalations():
    print("\n[MIGRATING] Escalations...")
    tickets = load_json("escalations.json")
    if not tickets:
        print("   [WARN] No escalation tickets found, skipping.")
        return
    sb = get_client()
    for ticket in tickets:
        try:
            sb.table("escalations").upsert(ticket).execute()
            print(f"   [OK] {ticket['id']}")
        except Exception as e:
            print(f"   [FAIL] {ticket.get('id', '?')}: {e}")


def migrate_audit_log():
    print("\n[MIGRATING] Audit log...")
    records = load_json("audit_log.json")
    if not records:
        print("   [WARN] No audit records found, skipping.")
        return
    sb = get_client()
    for record in records:
        try:
            sb.table("audit_log").upsert(record).execute()
        except Exception as e:
            print(f"   [FAIL] {record.get('id', '?')}: {e}")
    print(f"   [OK] {len(records)} audit records migrated")


def migrate_admin_settings():
    print("\n[MIGRATING] Admin settings...")
    path = DATA_DIR / "admin_settings.json"
    if not path.exists():
        print("   [WARN] No admin_settings.json found, skipping.")
        return
    with open(path, "r", encoding="utf-8") as f:
        settings = json.load(f)
    sb = get_client()
    try:
        sb.table("admin_settings").upsert({
            "id": 1,
            "settings": settings,
            "updated_at": datetime.now().isoformat(),
        }).execute()
        print("   [OK] Admin settings migrated (singleton row)")
    except Exception as e:
        print(f"   [FAIL] {e}")


def migrate_dashboard_activity():
    print("\n[MIGRATING] Dashboard activity...")
    activity = load_json("dashboard_activity.json")
    if not activity:
        print("   [WARN] No dashboard activity found, skipping.")
        return
    sb = get_client()
    for item in activity:
        row = {
            "query": item.get("query", ""),
            "document_grounded": item.get("document_grounded", False),
            "timestamp": item.get("timestamp", datetime.now().isoformat()),
        }
        try:
            sb.table("dashboard_activity").insert(row).execute()
        except Exception as e:
            print(f"   [FAIL] {e}")
    print(f"   [OK] {len(activity)} activity records migrated")


def migrate_knowledge_gaps():
    print("\n[MIGRATING] Knowledge gaps (from unanswered_queries.log)...")
    log_path = DATA_DIR / "unanswered_queries.log"
    if not log_path.exists():
        print("   [WARN] No unanswered_queries.log found, skipping.")
        return

    gaps = []
    with open(log_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(" - ", 1)
            if len(parts) < 2:
                continue
            timestamp, msg = parts[0].strip(), parts[1]

            if msg.startswith("Unanswered Query:"):
                m = re.search(
                    r"Unanswered Query: '(.*?)' \| Closest Match: '(.*?)' \| Confidence: ([\d\.]+)",
                    msg,
                )
                if m:
                    gaps.append({
                        "type": "unanswered",
                        "query": m.group(1),
                        "closest_match": m.group(2),
                        "confidence": float(m.group(3)),
                        "created_at": timestamp.replace(",", "."),
                    })
            elif msg.startswith("Negative Feedback"):
                m = re.search(
                    r"Negative Feedback \| Query: '(.*?)' \| Matched Q: '(.*?)' \| Answer: '(.*?)'",
                    msg,
                )
                if m:
                    gaps.append({
                        "type": "negative_feedback",
                        "query": m.group(1),
                        "matched_question": m.group(2),
                        "answer": m.group(3),
                        "created_at": timestamp.replace(",", "."),
                    })

    if not gaps:
        print("   [WARN] No parseable entries found in log.")
        return

    sb = get_client()
    for gap in gaps:
        try:
            sb.table("knowledge_gaps").insert(gap).execute()
        except Exception as e:
            print(f"   [FAIL] {e}")
    print(f"   [OK] {len(gaps)} knowledge gap entries migrated")


def main():
    print("=" * 60)
    print("  Mizenboshi - Supabase Data Migration")
    print("=" * 60)

    if not is_configured():
        print("\n[ERROR] SUPABASE_URL and SUPABASE_KEY not set in .env")
        print("   Please configure them and try again.")
        sys.exit(1)

    print(f"\n[INFO] Supabase URL: {get_client().supabase_url}")

    migrate_users()
    migrate_faqs()
    migrate_documents()
    migrate_escalations()
    migrate_audit_log()
    migrate_admin_settings()
    migrate_dashboard_activity()
    migrate_knowledge_gaps()

    print("\n" + "=" * 60)
    print("  [SUCCESS] Migration complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
