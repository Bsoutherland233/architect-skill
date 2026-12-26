---
name: mileage-log
description: Turns a list of trips into a mileage reimbursement table.
---
# Mileage log
1. Ask for the trips CSV and the rate to use. The person gives the rate. Never supply one.
2. Run `python scripts/build.py trips.csv --rate RATE`. It prints a table and a total.
3. If it stops, show the message and ask the person to fix the row.
4. Write one plain sentence that sums up the result. Copy the total from the script. Do no math yourself.
