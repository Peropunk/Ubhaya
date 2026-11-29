"""Checkpoint flows through the public API with local inference switched off."""
import hashlib
import json

import pytest

from app import extract
from app.config import DEMO_CASE_DIR
from app.db import connect
from app.extract import alternatives
from app.intake.audit import verify
from app.report import report_html
from eval.run_eval import evaluate


def unexpected_model_call(*args, **kwargs):
    pytest.fail("Cached mode called Ollama")


def test_analysis_review_and_report(client, demo_case, monkeypatch):
    monkeypatch.setenv("UBHAYA_EXTRACT_MODE","cached")
    monkeypatch.setattr(extract, "extract_claims", unexpected_model_call)
    monkeypatch.setattr(alternatives, "select_alternatives", unexpected_model_call)
    cid = demo_case["case"]["id"]
    base = "/cases/"+cid
    counts = client.post(base+"/analyze")
    assert counts.status_code == 200, counts.text
    assert {k: counts.json()[k] for k in ("claims","events","findings","parse_errors")} == \
        {"claims":18,"events":276,"findings":18,"parse_errors":[]}
    assert len(counts.json()["findings_sha256"]) == 64
    claims = client.get(base+"/claims").json()
    assert {claim["source"] for claim in claims} == {"cached"}
    copy = next(c for c in claims if c["action"]=="file_copy")
    assert copy["finding"]["verdict"] == "supported"
    evidence = client.get("/claims/"+copy["id"]).json()["events"]
    assert {e["locator"] for e in evidence} == {f"row {n}" for n in range(22,32)}
    conflict = next(c for c in claims if c["action"] == "personal_copy")
    url = "/claims/" + conflict["id"]
    suggestions = client.post(url + "/alternatives")
    assert suggestions.status_code == 200
    detail = client.get(url).json()
    event_ids = {e["id"] for e in detail["events"]}
    assert 1 <= len(detail["alternatives"]) <= 3
    assert all(not a["ai_generated"] and set(a["event_ids"]) <= event_ids for a in detail["alternatives"])
    assert client.post(base+"/analyze").json() == counts.json()
    assert client.get(base+"/claims").json() == claims
    before = client.get(base+"/observations?calibrated=false").json()
    after = client.get(base+"/observations").json()
    assert any(a["certainty"]=="possible" for a in before)
    assert not any(a["certainty"]=="possible" for a in after)
    double = next(a for a in after if "42 seconds" in a["explanation"])
    review = client.post("/reviews",json={"reviewer":"Demo reviewer","reason":"Possible double tap",
                                          "target_id":double["id"],"decision":"reject"})
    assert review.status_code == 200, review.text
    report = client.get(base+"/report.json").json()
    assert report_html(report).count("Cached claim") == 18
    assert [r["id"] for r in report["reviews"]] == [review.json()["id"]]
    assert len(report["manual_time_required"]) == 1
    aid = report["manual_time_required"][0]
    r = client.post(f"/artifacts/{aid}/manual-time",params={"timestamp":"2025-12-03T22:24:05","reviewer":"Demo"})
    assert r.status_code == 200
    assert client.get(base+"/report.json").json()["manual_time_required"] == []
    assert [r["catalogue_id"] for r in report["requests"][:3]] == ["visitor_register","dhaba_cctv","telecom_location"]
    with connect() as conn:
        assert verify(conn,cid)["ok"]


