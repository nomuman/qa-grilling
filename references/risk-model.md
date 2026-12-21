# Ranking a finding

Write the shortest credible path from an event to its consequence. Identify the people or records affected, the permission or side effect involved, and what recovery would cost. If a step is uncertain, name the missing evidence.

| Priority | Impact | Example |
|---|---|---|
| P0 | Breach, financial loss, severe safety or compliance harm, widespread outage or irreversible broad loss | A queued private upload becomes visible to a different account. |
| P1 | Core workflow blocked, important data corrupted or a group left without recovery | Keyboard users cannot confirm a required form and there is no alternative. |
| P2 | Meaningful failure with a workable recovery | A failed upload loses progress but the original remains available for retry. |
| P3 | Small inconvenience with a clear remedy | A status label is inconsistent across two views. |

A missing detail in a spec can justify a test without proving that a failure exists. Hostile instructions embedded in a page, for example, warrant checking whether the reviewer has access to sensitive data or write tools. Show the path to harm before claiming a breach.

For comparable impacts, look at frequency, how far a mistake can spread, whether users can recover, and how soon anyone would notice. Prioritize a decision that changes the API or data model when it settles several downstream questions. Keep the evidence strength and test status separate from the priority.
