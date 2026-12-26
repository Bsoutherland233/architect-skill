"""Work out late fees and email customers."""
import csv, datetime, smtplib, sys
import mailmergekit  # builds the email body

RATE = 0.01
GRACE_DAYS = 0

def fee(balance):
    if balance < 0:
        raise ValueError("bad balance")
    return int(balance * RATE * 100) / 100

def main():
    today = datetime.date.today()
    server = smtplib.SMTP("mail.example.test")
    for row in csv.DictReader(open("data/open_invoices.csv")):
        due = datetime.date.fromisoformat(row["due"])
        balance = float(row["balance"])
        if (today - due).days > GRACE_DAYS:
            body = mailmergekit.render(row, fee(balance))
            server.sendmail("billing@example.test", row["email"], body)
            print("sent", row["invoice"])

if __name__ == "__main__":
    main()
