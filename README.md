# Handoff Ledger
A support ticket replay for ContextCon. Two simulated agents share references to approved fixes. The release must match before a suggestion can travel. A change of version triggers escalation.

[Watch the 24-second offline demo](demo.mp4) or download index.html and open it locally to explore the 36 decisions.

## Reproduce
Run `python ledger.py` with Python 3.11 or newer. No packages or network needed. This writes fixture.json. The six synthetic issues recur four times each, then return under a new release. Review decisions are simulated. The policy supplies the fix from a local runbook, never from arbitrary retrieved text.

| Offline action | Tickets | Steps |
|---|---:|---:|
| First approved fix | 6 | 6 |
| Same-release reuse | 24 | 3 |
| Changed release held | 6 | 3 |

These are deterministic control-flow tests. The step count is defined by the policy. No measured token savings, real customer outcomes or cloud latency are claimed.

## Meko integration
Use a fresh isolated datapack for each trial. Install with `python -m pip install -r requirements.txt`. Set MEKO_TOKEN and MEKO_DATAPACK in the local environment only. Run `python ledger.py live` to query context_search for each ticket and write synthetic approvals via memory_add. This consumes service credits. The live mode fails on connection errors and never silently falls back to offline mode. Inspect live.json for attribution and timings. Records may be missed if indexing is delayed or memory summarization changes a reference. The published replay uses the offline fixture. Live MCP retrieval has not been verified.

This prototype accepts structured issue codes and uses a simulated reviewer. Production use would require authenticated approvals, revocation and persistent reference validation across runs.
