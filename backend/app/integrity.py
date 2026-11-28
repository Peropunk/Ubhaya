"""Tie the mutable result tables back to the hash-chained audit log.

The audit chain proves its own entries were not edited, but findings and
reviews live in ordinary tables. Without this check, editing a verdict in
the database changes every export while the chain still reports "intact".

- Each analysis run records a SHA-256 of all findings (with their claims) in
  its `analysis_run` audit entry. The check recomputes it.
- Each review's full row is already in its `review_recorded` entry. The check
  compares the table row with it, and exports take reviews from the chain.
"""
from __future__ import annotations

import sqlite3

from .db import fetch_one
from .intake import audit

FINDINGS_SQL = """
SELECT c.id, c.statement_id, c.quote, c.char_start, c.char_end, c.t_min, c.t_max,
       f.id, f.verdict, f.strength, f.rule_ids, f.event_ids, f.certainty
FROM findings f JOIN claims c ON c.id = f.claim_id JOIN statements s ON s.id = c.statement_id
WHERE s.case_id = ? ORDER BY c.id
"""


def findings_digest(conn: sqlite3.Connection, case_id: str) -> str:
    rows = [list(r) for r in conn.execute(FINDINGS_SQL, (case_id,)).fetchall()]
    return audit.sha256_hex(audit.canonical_json(rows))


def chained_reviews(conn: sqlite3.Connection, case_id: str) -> list[dict]:
    """Reviews as recorded in the audit chain (the authoritative copy)."""
    return [e["payload"] for e in audit.entries(conn, case_id) if e["action"] == "review_recorded"]


def check(conn: sqlite3.Connection, case_id: str) -> dict:
    runs = [e for e in audit.entries(conn, case_id) if e["action"] == "analysis_run"]
    current = findings_digest(conn, case_id)
    recorded = runs[-1]["payload"].get("findings_sha256") if runs else None
    if not runs:
        status = "not_analyzed"
    elif recorded is None:
        status = "unrecorded"  # analysed by a build that predates this check
    else:
        status = "ok" if recorded == current else "changed"

    mismatched = []
    reviews = chained_reviews(conn, case_id)
    for recorded_review in reviews:
        row = fetch_one(conn, "SELECT * FROM reviews WHERE id = ?", (recorded_review["id"],))
        if row != recorded_review:
            mismatched.append(recorded_review["id"])

    problems = []
    if status == "changed":
        problems.append("Findings differ from the digest recorded by the last analysis run.")
    if status == "unrecorded":
        problems.append("The last analysis run has no findings digest. Re-run analysis.")
    if mismatched:
        problems.append("Review rows differ from the audit chain: " + ", ".join(mismatched) + ".")
    return {"ok": not problems, "findings": status, "findings_sha256": current, "recorded_sha256": recorded,
            "reviews_checked": len(reviews), "reviews_mismatched": mismatched, "problems": problems}
