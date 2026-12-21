# Payments

- Follow one authorization, capture and refund through an authentication retry or a lost reply. Match each operation to the provider and server records. Repeating a step must not duplicate its effect.
- Deliver a callback late, twice or after cancellation. Check how an order without a payment, a payment without an order and a renewal race are reconciled.
- Compare currency, minor units and rounding across partial refunds, receipts and the remaining balance. Confirm support can trace the result without relying on the displayed status.
