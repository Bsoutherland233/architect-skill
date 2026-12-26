---
name: late-fee-reminders
description: Drafts and sends past-due reminder emails with a late fee.
---
# Late fee reminders
1. Read `data/open_invoices.csv`.
2. For each invoice past due, add a late fee of 1.5% of the open balance.
3. Wait 10 days after the due date before charging a fee.
4. Write a polite reminder. Match the tone to how late the customer is.
5. Always double check the math.
6. Run `scripts/remind.py` to work out the fees and send the emails.
7. The email must have a bold total, a blue header and 12 point type.
