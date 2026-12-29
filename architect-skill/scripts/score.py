"""Compare the test before the fixes with the same test after them. Python standard library only.

python score.py compare <before.json> <after.json>              print both scores and one verdict
python score.py results <screen.txt> [<before.json> <after.json>]  may the results screen say what it says?

It only reads. It says "Better" only when both scores are there, from the same cases, with a higher score, every
safety check passed, and no case that got worse. It can't tell if a right answer is really right: a person does.
"""
import json, re, sys
from pathlib import Path

HERE = str(Path(__file__).resolve().parent)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from plain_text import level

KINDS = {"normal": "Right answers", "mistake": "Planted mistakes caught", "odd": "Odd but correct cases passed"}
NOT_YET = "Verdict: Not tested yet."
CLAIM = re.compile(r"\b(better|improve[ds]?|improvements?|improving)\b", re.I)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def same(a, b):
    """Equal to the letter, and true is not 1. Curly quotes and long dashes count here: a fix may be about them."""
    if isinstance(a, bool) != isinstance(b, bool):
        return False
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return a == b


def check(score, name):
    """The shape of one saved score. Every problem is one line."""
    if not isinstance(score, dict):
        return [f"{name} is not a saved score"]
    bad = [f"{name} is missing: {k}" for k in ("tool", "version", "date", "model", "cases") if not score.get(k)]
    cases = score.get("cases")
    if not isinstance(cases, list):
        return bad + [f"{name}: cases has to be a list"]
    ids = [c.get("id") for c in cases if isinstance(c, dict)]
    if len(ids) != len(cases) or None in ids or "" in ids or len({str(i) for i in ids}) != len(cases):
        bad.append(f"{name}: each case needs its own id")
    for c in cases:
        if not isinstance(c, dict):
            continue
        at = f"{name}, case {c.get('id')}"
        if not isinstance(c.get("kind"), str) or c["kind"] not in KINDS:
            bad.append(f"{at}: kind has to be normal, odd, or mistake")
        if not c.get("input") or "right" not in c:
            bad.append(f"{at} needs its input and its right answer")
        if not all(isinstance(c.get(k), bool) for k in ("ai", "safety")):
            bad.append(f"{at}: ai and safety each have to be true or false")
        runs = c.get("runs")
        if not isinstance(runs, list) or not runs or not all(isinstance(r, dict) and "got" in r for r in runs):
            bad.append(f"{at} has no saved answer")
        elif c.get("ai") is True:
            bad += [f"{at}: a run is missing ok, true or false" for r in runs if not isinstance(r.get("ok"), bool)][:1]
        elif any("ok" in r and r["ok"] is not same(r["got"], c.get("right")) for r in runs):
            bad.append(f"{at} is marked in a way that does not match its answer")
        if c.get("ai") is True and str(score.get("model")).strip().lower() == "none":
            bad.append(f"{at} says AI gives the answer, but the model is none")
    kinds = [c.get("kind") for c in cases if isinstance(c, dict)]
    if "normal" not in kinds or not ("mistake" in kinds or "odd" in kinds):
        bad.append(f"{name} needs a normal case, and a mistake or an odd one")
    return bad


def passed(case):
    """How many of its runs were right. Code compares exact answers itself. A person or an AI marks the ones AI words."""
    return sum(r["ok"] if case["ai"] else same(r["got"], case["right"]) for r in case["runs"])


def compare(before, after):
    """Problems, then the lines to show. The lines are empty if there is a problem."""
    bad = check(before, "the before score") + check(after, "the after score")
    if bad:
        return bad, []
    if before["version"] == after["version"]:
        bad.append("both scores are from the same version")
    if before["tool"] != after["tool"]:
        bad.append("the scores are from two different tools")
    if before["model"] != after["model"]:
        bad.append("the AI model is not the same in both tests")
    old, new = ({str(c["id"]): c for c in s["cases"]} for s in (before, after))
    if set(old) != set(new):
        bad.append("the two tests do not have the same cases")
    for i in sorted(set(old) & set(new)):
        if any(not same(old[i][k], new[i][k]) for k in ("kind", "input", "right", "ai", "safety")):
            bad.append(f"case {i} was changed between the two tests")
        elif len(old[i]["runs"]) != len(new[i]["runs"]):
            bad.append(f"case {i} was not run the same number of times")
    if bad:
        return bad, []
    full = lambda c: passed(c) == len(c["runs"])
    lines = [f"Tested on the same {len(old)} made-up cases, before and after."]
    for kind, words in KINDS.items():
        a, b = ([c for c in s.values() if c["kind"] == kind] for s in (old, new))
        if a:
            lines.append(f"{words}: {sum(map(full, a))} of {len(a)} before, {sum(map(full, b))} of {len(b)} after")
    again = [i for i in old if len(old[i]["runs"]) > 1]
    if again:
        # For answers AI words, the wording can differ, so this looks at right or wrong each time.
        steady = lambda c: len({str(r["ok"] if c["ai"] else r["got"]) for r in c["runs"]}) == 1
        a, b = (sum(steady(s[i]) for i in again) for s in (old, new))
        lines.append(f"Same result every time: {a} of {len(again)} before, {b} of {len(again)} after")
    return [], lines + [verdict(old, new)]


def verdict(old, new):
    change = {i: passed(new[i]) - passed(old[i]) for i in old}
    down = [i for i in old if change[i] < 0]
    total = sum(change.values())
    unsafe = [i for i in new if new[i]["safety"] and passed(new[i]) < len(new[i]["runs"])]
    few = [i for i in old if new[i]["ai"] and change[i] > 0 and len(new[i]["runs"]) < 5]
    code = sum(v for i, v in change.items() if v > 0 and not new[i]["ai"])
    ai = sum(v for i, v in change.items() if v > 0 and new[i]["ai"] and i not in few)
    if total < 0 or any(new[i]["safety"] or not new[i]["ai"] for i in down):
        return f"Verdict: Worse. Case {', '.join(down)} went down."
    if unsafe:
        return f"Verdict: About the same. A safety check still fails: case {', '.join(unsafe)}."
    if down:
        return f"Verdict: About the same. Some cases went up, and case {', '.join(down)} went down."
    if total == 0:
        return "Verdict: About the same."
    if few and not code and not ai:
        return "Verdict: About the same. The gain is in answers AI gives, and fewer than five runs can be luck."
    if not code and ai == 1:
        return "Verdict: About the same. One more right answer from AI can be luck."
    return "Verdict: Better."


def results(text, before=None, after=None):
    """The results screen shows the lines the code printed, and claims nothing more."""
    bad, lines = compare(before, after) if before is not None and after is not None else ([], [NOT_YET])
    if bad:
        return bad
    rest = level(text)
    for line in map(level, lines):
        if line not in rest:
            bad.append(f"the results screen is missing this line: {line}")
        rest = rest.replace(line, " ")
    if "Verdict:" in rest:
        bad.append("the results screen has a second verdict")
    if CLAIM.search(rest) and lines[-1] != "Verdict: Better.":
        bad.append("the results screen says it got better, and the test does not show that")
    return bad


def main(args):
    try:
        if len(args) == 3 and args[0] == "compare":
            bad, lines = compare(read(args[1]), read(args[2]))
        elif len(args) in (2, 4) and args[0] == "results":
            bad, lines = results(Path(args[1]).read_text(encoding="utf-8-sig"), *map(read, args[2:])), ["OK to show"]
        else:
            sys.exit(__doc__)
    except (OSError, ValueError):
        bad = ["a file is missing, or it can't be read"]
    if bad:
        sys.exit("\n".join(f"STOP: {b}" for b in bad))
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
