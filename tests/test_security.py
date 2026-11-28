"""Regression tests for the security review: each test replays a confirmed attack."""
import hashlib
import io
import json

import pytest

from app.db import connect
from app.intake.store import UploadTooLarge, put_stream

EVIL = {"Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site"}
SAME = {"Origin": "http://127.0.0.1:8000", "Sec-Fetch-Site": "same-origin"}
UPLOAD = dict(files={"file": ("planted.txt", b"fake evidence", "text/plain")}, data={"type": "statement", "source": "x"})


@pytest.fixture
def cid(demo_case):
    return demo_case["case"]["id"]


# --- cross-site request forgery: simple requests need no CORS preflight -------------
def test_cross_site_upload_is_blocked(client, cid):
    assert client.post(f"/cases/{cid}/artifacts", headers=EVIL, **UPLOAD).status_code == 403
    with connect() as conn:
        assert conn.execute("SELECT COUNT(*) FROM artifacts WHERE filename='planted.txt'").fetchone()[0] == 0


@pytest.mark.parametrize("headers", [{"Origin": "https://evil.example"}, {"Sec-Fetch-Site": "cross-site"},
                                     {"Sec-Fetch-Site": "same-site"}, {"Origin": "null"},
                                     {"Origin": "http://127.0.0.1:9999"}])
def test_cross_site_query_only_writes_are_blocked(client, cid, headers):
    r = client.post("/artifacts/A007/manual-time", headers=headers,
                    params={"timestamp": "2025-12-03T23:59:00", "reviewer": "attacker"})
    assert r.status_code == 403
    assert client.post(f"/cases/{cid}/analyze", headers=headers).status_code == 403


def test_same_origin_and_non_browser_writes_still_work(client, cid):
    assert client.post(f"/cases/{cid}/artifacts", headers=SAME, **UPLOAD).status_code == 201
    assert client.post(f"/cases/{cid}/artifacts", **UPLOAD).status_code == 201  # CLI / scripts send no Origin


def test_cross_site_reads_are_not_blocked_by_the_write_guard(client, cid):
    # A cross-site page cannot read the response (no CORS headers); GETs stay usable for links.
    assert client.get(f"/cases/{cid}", headers=EVIL).status_code == 200


# --- DNS rebinding: only local host names are served ---------------------------------
@pytest.mark.parametrize("host,status", [("attacker.example", 400), ("attacker.example:8000", 400),
                                         ("127.0.0.1:8000", 200), ("localhost:8000", 200), ("[::1]:8000", 200)])
def test_host_allowlist(client, host, status):
    assert client.get("/health", headers={"Host": host}).status_code == status


def test_extra_hosts_can_be_allowed(client, monkeypatch):
    monkeypatch.setenv("UBHAYA_ALLOWED_HOSTS", "ubhaya.test")
    assert client.get("/health", headers={"Host": "ubhaya.test:8000"}).status_code == 200


# --- response headers -------------------------------------------------------------------
def test_ui_cannot_be_framed_and_has_strict_csp(client):
    r = client.get("/ui/")
    assert r.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]
    assert "script-src 'self'" in r.headers["content-security-policy"]


def test_evidence_content_is_sandboxed(client, cid):
    aid = client.post(f"/cases/{cid}/artifacts", files={"file": ("x.html", b"<script>alert(1)</script>")},
                      data={"type": "statement", "source": "x"}).json()["id"]
    r = client.get(f"/artifacts/{aid}/content")
    assert r.headers["content-type"] == "application/octet-stream"
    assert r.headers["x-content-type-options"] == "nosniff"
    assert "sandbox" in r.headers["content-security-policy"]


# --- upload size ---------------------------------------------------------------------------
def test_declared_oversize_upload_rejected_before_spooling(client, cid, monkeypatch):
    monkeypatch.setenv("UBHAYA_MAX_UPLOAD_MB", "0.001")  # about 1 KB
    big = dict(files={"file": ("big.bin", b"x" * 5000)}, data={"type": "statement", "source": "x"})
    assert client.post(f"/cases/{cid}/artifacts", **big).status_code == 413


