# The upload succeeded but the reply was lost

## Request

> A person selects a video up to 500 MB. The app compresses and uploads it in the background, then shows it in the timeline. Review what happens if the connection drops before the reply arrives.

## Example one-shot review

**Retrying can create a second post.** Both a failed save and a lost reply leave the app showing “Retry”.

```text
Select → compress → queue → upload → server commits → app receives reply
                              │                │
                       no commit yet      reply lost
                              └─ same retry UI ─┘
```

**F1 · missing rule.** The spec leaves retry identity open. I could not check the API contract.

**A1 · proposed behavior.** Issue an operation ID when the user starts posting. Persist it with the account and reuse it for retries, including after a restart. A new post gets a fresh ID even if the file is identical.

| Event | Acceptance check |
|---|---|
| Connection drops before the commit | Retry saves one post. |
| Server saves the post but the reply is lost | Retry returns the saved post. The timeline contains one item. |
| The app exits after the commit | On relaunch, the pending job resolves to that same post. |
| Another account signs in | The pending video stays out of the new account. No retry runs as the second user. |
| The user deliberately posts the file again | The new operation creates a second post. |

The account check matters on every lookup. A request from a different account must never return the previous user's video.

**Evidence.** This example uses the supplied text and the mobile, media, API and offline references. The table describes tests to run. It contains no device or server results.

**Before release.** Drop the response after a confirmed commit, restart the app and compare post counts. Record a scoped operation reference, attempt number, commit status and visible result. Keep video content, account details and credentials out of the log.

## When to ask instead

In an interactive review, check existing retry and ownership rules first. If an unresolved choice could block posting after a restart, ask one question.

> If the app restarts before a reply arrives, should it resume the post when the same account returns? I recommend looking up the existing upload first, even if it adds a short wait.

If the product already specifies automatic recovery, test it. For a one-shot review, state the assumption and finish.
