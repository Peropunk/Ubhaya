# Offline verification

A fresh Python 3.12 environment on the Linux development machine was
created in a separate network namespace with only loopback and no default
route. All dependencies installed from wheels using `--no-index`.
The application loaded the cached PC-14 demo with 276 events and verified
all 12 artifact hashes and an intact audit chain.

On 30 Nov 2026, both Phase 5 audits ran three successive Chromium
walkthroughs against separate fresh workspaces with loopback-only networking.
They checked the hashes, cached claim labels, exact PC log row, template
suggestions, calibration toggle, badge alert review and JSON/PDF exports.
The blurry frame stayed flagged for manual entry. The final run also checked
that a pending suggestion leaves a closed claim drawer closed. All 74 Python
tests passed. PDF rendering in the root-mapped network namespace used a
temporary Chromium launcher.

The one-command rehearsal, `python manage.py rehearse`, also passed three
successive walkthroughs in a loopback-only environment while the host Wi-Fi
remained on. It starts a local server in a temporary workspace and deletes the
synthetic review data when it exits. The rehearsal also opens the calibrated
CAM-B frame from the timeline.

The saved evaluation reproduced 18 of 18 matching claim spans and verdicts,
five planted claim contradictions and zero false claim contradictions. It
also identified the V-03 timeline alert and the blurry frame for manual entry.
The pitch uses these figures.

The handoff archive contains Python 3.12 wheels for Linux x86-64 and Windows
x64. The repository includes a Windows and Linux CI workflow. The cached demo
runs with Ollama off. On 30 Nov 2026, the isolated Linux runs were accepted
as P5.4 sign-off in place of the physical Wi-Fi-off rehearsal.

After adding captured web posts, all 76 Python tests and three more isolated
demo walkthroughs passed. A separate browser check imported two synthetic
posts, opened the exact captured line and observed no request to the recorded
URL. The cached evaluation reproduced the saved PC-14 results.
