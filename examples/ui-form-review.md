# Counting characters in a display name

## Request

> Review this rule in quick, one-shot mode. A profile needs a display name of up to 30 characters and an optional bio of up to 160. Save writes both fields to the server.

## Example response

**A name may fit on the screen and still be rejected on save.** The spec leaves the counting rule open. A flag emoji such as 🇯🇵 looks like one character and contains two Unicode code points.

**A1 · proposed rule.** Use the same count on the form and server. Reuse the product's existing rule if it has one. For this review, assume the limit counts grapheme clusters.

| Input | Expected under A1 |
|---|---|
| Empty name, valid bio | Keep the entered bio and identify the required field. |
| 29 letters followed by 🇯🇵, empty bio | Save successfully, then show the same name after reload. |
| 30 letters followed by 🇯🇵 | Reject the change. Associate the error with the name field and move focus there. |
| Valid name and 160, then 161 letters in the bio | Accept the first length and reject the second without overwriting the saved profile. |

Only the supplied rule was reviewed. The character counter, server and keyboard behavior still need to be checked.

## If the rule already specifies grapheme clusters

Skip the assumption. Send the boundary cases straight to the test plan. No question is needed.
