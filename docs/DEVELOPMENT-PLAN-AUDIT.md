# UBHAYA prototype development plan audit

**Audit date:** 30 November 2026, IST. **Build:** `p5-hardening` at `987ee08`. This assessment covers the complete [prototype development plan](../UBHAYA%20Prototype%20Development%20Plan.md), including its 40 chunks and the separate technical, demo and team requirements. The local branch was five commits ahead of the checked-out remote-tracking `origin/main` at `841cb95`. The application and handoff were audited as a prototype for the synthetic PC-14 case.

**Overall verdict:** The cached PC-14 demo works from intake to reviewed PDF and JSON. The repository does not yet meet the entire plan. The largest software gaps are live multilingual extraction qualification, general interval-based reasoning, calibration in the analysis pipeline, and the eligibility logic for evidence requests. Several completion gates require organiser or team evidence.

**Status key.** Complete means that the stated deliverable or acceptance example has evidence at the applicable scope. Partial means the demo or a documented alternative works, with a material difference from the plan. Open means an acceptance target or sign-off is missing. Deferred applies to optional stretch work. Unverified means the available record cannot establish whether the activity happened.

**Chunk totals:** 20 complete, 16 partial and 4 open. Phase 1 is the only phase with all of its chunks complete. Phase-level sign-offs and optional features are shown separately from the chunk totals.

## Verification results

| Check | Result |
| --- | --- |
| Python test suite | **76 passed** in a fresh temporary test workspace. Starlette emitted an existing TestClient deprecation warning. |
| Foundation commands | `make load-demo`, `make verify` and `make run` passed with the project Python override. The fresh case showed 12 valid hashes, an intact audit chain and a working UI. |
| Browser rehearsal | **Three passes** in an isolated Linux namespace with loopback only. Verified hash checks, cached labels, claim source, calibration toggle and camera frame, review, ranked requests, and JSON/PDF exports. A temporary Chromium launcher enabled PDF rendering in the root-mapped test namespace. The host Wi-Fi remained on. |
| Cached evaluation | Reproduced the saved JSON byte for byte. **18/18 matching spans, 18/18 correct verdicts, 5 planted contradictions, 0 false claim contradictions, 0 missed or additional claims**. The separately scored V-03 alert and blurry-frame manual-time flag were both present. |
| API contract | **14 of 14 HTTP operations** registered in OpenAPI, counting JSON and PDF separately. Fresh fixture calls verified the planned path from claim extraction to both exports. |
| Evidence traceability | **15 findings cite 31 source references across 18 unique locations.** A browser check opened all 18 claim drawers and followed every one of the 31 references. Three no-evidence findings have empty citation lists. Two claims omit a citation from the answer key. The separate frame-opening check passed in the timeline. |
| Handoff deliverables | Six-slide PDF, five-minute narrated MP4, current sample reports and an offline candidate ZIP exist. The candidate was previously clean-installed from its README and its current checksum and manifest were rechecked. |
| Live extraction | Fresh Qwen2.5 0.5B runs for Manager, Ravi and Guard each returned unavailable at the 30-second cutoff (30.07, 30.03 and 30.03 s). No live accuracy score was produced. Historical runs cover both models. |

[Browser walkthrough](../scripts/verify_demo.cjs) · [Saved evaluation](handoff/evaluation.json) · [Offline verification](handoff/offline-verification.md) · [Handoff](handoff/README.md)

## Scope and definition of done

| Plan item | Assessment |
| --- | --- |
| Intake, storage and audit | Complete. SHA-256, content-addressed read-only storage, artifact IDs, explicit verification and an audit chain work in the demo. |
| Six demo inputs | Complete for the bundled case. Five evidence parsers produce events. The fixture loader registers and reads the three text statements and passes them into extraction. An ordinary statement upload creates an artifact without registering a statement. |
| AI claim extraction in English, Hinglish and Hindi | Partial. Cached exact quotes pass for all three languages. The local live path exists and its recorded trials timed out before meeting the target. |
| Time ranges and calibration | Partial. Demo source widths, UTC conversion, and the calibrated timeline work. Claim time handling is fixture-oriented and analysis uses uncalibrated stored events. |
| Four traceable verdicts | Partial. The demo produces all four verdicts with valid links where sources are cited. General rule coverage and exact agreement with the citation key are incomplete. |
| Accounts, requests, review and reports | Partial. All are usable in the demo. Request eligibility, AI drafting, saved draft edits and applied edits to findings differ from the plan. |
| Answer-key evaluation | Complete for measuring cached spans and verdicts. The evaluator also reports the planted alert, unreadable frame and top three requests. It does not score exact source citations, rule labels or live quality in the standard run. |
| Offline end-to-end criterion | Complete under the accepted P5.4 substitution. The isolated Linux run was accepted in place of a physical Wi-Fi-off rehearsal. Setup timing or backup playback on the presenting laptop are separate gates. |
| Every finding opens its source | Complete for the source references the demo emits. The three no-evidence findings show no cited record, and two findings omit a source expected by the answer key. |
| False alarm and known failure | Complete. V-03 generates a separate timeline alert and can be rejected with a reason. The blurry CAM-B frame is flagged for manual time and remains unresolved in the sample report. |
| Setup README and recorded backup | Complete as artifacts. Formal freeze and presenting-laptop playback are open. |
| Exclusions | No face recognition, suspect score, cloud inference, or application user accounts/permissions found. The fixtures are synthetic and local requests go to Ollama on loopback. The README requires synthetic inputs. Generic upload cannot establish whether user-supplied files are synthetic. |
| Stretch | Captured web posts are implemented as supplemental, offline JSON Lines input. Audio transcription, OpenTimestamps anchoring and IndicTrans2 are deferred. |

