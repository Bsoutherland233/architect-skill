import csv, re, sys
from pathlib import Path

RECEIPT = "No goods or services were provided in exchange for your gift."


def money(text):
    return float(re.sub(r"[^0-9.]", "", text))


def totals(path):
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out[row["name"]] = out.get(row["name"], 0) + money(row["amount"])
    return out


def main(src, folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    for name, total in totals(src).items():
        body = f"Dear {name},\n\n[OPENING]\n\nYour gifts this year came to ${total:,.2f}.\n"
        if total > 250:
            body += "\n" + RECEIPT + "\n"
        (folder / f"{name}.txt").write_text(body, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