@pytest.mark.parametrize("cache_contents, message", [
    (None, "No cached claims"),
    ("{}", "Invalid cached claims"),
    ("[", "Cannot read cached claims"),
    ("out-of-bounds", "Cached quote does not match"),
])
def test_unusable_cache_never_calls_live_extraction(client, demo_case, monkeypatch, tmp_path, cache_contents, message):
    monkeypatch.setenv("UBHAYA_EXTRACT_MODE", "cached")
    monkeypatch.setattr(extract, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(extract, "extract_claims", unexpected_model_call)
    base = f"/cases/{demo_case['case']['id']}"
    statement = client.get(base + "/statements").json()[0]
    if cache_contents is not None:
        directory = tmp_path / "cache"
        directory.mkdir()
        original = statement["text"]
        digest = hashlib.sha256(original.encode()).hexdigest()
        if cache_contents == "out-of-bounds":
            cache_contents = json.dumps([dict(type="action", quote=original[-12:],
                                              char_start=len(original) - 12, char_end=len(original) + 1)])
        (directory / f"{digest}.json").write_text(cache_contents, encoding="utf-8")

    url = f"{base}/statements/{statement['id']}"
    response = client.post(url + "/extract")
    assert response.status_code == 422
    assert message in response.json()["detail"]

    quote = statement["text"][:12]
    manual = client.post(url + "/manual-claims", json={"quote": quote, "char_start": 0, "type": "action"})
    assert manual.status_code == 200
    assert client.post(url + "/extract").json() == [manual.json()]
    assert manual.json()["source"] == "manual"


def test_live_extraction_still_uses_the_local_model(client, demo_case, monkeypatch):
    monkeypatch.setenv("UBHAYA_EXTRACT_MODE", "live")
    base = f"/cases/{demo_case['case']['id']}"
    statement = client.get(base + "/statements").json()[0]
    quote = statement["text"][:12]

    def extract_from_model(supplied, case_date):
        assert supplied["id"] == statement["id"]
        assert case_date == "2025-12-03"
        return [dict(type="action", quote=quote, char_start=0, char_end=len(quote))]

    monkeypatch.setattr(extract, "extract_claims", extract_from_model)
    response = client.post(f"{base}/statements/{statement['id']}/extract")
    assert response.status_code == 200
    assert [(claim["quote"], claim["source"]) for claim in response.json()] == [(quote, "llm")]


def test_cached_evaluation_records_planted_alert_and_failure(monkeypatch):
    monkeypatch.setenv("UBHAYA_EXTRACT_MODE", "cached")
    result = evaluate()
    key = json.loads((DEMO_CASE_DIR / "answers.json").read_text(encoding="utf-8"))
    assert result["claim_sources"] == {"cached": 18}
    assert result["correct_verdicts"] == result["found"] == result["expected"] == 18
    assert result["contradictions_found"] == len(key["planted"]["real_contradictions"])
    assert result["false_contradictions"] == 0
    assert result["false_alarm"] == {"source": key["planted"]["false_alarm"], "flagged": True}
    assert result["known_failure"] == {"source": key["planted"]["known_failure"], "manual_time_required": True}
    assert result["top_requests"] == key["expected_requests_top3"]


def test_captured_posts_preserve_exact_source_and_pc14_findings(client, demo_case, monkeypatch):
    monkeypatch.setenv("UBHAYA_EXTRACT_MODE", "cached")
    base = f"/cases/{demo_case['case']['id']}"
    baseline = client.post(base + "/analyze").json()
    post = dict(published_at="2025-12-03T16:44:05Z", author="Demo operator",
                url="https://pc14.example/posts/1", text="Synthetic note\nSecond line")
    first_line = json.dumps(post)
    later = dict(post, published_at="2025-12-08T22:15:00+05:30", url="https://pc14.example/posts/2")
    body = (first_line + "\r\n\r\n" + json.dumps(later) + "\r\n").encode()
    response = client.post(base + "/artifacts", files={"file": ("posts.jsonl", body, "text/plain")},
                           data={"type": "web_post_capture", "source": "Synthetic capture"})
    assert response.status_code == 201, response.text
    artifact = response.json()

    analysis = client.post(base + "/analyze").json()
    assert analysis["parse_errors"] == []
    assert analysis["events"] == baseline["events"] + 2
    assert analysis["findings_sha256"] == baseline["findings_sha256"]
    events = client.get(base + "/events", params={"artifact_id": artifact["id"]}).json()
    assert [e["locator"] for e in events] == ["line 1", "line 3"]
    posted = events[0]
    assert posted["action"] == "web_post"
    assert posted["actor"] == post["author"]
    assert posted["raw"] == first_line
    assert posted["original_time"] == post["published_at"]
    assert posted["fields"] == {"text": post["text"], "url": post["url"]}
    assert posted["t_min"] == "2025-12-03T22:13:05+05:30"
    assert posted["t_max"] == "2025-12-03T22:15:05+05:30"
    assert client.get(f"/artifacts/{artifact['id']}/content").content == body
    assert client.get(f"/artifacts/{artifact['id']}/verify").json()["ok"]
    assert posted in client.get(base + "/report.json").json()["events"]
    assert client.post(base + "/analyze").json() == analysis


def test_invalid_capture_reports_the_line_without_partial_events(client, demo_case, monkeypatch):
    monkeypatch.setenv("UBHAYA_EXTRACT_MODE", "cached")
    base = f"/cases/{demo_case['case']['id']}"
    post = dict(published_at="2025-12-03T22:07:00+05:30", author="Demo operator",
                url="https://pc14.example/posts/1", text="Synthetic note")
    invalid = dict(post, published_at="2025-12-03T22:07:00")
    body = (json.dumps(post) + "\n" + json.dumps(invalid)).encode()
    artifact = client.post(base + "/artifacts", files={"file": ("posts.jsonl", body, "text/plain")},
                           data={"type": "web_post_capture", "source": "Synthetic capture"}).json()

    response = client.post(base + "/analyze")
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["findings"] == 18
    assert len(result["parse_errors"]) == 1
    error = result["parse_errors"][0]
    assert error["artifact_id"] == artifact["id"]
    assert "line 2" in error["error"] and "UTC offset" in error["error"]
    assert client.get(base + "/events", params={"artifact_id": artifact["id"]}).json() == []


def test_chat_and_overlay_keep_source_locators(demo_case,client):
    base="/cases/"+demo_case["case"]["id"]
    timeline=client.get(base+"/timeline").json()
    arrival=next(e for e in timeline if "dhaba pahunch" in (e["raw"] or ""))
    assert arrival["locator"]=="line 22"
    assert arrival["original_time"]=="03/12/2025, 22:07"
    cam=next(e for e in timeline if e["fields"].get("camera")=="CAM-B")
    assert cam["t_min"]=="2025-12-03T22:11:40+05:30"
    assert cam["t_max"]=="2025-12-03T22:13:40+05:30"


def test_operator_identity_rationale(demo_case, client):
    base = "/cases/" + demo_case["case"]["id"]
    assert client.post(base + "/analyze").status_code == 200
    claims = client.get(base + "/claims").json()
    claim = next(c for c in claims if c["action"] == "personal_copy")
    detail = client.get("/claims/" + claim["id"]).json()
    assert detail["finding"]["verdict"] == "uncertain"
    assert "ravi.k" in detail["rationale"]["summary"]
    assert "physically operating" in detail["rationale"]["unresolved"]
    assert [r["id"] for r in detail["rationale"]["rules"]] == detail["finding"]["rule_ids"]
    linked = [r for r in client.get(base + "/requests").json() if claim["id"] in r["claim_ids"]]
    assert linked[0]["catalogue_id"] == "dhaba_cctv"


def test_payment_alone_cannot_support_operator_identity():
    from app.rules import match

    config = {"case_date": "2025-12-03", "actors": {"Ravi Kumar": {"accounts": ["ravi.k"]}},
              "places": {"dhaba": {"merchants": ["Sharma Dhaba"]}}}
    payment = {"id": "E1", "action": "upi_debit", "actor": "Ravi Kumar",
               "fields": {"counterparty": "Sharma Dhaba"}, "t_min": "2025-12-03T22:19:31+05:30",
               "t_max": "2025-12-03T22:21:31+05:30"}
    claim = {"action": "personal_copy", "quote": "Ravi copied the files himself", "t_min": None}
    result = match(claim, [payment], config)
    assert (result["verdict"], result["strength"], result["event_ids"]) == ("no_evidence", None, [])
