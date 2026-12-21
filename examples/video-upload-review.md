# The upload succeeded but the reply was lost

## Request

> A person selects a video up to 500 MB. The app compresses and uploads it in the background, then shows it in the timeline. Review what happens if the connection drops before the reply arrives.

## Example one-shot review

**Retrying can create a second post.** The spec says when to show the post but leaves the retry rule open. The server may have saved the video even though the app still shows “Retry”.

```text
Select → compress → queue → upload → server commits → app receives reply
                              │                │
                       no commit yet      reply lost
                              └─ same retry UI ─┘
```

**F1 · missing rule.** The person sees the same failure in both cases. A fresh ID on every retry would make a second commit possible. The API contract was unavailable, so this remains a design risk.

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

> The app can restart after the server saves the video but before the reply arrives. I recommend looking up the original upload before retrying, which may add a short wait. Should the app resume that pending post automatically when the same account returns?

If the product already specifies automatic recovery, test it. For a one-shot review, state the assumption and finish.
