"""Check a finished best-practices sheet against the tool folder. Python standard library only.

python sheet.py <sheet.json or - for standard input> <tool folder>

It only reads and never saves a file. It exits 1 with one STOP line for each problem. Or it prints the answer to
"Can you use it now?", the colors, the counts, and one summary line, and exits 0. A new idea has only cards. It never prints a quote or a line from the tool's files.
"""
import json, re, sys
from pathlib import Path, PurePosixPath, PureWindowsPath

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import list_places
from list_places import private_plain_name
from plain_text import level

SIZES = {"small", "one tool", "system"}
# The color test in references/walk-through.md. The AI names the line that fits, and this picks the color.
TESTS = {"private data": "red", "outside text": "red", "no yes": "red", "rules differ": "red", "wrong result": "red",
         "caught by code": "yellow", "bad example": "yellow", "missing rule": "yellow", "needs a test": "yellow", "worth adding": "yellow", "cleanup": "blue"}
EXTRAS_ONLY = ("bad example", "worth adding", "cleanup")
SAFETY = ("private data", "outside text", "no yes")
ONCE = SAFETY + EXTRAS_ONLY
PARTS = ("comes in", "keeps", "goes out", "works out")
BY_PART = set(TESTS) - set(ONCE)
LOOKS = ("missing or odd", "orders in text", "two rules, one case", "copied by AI", "written over or lost",
         "done twice", "let pass", "a person's yes", "private details", "access it should not have")
ANSWERS = {"Has it", "Needs it", "Not needed", "Couldn't check"}
PLAIN = list_places.SETTINGS | list_places.NAMED | {".txt", ".properties", ".rst", ".markdown", ".html", ".htm", ".css", ".jsx", ".tsx"}
# The ones people look up by name. If a tool needs one, the first page says so, in this order, four at most.
NAMES = {17: "golden set (made-up test cases with approved answers)", 19: "evals (the old and new version on the same cases)",
         3: "schema (a list of what each record must have)", 7: "linter (code that checks the result and stops)",
         23: "hook (a step the app runs by itself)", 8: "pinned versions", 20: "repeat runs"}
# Things to add, not problems. A small tool gets two cards of these at most, not counting red ones.
EXTRAS = {3, 7, 8, *range(16, 24), 26, 27, 28}
SCRIPT_FIELDS = ("does", "in_out", "breaks", "improve")


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def has_words(value, minimum=3):
    return isinstance(value, str) and len(value.split()) >= minimum


def read_text(path):
    """UTF-8, or the older Windows kind that Word can save a plain text file in."""
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def split_rel(raw):
    """Split a relative path safely, rejecting absolute paths and .. before touching disk."""
    if not isinstance(raw, str) or not raw.strip() or "\x00" in raw:
        return None, "needs a file path inside the tool folder"
    if (
        raw.startswith(("/", "\\"))
        or Path(raw).is_absolute()
        or PurePosixPath(raw).is_absolute()
        or PureWindowsPath(raw).is_absolute()
        or PureWindowsPath(raw).drive
    ):
        return None, "path cannot be an absolute path; use a path inside the tool folder"
    raw_parts = re.split(r"[/\\]", raw)
    if ".." in raw_parts:
        return None, "path cannot use .. to leave the tool folder"
    parts = [p for p in raw_parts if p and p != "."]
    if not parts:
        return None, "needs a file path inside the tool folder"
    return parts, None


