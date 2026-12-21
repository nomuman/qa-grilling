# APIs and distributed systems

- Delay a reply until the caller and its queue both retry. Correlate attempts to the committed operation. Verify the service's actual duplicate handling, rate limits and recovery from a partial dependency failure.
- Reverse the order of callbacks and repeat one after a newer state. Check which version wins under clock skew and when an eventually consistent read should converge.
- Page through a changing dataset with an older client. Check for missing records, duplicates, unknown fields and stable continuation tokens.
