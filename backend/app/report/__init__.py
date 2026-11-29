"""Render a printable report with the laptop's Chromium installation."""
import os
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

CHECKLIST = [
    "Identify each electronic record, its source device and how the output was produced.",
    "Document ordinary use, regular input, operation and reproduction under section 63(2).",
    "Collect the applicable scheduled certificate, party and expert particulars and signatures.",
    "Record the hash algorithm and digest, attach the hash report and check submission requirements.",
]
LEGAL_SOURCE = "https://www.indiacode.nic.in/bitstream/123456789/20063/1/a2023-47.pdf"


def browser_executable():
    override = os.getenv("UBHAYA_BROWSER")
    if override:
        return override

    if executable := shutil.which("chrome-headless-shell"):
        return executable

    # Playwright's standalone Chromium renderer is usually outside PATH.
    if location := os.getenv("PLAYWRIGHT_BROWSERS_PATH"):
        cache = Path(location)
    elif sys.platform == "win32":
        cache = Path(os.getenv("LOCALAPPDATA") or Path.home() / "AppData/Local") / "ms-playwright"
    elif sys.platform == "darwin":
        cache = Path.home() / "Library/Caches/ms-playwright"
    else:
        cache = Path(os.getenv("XDG_CACHE_HOME") or Path.home() / ".cache") / "ms-playwright"
    shell_name = "chrome-headless-shell.exe" if os.name == "nt" else "chrome-headless-shell"
    shells = cache.glob(f"chromium_headless_shell-*/*/{shell_name}")
    for shell in sorted(shells, key=lambda p: p.stat().st_mtime, reverse=True):
        if shell.is_file() and os.access(shell, os.X_OK):
            return str(shell.resolve())

    for command in ("chromium", "google-chrome", "chrome", "msedge", "brave-browser"):
        if executable := shutil.which(command):
            return executable

    windows_browser_paths = (
        "Microsoft/Edge/Application/msedge.exe",
        "Google/Chrome/Application/chrome.exe",
        "BraveSoftware/Brave-Browser/Application/brave.exe",
    )
    for variable in ("ProgramFiles(x86)", "ProgramFiles", "ProgramW6432", "LOCALAPPDATA"):
        if root := os.getenv(variable):
            for relative_path in windows_browser_paths:
                candidate = Path(root) / relative_path
                if candidate.is_file():
                    return str(candidate)

    for bundle, executable in (("Google Chrome", "Google Chrome"), ("Microsoft Edge", "Microsoft Edge"),
                               ("Chromium", "Chromium"), ("Brave Browser", "Brave Browser")):
        candidate = Path("/Applications") / f"{bundle}.app" / "Contents" / "MacOS" / executable
        if candidate.is_file():
            return str(candidate)
    return None


VERDICTS = {"supported": "Supported", "contradicted": "Contradicted", "uncertain": "Uncertain", "no_evidence": "No evidence"}
ROLES = {"complainant": "Complainant", "suspect": "Suspect", "witness": "Witness"}

PRINT_CSS = """
@page { size: A4; margin: 16mm 14mm 18mm; @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 8pt sans-serif; color: #555; } }
body { font: 9.5pt/1.4 "Segoe UI", "Nirmala UI", "Noto Sans", "Noto Sans Devanagari", Arial, sans-serif; color: #1d231e; margin: 0; }
h1 { font-size: 18pt; margin: 0 0 2pt; } h2 { font-size: 12.5pt; margin: 16pt 0 6pt; break-after: avoid; border-bottom: 1px solid #b9beb5; padding-bottom: 2pt; }
h3 { font-size: 10.5pt; margin: 10pt 0 4pt; break-after: avoid; }
p { margin: 0 0 4pt; } .muted { color: #555d55; } .mono, code { font-family: Consolas, "DejaVu Sans Mono", monospace; font-size: 8pt; overflow-wrap: anywhere; }
.nowrap { white-space: nowrap; overflow-wrap: normal; }
table { width: 100%; border-collapse: collapse; margin: 2pt 0 6pt; } tr { break-inside: avoid; }
th, td { text-align: left; vertical-align: top; padding: 3pt 4pt; border-bottom: 1px solid #d5d8d0; }
th { font-size: 8pt; text-transform: uppercase; letter-spacing: .03em; color: #555d55; }
.tag { display: inline-block; padding: 0 5pt; border-radius: 8pt; font-size: 8pt; font-weight: 700; white-space: nowrap; }
.supported, .ok { background: #e3efe9; color: #205d4c; } .contradicted, .bad { background: #f6e3e1; color: #922f29; }
.uncertain, .no_evidence, .neutral { background: #ecece6; color: #555d55; }
.banner { border: 1px solid #b9beb5; padding: 6pt 8pt; margin: 8pt 0; } .banner.bad { border-color: #922f29; }
.counts span { margin-right: 6pt; } .draft { white-space: pre-wrap; font-size: 8.5pt; background: #f4f4ef; padding: 4pt 6pt; margin: 2pt 0 8pt; }
blockquote { margin: 0; font-style: italic; }
"""