def proof_path(root, raw, listed):
    """Return a safe, readable file path for a proof, or an error message without opening it."""
    parts, err = split_rel(raw)
    if err:
        return None, err
    if any(list_places.CLOSED.search(p) for p in parts):
        return None, "points to a closed or private file and cannot be read"
    cur = root
    for part in parts:
        cur = cur / part
        if cur.is_symlink() or (hasattr(cur, "is_junction") and cur.is_junction()):
            return None, "path cannot use a link"
    try:
        resolved = cur.resolve()
        resolved.relative_to(root)
    except (OSError, ValueError):
        return None, "path has to stay inside the tool folder"
    if not cur.is_file():
        return None, "file was not found in the tool folder"
    if resolved in listed:
        return resolved, None
    if cur.suffix.lower() in PLAIN:
        if any(private_plain_name(part) for part in parts):
            return None, "points to a closed or private file and cannot be read"
        try:
            if cur.stat().st_size < list_places.BIG:
                return resolved, None
        except OSError:
            return None, "could not check the file"
        return None, "file is too big to read"
    return None, "file is not a readable code or plain text file"


def check_proof(proof, label, root, listed, cache):
    if not isinstance(proof, dict):
        return [f"{label}: each proof has to be an object with file and quote"]
    bad = []
    path, err = proof_path(root, proof.get("file"), listed)
    if err:
        bad.append(f"{label}: proof {err}")
    quote = proof.get("quote")
    clean = level(quote) if isinstance(quote, str) else ""
    if not isinstance(quote, str) or len(clean) < 8:
        bad.append(f"{label}: proof quote needs at least 8 characters")
    if bad:
        return bad
    if path not in cache:
        try:
            cache[path] = level(read_text(path))
        except OSError:
            return [f"{label}: could not read the proof file"]
    if clean not in cache[path]:
        return [f"{label}: proof quote was not found in the file"]
    return []


def check_proofs(proofs, label, root, listed, cache):
    if not isinstance(proofs, list):
        return [f"{label}: proof has to be a list"]
    bad = []
    for proof in proofs:
        bad.extend(check_proof(proof, label, root, listed, cache))
    return bad


def check_rows(rows, cards, size, root, listed, cache, linked):
    if not isinstance(rows, list):
        return ["rows has to be a list"], {}
    bad, seen = [], set()
    counts = {a: 0 for a in ANSWERS}
    extra = set()
    valid_cards = isinstance(cards, list)
    card_count = len(cards) if valid_cards else 0
    for idx, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            bad.append(f"row at position {idx} has to be an object")
            continue
        n = row.get("n")
        if not is_int(n) or not 1 <= n <= 28:
            label = f"row at position {idx}"
            bad.append(f"{label}: n has to be a whole number from 1 to 28")
        else:
            label = f"row {n}"
            if n in seen:
                bad.append(f"row {n} appears more than once")
            seen.add(n)
        ans = row.get("answer")
        if not isinstance(ans, str) or ans not in ANSWERS:
            bad.append(f"{label}: answer has to be Has it, Needs it, Not needed, or Couldn't check")
        else:
            counts[ans] += 1
        if not has_words(row.get("why")):
            bad.append(f"{label}: why needs at least three words")
        if "proof" in row:
            proofs = row["proof"]
            bad.extend(check_proofs(proofs, label, root, listed, cache))
            if ans == "Has it" and proofs == []:
                bad.append(f"{label}: Has it needs at least one proof")
        elif ans == "Has it":
            bad.append(f"{label}: Has it needs at least one proof")
        if ans == "Needs it":
            card = row.get("card")
            if not valid_cards:
                if not is_int(card) or card < 1:
                    bad.append(f"{label}: Needs it needs a card number")
            elif not is_int(card) or not 1 <= card <= card_count:
                if card_count == 0:
                    bad.append(f"{label}: Needs it points to a card, but the cards list is empty")
                else:
                    bad.append(f"{label}: Needs it needs a card number from 1 to {card_count}")
            else:
                linked.add(card)
                if cards[card - 1] != "red" and is_int(n) and n in EXTRAS:
                    extra.add(card)
        elif isinstance(ans, str) and ans in ANSWERS and "card" in row:
            bad.append(f"{label}: only Needs it rows can have a card")
    missing = sorted(set(range(1, 29)) - seen)
    if missing:
        bad.append(f"missing row numbers: {', '.join(map(str, missing))}")
    if size == "small" and len(extra) > 2:
        bad.append("too many cards that add something: a small tool gets two at most, so keep the ones a real mistake calls for")
    return bad, counts


