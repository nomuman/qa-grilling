# Asking about an unresolved decision

Use this guide only in interactive mode. In one-shot mode, or when asked to use your judgment, state your recommended default as an assumption and finish the review.

## Is a question necessary?

| Evidence | Response |
|---|---|
| A spec, test or contract already answers it | Give the acceptance check. |
| Two requirements contradict each other | Quote the conflicting rules briefly and explain what breaks. |
| A missing source could settle it | Look for the source within scope, or record the verification gap. |
| Either option has a small, recoverable cost | Pick a default and mark the assumption. |
| A reachable P0/P1 outcome depends on a product choice | Ask about the most consequential choice. |

Ask P0 before P1. For a tie, choose the decision that settles the most other cases. If an apparently minor choice changes a public contract or commits an irreversible action, reassess its impact first.

## One turn

> A device can come online with edits to a note someone deleted elsewhere. I recommend keeping the edits as a private draft. That lets the author recover the text while keeping the shared note deleted. Should we keep that draft?

Then wait. Skip questions about storage limits, analytics or UI wording unless the answer changes this decision. A single sentence with several unrelated choices still asks several questions.

## Carry the answer forward

Record the decision, who made it, the affected requirement and the check it changes. If the answer is “keep a draft”, check that the draft survives a restart and stays out of the shared notebook.

Stop when the remaining work consists of tests, known defects or documented assumptions. If the user stops early, preserve the decision ledger, open high-risk choices and remaining gaps. Do not mark the review complete.