def test_store_stops_at_limit_and_keeps_nothing(data_dir):
    with pytest.raises(UploadTooLarge):
        put_stream(io.BytesIO(b"x" * 5000), max_bytes=1000)
    store = data_dir / "store"
    assert not [p for p in store.rglob("*") if p.is_file()]


# --- one bad upload must not block analysis of the case --------------------------------
def test_malformed_upload_is_reported_not_fatal(client, cid):
    bad = client.post(f"/cases/{cid}/artifacts", files={"file": ("bad.csv", b"time,badge_id\n1,2\n")},
                      data={"type": "door_log", "source": "x"}).json()
    r = client.post(f"/cases/{cid}/analyze")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["findings"] == 18
    assert [e["artifact_id"] for e in body["parse_errors"]] == [bad["id"]]
    actions = [e["action"] for e in client.get(f"/cases/{cid}/audit").json()]
    assert "events_parse_failed" in actions


# --- results tables are bound to the audit chain -----------------------------------------
def test_edited_verdict_is_detected(client, cid):
    client.post(f"/cases/{cid}/analyze")
    assert client.get(f"/cases/{cid}/integrity").json()["ok"] is True
    with connect() as conn:
        conn.execute("UPDATE findings SET verdict='supported', rule_ids='[]' WHERE verdict='contradicted'")
    check = client.get(f"/cases/{cid}/integrity").json()
    assert check["ok"] is False and check["findings"] == "changed"
    assert check["audit"]["ok"] is True  # the chain alone would not have caught this
    assert client.get(f"/cases/{cid}/report.json").json()["integrity"]["ok"] is False
    client.post(f"/cases/{cid}/analyze")  # re-analysis restores and re-records the digest
    assert client.get(f"/cases/{cid}/integrity").json()["ok"] is True


def test_edited_review_is_detected_and_report_keeps_chain_copy(client, cid):
    client.post(f"/cases/{cid}/analyze")
    finding = client.get(f"/cases/{cid}/claims").json()[0]["finding"]["id"]
    rid = client.post("/reviews", json={"target_id": finding, "reviewer": "Insp. A", "decision": "accept",
                                        "reason": "matches log"}).json()["id"]
    with connect() as conn:
        conn.execute("UPDATE reviews SET reason='edited later' WHERE id=?", (rid,))
    report = client.get(f"/cases/{cid}/report.json").json()
    assert report["integrity"]["reviews_mismatched"] == [rid]
    assert [r["reason"] for r in report["reviews"]] == ["matches log"]


def test_report_carries_chain_head(client, cid):
    report = client.get(f"/cases/{cid}/report.json").json()
    entries = client.get(f"/cases/{cid}/audit").json()
    assert report["audit"]["head_hash"] == entries[-1]["entry_hash"]


# --- cached annotations cannot inject SQL column names -------------------------------------
def test_cached_claims_keep_only_validated_fields(monkeypatch, tmp_path, cid):
    import app.extract as extract

    with connect() as conn:
        statement = conn.execute("SELECT id, text FROM statements WHERE case_id=? ORDER BY id LIMIT 1", (cid,)).fetchone()
    quote = statement["text"][0:9]
    (tmp_path / "cache").mkdir()
    digest = hashlib.sha256(statement["text"].encode()).hexdigest()
    (tmp_path / "cache" / f"{digest}.json").write_text(json.dumps([
        {"quote": quote, "type": "action", "char_start": 0, "char_end": 9, "source) VALUES (1); --": "x"}]), encoding="utf-8")
    monkeypatch.setattr(extract, "REPO_ROOT", tmp_path)
    monkeypatch.setenv("UBHAYA_EXTRACT_MODE", "cached")
    with connect() as conn:
        claims = extract.extract_statement(conn, cid, statement["id"])
    assert [c["quote"] for c in claims] == [quote]