def check_answer(entry, label, cards, linked, look=False, way=False):
    choices = ("card", "fine", "couldn't check") if look else ("card", "fine")
    answers = [key for key in choices if key in entry]
    fields = {"name", "case"} if look else {"at"}
    if len(answers) != 1 or set(entry) - set(choices) - fields - {"proof"}:
        return [f"{label}: give one answer from {', '.join(choices)}"]
    key = answers[0]
    if key == "card":
        numbers = entry[key] if isinstance(entry[key], list) else [entry[key]]
        if not numbers or not all(is_int(n) and 1 <= n <= len(cards) for n in numbers):
            return [f"{label}: give one or more card numbers from the cards list"]
        if way and any(cards[n - 1]["test"] in EXTRAS_ONLY for n in numbers):
            return [f"{label}: a way past a check needs a card about the check"]
        linked.update(numbers)
    elif not has_words(entry[key], 5):
        return [f"{label}: {key} needs at least five words"]
    elif way and not entry.get("proof"):
        return [f"{label}: fine needs proof of who and why, or that no one gets past a check"]
    return []


def check_looks(looks, cards, linked, root, listed, cache):
    if not isinstance(looks, list):
        return ["looks has to be a list"]
    bad, seen = [], set()
    for n, look in enumerate(looks, 1):
        name = look.get("name") if isinstance(look, dict) else None
        if not isinstance(name, str) or name not in LOOKS:
            bad.append(f"look {n}: unknown name {name!r}")
            continue
        if name in seen:
            bad.append(f"{name}: answered more than once")
        seen.add(name)
        bad.extend(check_answer(look, name, cards, linked, look=True))
        bad.extend(check_proofs(look.get("proof", []), name, root, listed, cache))
        if name == "two rules, one case" and "fine" in look and not has_words(look.get("case"), 8):
            bad.append(f"{name}: case needs at least eight words")
    bad.extend(f"{name}: no answer in looks" for name in LOOKS if name not in seen)
    return bad


def check_places(entries, found, cards, linked, root, listed, cache):
    places = {f"{file}:{line}" for _, file, line, _ in found}
    ways = {f"{file}:{line}" for kind, file, line, _ in found if kind == list_places.WAY}
    bad, seen = [], set()
    if not isinstance(entries, list):
        bad.append("places has to be a list")
        entries = []
    for n, entry in enumerate(entries, 1):
        at = entry.get("at") if isinstance(entry, dict) else None
        if not isinstance(at, list) or not at:
            bad.append(f"places entry {n}: at has to be a list of one or more file:line names")
            continue
        for place in at:
            if not isinstance(place, str) or place not in places:
                bad.append(f"{place!r}: not on the list of places")
            elif place in seen:
                bad.append(f"{place}: answered more than once")
            else:
                seen.add(place)
        locations = [p for p in at if isinstance(p, str)]
        label = ", ".join(locations)
        bad.extend(check_answer(entry, label, cards, linked, way=bool(ways.intersection(locations))))
        bad.extend(check_proofs(entry.get("proof", []), label, root, listed, cache))
    bad.extend(f"{place}: no answer in places" for place in sorted(places - seen))
    return bad


