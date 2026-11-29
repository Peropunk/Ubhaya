# Chunk tracker

Status of every chunk in the development plan. Update this when a chunk's "done when" passes.

| ID | Chunk | Status | Proof |
| --- | --- | --- | --- |
| P0.1 | Ask organisers what may be prepared in advance | **Open (PM, people task)** | |
| P0.2 | Synthetic case pack + answer key | Done | `data/make_demo_case.py`; `tests/test_demo.py` (18 claims, quotes exact, planted rows) |
| P0.3 | Frozen data schemas and API spec | Done, needs RE + FE review | `docs/SPEC.md` |
| P0.4 | LLM bake-off | **Open**: All six original trials timed out. A shorter Qwen prompt also timed out on all three statements | |
| P0.5 | OCR bake-off | Complete for the three synthetic frames. Built-in reader selected after comparison with Tesseract | [Overlay results](handoff/overlay-results.md) |
| P0.6 | Rule specs with worked examples | Done | `docs/RULES.md` |
| P0.7 | Wireframes for 6 screens | All six screens implemented. Team sign-off open | `frontend/` |
| P0.8 | Offline setup script | Wheelhouse install passed with loopback only. Native Windows fresh clone from the README: setup, demo load and tests in 0.5 min (28 Nov, online install). Presenting-laptop Wi-Fi-off test open | `scripts/setup_offline.ps1`, `.sh` |
| P1.1 | Repo scaffold | Done | `make run`; `tests/test_api.py` |
| P1.2 | Intake, read-only store, audit chain | Done | `tests/test_intake.py` (re-hash matches; edited entry breaks chain) |
| P1.3 | Fixture loader | Done | `make load-demo` → C001, 12 artifacts, 3 statements, 276 events |
| P1.4 | Parsers: door, PC log (UTC), UPI | Done | `tests/test_parsers.py` |
| P1.5 | Interface shell: case overview | Done | http://127.0.0.1:8000/ui/ |
| P2.1 | Validate extracted claims | Implemented. Cached path verified. Live acceptance target open | `backend/app/extract/` |
| P2.2 | Convert event timestamps and assign uncertainty ranges | Done | `tests/test_timeengine.py`; `tests/test_demo.py` checks all 276 stored ranges and PC-14 row 22 through the events API |
| P2.3 | Match claims to events for the first verdict | Done in cached demo | |
| P2.4 | Highlight claims and link verdicts to evidence rows | Implemented | |
| P2.5 | Score extracted claims against the answer key | Done | |

| P3.1 | WhatsApp parser | Done for the demo export | Arrival on line 22 |
| P3.2 | CCTV overlay and manual time | Done for the demo stills | Two readable frames, one manual entry |
| P3.3 | Clock calibration | Done | CAM-B becomes 22:12:40 ± 60 s |
| P3.4–P3.5 | Rules and verdicts | Verified on PC-14 | `tests/test_analysis.py` |
| P3.6, P5.2 | Evaluation and saved results | Done in cached mode. Results rerun and checked against the pitch, including the badge alert and the manual-time flag | [Evaluation](handoff/evaluation.json) |
| P4.1–P4.7 | Accounts, alternatives, ranking, drafts, reviews, exports and timeline | Implemented for the synthetic case. Live alternatives depend on local inference | [Handoff](handoff/README.md) |
| P4.6 | Readable PDF report | Done 29 Nov: integrity banner, verdict counts, findings by speaker with cited file and row, alerts, reviews from the chain, request drafts, full SHA-256 table, checklist. 4 A4 pages, Edge 1.1 s. Sample regenerated | `report_html()`, `tests/test_report.py`, [sample PDF](handoff/sample-report.pdf) |
| P4.7 | Visual timeline | Done 29 Nov on branch `p4.7-visual-timeline`: range bars per source, calibration toggle moves CAM-B 22:05:40 → 22:12:40 ± 60 s, bars open source rows | `frontend/timeline.js` |
| P5.1 | Mentor feedback | Open. The repository and merged Phase 4 PRs contain no agreed checkpoint 2 action list | [Report PR](https://github.com/Peropunk/Ubhaya/pull/3), [timeline PR](https://github.com/Peropunk/Ubhaya/pull/4) |
| P5.3 | Offline fallback | Done. The workspace and report label cached claims. Cached mode uses bundled annotations and evidence-bound templates. Uncached statements can be entered manually | [Offline verification](handoff/offline-verification.md) |
| P5.4 | Demo verification | Done. Three isolated Linux browser runs were accepted in place of the physical Wi-Fi-off rehearsal | [Offline verification](handoff/offline-verification.md) |
| P5.5 | Stretch features | Locally captured synthetic web posts are implemented. Other stretch features remain deferred | [Capture format and API contract](SPEC.md) |
| Phase 5 freeze | Tag and distribute the frozen build | Open | Create the `final` tag and copy the build to two laptops and a USB drive after the acceptance runs |
| Security | Review and fixes | Done 28 Nov: 10 findings, 8 fixed with regression tests, rest accepted or mitigated | [Security review](SECURITY.md), `tests/test_security.py` |
| P6.1 | Backup recording | Five-minute narrated backup and browser clip regenerated for application revision `45e824c`. Formal freeze and playback on the presenting laptop remain open | [Handoff](handoff/README.md) |
| P6.2 | Final slides | Done. Six-slide PDF checked against the saved evaluation, with the badge alert, blurry frame and live-model limit disclosed | [Pitch](handoff/pitch.md) |
| P6.3 | Handoff package | Local candidate prepared with source, pinned wheels, synthetic data and sample reports. Organiser format and independent teammate setup remain open | [Handoff](handoff/README.md) |
| P6.4 | Team rehearsals | Two technical timing checks under five minutes. Q&A owners assigned by role. Two full team rehearsals remain open | [Rehearsal record](handoff/rehearsal.md) |

## Deviations from the plan text (decided in P0.2 / P0.6)

1. **Ravi's "dhaba pahunch gaya" chat is at 22:07, not 22:03.** With ± 60 s ranges, a 22:03 chat sits only 8:53 after the latest possible badge OUT (21:53:07), so R4 (12 min travel) would wrongly flag his real trip as "possible two places at once". At 22:07 the real trip is clean and every planted R4 conflict is still certain. Worked numbers in `docs/RULES.md` §3 R4.
2. **calibration.json has two records**, CAM-A (0 s ± 60 s) and CAM-B (+420 s ± 60 s). With CAM-A uncalibrated (± 10 min) the CAM order conflict would never fully vanish when calibration is switched on.
3. **Without calibration the CAM order conflict fires as R1 *possible*, not *certain*,** because uncalibrated CCTV is ± 10 min. It shows as uncertain and disappears with calibration on.
4. **Strength depends on the claim.** A bank entry is direct evidence of a payment but indirect evidence of where a person was; a login is direct for "the account was used" but indirect for "Ravi sat at the keyboard". This is what makes M4 and Ravi's R3 come out uncertain (the case's open question) while M5 and M6 are contradicted.
5. **Case date is 3 Dec 2025** (one constant in the generator).
6. **Interface is plain HTML + JS served by FastAPI at `/ui`**, no build step and no CDN, so it runs offline with nothing extra to install. The plan's "React or Streamlit" choice is still open; the API contract is the same either way.
7. **`make` on Windows is `mingw32-make`**; every target is a thin wrapper over `python manage.py <command>`, which works everywhere.
