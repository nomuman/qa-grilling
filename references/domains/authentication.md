# Authentication and accounts

- Interrupt signup, let verification expire and repeat the flow on a second device. Check which account owns the session after a password reset, single sign-on, linking or unlinking.
- Sign out, change roles or delete the account during a background write. Verify access at commit and check cached views after a different account signs in.
- Compare the export and deletion rules for pending records, linked accounts and remaining sessions.