def check_scripts(scripts, not_read, code_files):
    bad = []
    nr_ok = is_int(not_read) and not_read >= 0
    if not nr_ok:
        bad.append("not_read has to be a whole number, 0 or more")
    if not isinstance(scripts, list):
        bad.append("scripts has to be a list")
        return bad
    seen = set()
    for idx, item in enumerate(scripts, 1):
        if not isinstance(item, dict):
            bad.append(f"script at position {idx} has to be an object")
            continue
        parts, err = split_rel(item.get("file"))
        if err:
            label = f"script at position {idx}"
            bad.append(f"{label}: {err}")
        elif any(list_places.CLOSED.search(p) for p in parts):
            label = f"script at position {idx}"
            bad.append(f"{label}: points to a closed or private file")
        else:
            rel = "/".join(parts)
            label = f"script {rel}"
            if rel not in code_files:
                bad.append(f"{label} is not a code file in the tool folder")
            elif rel in seen:
                bad.append(f"{label} is listed more than once")
            else:
                seen.add(rel)
        for field in SCRIPT_FIELDS:
            if not has_words(item.get(field)):
                bad.append(f"{label}: {field} needs at least three words")
    if nr_ok:
        covered = len(seen) + not_read
        total = len(code_files)
        if covered < total:
            bad.append(f"scripts and not_read cover {covered} of {total} code files; {total - covered} left out")
        elif covered > total:
            bad.append(f"scripts and not_read add up to {covered}, which is more than the {total} code files found")
    return bad


def check_cards(cards):
    """Returns (problems, one color for each card)."""
    if not isinstance(cards, list):
        return ["cards has to be a list"], None
    bad, tests, names, parts = [], [], set(), {}
    for n, card in enumerate(cards, 1):
        if not isinstance(card, dict) or set(card) - {"part"} != {"item", "test"}:
            bad.append(f"card {n} needs two parts: item, a short name, and test, the line of the color test that fits. Leave the color out")
            continue
        if not isinstance(card["item"], str) or not card["item"].strip():
            bad.append(f"card {n} needs a short name")
        elif level(card["item"]).lower() in names:
            bad.append(f"card {n} has the same name as another card")
        else:
            names.add(level(card["item"]).lower())
        if not isinstance(card["test"], str) or card["test"] not in TESTS:
            bad.append(f"card {n}: test has to be one of: {', '.join(TESTS)}")
        else:
            test = card["test"]
            tests.append(test)
            part = card.get("part")
            if test in BY_PART and part not in PARTS:
                bad.append(f'card {n}: a "{test}" card needs its part: {", ".join(PARTS)}')
                continue
            if test in SAFETY:  # each leak and each wrong send keeps its own card and its own yes
                continue
            group = part if test in BY_PART else test
            if group in parts:
                other, earlier = parts[group]
                if group == "works out" and TESTS[test] == TESTS[earlier] == "red":
                    continue
                why = f'only one card can be "{group}"' if group in ONCE else f'one card for "{group}"'
                bad.append(f"{why}. Put cards {other} and {n} together.")
            else:
                parts[group] = (n, test)
    return bad, None if bad else [TESTS[t] for t in tests]


def answer(colors, idea=False):
    """What the first page has to say: the answer, each color, and the counts."""
    many = [colors.count(c) for c in ("red", "yellow", "blue")]
    lines = [] if idea else [f"Can you use it now? {'Not yet' if many[0] else 'Yes'}."]
    if colors:
        lines.append("Colors: " + ", ".join(f"{n} {c}" for n, c in enumerate(colors, 1)) + ".")
    return lines + [f"Counts: {many[0]} must fix first, {many[1]} fix soon, {many[2]} small cleanup."]


