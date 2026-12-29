"""Check one review before it becomes a page, and check the page before it is saved. Python standard library only.

python check.py <review.json>                 is the review ready to become a page?
python check.py <review.json> <page.html>     does this page show what the review says?

It stops with an error for each problem. It checks the shape, the counts and the words. It can't tell if a
finding is true: that is the AI's job, and then the person's.
"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

HERE = str(Path(__file__).resolve().parent)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from plain_text import level

SCHEMA = Path(__file__).resolve().parent.parent / "schemas" / "page.schema.json"
COLORS = ["red", "yellow", "blue"]
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "integer": int}
PLAIN = ("Yes", "No", "Later")
DISCLAIMER = "Save a backup and test on a copy first. Don't use the new version until it has been thoroughly tested and proven."
ASK = ["You have options. How do you want to fix it?", "Pick one, or type your own answer."]
WAYS = ["Give me a file (my pick): An MD file you can hand to any AI. It says what to fix and how to test it.",
        "Fix it here: Continue in this chat. I'd work on a copy, so your original stays as it is.",
        "Fix it where it lives: Anywhere you keep it, such as a folder, GitHub, Google Drive, Notion or Obsidian. Somewhere else? Just type it.",
        "Explain it simpler"]
FONT = "https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..700&display=swap"
SAFE = ("default-src 'none'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
        "script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'")
LAST = '<section class="final">'
SECRET = re.compile(r"(?i)\b(password|passcode|api[ _-]?key|secret|token)\b\s*(is|[:=])\s*[\"']?(?=\S*\d)\S{6,}|\bAKIA[0-9A-Z]{16}\b|\bsk-[\w-]{16,}|\bgh[pousr]_\w{20,}|-----BEGIN")
BUILDER = re.compile(r"\bTier [123]\b|\b[\w-]+\.(py|md|csv|xlsx|json|env|ps1|ya?ml)\b|(?<!\w)\.env\b")
PRACTICES = re.compile(r"Best practices: \d+ in place, \d+ needed( \(all in the items above\))?, \d+ not needed, \d+ couldn't be checked\.")
EMOJI = re.compile("[\u2600-\u27BF\u2B00-\u2BFF\U0001F000-\U0001FAFF]")


def shape(value, rule, where="the review"):
    """The parts of JSON Schema that page.schema.json uses."""
    kind = TYPES[rule["type"]]
    if not isinstance(value, kind) or (kind is int and isinstance(value, bool)):
        return [f"{where} has the wrong kind of value. It needs: {rule['type']}"]
    bad = []
    if "enum" in rule and value not in rule["enum"]:
        bad.append(f"{where} has to be one of: {', '.join(rule['enum'])}")
    if kind is str and not rule.get("minLength", 0) <= len(value.strip()) <= rule.get("maxLength", 10**6):
        bad.append(f"{where} has to be {rule.get('minLength', 0)} to {rule['maxLength']} characters, and it is {len(value.strip())}")
    if kind is list:
        if not rule.get("minItems", 0) <= len(value) <= rule.get("maxItems", 10**6):
            bad.append(f"{where} needs {rule.get('minItems', 0)} to {rule['maxItems']} entries, and it has {len(value)}")
        for n, entry in enumerate(value, 1):
            bad += shape(entry, rule["items"], f"{where}, number {n}")
    if kind is dict:
        bad += [f"{where} is missing: {key}" for key in rule["required"] if key not in value]
        bad += [f"{where} has a part that does not belong: {key}" for key in value if key not in rule["properties"]]
        for key, entry in value.items():
            if key in rule["properties"]:
                bad += shape(entry, rule["properties"][key], f"{where}, {key}")
    return bad


def texts(value, where="the review"):
    if isinstance(value, str):
        yield where, value
    elif isinstance(value, (dict, list)):
        for key, entry in value.items() if isinstance(value, dict) else enumerate(value, 1):
            yield from texts(entry, f"{where}, {key}")


def answered(item):
    """yes, no, later, or nothing yet. Picking one of the options is a yes to that one."""
    answer = item.get("answer")
    return "yes" if answer and (level(answer) in map(level, item.get("options", [])) or answer == "Yes") else answer.lower() if answer else None


def worst(items):
    return min((i["color"] for i in items), key=COLORS.index)


def decided(review):
    """The same count the chat gives at the end."""
    count = {k: sum(answered(i) == k for i in review["items"]) for k in ("yes", "no", "later")}
    total = len(review["items"])
    if count["yes"] == total:
        text = f"Yes to all {total} fixes." if total > 1 else "Yes to the 1 fix."
    else:
        text = f"Yes to {count['yes']}, no to {count['no']}, later to {count['later']}."
    left = sum(i["color"] == "red" and answered(i) != "yes" for i in review["items"])
    if left:
        text += (" One red item is still open, so don't use the tool yet." if left == 1
                 else f" {left} red items are still open, so don't use the tool yet.")
    return text


def check_review(review, after=False):
    bad = shape(review, json.loads(SCHEMA.read_text(encoding="utf-8")))
    if bad:
        return bad  # the rules below need the right shape
    items = review["items"]
    for where, text in texts(review):
        if re.search("[\u2013\u2014]", text):
            bad.append(f"{where} has a long dash")
        if SECRET.search(text):
            bad.append(f"{where} looks like it holds a password or a key. Take it out")
        if BUILDER.search(text):
            bad.append(f"{where} has a file name or a tier. Say it in plain words")
        if EMOJI.search(text):
            bad.append(f"{where} has an emoji. The page adds its own")
    if [i["color"] for i in items] != sorted((i["color"] for i in items), key=COLORS.index):
        bad.append("the items go red, then yellow, then blue")
    if len({i["title"].lower() for i in items}) != len(items):
        bad.append("two items have the same title")
    idea = review["kind"] == "idea"
    if idea and review["big"]:
        bad.append("a new idea does not get the line that one run may not find everything")
    line = review["opening"].get("practices", "")
    if idea == bool(line) or (line and not PRACTICES.match(level(line))):
        bad.append("the opening needs the best practices line, word for word. A new idea has none")
    if not idea and any(i["color"] == "red" for i in items) and not review["opening"]["use_now"].lower().startswith("not yet"):
        bad.append("there is a red item, so \"Can you use it now?\" has to start with \"Not yet\"")
    if not idea and not any(i["color"] == "red" for i in items) and not review["opening"]["use_now"].lower().startswith("yes"):
        bad.append("there is no red item, so \"Can you use it now?\" has to start with \"Yes\"")
    for n, step in enumerate(review["steps"], 1):
        numbers = step.get("items", [])
        if any(not 1 <= k <= len(items) for k in numbers) or bool(numbers) == (step["state"] == "ok"):
            bad.append(f"step {n}: a red or yellow step names the items that fix it, and an ok step names none")
        elif numbers and step["state"] != worst(items[k - 1] for k in numbers):
            bad.append(f"step {n}: its color has to match its worst item, red or yellow")
    for n, item in enumerate(items, 1):
        options = item.get("options")
        words = sum(len(item[k].split()) for k in ("title", "what", "eli5", "why", "fix", "better", "pick"))
        words += sum(len(item[k]["text"].split()) for k in ("today", "after") if k in item)
        if words > 150:
            bad.append(f"item {n} has {words} words. Keep a card to 150")
        if ("today" in item) != ("after" in item) or ("picture" in item and "today" not in item):
            bad.append(f"item {n} needs both today and after, or neither")
        if options and (len({level(o).lower() for o in options}) != len(options) or {level(o).lower() for o in options} & {"yes", "no", "later", "explain it simpler"}):
            bad.append(f"item {n}: the options have to be different real answers")
        start = options[0] if options else "Yes"
        if not level(item["pick"]).lower().startswith(level(start).lower()):
            bad.append(f"item {n}: the pick has to start with \"{start}\"")
        if "answer" in item and level(item["answer"]) not in (PLAIN[1:] + tuple(map(level, options)) if options else PLAIN):
            bad.append(f"item {n}: \"{item['answer']}\" is not an answer. Ask in the chat first")
    if after:
        bad += [f"item {n} has no answer yet" for n, i in enumerate(items, 1) if "answer" not in i]
        if "end" not in review:
            bad.append("the review is missing: end")
        if not any(answered(i) == "yes" for i in items):
            bad.append("nothing got a yes, so there is no page to make")
    return bad


class Page(HTMLParser):
    """What is really on the page: the words a person sees, the links, the cards and the scripts."""
    def __init__(self, text):
        super().__init__()
        self.words, self.links, self.cards, self.scripts, self.rule, self.hidden = [], [], [], 0, "", False
        self.feed(text)
        self.seen = re.sub(r"\s+", " ", " ".join(self.words))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.links += [attrs[k] or "" for k in ("src", "href", "action", "srcset", "data") if k in attrs]
        self.links += [k for k in attrs if k.startswith("on")]
        self.scripts += tag == "script"
        self.hidden = tag in ("script", "style")
        if tag in ("details", "article") and "class" in attrs and attrs["class"].split()[0] in ("item", "card"):
            self.cards.append(attrs["class"].split()[1])
        if attrs.get("http-equiv") == "Content-Security-Policy":
            self.rule = attrs["content"]

    def handle_endtag(self, tag):
        self.hidden = False

    def handle_data(self, data):
        if not self.hidden:
            self.words.append(data)


def check_page(review, text, after=False):
    """The last look at the page itself, so nothing is dropped between the review and the screen."""
    page, bad = Page(text), []
    has = lambda words: re.sub(r"\s+", " ", words).strip() in page.seen
    if re.search("[\u2013\u2014]", text):
        bad.append("the page has a long dash")
    bad += [f"the page points somewhere it should not: {x[:60]}" for x in page.links if x != FONT]
    if page.rule != SAFE:
        bad.append("the page has lost the rule that keeps it from sending anything")
    if page.scripts != (0 if after else 1):
        bad.append("the page has a script that does not belong")
    want = [i["color"] for i in review["items"] if not after or answered(i) == "yes"]
    if page.cards != want:
        bad.append("the cards on the page do not match the review")
    for n, item in enumerate(review["items"], 1):
        parts = ["title", "what", "eli5", "why", "fix", "better", "pick"] if not after else ["title", "fix"] if answered(item) == "yes" else ["title"]
        bad += [f"item {n} is missing its {part} on the page" for part in parts if not has(item[part])]
    if after:
        closing = [DISCLAIMER, *ASK, *WAYS, decided(review), review["end"]["better"], review["end"]["eli5"]]
        bad += [f"the closing is missing: {x[:40]}" for x in closing if not has(x)]
    return bad


def read(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        sys.exit(f"FAIL could not read the review: {error}")


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("Give one review: python check.py <review.json> [page.html]")
    review = read(sys.argv[1])
    bad = check_review(review)
    if not bad and len(sys.argv) == 3:
        try:
            page = Path(sys.argv[2]).read_text(encoding="utf-8")
        except (OSError, ValueError) as error:
            sys.exit(f"FAIL could not read the page: {error}")
        after = LAST in page  # text from a review can never hold this, because its marks are escaped
        bad = check_review(review, after) or check_page(review, page, after)
    for problem in bad:
        print("FAIL", problem)
    if bad:
        return 1
    print("PASS: the shape, the counts and the words are in order. This does not say if a finding is true.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
