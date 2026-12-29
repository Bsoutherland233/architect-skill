---
name: donor-letters
description: Builds year-end thank-you letters with each donor's total from the gift export.
---

# Donor Letters

1. Ask for the gift export (CSV with donor_id, name, amount, date).
2. Run `python scripts/letters.py <file> <output folder>`.
3. A refund is shown in parentheses and lowers the donor's total.
4. A donor who gave $250 or more in the year gets the tax receipt paragraph.
5. Write one warm opening sentence for each letter.
6. The director reads every letter, signs it, and mails it.