def check(sheet, folder):
    """Check one sheet against one tool folder. Returns (problems, summary_line)."""
    if not isinstance(sheet, dict):
        return ["the sheet has to be a JSON object"], ""
    size = sheet.get("size")
    if size == "idea":
        return check_cards(sheet.get("cards"))[0], ""
    root = Path(folder)
    if not root.is_dir():
        return ["the tool folder was not found"], ""
    root = root.resolve()
    bad = []
    if not isinstance(size, str) or size not in SIZES:
        bad.append("size has to be small, one tool, or system")
    card_bad, cards = check_cards(sheet.get("cards"))
    bad.extend(card_bad)
    closed, big = [], []
    listed_files = list(list_places.files(root, closed, big))
    listed_resolved = {p.resolve() for p in listed_files}
    code_files = {p.relative_to(root).as_posix() for p in listed_files if p.suffix in list_places.CODE}
    linked, cache = set(), {}
    row_bad, counts = check_rows(sheet.get("rows"), cards, size, root, listed_resolved, cache, linked)
    bad.extend(row_bad)
    bad.extend(check_scripts(sheet.get("scripts"), sheet.get("not_read"), code_files))
    found = list_places.list_places(root)[0]
    items = sheet["cards"] if cards is not None else []
    bad.extend(check_places(sheet.get("places"), found, items, linked, root, listed_resolved, cache))
    bad.extend(check_looks(sheet.get("looks"), items, linked, root, listed_resolved, cache))
    if cards is not None:
        for n, card in enumerate(sheet["cards"], 1):
            if n not in linked and card["test"] not in EXTRAS_ONLY:
                bad.append(f"card {n}: no row, place or look points to it")
    if bad:
        return bad, ""
    needed = {row["n"] for row in sheet["rows"] if row["answer"] == "Needs it"}
    for n, card in enumerate(items, 1):
        if n in linked or card["test"] != "worth adding":
            continue
        for row, description in NAMES.items():
            name = description.split(" (")[0]
            pattern = r"evals?\b(?!\()" if name == "evals" else name + r"\b"
            if row not in needed and re.search(rf"\b{pattern}", level(card["item"]), re.I):
                bad.append(f"Card {n} asks for {name}, so row {row} must say Needs it.")
    if bad:
        return bad, ""
    could_not = counts["Couldn't check"]
    line = (
        f"Best practices: {counts['Has it']} in place, {counts['Needs it']} needed{' (all in the items above)' if counts['Needs it'] else ''}, "
        f"{counts['Not needed']} not needed, {could_not} couldn't be checked."
    )
    add = [words for n, words in NAMES.items() if n in needed][:4]
    if add:
        line += f" To add: {', '.join(add)}."
    if sheet["not_read"] > 0:
        line += f" Scripts not read: {sheet['not_read']}."
    return [], line


def read_sheet(source):
    try:
        raw = sys.stdin.buffer.read().decode("utf-8-sig") if source == "-" else Path(source).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        sys.exit("STOP: could not read the sheet")
    try:
        return json.loads(raw), None
    except json.JSONDecodeError:
        return None, raw


def repair(raw, data):
    """Two slips that change nothing get repaired, and each one is reported: a comma after the last entry, and an
    empty card number on a line that needs no card. Anything else still stops. Returns (sheet, what was repaired)."""
    done = []
    if data is None:
        def fix(m):
            if m[0] != "," or raw[:m.start()].rstrip()[-1:] in ("", "[", "{", ",", ":"):
                return m[0]
            done.append(f"an extra comma on line {raw.count(chr(10), 0, m.start()) + 1}")
            return ""
        try:  # text in quotes is matched first, so a comma inside it is left alone
            data = json.loads(re.sub(r'"(?:\\.|[^"\\])*"|,(?=\s*[}\]])', fix, raw))
        except json.JSONDecodeError:
            return None, []
    for row in data["rows"] if isinstance(data, dict) and isinstance(data.get("rows"), list) else []:
        if isinstance(row, dict) and "card" in row and row["card"] is None and row.get("answer") in ("Has it", "Not needed", "Couldn't check"):
            del row["card"]
            done.append(f"an empty card number on row {row.get('n')}")
    return data, done


def main(args):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if len(args) != 2:
        sys.exit("STOP: Give the sheet file (or - for standard input) and the tool folder.")
    data, repaired = repair(*reversed(read_sheet(args[0])))
    if data is None:
        sys.exit("STOP: the sheet is not valid JSON")
    idea = isinstance(data, dict) and data.get("size") == "idea"
    bad, line = check(data, args[1])
    if bad:
        sys.exit("\n".join(f"STOP: {b}" for b in bad))
    print("\n".join(answer(check_cards(data["cards"])[1], idea) + ([line] if line else [])))
    if repaired:
        print("Repaired: " + ", ".join(repaired) + ".")


if __name__ == "__main__":
    main(sys.argv[1:])
