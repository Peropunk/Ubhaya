# UBHAYA

The stage pitch targets 4:40, with timed Q&A after the pitch. Open the fresh
PC-14 case in cached mode. Keep the six-slide PDF and backup video available
on the same laptop.

## 1. A claim should open its source

The synthetic PC-14 case asks what the records support about a file copy.
UBHAYA preserves source bytes, hashes each artifact and points findings to
the original row, line or frame.

**0:00–0:40 · PM → FE.** Show the loaded case and verify its evidence hashes.

## 2. Follow one claim

Open “The files were copied around 22:15.” The PC log shows USB and copy
records. PC-14 row 22 shows 16:44:05 UTC, which becomes 22:14:05 IST with a
one-minute range on either side.

**0:40–1:25 · FE.** Analyze the case, show the cached-claim label and
highlight the exact source row.

## 3. Calibration, alerts and review

The possible camera-order conflict clears when the calibration is enabled.
The blurry frame needs a manual time entry. The repeated V-03 scan is
reviewed as a possible double tap.

**1:25–2:35 · RE → FE.** Toggle calibration, save a rejection on the V-03
alert and show the blurry still's manual-time status.

## 4. Ask for the next record

The visitor-card register, dhaba CCTV and telecom records are the top three
draft requests. Each request lists the claims it addresses and its score
components. The telecom draft leaves the subscriber identifier for
verification by an authorised reviewer.

**2:35–3:15 · RE.** Open the three drafts and show a score breakdown.

## 5. What we measured

| Cached PC-14 measure | Result |
| --- | --- |
| Matching claim spans | 18 of 18 |
| Matching verdicts | 18 of 18 |
| Planted contradictions found | 5 |
| False claim contradictions | 0 |

The [saved evaluation](evaluation.json) also records the flagged V-03 timeline
alert and the manual-time requirement for the blurry frame. Both tested local
models exceeded the latency target in the live benchmark. The demo uses the
bundled claim annotations.

**3:15–4:05 · DT → AI.** Explain which numbers come from cached annotations
and what happened in the live model trials.

## 6. Export and discuss

Show the reviewed JSON or PDF with evidence hashes and limitations.
Ask mentors which evidence requests they would send first.

**4:05–4:40 · BE → PM.** Export the reviewed PDF and close with the open
question about who operated PC-14.

## Timed Q&A

Allow 25 seconds per answer. Role owners follow the development plan.
Use the [rehearsal record](rehearsal.md) to record both runs.

| Question | Owner | Answer |
| --- | --- | --- |
| Does a login identify the person at the keyboard? | RE | The log identifies the account. The other records leave the operator's identity open, and the finding shows what independent evidence could help. |
| What happens if the camera text is unreadable? | FE | The reviewer opens the original still. If they can independently confirm the time, a manual entry records the time and reviewer in the audit trail. |
| What does 18 of 18 measure? | DT | It measures the match to the synthetic answer key using cached claim spans and deterministic verdicts. The V-03 timeline alert is tracked separately. |
| What happens when the local model times out? | AI | The bundled demo runs on cached annotations with Ollama closed. The workspace and report label those claims. |
| What happens if the presenting laptop or PDF renderer fails? | BE | Use the second laptop with the same build or play the backup video. JSON export works independently of PDF rendering. |
| Can we bring the prepared prototype to the event? | PM | The team is waiting for the organiser's written confirmation of the permitted advance work and package format. |
