# UBHAYA pending work

This backlog records the **16 partial and 4 open chunks** from the [development plan audit](docs/DEVELOPMENT-PLAN-AUDIT.md), plus unresolved requirements that span multiple chunks. It reflects the audited `p5-hardening` checkout at `987ee08` on 30 November 2026. Chunk IDs and roles follow the [prototype development plan](UBHAYA%20Prototype%20Development%20Plan.md).

**Partial** means part of the requirement is available, with work or sign-off outstanding. **Open** means the acceptance target or required confirmation is still outstanding. Optional stretches and team activities that could not be verified are listed separately. The accepted isolated Linux rehearsal closes P5.4 only. The independent teammate setup and real team rehearsals are still required.

## Open chunks

### P0.1 Organiser rules · PM

- [ ] Obtain written confirmation of what can be prepared before the event, including code, synthetic data and local models.
- [ ] Record any disclosure rules and required handoff files or submission format. Keep the reply with the Phase 6 handoff so the candidate can be checked against it.

**Done when** the written organiser response is saved and the relevant conditions are recorded. [Organiser message draft](docs/handoff/organiser-draft.md)

### P0.4 Live model qualification · AI

- [ ] Evaluate a local model on all three statements in English, Hinglish and Hindi. Save the model, timing environment, exact matched claim spans, misses, extras and elapsed time per statement.
- [ ] Address the live extraction latency or accuracy gaps before selecting a model. The historical trials and three fresh Qwen2.5 0.5B trials produced no qualifying score at the 30-second cutoff.

