# Counting characters in a display name

## Request

> Review this rule in quick, one-shot mode. A profile needs a display name of up to 30 characters and an optional bio of up to 160. Save writes both fields to the server.

## Quick reply

Assuming the form and server both count grapheme clusters, 29 letters and 🇯🇵 should save. Add one letter and the name should fail without replacing the saved profile. Check the bio at 160 and 161 characters too. I reviewed only the rule.

<details>
<summary>Boundary tests for the form and server</summary>

| Input | Expected |
|---|---|
| Empty name, valid bio | Identify the missing name and retain the draft bio. |
| 29 letters followed by 🇯🇵, empty bio | Save and reload the same name. |
| 30 letters followed by 🇯🇵 | Reject the change and focus the name field with its error. |
| Valid name, bio of 160 then 161 letters | Accept 160. Reject 161 and retain the last saved bio. |

A flag has two code points. These cases distinguish a grapheme counter from a code point counter.

</details>

## If the rule already specifies grapheme clusters

Skip the assumption. Send the boundary cases straight to the test plan. No question is needed.