def _e(value) -> str:
    return escape("" if value is None else str(value))


def _tag(text, tone) -> str:
    return f'<span class="tag {_e(tone)}">{_e(text)}</span>'


def _table(headers, rows) -> str:
    head = "".join(f"<th>{_e(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def report_html(report) -> str:
    """Printable HTML for the case report. Every value from the case is escaped."""
    case, integrity, chain = report["case"], report.get("integrity") or {}, report["audit"]
    artifacts = {a["id"]: a for a in report["artifacts"]}
    events = {e["id"]: e for e in report["events"]}
    statements = {s["id"]: s for s in report.get("statements", [])}

    def source(event_id):
        e = events.get(event_id)
        if not e:
            return _e(event_id)
        name = artifacts.get(e["artifact_id"], {}).get("filename", e["artifact_id"])
        return f'<span class="mono nowrap">{_e(name)} · {_e(e["locator"])}</span>'

    out = [f"<!doctype html><html lang=en><meta charset=utf-8><title>{_e(case['title'])}</title><style>{PRINT_CSS}</style><body>"]
    out.append(f"<h1>{_e(case['title'])}</h1>")
    out.append(f'<p class="muted">Case {_e(case["id"])} · {_e(case.get("scope") or "")} · Times in IST ({_e(case.get("timezone"))})'
               + (" · " + _tag("Synthetic data", "neutral") if case.get("synthetic") else "") + "</p>")

    # Integrity first: the reader should know whether to trust what follows.
    trusted = chain.get("ok") and integrity.get("ok", True)
    lines = [f"Audit chain: {'intact' if chain.get('ok') else 'BROKEN at entry ' + _e(chain.get('broken_at'))}, "
             f"{_e(chain.get('entries'))} entries. Head <span class=mono>{_e(chain.get('head_hash'))}</span>"]
    if integrity:
        lines.append(f"Findings match the digest recorded at analysis: {'yes' if integrity.get('findings') == 'ok' else _e(integrity.get('findings'))}. "
                     f"Reviews checked against the chain: {_e(integrity.get('reviews_checked'))}, mismatched: {_e(len(integrity.get('reviews_mismatched', [])))}.")
        lines += [f"<strong>{_e(p)}</strong>" for p in integrity.get("problems", [])]
    if report.get("manual_time_required"):
        names = ", ".join(artifacts.get(a, {}).get("filename", a) for a in report["manual_time_required"])
        lines.append(f"Awaiting manual time entry: <span class=mono>{_e(names)}</span>")
    out.append(f'<div class="banner {"ok" if trusted else "bad"}">' + "<br>".join(lines) + "</div>")

    claims = report["claims"]
    counts = {v: sum(1 for c in claims if (c.get("finding") or {}).get("verdict") == v) for v in VERDICTS}
    out.append('<p class="counts">' + "".join(_tag(f"{counts[v]} {label.lower()}", v) for v, label in VERDICTS.items())
               + f' <span class="muted">{len(claims)} claims from {len(statements) or "the"} statements</span></p>')

    out.append("<h2>Findings</h2>")
    by_statement = {}
    for c in claims:
        by_statement.setdefault(c["statement_id"], []).append(c)
    for sid, group in by_statement.items():
        s = statements.get(sid, {})
        out.append(f"<h3>{_e(s.get('speaker', sid))} <span class=muted>· {_e(ROLES.get(s.get('role'), s.get('role', '')))}</span></h3>")
        rows = []
        for c in group:
            f = c.get("finding") or {}
            verdict = f.get("verdict")
            claim_text = f"<blockquote>{_e(c['quote'])}</blockquote>"
            if c.get("source") == "cached":
                claim_text += '<span class="muted">Cached claim</span>'
            rows.append([f'<span class="mono nowrap">{_e(c["id"])}</span>', claim_text,
                         _tag(VERDICTS.get(verdict, "Not analysed"), verdict or "neutral")
                         + (f'<br><span class=muted>{_e(f.get("strength"))}</span>' if f.get("strength") else ""),
                         _e(", ".join(f.get("rule_ids") or [])) or '<span class=muted>none</span>',
                         "<br>".join(source(i) for i in f.get("event_ids") or []) or '<span class=muted>no record</span>'])
        out.append(_table(["ID", "Claim", "Verdict", "Rules", "Cited source"], rows))

    if report.get("observations"):
        out.append("<h2>Timeline alerts</h2>")
        out.append(_table(["Alert", "Certainty", "Explanation", "Sources", "Review"], [
            [f'<span class="mono nowrap">{_e(o["id"])}</span>', _e(o.get("certainty")), _e(o.get("explanation")),
             "<br>".join(source(i) for i in o.get("event_ids", [])),
             "<br>".join(f"{_e(r['decision'])} by {_e(r['reviewer'])}: {_e(r['reason'])}" for r in o.get("reviews", []))
             or '<span class=muted>not reviewed</span>'] for o in report["observations"]]))

    out.append("<h2>Reviewer decisions</h2>")
    out.append(_table(["Review", "Target", "Decision", "Reviewer", "Reason", "Time"], [
        [f'<span class="mono nowrap">{_e(r["id"])}</span>', f'<span class="mono nowrap">{_e(r["target_id"])}</span>', _e(r["decision"]),
         _e(r["reviewer"]), _e(r["reason"]), f'<span class="mono nowrap">{_e(r["time"])}</span>'] for r in report["reviews"]])
               if report["reviews"] else '<p class="muted">No reviews recorded.</p>')

    out.append("<h2>Evidence requests</h2>")
    for r in report["requests"]:
        parts = " · ".join(f"{_e(k)} {_e(v)}" for k, v in r["score_parts"].items())
        out.append(f"<h3>{_e(r['title'])} <span class=muted>· score {_e(r['score'])} ({parts}) · claims {_e(', '.join(r['claim_ids']))}</span></h3>")
        out.append(f'<div class="draft">{_e(r["draft_text"])}</div>')
    if not report["requests"]:
        out.append('<p class="muted">No open claims need further evidence.</p>')

    out.append("<h2>Evidence files and SHA-256</h2>")
    out.append(_table(["ID", "File", "Type", "Size", "SHA-256"], [
        [f'<span class="mono nowrap">{_e(a["id"])}</span>', _e(a["filename"]), _e(a["type"]), f'{_e(a["size"])} B',
         f'<span class="mono">{_e(a["sha256"])}</span>'] for a in report["artifacts"]]))

    out.append("<h2>Limitations</h2><ul>" + "".join(f"<li>{_e(x)}</li>" for x in report["limitations"]) + "</ul>")
    out.append("<h2>Section 63 checklist</h2><ol>" + "".join(f"<li>{_e(x)}</li>" for x in report["section_63_checklist"]) + "</ol>")
    out.append(f'<p class="muted">Source: <span class=mono>{_e(report.get("checklist_source"))}</span>. The JSON export holds every field, '
               "including all events and full finding records.</p></body></html>")
    return "".join(out)


def render_pdf(report):
    browser = browser_executable()
    if not browser:
        raise RuntimeError("Set UBHAYA_BROWSER to the full path of Chrome, Edge, Brave or Chromium for PDF export")
    with TemporaryDirectory() as directory:
        root = Path(directory)
        html = root/"report.html"
        html.write_text(report_html(report),encoding="utf-8")
        pdf = root/"report.pdf"
        try:
            subprocess.run([browser,"--headless","--disable-gpu","--no-pdf-header-footer","--disable-background-networking",
                            "--no-first-run","--no-default-browser-check",
                        f"--user-data-dir={root/'profile'}",f"--print-to-pdf={pdf}",html.as_uri()],
                           check=True,timeout=45,capture_output=True)
            return pdf.read_bytes()
        except (OSError, subprocess.SubprocessError) as exc:
            raise RuntimeError("PDF renderer failed. Set UBHAYA_BROWSER to a working Chromium headless executable.") from exc
