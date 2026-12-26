"""Trips CSV (date,purpose,miles) to a table with a total. Stops on any bad row. Writes no files."""
import argparse, csv, datetime, sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")

def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            try:
                day = datetime.date.fromisoformat(r["date"])
                miles = Decimal(r["miles"])
            except (KeyError, TypeError, ValueError, InvalidOperation):
                sys.exit(f"row {n}: need date as YYYY-MM-DD and miles as a number")
            if not miles.is_finite():
                sys.exit(f"row {n}: miles must be a number")
            yield day, r["purpose"], miles  # negative miles are allowed: they correct an earlier trip

def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("path")
    p.add_argument("--rate", required=True, type=Decimal)
    a = p.parse_args(argv)
    if not a.rate.is_finite() or a.rate <= 0:
        sys.exit("rate must be more than zero")
    total = Decimal(0)
    for day, purpose, miles in rows(a.path):
        pay = (miles * a.rate).quantize(CENT, ROUND_HALF_UP)
        total += pay
        print(f"{day}  {purpose:<30} {miles:>8} {pay:>10}")
    print(f"TOTAL {total}")

if __name__ == "__main__":
    main()
