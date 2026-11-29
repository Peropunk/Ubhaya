# UBHAYA handoff

The prototype follows the fictional PC-14 case from evidence intake to a
reviewed report. The Phase 6 candidate and these media use application
revision `45e824c`. Start with the [repository README](../../README.md)
to install from the bundled wheels and open the demo.

| Material | Purpose |
| --- | --- |
| [Pitch slides](pitch-slides.pdf) and [presenter notes](pitch.md) | Six slides, presenter cues and Q&A |
| [Rehearsal record](rehearsal.md) | Pitch timings, answer owners and team sign-off |
| [Offline verification](offline-verification.md) | Fresh loopback-only setup and three browser runs |
| [Evaluation](evaluation.json) | Cached extraction and verdict scores |
| [Model benchmark](model-benchmark.json) | Live latency measurements on this machine |
| [Short-prompt model rerun](model-benchmark-short-prompt.json) | Three additional timed trials |
| [Overlay results](overlay-results.md) | Readable frames and the manual entry case |
| [Organiser draft](organiser-draft.md) | Request for written advance-preparation rules |
| [Sample JSON report](sample-report.json) | Synthetic reviewed report |
| [Sample PDF report](sample-report.pdf) | Printable synthetic reviewed report |
| [Five-minute backup](backup-demo.mp4) and [transcript](backup-demo-transcript.md) | Narrated walkthrough using captures from the running demo |
| [Browser interaction clip](backup-demo.webm) | Short recording of the interactive demo path |

The cached demo has 18 adjudicated claims and 276 parsed events before any
manual time entry. The two clear camera overlays yielded timestamps. The
blurry still required manual entry. The report records the synthetic review
rejecting the repeated V-03 scan as a possible double tap.

All six original live extraction trials timed out. Three further trials
with a shorter prompt also timed out. The fallback scores describe the
bundled annotations and deterministic verdict engine.

The candidate was prepared for local handoff. The formal freeze, organiser
instructions, presenting-laptop playback, independent teammate setup and
two team rehearsals remain open. The isolated Linux rehearsal was accepted
for P5.4.

## P6.3 independent setup

A teammate who did not write the package starts from the extracted ZIP and
follows the [repository README](../../README.md). On a fresh run, the demo
should load 12 artifacts, three statements and 276 events. Verify all 12
hashes, open the PC-14 source row from a claim and export the reviewed report.

Record the teammate, ZIP filename and SHA-256, operating system, README
steps completed and any problem they had to solve. The clean Linux audit
already passed these checks. This record is for the teammate's own run.
