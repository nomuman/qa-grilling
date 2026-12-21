# Where to interrupt an operation

Pick a behavior, an outcome to protect and a reachable event. Change the timing of that event around the point where the operation takes effect. Keep only the cases that change what should happen or how to verify it.

## A reply goes missing

A person taps Post. The app queues the video, the server saves it, and the timeline refreshes. One tap should create at most one post.

| Event | What might disagree | What to verify |
|---|---|---|
| Offline before the server saves | The queue still shows a pending upload | Retrying can finish the original operation. |
| Offline after the save, before the reply | The timeline shows a post but the queue still shows a retry | Each retry returns the same post without creating a second one. |
| App exits before it records success | A restarted worker finds an unfinished item | The original operation ID survives and resolves to the same post. |
| Account changes while a retry waits | The queue belongs to the old account, the screen to the new one | No video or progress appears under the new account. |

Trace the longest plausible failure chain. A lost reply followed by a restart can lose the operation ID. A retry with a fresh ID then looks like a new post. Showing a spinner for longer cannot fix that.

## Change the condition

- For ordering, compare a stale response arriving before and after a newer edit.
- For permissions, revoke access before the write and again while a cached result is visible.
- For migration, try an old reader after a new writer, then restore the previous release with the new data still present.
- For recovery, cancel after a partial write and resume with less storage or an expired session.

Draw states only where an observer, owner or allowed action changes. Stop adding combinations once the same rule and test cover them.
