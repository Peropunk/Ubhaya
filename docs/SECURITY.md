# Security review (28 Nov 2026)

Scope: the whole backend (`backend/app/`), the interface (`frontend/`), setup scripts and CI, at commit `fd69cfc`. Each finding was confirmed with a live request against a throwaway case before fixing, and each fix has a regression test in `tests/test_security.py`.

UBHAYA runs on one laptop with no accounts, so the main threat is **any web page open in the investigator's browser**: it can make the browser send requests to `127.0.0.1:8000`. A second threat is **edits made directly to the SQLite file**, which an evidence tool must at least detect.

## Fixed

| # | Severity | Finding | Confirmed by | Fix |
| --- | --- | --- | --- | --- |
| 1 | High | **Cross-site request forgery.** Multipart uploads and query-only POSTs are "simple" requests with no CORS preflight. A page on any site could plant evidence (`POST /cases/{id}/artifacts` → 201), write a manual CCTV time (`POST /artifacts/{id}/manual-time` → 200, which then blocks the real reviewer with 409), and trigger analysis. JSON endpoints were already safe (FastAPI rejects `text/plain` JSON). | Requests with `Origin: https://evil.example` succeeded | Cross-site write guard on `Sec-Fetch-Site` / `Origin` (`security.py`) |
| 2 | High | **DNS rebinding.** Any `Host` header was served, so an attacker domain re-pointed at 127.0.0.1 could read every artifact as a same-origin page. | `Host: attacker.example` → 200 with door-log contents | Host allowlist; extra names via `UBHAYA_ALLOWED_HOSTS` |
| 3 | Medium | **Results not bound to the audit chain.** Findings and reviews are read from ordinary tables; the chain recorded only counts. Flipping all 5 contradicted verdicts to "supported" in the database changed the exported report while `audit/verify` still said intact. | Report showed 0 contradictions, audit `ok: true` | `analysis_run` records a findings digest; `GET /cases/{id}/integrity` checks it and every review row; exports take reviews from the chain and include the check; the overview badge shows "Records changed" |
| 4 | Medium | **One bad upload blocked the case.** A malformed CSV made every later `POST /analyze` fail with 500 (`KeyError`). | 500 on analyze after uploading a 2-column door log | Per-artifact parse failures are skipped, returned as `parse_errors` and logged as `events_parse_failed` |
| 5 | Medium | **Unbounded uploads** (disk exhaustion, reachable through #1). | No limit in code | `UBHAYA_MAX_UPLOAD_MB` (default 200): 413 on declared length; the store aborts mid-stream and keeps nothing |
| 6 | Low | **Clickjacking and sniffing.** No `X-Frame-Options` / CSP, so the review forms could be framed; evidence was served without `nosniff`. | Response headers | `X-Frame-Options: DENY`, strict CSP on `/ui`, `sandbox` CSP and `nosniff` on evidence content |
| 7 | Low | **Cached claim keys became SQL column names.** Cache rows were validated but the raw dicts were inserted. | Code reading | Insert only the validated model fields |
| 8 | Low | **Image decompression bomb** in the overlay reader. | Code reading | `Image.MAX_IMAGE_PIXELS = 40_000_000`; failures handled by #4 |
| 9 | Low | **Chain truncation** (already noted in `context.md`): deleting the newest audit entries leaves a valid prefix. | Known | Not preventable locally; `audit/verify` and every export now carry `head_hash`, so a later export can be compared with an earlier one |
| 10 | Low | CI token had default permissions; `run --host 0.0.0.0` gave no warning. | Config reading | `permissions: contents: read`; warning on non-loopback bind |

## Accepted (by design or out of scope)

- **No authentication; reviewer name is free text.** User accounts are out of scope in the plan. Anyone at the laptop can review as anyone. The audit chain records what was claimed, not who was at the keyboard.
- **The API returns each artifact's absolute store path** (it includes the Windows user name). It is local-only and exports already strip it.
- **The DB file and evidence store are protected only by OS file permissions.** The integrity check detects edits to findings and reviews but cannot stop them; a person who can rewrite the DB can also re-run analysis.
- **`/docs` loads Swagger UI from a CDN** and so does not work offline. It is excluded from the strict CSP.

## Not found

No SQL injection (all values are parameterised; column names come from code), no DOM XSS (the interface builds nodes with `textContent` only), no path traversal (the store is content-addressed and filenames never reach the filesystem), and the PDF renderer escapes all report content.
