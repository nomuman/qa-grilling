# QA review

Start with the failure that changes a decision or blocks release. Use only the sections you need. Keep a small review in prose.

## Finding and acceptance check

For each distinct risk, describe the trigger, who is affected, the observed or possible consequence and the evidence for it. Name the priority and finding type. Put the proposed rule and its observable test together.

For example, if the server saved a post but the client missed the response, retry the same operation. The server should return the existing post and the timeline should contain one item. This is a proposed check until someone runs it.

## Decision ledger

Separate confirmed decisions from assumptions and unresolved choices. Give each an ID when several checks depend on it. Preserve open P0/P1 issues if the review stops.

## Traceability

For a larger change, use one row per distinct outcome. Link to the evidence instead of repeating it.

| Finding ID | Decision or assumption | Acceptance criterion | Test and status | Evidence |
|---|---|---|---|---|

## Evidence coverage

Record the host, skill version or commit and dirty state, depth, active domain packs and artifacts inspected. Use a short note for a single source.

| Artifact or environment | Verification class | What was observed | Gap or blocker |
|---|---|---|---|

Separate static/local, live-host/device/E2E, CI, release/production and blocked/unverified checks. A test plan alone is unverified.

## Release and recovery

If a failure can escape testing, give its detection signal, a recovery or rollback condition and who is affected while it persists. Prefer a scoped operation ID and status over raw logs. Include accepted risk only if someone explicitly accepted it.
