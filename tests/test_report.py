"""PDF browser discovery on machines where Edge is outside PATH."""
from app import report


def test_finds_windows_browser_outside_path(tmp_path, monkeypatch):
    monkeypatch.delenv("UBHAYA_BROWSER", raising=False)
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(tmp_path / "browsers"))
    monkeypatch.setattr(report.shutil, "which", lambda _: None)
    monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path))
    edge = tmp_path / "Microsoft" / "Edge" / "Application" / "msedge.exe"
    edge.parent.mkdir(parents=True)
    edge.touch()
    assert report.browser_executable() == str(edge)


def test_prefers_installed_headless_shell_over_desktop_browser(tmp_path, monkeypatch):
    monkeypatch.delenv("UBHAYA_BROWSER", raising=False)
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(tmp_path))
    monkeypatch.setattr(report.shutil, "which", lambda name: "chrome" if name == "chrome" else None)
    name = "chrome-headless-shell.exe" if report.os.name == "nt" else "chrome-headless-shell"
    shell = tmp_path / "chromium_headless_shell-1243" / "browser" / name
    shell.parent.mkdir(parents=True)
    shell.touch()
    shell.chmod(0o755)
    assert report.browser_executable() == str(shell)


# --- printable report layout (P4.6) -------------------------------------------------------
from app.db import connect
from app.report import report_html


def test_report_html_lists_every_finding_hash_and_review(client, demo_case):
    cid = demo_case["case"]["id"]
    client.post(f"/cases/{cid}/analyze")
    alert = next(o for o in client.get(f"/cases/{cid}/observations").json() if "42 seconds" in o["explanation"])
    client.post("/reviews", json={"target_id": alert["id"], "reviewer": "Demo reviewer", "decision": "reject",
                                  "reason": "The repeated scan may be a double tap."})
    data = client.get(f"/cases/{cid}/report.json").json()
    html = report_html(data)
    assert all(a["sha256"] in html for a in data["artifacts"])  # hash list matches intake
    assert "8 supported" in html and "5 contradicted" in html and "2 uncertain" in html and "3 no evidence" in html
    for speaker in ("Sunil Mehta", "Ravi Kumar", "Ramesh Yadav"):
        assert f"<h3>{speaker} " in html
    assert "pc14_events.csv · row 22" in html  # cited sources name file and locator
    assert "The repeated scan may be a double tap." in html and "Audit chain: intact" in html
    assert "cam_b_blurry.png" in html  # still awaiting manual time
    assert "Visitor card V-03 issue register" in html


def test_report_html_escapes_case_content(client, demo_case):
    cid = demo_case["case"]["id"]
    client.post(f"/cases/{cid}/analyze")
    with connect() as conn:
        conn.execute("UPDATE claims SET quote='<img src=x onerror=alert(1)>' WHERE id=(SELECT MIN(id) FROM claims)")
    html = report_html(client.get(f"/cases/{cid}/report.json").json())
    assert "<img src=x" not in html and "&lt;img src=x onerror=alert(1)&gt;" in html


def test_report_html_warns_when_records_changed(client, demo_case):
    cid = demo_case["case"]["id"]
    client.post(f"/cases/{cid}/analyze")
    with connect() as conn:
        conn.execute("UPDATE findings SET verdict='supported' WHERE verdict='contradicted'")
    html = report_html(client.get(f"/cases/{cid}/report.json").json())
    assert '<div class="banner bad">' in html and "Findings differ from the digest" in html