[Plan scope](../UBHAYA%20Prototype%20Development%20Plan.md#goal-scope-and-definition-of-done) · [Project README](../README.md) · [Fixture loader](../backend/app/demo.py) · [Analysis](../backend/app/analysis.py)

## Phase tasks

### Phase 0 Setup

| ID | Owner | Status | Evidence and gaps |
| --- | --- | --- | --- |
| P0.1 | PM | Open | An organiser message is drafted. There is no written reply in the handoff or other supplied context. |
| P0.2 | DT | Complete | Synthetic pack, 18 labelled claims, planted records and generator exist. Regeneration matched the text/JSON inputs byte for byte and reproduced identical CCTV pixels and OCR results. The three PNG encodings differed byte for byte. |
| P0.3 | BE | Partial | Written data and API spec exists. RE/FE review is still open in the tracker. Some runtime fields and contract details have drifted. |
| P0.4 | AI | Open | Two models were tried on all three statements. Six initial runs and three shorter-prompt runs timed out. Three fresh Qwen2.5 0.5B trials also returned unavailable at the 30-second cutoff. A model meeting at least 15/18 correct claims and under 30 seconds per statement is unqualified. |
| P0.5 | AI | Partial | Fixed-layout OCR and Tesseract were compared on all three CCTV frames, and the built-in reader was selected. Payment screenshots are absent, so their OCR error rates are unavailable. The demo pack elsewhere specifies payment CSV. |
| P0.6 | RE | Complete | Worked time, certainty, evidence strength and R1–R6 examples exist. This completes the written spec task. Rule implementation and unit coverage are assessed under P3.4. |
| P0.7 | FE | Open | All six UI views exist. The plan asks for agreed paper/Figma wireframes, and their review or agreement is unverified. |
| P0.8 | BE | Partial | Pinned Python dependencies, Linux/Windows scripts, bundled wheels, fresh isolated Linux install and recorded native Windows setup exist. Model qualification, per-laptop installation and the timed offline setup on the designated presenting laptop remain open. |

The exit check is partial. The pack exists. The full team laptop inventory and the Phase 1–2 task split agreement are unverified. [Progress tracker](PROGRESS.md) · [Rule examples](RULES.md) · [OCR results](handoff/overlay-results.md) · [Model benchmark](handoff/model-benchmark.json) · [Short-prompt benchmark](handoff/model-benchmark-short-prompt.json)

### Phase 1 Foundation

| ID | Owner | Status | Evidence and gaps |
| --- | --- | --- | --- |
| P1.1 | BE | Complete | FastAPI, SQLite, configuration, Makefile wrapper, tests and README exist. |
| P1.2 | BE | Complete | Upload, SHA-256, read-only physical storage, IDs, stored-byte verification and hash-chain checks pass. |
| P1.3 | DT | Complete | The loader creates C001 with 12 artifacts, 3 statements and 276 events from a fresh workspace. |
| P1.4 | RE | Complete | Door, PC UTC and UPI rows become events with original timestamps and row locators. |
| P1.5 | FE | Complete | Case overview displays loaded artifacts, types and verification status. The artifact viewer displays and copies the full hash. |

Both requested wrapper functions exist. Presenter notes exist for the first working slice, although a separate contemporaneous Checkpoint 1 script or handoff is unverified. [CLI](../manage.py) · [Demo fixture tests](../tests/test_demo.py) · [Intake tests](../tests/test_intake.py) · [Parser tests](../tests/test_parsers.py)

### Phase 2 First working slice

| ID | Owner | Status | Evidence and gaps |
| --- | --- | --- | --- |
| P2.1 | AI | Partial | Manager returns 7 exact cached spans, Ravi 6 and the guard 5. Live extraction is wired and lacks a qualifying run. |
| P2.2 | RE | Complete | PC row 22 keeps `16:44:05Z` and displays an IST center of 22:14:05 with a ±60 s interval. |
| P2.3 | RE | Complete | The file-copy claim is supported by the USB record and copy rows. The demo also has no-evidence findings. |
| P2.4 | FE | Complete | Clickable, verdict-colored quote highlights open claim detail and the exact PC source row. |
| P2.5 | DT | Complete | Evaluator emits found, missed and extra spans. The standard score uses the bundled cache. |

Checkpoint 1 technical criteria pass for the cached path. The mentor question exists in the pitch. A real live-model checkpoint, mentor discussion, team response to any schedule slip and the `demo-g1` tag are unverified or absent. [Analysis tests](../tests/test_analysis.py) · [Evaluation script](../eval/run_eval.py) · [Pitch notes](handoff/pitch.md)

### Phase 3 Core engine

| ID | Owner | Status | Evidence and gaps |
| --- | --- | --- | --- |
| P3.1 | DT | Complete | Ravi’s Hinglish arrival is a sender-tagged event on line 22. The fixture uses 22:07 under the documented change from 22:03. |
| P3.2 | AI | Complete | CAM-A reads 22:06:20. The blurry CAM-B frame is withheld at approximately 0.528 similarity against a 0.80 cutoff and can take an audited manual reading. |
| P3.3 | RE | Partial | The calibrated CAM-B timeline reads 22:12:40 ±60 s and removes the possible ordering conflict. Findings and exported event rows still use raw ranges. |
| P3.4 | RE | Partial | R1–R5 have demo paths. General definite/possible rules, configured order handling, R6 preprocessing and per-example unit tests are incomplete. |
| P3.5 | BE | Partial | All 18 claims receive the expected verdict. The code uses fixture-specific actions, and two sets of evidence citations are incomplete against the answer key. |
| P3.6 | DT | Complete | Verdict accuracy, contradictions found and false claim contradictions print. The saved evaluation includes the separate false alarm and known failure. The companion concept-plan testing table was unavailable for a separate comparison. |

The delivered FE and request-template work exists. The proposed parallel sequencing, mock-API handoff and split ownership cannot be established from repository state. [Analysis](../backend/app/analysis.py) · [Rules implementation](../backend/app/rules/__init__.py) · [Overlay reader](../backend/app/extract/overlay.py)

### Phase 4 Product and trust

| ID | Owner | Status | Evidence and gaps |
| --- | --- | --- | --- |
| P4.1 | FE | Partial | Three speaker cards show supported, contradicted and open counts and link to claims. The current account-card grid stacks them, while the plan calls for Manager and Ravi side by side. |
| P4.2 | AI | Partial | Conflict details offer on-demand, event-linked suggestions. Cached output uses safe templates. Live output uses Ollama to choose template indices. The plan describes AI-written explanations and alternatives for each conflict. |
| P4.3 | RE | Partial | All five catalogue scores and the intended top-three order match. The action/verdict filter includes contradicted claims and does not check disagreement between accounts. |
| P4.4 | AI | Partial | All top-three drafts include claim IDs and windows. Python fills templates, and the telecom draft leaves the subscriber identifier for reviewer verification. The planned AI drafting job is absent. |
| P4.5 | BE | Partial | Accept, reject and edit are recorded with reviewer, reason, time and audit entry. Reopened findings show the review history. Edit is a review annotation and leaves the finding verdict/reasoning unchanged. |
| P4.6 | BE | Complete | Reviewed JSON and PDF contain evidence hashes, findings, decisions, limitations and the Section 63 checklist. PDF generation requires a local Chromium-compatible executable. |
| P4.7 | FE | Complete | Timeline shows ranges, original camera times, calibration and linkable bars. The toggle visibly creates and clears the expected possible R1 alert. |

Checkpoint 2 technically demonstrates the intake-to-report path, measurements and the ranked drafts. No agreed mentor priority list or `demo-g2` tag is recorded. [Handoff](handoff/README.md) · [Ranking](../backend/app/ranking/__init__.py) · [Frontend](../frontend/app.js) · [Timeline](../frontend/timeline.js)

### Phase 5 Hardening

| ID | Owner | Status | Evidence and gaps |
| --- | --- | --- | --- |
| P5.1 | All | Open | The repository and Phase 4 reviews contain no agreed checkpoint action list or explicit confirmation of zero action items. |
| P5.2 | DT | Complete | Cached evaluation reruns identically. Values in the deck match the saved results. |
| P5.3 | AI | Complete | The demo runs with Ollama off. Cached claims are labelled in the UI/PDF and in JSON provenance. Alternatives/drafts use deterministic phrasing and the missing-cache path prompts for manual or live extraction. |
| P5.4 | BE, FE | Complete | Three isolated Linux runs were accepted by the user in place of the physical Wi-Fi-off rehearsal. The current audit independently repeated three runs. |
| P5.5 | AI, RE | Partial | Synthetic captured web posts were added after P5.4 acceptance while the formal freeze was open. They are implemented on the local branch and verified without changing PC-14 verdicts. The three other stretch items are deferred. Integration into main is unverified. |

Formal code freeze is open. The `final` tag and verified copies to two laptops plus USB are absent from the available record. [Offline verification](handoff/offline-verification.md) · [Captured posts](../README.md#import-a-captured-web-post)

### Phase 6 Demo and handoff

| ID | Owner | Status | Evidence and gaps |
| --- | --- | --- | --- |
| P6.1 | FE | Partial | Five-minute narrated H.264/AAC video and browser clip match the candidate application. Offline playback was tested on the development machine. The formal freeze and presenting-laptop playback are still open. |
| P6.2 | PM | Complete | Six-slide PDF and notes match the saved cached metrics and disclose the V-03 alert, blurry frame and timed-out live trials. |
| P6.3 | BE | Partial | Candidate contains code, setup README, pinned wheels, data, and sample report. Clean offline extraction/setup passed. The user requires an independent teammate setup run. Organiser package instructions and the formal freeze remain open. |
| P6.4 | PM | Partial | Q&A answers have role owners. Two technical timings were under five minutes. The user requires two timed team runs, and the concept-plan risks table was unavailable for the cross-check. |

[Handoff](handoff/README.md) · [Rehearsal record](handoff/rehearsal.md) · [Pitch](handoff/pitch.md)

## Architecture and data contract

The intended single Python backend, SQLite database, plain fixture files, parser/extraction/time/rule/ranking/report modules, cache, evaluator, offline setup and tests all exist. SQLite DDL lives in `db.py` and Pydantic types in `models.py`. The documented frontend substitution uses plain HTML, CSS and JS served by FastAPI. Statement registration is part of `demo.py`, and WhatsApp uses `parsers/chat.py`. Ownership assignments and team approvals remain process items. [Repository layout](../README.md#repository-layout) · [Pydantic models](../backend/app/models.py) · [SQLite schema](../backend/app/db.py)

| Plan entity | Implementation and differences |
| --- | --- |
| Case | `id,title,timezone,scope` present. Adds creation time, synthetic marker and counts. Defaults to Asia/Kolkata and allows more than one case. |
| Artifact | Planned `id,sha256,type,source,acquired_at,path` present. Adds case ID, filename, size, metadata and registration time. Reports omit the local path. |
| Event | All planned locator/actor/action/place/original-time/timezone/range/confidence fields present. Adds raw line, parsed fields and case ID. Current UI supports row, line and image frame locators. No general PDF page-source viewer exists. |
| Calibration | Stores source, offset, uncertainty, method, validity endpoints and a reference string. Plan specifies `reference_artifact_id`. Current `reference_artifact` has no enforced artifact relationship, and CAM-B names a calibration photo outside the pack. |
| Statement | Speaker, role enum, language and artifact ID present. Adds text and case ID. Ordinary artifact upload does not create a Statement. |
| Claim | Planned identity, exact quote/span, type, subject, value, bounds and negation fields present. Adds action/place/time expression/exclusive flag/version/provenance. Original statement time expression is retained but matching derives time from quote text. |
| Finding | Planned verdict, strength, citation IDs, rule IDs, explanation and AI flag present. Adds certainty. Code decides verdicts. Certainty on claim findings is less expressive than the plan. |
| Alternative | ID, finding ID, text, event IDs and provenance are stored. Templates are labelled as templates, and model-selected templates are labelled as AI suggestions. |
| EvidenceRequest | DB table and Pydantic model define the requested fields. The active ranking returns generated dicts keyed by catalogue ID and leaves the request `id` absent. Computed requests and textarea edits are not persisted through that table. |
| Review | Planned fields present, plus edit payload. Audit binds the reviewer decision and report sources it from the chain. Edit annotates the review record. |
| AuditEntry | All planned hash fields are present. Uses SHA-256 of previous hash + payload hash + action. Payload hash covers sequence, time, actor, action and payload. A chain-prefix check relies on a previously saved head to detect a shortened history. |

[Schema and API spec](SPEC.md) · [Storage and audit](../backend/app/intake/audit.py) · [Calibration fixture](../data/demo_case/calibration.json) · [Integrity checks](../backend/app/integrity.py)

## HTTP API contract

All plan paths are registered. Placeholder names differ in OpenAPI (`cid`, `aid`, `case_id` or `claim_id`). The HTTP path shape and existing callers are unaffected. [Core routes](../backend/app/main.py) · [Analysis routes](../backend/app/analysis.py)

| Planned operation | Actual behavior |
| --- | --- |
| `POST /cases` | Creates and audits a case. Verified HTTP 201. |
| `POST /cases/{id}/artifacts` | Multipart file/type/source plus optional timestamps and metadata. Hashes/registers stored file bytes. Upload does not create statement or calibration DB rows. |
| `GET /artifacts/{id}/verify` | Rehash comparison with chain record. Verified all 12 hashes. |
| `POST /cases/{id}/statements/{sid}/extract` | Verified all three cached extraction calls and exact spans. Live is explicit and returns a service error when Ollama is unavailable. |
| `POST /cases/{id}/analyze` | Requires PC-14 site configuration. Extracts claims, parses evidence and computes findings, returning counts, parser errors and a findings digest. Calibration and ranking are handled by separate read endpoints. |
| `GET /cases/{id}/timeline` | Returns events and ranges, with a `calibrated` boolean and calibration metadata for applicable cameras. |
| `GET /cases/{id}/claims` | Returns the 18 claims and their finding records in the bundled case. |
| `GET /claims/{id}` | Returns claim, finding, evidence locators, alternatives, reviews and rationale. |
| `GET /cases/{id}/accounts` | Returns speaker groups for supported, contradicted and open. Uncertain and no-evidence findings are grouped under open. |
| `GET /cases/{id}/requests` | Returns computed ranking, score parts, claim IDs and templates. Eligibility and request IDs differ from the planned contract. |
| `POST /reviews` | Verified accept, reject and edit submissions persist. Requires reason and reviewer, with an edit payload for edit. The verdict is unchanged after edit. Timeline observations can also be reviewed. |
| `GET /cases/{id}/audit/verify` | Returns chain checks, first broken entry details when applicable and a head hash on success. |
| `GET /cases/{id}/report.pdf` | Returns a valid PDF with a local browser. Can return HTTP 503 for an unavailable renderer. |
| `GET /cases/{id}/report.json` | Returns evidence metadata, claims, raw event ranges, reviews, calibrated observations, requests, limits, checklist and integrity information. |

Additional routes cover health, UI and docs, case and artifact listing/detail, artifact bytes, events, statements, audit entries, integrity, observations, manual claims, manual time and alternative suggestions. There is no separate save route for request drafts. The normal upload of a synthetic text statement returned HTTP 201, and the new case still had zero registered statements. A new case without site configuration returned HTTP 422 on analysis.

## Logic specification

### Time and calibration

| Plan rule | Audit result |
| --- | --- |
| Original time and timezone retained, normalized inclusive IST time range | Stored for demo events. PC-log UTC is converted before bounds. Claims store bounds and `time_expr` but have no separate original timezone field and do not use the model time expression as the range input. |
| PC, door, UPI and chat default ±60 s | Implemented. Chat strings have minute precision. |
| Uncalibrated CCTV ±10 min | Implemented for accepted overlay timestamps or manually entered times. |
| Calibrated CCTV uses the calibration uncertainty inside its validity period | Implemented in the camera timeline. It replaces the raw width with the record’s uncertainty around the shifted center. CAM-A has an extra 0 s / ±60 s record. CAM-B applies +420 s / ±60 s on 1–10 December. |
| Claim exact ±5 min and approximate ±15 min | Implemented for numeric clock text, with English and selected Hindi/Hinglish modifiers. Missing am/pm uses a fixed afternoon rule for hours 1–11. The parser is written for the PC-14 evening case and a few exact fixture phrases. |
| Night or late-only claim window 18:00–06:00 | Night, `raat` and `रात` work. A probe for “I left late.” fell back to the full case evidence window. |
| Analysis uses aligned ranges | Gap. `analyze()` uses stored ranges. CAM-B stays at 21:55:40–22:15:40 in exported event rows and changes to 22:11:40–22:13:40 in the timeline. Corrected observations can appear alongside raw report event ranges. |

[Event time engine](../backend/app/timeengine/__init__.py) · [Claim time engine](../backend/app/timeengine/claims.py) · [Timeline and report](../backend/app/analysis.py) · [Worked timing examples](RULES.md#1-time-ranges)

### Contradiction rules R1 to R6

| Rule | Implemented | Gap against the plan |
| --- | --- | --- |
| R1 Impossible order | Timeline observations compare the earliest CAM-A/CAM-B examples and label possible or certain. The badge false alarm is a separate R1 observation. | The camera pair/order is hard-coded. `required_orders` from the site configuration is unused by the backend. R1 does not drive claim verdicts. |
| R2 Time mismatch | Demonstrates non-overlap for selected actions and allows the near-time Ravi exit claim to remain supported. | Action-specific branches use selected events. For example, a mismatching visitor-badge claim can receive a contradicted verdict after the branch has assigned indirect strength. There is no shared R2 predicate enforcing the verdict contract. |
| R3 Exclusion broken | Demonstrates visitor access, login denial and employee-entry examples. | Action names drive the branches. The `negated`/`exclusive` flags and complete-vs-partial interval checks are not applied generally. In a synthetic probe, an exclusive-access claim for 23:00–23:05 was contradicted using the 22:06 visitor entry. |
| R4 Two places at once | Uses the office–dhaba minimum travel threshold, configured actor aliases and selected logon, payment, chat and exit evidence. | Case actions and places are specialized. The code does not emit a general possible result for partly overlapping travel constraints, and the login path combines endpoints across all candidate logons. |
| R5 Value mismatch | Recognizes the planted amount mismatch and correct repayment values using the UPI rows and amount patterns from the quote. | Generic account and identifier mismatches and screenshot evidence are absent. The matcher reads the amount from the quote instead of using a common normalized value comparison. |
| R6 Duplicate guard | Suppresses a repeated badge observation when the gap is at most two seconds. The 42 s alert survives. | No cross-source-type event deduplication before matching. The configured `duplicate_window_s` is unused by the backend. |

The plan calls for certainty across every possible time in the range and possible certainty across only part of it. As implemented, claim findings report `certain` on contradicted verdicts and generally leave certainty empty elsewhere. The observations endpoint carries the demo’s possible/certain distinction. Existing tests exercise fixture results and selected branches. There is no one-to-one unit-test matrix for every worked rule example and interval boundary. [Matcher](../backend/app/rules/__init__.py) · [Observations](../backend/app/analysis.py) · [Site configuration](../data/demo_case/site_config.json) · [Rule examples](RULES.md#3-rules)

### Verdicts and evidence strength

| Planned behavior | Audit result |
| --- | --- |
| Contradicted requires certain direct evidence | Five fixture verdicts agree with the key. Individual action branches can label contradicted before enforcing direct strength consistently. |
| Uncertain for possible conflict, competing evidence or low confidence | The operator identity conflict is uncertain. Low-confidence OCR sends the frame to manual entry. It does not create or qualify a finding by itself, and only selected claim branches model competing evidence. |
| Supported requires overlapping evidence and no rule | The demo examples work. Some branches use action-specific fallback decisions, including repayment comparisons that only check timing for selected quote words and absence evidence inferred from matching door records. |
| No evidence when nothing relates | Three demo findings are no-evidence. Unsupported action vocabulary can also return no-evidence even if a related record is present. |
| Direct and indirect labels and “supported, not proven” | Direct/indirect metadata and UI strength labels exist. The exact indirect-support qualifier is absent. The documented reasoning separates account activity from person identity. |
| Exact traceability | The demo uses exact source locators. The answer-key claim `R5` (repayment) omits WhatsApp line 30, and `G5` (employee-entry claim) omits door row 184. Every expected nonempty rule ID was present in its claim. The standard verdict metric does not detect the citation omissions. |

[Answer key](../data/demo_case/answers.json) · [Findings and details](../backend/app/analysis.py) · [UI finding labels](../frontend/app.js)

### Evidence-request ranking

| Catalogue item | D | F | P | U | Planned and actual score |
| --- | ---: | ---: | ---: | ---: | ---: |
| V-03 register | 3 | 3 | 1 | 0 | 8 |
| Sharma Dhaba CCTV | 2 | 2 | 2 | 2 | 6 |
| Telecom location | 3 | 1 | 3 | 0 | 4 |
| PC-14 password-change history | 1 | 2 | 1 | 0 | 3 |
| Aman’s bank statement | 1 | 1 | 3 | 0 | 0 |

The fixed catalogue computes `2D + F - P + U`, exposes components and returns the expected top three. It uses preassigned urgency scores. There is no dynamic calculation using the planned 7/30-day retention thresholds, and the response does not expose a separate holder field. The intended filter is for open claims where accounts disagree. The implementation accepts any non-supported finding with a matching action label. The live probe found contradicted claims in the V-03, dhaba and bank request groups. [Catalogue and formula](../backend/app/ranking/__init__.py) · [Saved evaluation](handoff/evaluation.json)

## AI contract

| Requirement | Audit result |
| --- | --- |
| Local Ollama with temperature 0 and JSON mode | Implemented for optional claim extraction and alternative selection. The application calls loopback. Verdicts and explanations are deterministic. |
| Claim input | Text, speaker, role, language and case date are sent in the prompt context. |
| Claim output schema | Validates the seven plan claim types and quote/subject/action/place/value/time/negation/exclusivity. Model output omits character positions. The application computes them from a uniquely occurring exact quote and validates cache offsets. A quote repeated in the source is rejected by the live extractor instead of accepting a supplied location. |
| Validate exact text, positions, allowed types and parseable times | Exact text and output types work. Live `time_expr` only has to appear verbatim somewhere in the statement. A mocked extraction accepted `25:99`, and a separate mocked response with an empty claim list was accepted. Actual case analysis derives time from the quote and can reject an invalid clock later. |
| Versioned system prompt with three worked examples, including Hinglish | `claims-v1.txt` includes English, Hinglish and Hindi examples. It instructs exact language, compound splitting, skipped opinions, copied time expressions and no verdicts. Cache/live rows retain the prompt version. Manual claims have no model prompt version. |
| Retry once with validation message, then manual state | Schema/quote validation retries with the error appended. A second invalid result returns a manual-claims error, and a manual form exists. There is no persisted per-statement “needs manual claims” state. Connectivity and timeouts take a direct error path. |
| One to three grounded alternatives with known event IDs only | On-demand cached alternatives come from deterministic event templates. Live mode validates selected indices and can only select from cited event options, preventing new names/places/times/amounts. The plan’s model-written alternative text and automatic alternatives for each conflict are absent. |
| AI draft generation with fixed inputs and output validation | AI job absent. Python formats the date, fixed windows and claim IDs. Telecom uses a reviewer-verification placeholder. The approach avoids free-text model changes to identifiers and times. |
| Model-free cached fallback | Implemented and labelled. Cache is keyed by statement-text SHA-256 and cohort includes all 18 spans in the three statement languages. The cache has no separate author/reviewer sign-off field. |

[Extraction and retry](../backend/app/extract/__init__.py) · [Prompt](../backend/app/extract/prompts/claims-v1.txt) · [Alternatives](../backend/app/extract/alternatives.py) · [Ranking templates](../backend/app/ranking/__init__.py)

## Demo fixtures and answer key

| Fixture or acceptance item | Audit finding |
| --- | --- |
| Generator and synthetic data | `data/make_demo_case.py` uses seed 1403, date 3 Dec 2025 and rendered stills. All text fixtures and the answer key reproduced byte for byte. The generated PNG container bytes differed, while decoded pixels and OCR outputs matched. Committed files themselves verify against intake hashes. |
| Door CSV | 187 data rows. Ravi OUT row 184 at 21:52:07, V-03 IN rows 185/186 at 22:06:10 and 22:06:52, OUT row 187 at 22:31:24. |
| PC UTC CSV | 33 data rows. Logon row 21 at 16:43:21Z, USB row 22 at 16:44:05Z and copies through row 31 at 16:52:41Z. |
| UPI CSV | 16 data rows. ₹340 Sharma Dhaba debit on row 11 and ₹15,000 Aman repayment with `udhaar wapas` on row 12. The plan's separate payment OCR screenshots are absent. |
| WhatsApp | 39 physical lines and 38 parsed message events. Loan discussion is present. The arrival is line 22 at 22:07 under the documented fixture deviation, and a repayment message is on line 30. |
| CCTV | Two readable generated overlays and one blurred generated still. No face recognition. The blurry overlay is withheld and flagged instead of contributing a guessed reading. |
| Calibration | Two records rather than one. Adds CAM-A with zero offset and ±60 s so the corrected sequence can clear. CAM-B is exactly +420 s and ±60 s for the specified window. The referenced calibration photo is absent. |
| Site configuration | Contains cameras, example required orders, actor/merchant links, the 720 s minimum-travel rule and 2 s duplicate threshold. The configured required orders and duplicate threshold are not consumed by the rule path. |
| Three statements | Manager English, Ravi Hinglish and guard Hindi in Devanagari. Recorded spans split 7/6/5. |
| Five contradictions | The answer key labels `M1`, `M5`, `M6`, `R2` and `G2`. The fifth uses the ₹20,000 claim versus ₹15,000 transfer. Ravi’s arrival case uses the chat and the travel constraint. |
| Two harmless apparent conflicts | CAM-B ordering becomes possible on raw uncertain intervals and clears when calibration is on. PC rows show both original UTC and converted IST. |
| V-03 false alarm | Row 186 is flagged separately from claim contradictions. A review rejecting the alert is in the sample report. |
| Known failure | Blurry CAM-B is detected as needing manual time and the evaluation prints it explicitly. A manual entry records an audit entry. |
| Answer-key format | Contains all requested top-level fields, expected verdicts/rules and exact refs. Adds quote spans, detailed planted records and extra fixture references. Example row numbers in the plan are illustrative. Actual row numbers are measured from the generated pack. |
| Answer-key independence | Runtime loads the evidence and bundled claim annotations. The answer key is used by evaluation and tests. Standard evaluation scores exact spans, verdicts, contradictions and the demo outcomes, with citation and rule validation performed separately in this audit. |

[Generator](../data/make_demo_case.py) · [Answer key](../data/demo_case/answers.json) · [Demo data tests](../tests/test_demo.py) · [Overlay comparison](handoff/overlay-comparison.json)

## Screens and interactions

| Screen | Implemented | Difference |
| --- | --- | --- |
| 1 Case overview | Synthetic badge, artifact type, parsed-event count, verify status, verify-all, source viewer and full SHA-256 in the viewer. | Full hashes are shown on opening an artifact. They are not printed in the overview table. |
| 2 Statement view | All three statement texts, clickable quote spans, verdict colors, cached count and manual claim form. | No persisted per-statement failure badge. |
| 3 Claim detail | Quote, verdict/strength, rule rationale, links to original bytes/rows/lines, evidence interval, suggestions and review. | Source opens in a separate dialog. Reviewer edits annotate review history. “Supported, not proven” is not rendered as a literal label. |
| 4 Timeline | Time-range bars, original and corrected time, optional calibration, badges, anchored camera source and manual-time UI. | Grouped same-action records can share a visual bar that opens the first member. The calibration display names the camera source, while the CAM-B reference photo is not available to open and the observation cards do not directly expose dedicated source links. |
| 5 Account board | Three speaker cards with supported/contradicted/open counts and claim links. | Cards stack. The planned Manager/Ravi side-by-side layout is absent. |
| 6 Next evidence and report | Fixed ranked shortlist, score parts, editable draft textarea and working JSON/PDF downloads. | Draft edits are local to the page. The saved API/export still uses the generated wording. |

The color mapping is implemented. Cached and template output labels distinguish provenance. An AI badge is shown only when a live model selected the suggestion. The calibration toggle recreates the required visible demo moment. [UI](../frontend/app.js) · [Styles](../frontend/style.css) · [Timeline visualization](../frontend/timeline.js) · [Browser rehearsal](../scripts/verify_demo.cjs)

## Priorities, fallbacks and team rules

| Plan item | Audit result |
| --- | --- |
| Must priority | Intake, hashes, cached extraction, demo time conversion/calibration, traceable verdicts, account board, ranked requests, review and evaluator are present. Live extraction qualification and general reasoning remain the material gaps in the must scope. |
| Should priority | Templates, PDF and calibratable timeline exist. AI-authored, per-conflict alternatives remain partial. |
| Could priority | JSON report, audit verification and styled UI exist. WhatsApp media placeholders may be preserved as text, but there is no dedicated media parsing, file resolution or viewer. |
| Stretch priority | Local captured posts add timeline/JSON evidence with exact line links and no URL fetching. Audio, anchoring and IndicTrans2 remain deferred. |
| Cut order and framework fallback | Plain HTML/JS is a documented substitution for React or Streamlit, with no extra frontend runtime. The other demo views and both export formats are still present. The chronology of internal cut decisions is unverified. |
| LLM fallback | Explicit cached mode, labelled annotations and deterministic alternatives/drafts verified. |
| OCR fallback | Manual time entry records reviewer and original time in the audit chain. The blurry frame remains unresolved in the shipped walkthrough. |
| Presenting hardware fallback | Backup MP4 exists and plays locally. No verified tagged second-laptop copy or USB copy is recorded. |
| Wrong verdict fallback | The evaluator reports misses and incorrect results as measured. The committed answer key history ends before the recent hardening changes. Private team decisions about late misses are unverified. |
| Main always runnable | The audit verified the local hardening branch. The local remote-tracking `origin/main` predates the five local commits containing the latest Phase 5/6 changes. The repository has Linux/Windows CI configuration. Current remote CI health and every historical main revision were outside this audit. |
| Branch per chunk and checks before merge | History includes chunk-named branches as well as grouped implementation/hardening branches. A separate branch and passing merge gate for all 40 tasks cannot be established. |
| Checkpoint and freeze tags | No local `demo-g1`, `demo-g2` or `final` tags exist. |
| Phase-boundary syncs | Times, attendance and decisions are unverified. |
| Contract-change communication | A written spec exists. Notifications and sign-offs for all contract changes are unverified. The spec’s closed event-action list also omits the implemented `web_post` action. |
| Overnight shifts and three-line handoffs | Coverage and individual handoff messages are unverified. `context.md` records a general handoff. |
| Chunk tracking in team chat | An internal Markdown tracker exists. Team chat updates are unverified. |
| Synthetic-only data and no cloud AI | Generator, saved demo and README use synthetic inputs. Application model URLs target loopback. The plan’s whole-team historical data-handling commitment cannot be inferred for activity outside the repository. |
| Credits | `docs/REFERENCES.md` credits the major libraries, models, synthetic dataset and local media tools. Font licenses are stored with the fonts. The credits are not an exact inventory of every pinned package, and timing of credit updates against every installation is unverified. |

[Team rules in the plan](../UBHAYA%20Prototype%20Development%20Plan.md#team-working-rules) · [Team handoff](../context.md) · [CI](../.github/workflows/tests.yml) · [References](REFERENCES.md)

## Work remaining for plan conformance

1. Qualify live multilingual extraction against the 15/18 and under-30-seconds targets. Complete the validation contract for model-provided time and persist the manual-claims state.
2. Bring corrected ranges into the analysis/report pipeline and implement shared interval rules with per-example tests. Add citation and rule scoring to the evaluation so the two observed evidence omissions are visible.
3. Apply the planned open-disagreement filter, expose stable request IDs and carry request edits into exports. Decide how finding edits and the AI drafting/alternative contract should be represented in the final product.
4. Record the outstanding organiser, review, model/setup and checkpoint sign-offs. Close the freeze, presenter playback, independent teammate setup and two timed team rehearsals. The three deferred stretch features are optional.
