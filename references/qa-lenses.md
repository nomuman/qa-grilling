# Extended QA checks

Use a section when it can change an acceptance criterion. Start with the operation that can do the most harm.

## 1. Functional correctness

Reach the action from the main screen and a secondary entry point. Can either path report success with a required condition missing, or leave a derived total out of date?

## 2. State and transition validity

Draw the states a user or worker can actually reach. Repeat a transition, interrupt it halfway and deliver a late reply after cancellation. Which transitions should now be impossible?

## 3. Inputs and validation

Compare missing, empty and whitespace-only values with a wrong type or malformed input. Check where normalization occurs and whether the server enforces the same constraints as the client.

## 4. Boundaries and equivalence classes

Use a representative valid case, an empty case, and values on either side of each limit. Name the unit first. Thirty visible characters and thirty encoded bytes describe different inputs.

## 5. Data integrity

After a partial write, compare the primary record, dependent rows, files and cached totals. Look for an orphan, duplicate or stale reference that survives a refresh or deletion.

## 6. Persistence and durability

Stop during a save, reopen, then read from a second session. Which acknowledged values survive? Check transaction boundaries, cache loss, disk exhaustion and interrupted persistence.

## 7. Concurrency and race conditions

Have a second device, tab, background worker or administrator change the same object. Reverse the completion order. Which result wins, and what happens to the other edit?

## 8. Idempotency and repetition

Repeat a submission, callback or payment confirmation after losing a reply. Confirm one effect for the original operation, and a distinct effect for a deliberate new request.

## 9. Failure and partial failure

Compare failure before a write, after a write but before the reply, and after only one dependent write. Can the system tell which effects need repair?

## 10. Retry and recovery

Find every layer that retries. Check the combined attempt limit, backoff, expiry, lost credentials and the point where the user regains control. A retry needs a stopping condition.

## 11. Cancellation and interruption

Cancel or leave the screen as the server commits. Check the message shown on return, late completion and temporary files. Distinguish stopping the local wait from cancelling the operation.

## 12. Network and distributed behavior

Compare offline start, a stalled connection, network change and recovery. Include service lookup or handshake failure where relevant. Verify behavior under late, repeated and reordered delivery.

## 13. External dependencies

When a provider slows down, changes its response, rejects credentials or reaches quota, which part of the workflow still works? Check whether fallback data is identified as stale.

## 14. Lifecycle

Background, suspend, kill and restore the app, or refresh and reopen a browser tab. Compare the restored account, pending work, progress and visible result with the durable state.

## 15. Compatibility

Cross the oldest supported client with the current server and the newest reader with older data. Check unsupported capabilities and version errors on the relevant devices or browsers.

## 16. Migration

Use a representative historical record. Interrupt the migration, repeat it, then roll back after a new write. Compare counts, ownership and field values before and after.

## 17. Performance and latency

Measure cold start and repeated use with a slow device, a large data set or a slow dependency. Record time to the first usable action as well as completion.

## 18. Memory and resource use

Repeat a large import or media preview. Track peak memory and what remains after closing. Check retained listeners, file handles, duplicate buffers and full-file reads.

## 19. CPU, thermal, battery and bandwidth

Run a sustained operation on battery or metered data. Check polling, retries, wakeups and work left running after the user leaves. Observe when thermal limits change the result.

## 20. Storage and quotas

Start just below the required free space or quota. Include temporary copies, cache eviction and per-account limits. Make sure failure frees enough space for recovery.

## 21. Authentication

Expire the session during a write. Follow refresh failure, logout, and sign-in as another user. What happens to pending tasks and locally stored results?

## 22. Authorization

Compare the owner's access with a recipient's after a role change or revocation. Confirm that the service and cached views both honor the current scope.

## 23. Security and abuse

Identify where untrusted input reaches a parser, path, external fetch or privileged action. Check the documented validation, authorization, rate limits and replay rules at that boundary.

## 24. Privacy and data governance

Trace collection, default audience, sharing, export, retention and deletion. Include logs, diagnostics, backups and analytics when they hold copies. Record which copies can outlive the original.

## 25. Accessibility

Finish the core task by keyboard and with a screen reader. Check names, states, focus after errors and dialogs, enlarged text, contrast, motion settings and cues beyond color.

## 26. Internationalization and localization

Try a long translation, a right-to-left locale where supported, and a mixed-script name. Compare plural forms, sorting, numeric and currency formats, input and truncation.

## 27. Date, time and timezone

Cross midnight, a clock change or leap day. Compare the user's calendar and time zone with the server's. Distinguish an instant, a local date and a recurring local time.

## 28. UX and human error

Tap twice, go back during a wait, and return after a failure. Can someone tell what finished, what was retained and which action is safe to take next?

## 29. Expectation, trust and user control

Before a public or costly action, ask what a person would expect to happen and who would see it. Compare the preview, actual result and controls for changing that choice.

## 30. Destructive actions and reversibility

Change the target while confirmation is open. Check which version is deleted, overwritten or sent. Verify partial completion, repeated confirmation and any promised undo window.

## 31. Observability and diagnostics

Use a scoped operation ID to distinguish an unstarted request, a failed attempt and a committed write with a missing reply. Verify that diagnosis needs no user content or credentials.

## 32. Supportability

Can support identify a failed action from a safe reference and explain its state? Confirm the recovery path is authorized, auditable and safe to repeat.

## 33. Rollout and rollback

Mix feature flag states, old and new clients, and a rollback after writes. Define a stop signal and check whether earlier readers can handle data already stored.

## 34. Analytics and experimentation

Compare attempted, completed and failed actions across platforms. Check duplicate events, consent, experiment assignment and whether a retry can be counted as another conversion.

## 35. Testability

Find the clock, random choice, background job or external result that controls the outcome. Identify how a test could fix its value and observe the final state reliably.

## 36. Operations and maintenance

Follow a stalled queue, a repeatedly failing item and a replay after a configuration change. Check backlog visibility, credential rotation and a recovery path that preserves other work.

## 37. Content and moderation

Follow a reported, blocked, edited or deleted item through search results and shared views. Check whether moderation changes visibility everywhere and handles oversized or empty content.

## 38. Dependency and contract drift

Try a documented response with a missing optional field, a new enum value, reordered entries or a delayed callback. Which assumptions are guaranteed by the contract?
