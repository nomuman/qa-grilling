# Offline and sync

- Edit the same item on two devices. Delete it on one while the other is offline. State which version is authoritative and how unsent edits can be recovered without reviving the deleted item.
- Replay queued changes out of order with an expired session, a new account or missing media. Keep ownership and dependent writes together. A pending write must never move to a different account.
- Restore after an upgrade with a stale cursor and unsent changes. Check retry order, local clock skew and convergence after the next full sync.