**Done when** an evaluated local model matches at least 15 of the 18 expected claims and finishes each statement in under 30 seconds. [Original benchmark](docs/handoff/model-benchmark.json) · [Short-prompt benchmark](docs/handoff/model-benchmark-short-prompt.json) · [Audit results](docs/DEVELOPMENT-PLAN-AUDIT.md#verification-results)

### P0.7 Six-screen wireframes · FE

- [ ] Locate or prepare the paper or Figma wireframes for the six planned views and record team agreement. All six views are already available in the app.
- [ ] Document any accepted changes from the wireframes to the finished interface, including the source dialog and account layout.

**Done when** the six wireframes and their team agreement are recorded. [Screen requirements and findings](docs/DEVELOPMENT-PLAN-AUDIT.md#screens-and-interactions)

### P5.1 Checkpoint 2 feedback · All

- [ ] Obtain the agreed mentor action list, or record explicit confirmation that the checkpoint produced no action items.
- [ ] For each agreed item, record its priority and whether it was implemented or deliberately dropped.

**Done when** all agreed feedback has a recorded disposition, or the team confirms there were no action items. [Progress tracker](docs/PROGRESS.md)

## Partial chunks

### P0.3 Written contracts and review · BE

- [ ] Ask RE and FE to review the written schema and API contracts and record the decision.
- [ ] Reconcile the plan, spec and runtime where they differ. Examples include the calibration reference field, generated request IDs, the registered `web_post` action, and which operations belong to analysis versus separate read endpoints.

**Done when** the reviewed contract matches the accepted implementation and any retained differences are documented. [Current specification](docs/SPEC.md) · [Model and API audit](docs/DEVELOPMENT-PLAN-AUDIT.md#architecture-and-data-contract)

### P0.5 OCR comparison · AI

- [ ] Resolve whether the payment-screenshot comparison remains in scope. The plan asks for it in P0.5, while its fixture list specifies payment CSVs.
- [ ] If retained, prepare synthetic payment screenshots with known ground truth, compare the readers and record the error per image alongside the existing CCTV results.

**Done when** the comparison covers all agreed inputs and names the chosen reader, or the team documents the narrower CCTV-only scope. [Existing overlay comparison](docs/handoff/overlay-results.md)

### P0.8 Offline setup · BE

- [ ] Verify the pinned install and cache-first run on the designated presenting laptop from a fresh setup, and record the offline setup time. The plan target is under 20 minutes.
- [ ] Confirm what is installed on each required team laptop, including the qualified local model and packages if live mode remains part of the presentation. Current offline setup evidence covers isolated Linux, with an earlier native Windows setup also recorded.

**Done when** the presenting-laptop setup meets the timing target and the team laptop setup inventory is recorded. [Setup instructions](README.md#set-up-on-an-offline-laptop) · [Offline verification](docs/handoff/offline-verification.md)

### P2.1 Live extraction and manual recovery · AI

- [ ] Complete P0.4 and verify the live extraction route returns exact spans for all three statements.
- [ ] Validate the model-provided time expression before saving the claim. The audit’s mocked live response accepted `25:99` and accepted an empty claim list for a statement containing factual claims.
- [ ] Align the quote-position contract, including repeated text, and define when an empty result is valid. Persist and display a per-statement manual-claims state after repeated validation failure. Keep extraction API responses and the manual-entry form consistent.

**Done when** qualified live runs return valid exact spans and malformed output follows the retry and manual recovery behavior in the plan. [AI contract audit](docs/DEVELOPMENT-PLAN-AUDIT.md#ai-contract) · [Extractor](backend/app/extract/__init__.py)

### P3.3 Calibration and time normalization · RE

- [ ] Apply time correction consistently to the matching input, timeline and exported event data. CAM-B currently displays 22:12:40 ±60 seconds with calibration on, while matching and exported event rows use the raw range.
- [ ] Preserve original timestamps and identify the calibration record and validity window where a correction was applied. Resolve the CAM-B reference photo, which is described in the fixture but absent from the pack.
- [ ] Finish the statement-time coverage. Use the validated time expression in range resolution, preserve available source timezone or offset, and handle a late-only statement as the specified night window.

**Done when** a validity-window test proves that the matcher, timeline and reports use consistent corrected ranges while retaining the original reading. [Time and calibration audit](docs/DEVELOPMENT-PLAN-AUDIT.md#time-and-calibration) · [Calibration fixture](data/demo_case/calibration.json)

### P3.4 Rules R1 to R6 · RE

| Rule | Remaining work |
| --- | --- |
| R1 Impossible order | Consume configured `required_orders`, evaluate definite and possible ordering from event bounds, and define how applicable order conflicts reach findings. The current camera pair is hard-coded in timeline observations. |
| R2 Time mismatch | Apply a shared non-overlap test to the relevant events and enforce evidence strength before declaring a contradiction. |
| R3 Exclusion broken | Apply negation and exclusivity over the actual claim window and distinguish full from partial overlap. An audit claim for 23:00–23:05 was contradicted using a 22:06 visitor entry. |
| R4 Two places at once | Evaluate both possible and certain travel conflicts from the relevant event pairs and use configured places, aliases and transit thresholds consistently. |
| R5 Value mismatch | Extend the demo amount check to normalized amounts, accounts and identifiers covered by the plan. Add screenshot evidence if P0.5 keeps it in scope. |
| R6 Duplicate guard | Deduplicate eligible same-source events before matching, using the configured duplicate window. Current handling suppresses short repeated badge alerts only. Preserve the planted 42-second V-03 false alarm. |

- [ ] Add targeted tests for the worked examples and interval boundaries, including full overlap, partial overlap, disjoint times, indirect evidence and the duplicate-window boundary.

**Done when** all six rules pass their documented examples and boundary checks, with consistent certainty and evidence-strength handling. [Rule audit](docs/DEVELOPMENT-PLAN-AUDIT.md#contradiction-rules-r1-to-r6) · [Worked examples](docs/RULES.md)

### P3.5 Verdicts, citations and scoring · BE

- [ ] Enforce the verdict rules across supported, contradicted, uncertain and no-evidence findings. A contradiction requires certain direct evidence. Possible conflicts, indirect evidence and low-confidence readings need consistent treatment.
- [ ] Resolve the answer-key citation gaps for claim `R5` (WhatsApp line 30) and claim `G5` (door log row 184) against the intended evidence and reasoning. Preserve the audit trail for any agreed correction to the key.
- [ ] Extend evaluation to report rule-label and exact-source mismatches as well as verdict accuracy. Display the planned indirect-support qualifier in the claim UI.

**Done when** the regression run reproduces the expected verdicts, verifies expected rules and source references, and exposes mismatches separately. [Verdict audit](docs/DEVELOPMENT-PLAN-AUDIT.md#verdicts-and-evidence-strength) · [Answer key](data/demo_case/answers.json)

### P4.1 Account board layout · FE

- [ ] Show Manager and Ravi side by side at an appropriate desktop width, with readable stacking on small screens.
- [ ] Preserve per-speaker supported, contradicted and open counts and the exact claim click-through.

**Done when** the planned comparison layout and existing counting/link behavior are verified. [Screen audit](docs/DEVELOPMENT-PLAN-AUDIT.md#screens-and-interactions)

### P4.2 Grounded conflict alternatives · AI

- [ ] Implement the planned evidence-grounded explanations and one to three suggestions per applicable conflict, or record approval of the current model-selected-template design. The current live model chooses indices into deterministic options on demand.
- [ ] Verify each suggestion cites only listed evidence and excludes unsupported facts. Preserve provenance labels and the deterministic offline fallback.

**Done when** applicable conflicts meet the agreed explanation, grounding, count and labelling requirements. [AI alternatives audit](docs/DEVELOPMENT-PLAN-AUDIT.md#ai-contract)

### P4.3 Evidence-request eligibility and fields · RE

- [ ] Limit ranking to open claims with documented disagreement between accounts. Current requests can include contradicted claims.
- [ ] Complete the retention-based urgency calculation and holder metadata, and provide stable request IDs. Keep the score components and prescribed ordering visible.

**Done when** ineligible claims are excluded, scoring and IDs are reproducible, and the fixture still produces the intended top-three order where the accepted eligibility criteria apply. [Ranking audit](docs/DEVELOPMENT-PLAN-AUDIT.md#evidence-request-ranking)

### P4.4 Evidence-request drafting and edits · AI

- [ ] Implement the planned AI drafting job with validation of claim references, identifiers and time windows, or document approval of deterministic templates as the final design. Preserve the reviewer-verification placeholder where an identifier is unconfirmed.
- [ ] Provide a way to save a reviewer’s draft edit and include the saved wording in exports. The current textarea changes disappear on reload and stay out of the report.

**Done when** each ranked draft meets the agreed generation and validation contract and an edited draft survives reload and export. [Drafting and ranking implementation](backend/app/ranking/__init__.py) · [Screen audit](docs/DEVELOPMENT-PLAN-AUDIT.md#screens-and-interactions)

### P4.5 Effective, audited finding edits · BE

- [ ] Define which finding fields a reviewer can edit and implement an effective reviewed result. The edit action currently records an annotation and leaves the verdict and rationale unchanged.
- [ ] Keep original findings, reviewer identity, reasons and audit history visible. Verify how accepted, rejected and edited findings appear when reopened and in reports.

**Done when** an authorised edit has an observable reviewed result, backed by an audit entry that preserves the original decision context. [Review API audit](docs/DEVELOPMENT-PLAN-AUDIT.md#http-api-contract)

### P5.5 Optional stretch scope · AI, RE

- [ ] Decide which optional features remain in scope. Captured synthetic web posts are implemented locally. Audio transcription, OpenTimestamps anchoring and IndicTrans2 remain deferred.
- [ ] Record the integration decision for captured posts on main. For any additional stretch work, preserve the offline synthetic demo and rerun the existing regressions.

**Done when** the team records the selected scope and the chosen stretch changes pass the demo checks. Deferred features remain optional. [Stretch and priority audit](docs/DEVELOPMENT-PLAN-AUDIT.md#priorities-fallbacks-and-team-rules)

### P6.1 Frozen backup video and presenter playback · FE

- [ ] Once the build is formally frozen, confirm that the existing five-minute recording matches the frozen application or regenerate it from that build.
- [ ] Play the video offline on the presenting laptop and record the result. Local development playback is already verified.

**Done when** the recording is tied to the frozen build and offline playback on the presenting laptop is verified. [Backup video and handoff](docs/handoff/README.md)

### P6.3 Organiser package and independent setup · BE

- [ ] Obtain the organiser instructions from P0.1 and verify the final, frozen package includes the required files and disclosure material.
- [ ] Have a teammate who did not write the package extract the candidate and follow its README. Record their name, ZIP filename and SHA-256, OS, setup result, and any issue encountered.
- [ ] Confirm that the teammate can verify the evidence hashes, open the cited PC-14 source row and export the reviewed report. The technical clean Linux audit is supporting evidence. The teammate run remains required.

**Done when** the organiser format is checked against the frozen package and the independent teammate run is recorded. [Independent handoff check](docs/handoff/README.md#p63-independent-setup)

### P6.4 Two timed team rehearsals · PM

- [ ] Obtain the concept plan’s risk table and cross-check the role-owned Q&A. Record who covers each answer.
- [ ] Run the full team pitch twice. For each run, record the laptop, build revision, presenters, pitch duration, answer timings and follow-up fixes.
- [ ] Confirm both pitches finish in under five minutes. The existing simulated timings are supporting evidence. The team rehearsals remain required.

**Done when** both full team runs meet the pitch target and each timed Q&A answer has a confirmed owner. [Rehearsal record](docs/handoff/rehearsal.md) · [Pitch and Q&A](docs/handoff/pitch.md)

## Other unresolved plan items

- [ ] **Formal freeze and backup copies.** After the required gates are cleared, create the `final` tag and verify copies on two laptops and a USB drive. The handoff ZIP is currently a candidate.
- [ ] **Checkpoint records and branch integration.** Reconcile the missing `demo-g1` and `demo-g2` tags with the team’s checkpoint record. Review the local hardening and handoff commits for integration, and verify relevant CI on the intended branch.
- [ ] **Statement and calibration registration.** A generic upload registers the artifact but creates no statement or calibration row. Decide whether to support normal intake for these types beyond the fixture loader, and align the API contract and tests with that decision.
- [ ] **Fixture reproducibility.** Regeneration reproduced the text files, CCTV pixels and OCR behavior, while the PNG file bytes differed. If the rebuild requires identical hashes, make the image encoding deterministic or document that the committed originals are the hash baseline.
- [ ] **Screen differences outside the partial chunks.** Resolve whether the plan still calls for inline hashes in the overview, side-by-side source detail and direct observation source links. The current viewer and timeline demonstrate source access. WhatsApp media references are an optional unresolved item.
- [ ] **Team process and credits.** Confirm the phase-boundary syncs, contract-change notices, task split, team-chat updates and overnight handoffs that the repository cannot establish. Reconcile the credits with the pinned dependencies and shipped assets.

[Complete audit and evidence](docs/DEVELOPMENT-PLAN-AUDIT.md)
