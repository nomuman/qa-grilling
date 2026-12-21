# Reviewing a user journey

Pick a representative task, then follow it through interruption and recovery. Use the checks that can change a requirement or test. If the evidence already settles a question, record the expected behavior.

## What counts as success?

Name the actor, the record that changes, the source of truth and the point at which the user sees success. Check a secondary entry point. A form and an import may enforce different limits on the same field. Compare missing, invalid and boundary values in the client and service, including the unit used to count them.

## What survives an interruption?

Compare the visible state, queue, cache, permanent record and dependent files. Interrupt just before and after the commit. A timeout leaves the outcome unknown until the caller reconciles with the service.

- Retry the same request, then start an intentional new action. Check the number of stored results and downstream effects.
- Edit the same item from two sessions, complete the older request last and look at both screens.
- Navigate away or cancel during a write. Reopen after a restart or deletion. Identify stale data, orphaned files and work that may still complete.
- Identify who owns retries, how they stop, and what the person can safely do next.

## Who can see or change the result?

Check the acting account and its permissions when a request starts and again when the change takes effect. Trace default visibility, derived data, external processing, analytics, diagnostics, export, deletion and backup retention where applicable. Treat incoming content as untrusted. Describe required protections and observable results without exposing payloads or personal details.

## Can the person finish and recover?

Try the task by keyboard and with a screen reader. Check names, roles, states, focus recovery, captions, time limits, touch targets, enlarged text, contrast and cues beyond color or motion. A blocked task has the same consequence regardless of input method.

Check the longest translation, writing direction, Unicode boundaries, locale and time zone where they affect the rule. Pay attention to dates crossing midnight, daylight saving changes, expiry and clock differences. Confirm the action's target is still clear before an irreversible change.

## What happens under load or after an update?

Use a slow dependency, a constrained device or a large dataset where timing or resource limits affect behavior. Look for work that persists after failure. Compare old and new clients against the same saved data, interrupt a migration and consider rollback after a write. Check the release signal that would justify stopping a rollout.

## How could someone verify it?

Describe the smallest repeatable test with a visible outcome. Identify any clock, queue, dependency or permission the test must control. If support must distinguish a failed request from a lost reply, use a scoped operation reference, status, attempt count and commit outcome. Keep diagnostics free of private content. State what remains unverified.
