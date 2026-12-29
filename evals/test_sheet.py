"""Tests for sheet.py. Made-up data only. Python standard library only: python evals/test_sheet.py"""
import copy, json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve()
CANDIDATES = [HERE.parents[i] / rel for i, rel in ((1, "architect-skill"), (2, "skills/architect-skill")) if i < len(HERE.parents)]
SKILL = next((p for p in CANDIDATES if (p / "SKILL.md").is_file()), None)
SCRIPTS = SKILL / "scripts" if SKILL else HERE.parent
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True
import sheet


def make_row(n, answer="Not needed", why="This small tool does not need it.", proof=None, card=None):
    row = {"n": n, "answer": answer, "why": why}
    if proof is not None:
        row["proof"] = proof
    if card is not None:
        row["card"] = card
    return row


LOOKS = ("missing or odd", "orders in text", "two rules, one case", "copied by AI", "written over or lost",
         "done twice", "let pass", "a person's yes", "private details", "access it should not have")
FINE = "The files show how this works."
CASE = "No two rules cover the same input here."


def good_sheet():
    rows = [
        make_row(1, "Has it", "The script checks for empty names.", [{"file": "tool.py", "quote": 'if not name: return "hello friend"'}]),
        make_row(2, "Has it", "The plain text note explains this.", [{"file": "notes.txt", "quote": "explains how the sample tool runs"}]),
        make_row(3, "Has it", "The config file sets safe mode.", [{"file": "config.json", "quote": '"mode": "safe"'}]),
        make_row(4, "Needs it", "This needs a red card fix.", card=1),
        make_row(5, "Needs it", "This needs a yellow card fix.", card=2),
    ]
    rows += [make_row(n) for n in range(6, 27)]
    rows += [make_row(n, "Couldn't check", "Could not check this without running.") for n in (27, 28)]
    scripts = [
        {
            "file": "tool.py",
            "does": "Greets a person by name.",
            "in_out": "Takes a name and returns text.",
            "breaks": "Fails if given a number.",
            "improve": "Check that name is text.",
        },
        {
            "file": "helper.py",
            "does": "Trims spaces from a name.",
            "in_out": "Takes text and returns clean text.",
            "breaks": "Fails if input is empty.",
            "improve": "Handle missing values without crashing.",
        },
    ]
    looks = [{"name": name, "fine": FINE} for name in LOOKS]
    looks[2]["case"] = CASE
    return {
        "size": "small",
        "cards": [{"item": "Two limits", "test": "rules differ", "part": "works out"},
                  {"item": "No made-up test", "test": "worth adding"}],
        "rows": rows,
        "scripts": scripts,
        "not_read": 0,
        "places": [{"at": ["tool.py:1", "helper.py:1"], "fine": "The caller uses both functions directly."}],
        "looks": looks,
    }


class SheetCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        outer = Path(self.tmp.name)
        self.root = outer / "tool"
        self.root.mkdir()
        (self.root / "tool.py").write_text('def greet(name):\n    if not name:\n        return "hello friend"\n    return f"hello {name}"\n', encoding="utf-8")
        (self.root / "helper.py").write_text("def clean_name(text):\n    return text.strip()\n", encoding="utf-8")
        (self.root / "notes.txt").write_text("This plain text note explains how the sample tool runs.\n", encoding="utf-8")
        (self.root / "config.json").write_text('{"mode": "safe", "limit": 10}\n', encoding="utf-8")
        (self.root / "README.md").write_text("# Sample Tool\n\nThis guide explains how to check the tool safely.\n", encoding="utf-8")
        (self.root / ".env").write_text("API_KEY=secret_token_value_12345\n", encoding="utf-8")
        (self.root / "clients.json").write_text('{"client": "Acme Corp Secret Data"}\n', encoding="utf-8")
        (outer / "outside.txt").write_text("This outside file must never be read by proof checks.\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def stops(self, change, words):
        s = copy.deepcopy(good_sheet())
        change(s)
        bad, line = sheet.check(s, self.root)
        self.assertEqual(line, "")
        self.assertTrue(any(words in b for b in bad), bad)
        return bad

    def test_good_sheet_and_not_read(self):
        bad, line = sheet.check(good_sheet(), self.root)
        self.assertEqual((bad, line), ([], "Best practices: 3 in place, 2 needed (all in the items above), 21 not needed, 2 couldn't be checked."))
        s = good_sheet()
        s["scripts"].pop()
        s["not_read"] = 1
        bad, line = sheet.check(s, self.root)
        self.assertEqual((bad, line), ([], "Best practices: 3 in place, 2 needed (all in the items above), 21 not needed, 2 couldn't be checked. Scripts not read: 1."))

    def test_unlinked_worth_adding(self):
        data = good_sheet()
        data["rows"][4] = make_row(5)
        card = data["cards"][1]
        for item, n in (("A Golden Set", 17), ("Run an EVAL", 19), ("More evals", 19),
                        ("Add a schema", 3), ("Add a schema (JSON)", 3), ("Use a linter", 7), ("A hook", 23),
                        ("Pinned versions", 8), ("Repeat runs", 20)):
            with self.subTest(item=item):
                card["item"] = item
                bad, line = sheet.check(data, self.root)
                self.assertEqual(line, "")
                self.assertTrue(any("card 2" in b.lower() and f"row {n}" in b.lower() for b in bad), bad)
        for item in ("Shorter names", "Medieval webhooks", "Replace Python's eval()"):
            card["item"] = item
            self.assertEqual(sheet.check(data, self.root)[0], [])
        card["item"] = "Add a hook"
        data["rows"][4] = make_row(5, "Needs it", card=2)
        self.assertEqual(sheet.check(data, self.root)[0], [])

    def test_names_what_to_add(self):
        data = good_sheet()
        for n, card in ((3, 1), (17, 2), (19, 2), (23, 1)):
            data["rows"][n - 1] = make_row(n, "Needs it", "A real mistake gets through here.", card=card)
        bad, line = sheet.check(data, self.root)
        self.assertEqual(bad, [])
        self.assertTrue(line.endswith("To add: golden set (made-up test cases with approved answers), evals (the old and new version on the same cases), schema (a list of what each record must have), hook (a step the app runs by itself)."), line)

    def test_code_picks_the_color_and_the_answer(self):
        card = lambda test, name="One thing": {"item": name, "test": test, **({"part": "comes in"} if test in sheet.BY_PART else {})}
        want = {"private data": "red", "outside text": "red", "no yes": "red", "rules differ": "red", "wrong result": "red", "caught by code": "yellow",
                "bad example": "yellow", "missing rule": "yellow", "needs a test": "yellow", "worth adding": "yellow", "cleanup": "blue"}
        self.assertEqual({t: sheet.check_cards([card(t)])[1][0] for t in want}, want)
        self.assertEqual(set(sheet.TESTS), set(want))
        for test, color in want.items():
            self.assertEqual(sheet.answer([color])[0], "Can you use it now? " + ("Not yet." if color == "red" else "Yes."), test)
        self.assertEqual(sheet.answer([]), ["Can you use it now? Yes.", "Counts: 0 must fix first, 0 fix soon, 0 small cleanup."])
        self.assertEqual(sheet.answer(["yellow", "red", "red", "blue"]), ["Can you use it now? Not yet.", "Colors: 1 yellow, 2 red, 3 red, 4 blue.", "Counts: 2 must fix first, 1 fix soon, 1 small cleanup."])
        self.assertEqual(sheet.answer(["red"], idea=True), ["Colors: 1 red.", "Counts: 1 must fix first, 0 fix soon, 0 small cleanup."])

    def test_the_words_and_the_code_agree(self):
        if not SKILL:
            self.skipTest("no skill folder here")
        text = (SKILL / "references" / "walk-through.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| .+ \| `([a-z ]+)` \| (.) \|$", text, re.M)
        self.assertEqual({name: {"\U0001f534": "red", "\U0001f7e1": "yellow", "\U0001f535": "blue"}[dot] for name, dot in rows}, sheet.TESTS)
        self.assertEqual(len(rows), len(sheet.TESTS))

    def test_cards_that_stop(self):
        self.stops(lambda s: s["cards"].__setitem__(1, "red"), "card 2 needs two parts")
        self.stops(lambda s: s["cards"][1].update(color="yellow"), "Leave the color out")
        self.stops(lambda s: s["cards"][1].update(test="a person checks it"), "card 2: test has to be one of")
        self.stops(lambda s: s["cards"][1].update(test=["no yes"]), "card 2: test has to be one of")
        self.stops(lambda s: s["cards"][1].update(item=" "), "card 2 needs a short name")
        self.stops(lambda s: s["cards"][1].update(item="two  LIMITS"), "same name as another card")
        self.stops(lambda s: s["cards"].append({"item": "No rule", "test": "missing rule"}), "card 3: a \"missing rule\" card needs its part")
        self.stops(lambda s: s["cards"].append({"item": "No rule", "test": "missing rule", "part": ["comes in"]}), "needs its part")
        self.stops(lambda s: s["cards"].extend([{"item": "No rule", "test": "missing rule", "part": "keeps"}, {"item": "Maybe", "test": "needs a test", "part": "keeps"}]), "cards 3 and 4")
        four = good_sheet()
        for n, part in enumerate(("comes in", "keeps", "goes out"), 3):
            four["cards"].append({"item": part, "test": "missing rule", "part": part})
            four["looks"][n] = {"name": LOOKS[n], "card": n}
        self.assertEqual(sheet.check(four, self.root)[0], [])
        for test in ("bad example", "worth adding", "cleanup"):
            self.stops(lambda s: s["cards"].extend({"item": f"Extra {n}", "test": test} for n in (1, 2)), f'only one card can be "{test}"')
        two = good_sheet()
        two["cards"].append({"item": "Another", "test": "wrong result", "part": "works out"})
        two["looks"][2] = {"name": LOOKS[2], "card": 3}
        self.assertEqual(sheet.check(two, self.root)[0], [])

    def test_parts_for_red_and_yellow(self):
        self.assertEqual(sheet.PARTS, ("comes in", "keeps", "goes out", "works out"))
        for test in ("private data", "outside text", "no yes"):
            two = good_sheet()  # two leaks with two fixes keep two cards, so each gets its own yes
            two["cards"].extend({"item": f"Extra {n}", "test": test} for n in (1, 2))
            two["looks"][8] = {"name": "private details", "card": [3, 4]}
            self.assertEqual(sheet.check(two, self.root)[0], [])
        data = good_sheet()
        for test in ("private data", "outside text", "no yes"):
            data["cards"].append({"item": test, "test": test})
        data["looks"][1] = {"name": "orders in text", "card": 4}
        data["looks"][7] = {"name": "a person's yes", "card": [4, 5]}
        data["looks"][8] = {"name": "private details", "card": 3}
        self.assertEqual(sheet.check(data, self.root)[0], [])
        # The only send without a yes is the one outside text can reach.
        data["cards"].pop()
        data["looks"][7]["card"] = 4
        self.assertEqual(sheet.check(data, self.root)[0], [])
        for test in ("rules differ", "wrong result"):
            self.stops(lambda s: s["cards"][0].update(test=test, part=""), "needs its part")
        for first, second, part in (("wrong result", "rules differ", "comes in"),
                                    ("wrong result", "missing rule", "keeps"),
                                    ("caught by code", "wrong result", "works out"),
                                    ("wrong result", "needs a test", "works out"),
                                    ("caught by code", "missing rule", "works out")):
            with self.subTest(first=first, second=second):
                def split(s):
                    s["cards"][0].update(test=first, part=part)
                    s["cards"][1].update(test=second, part=part)
                self.stops(split, "cards 1 and 2")

    def test_each_place_once(self):
        self.stops(lambda s: s.pop("places"), "places has to be a list")
        self.stops(lambda s: s.update(places=[]), "tool.py:1")
        self.stops(lambda s: s["places"][0]["at"].append("tool.py:1"), "tool.py:1")
        self.stops(lambda s: s["places"].append({"at": ["helper.py:1"], "card": 1}), "helper.py:1")
        self.stops(lambda s: s["places"][0]["at"].append("tool.py:9"), "tool.py:9")
        self.stops(lambda s: s["places"][0].update(at="tool.py:1"), "at has to be a list")
        self.stops(lambda s: s["places"][0].update(at=[]), "at has to be a list")
        self.stops(lambda s: s["places"][0].pop("fine"), "tool.py:1")
        self.stops(lambda s: s["places"][0].update(card=1), "tool.py:1")
        self.stops(lambda s: s["places"][0].update(fine="Only four words here"), "five words")
        for value in (True, 0, 3, "1"):
            self.stops(lambda s: s.update(places=[{"at": ["tool.py:1", "helper.py:1"], "card": value}]), "tool.py:1")
        self.stops(lambda s: s["places"][0].update(**{"couldn't check": FINE}), "tool.py:1")

    def test_three_rules_on_one_look(self):
        data = good_sheet()
        for item in ("Friday", "Monday"):
            data["cards"].append({"item": item, "test": "rules differ", "part": "works out"})
        data["looks"][2] = {"name": LOOKS[2], "card": [1, 3, 4]}
        self.assertEqual(sheet.check(data, self.root)[0], [])
        data["places"][0] = {"at": ["tool.py:1", "helper.py:1"], "card": [1, 3, 4]}
        data["looks"][2] = {"name": LOOKS[2], "fine": FINE, "case": CASE}
        self.assertEqual(sheet.check(data, self.root)[0], [])
        for value in ([], [1, True], [1, 0], [1, 3], [1, "2"], [[1]]):
            self.stops(lambda s: s["looks"].__setitem__(2, {"name": LOOKS[2], "card": value}), LOOKS[2])
            self.stops(lambda s: s["places"].__setitem__(0, {"at": ["tool.py:1", "helper.py:1"], "card": value}), "tool.py:1")
        self.stops(lambda s: s["rows"][3].update(card=[1, 2]), "card number")

    def test_a_way_past_a_check_needs_proof_or_a_card(self):
        (self.root / "local.ini").write_text("allow_extra = true\n", encoding="utf-8")
        self.stops(lambda s: None, "local.ini:1")
        entry = {"at": ["local.ini:1"], "fine": "The ledger holds the signer and the reason."}
        self.stops(lambda s: s["places"].append(entry), "proof")
        self.stops(lambda s: s["places"].append(dict(entry, proof=[])), "proof")
        self.stops(lambda s: s["places"].append(dict(entry, proof=[{"file": ".env", "quote": "API_KEY=secret"}])), "closed or private")
        data = good_sheet()
        for quote, why in (("journal.add(signer, grounds)", "The journal holds the signer and grounds."),
                           ("The switch only changes the font.", "The switch only changes the font.")):
            (self.root / "switch.txt").write_text(quote, encoding="utf-8")
            proof = [{"file": "switch.txt", "quote": quote}]
            data["places"] = good_sheet()["places"] + [dict(entry, proof=proof, fine=why)]
            self.assertEqual(sheet.check(data, self.root)[0], [])
        self.stops(lambda s: s["places"].append(dict(entry, proof=[{"file": "switch.txt", "quote": "This is not in the file."}])), "not found")
        self.stops(lambda s: s["places"].append(dict(entry, proof=proof, fine="Too short")), "five words")
        for test in ("cleanup", "bad example", "worth adding"):
            for card in (2, [1, 2]):
                def wrong_card(s):
                    s["cards"][1]["test"] = test
                    s["places"].append({"at": ["local.ini:1"], "card": card})
                self.stops(wrong_card, "local.ini:1")
        data["cards"].append({"item": "No record", "test": "missing rule", "part": "keeps"})
        data["places"][-1] = {"at": ["local.ini:1"], "card": 3}
        self.assertEqual(sheet.check(data, self.root)[0], [])
        data["looks"][6] = {"name": "let pass", "card": 3}
        self.assertEqual(sheet.check(data, self.root)[0], [])
        data["scripts"][0]["file"] = "local.ini"
        self.assertTrue(any("not a code file" in b for b in sheet.check(data, self.root)[0]))

    def test_each_look_once(self):
        self.stops(lambda s: s.pop("looks"), "looks has to be a list")
        self.stops(lambda s: s["looks"].pop(), "access it should not have")
        self.stops(lambda s: s["looks"].append(s["looks"][0]), "missing or odd")
        self.stops(lambda s: s["looks"][0].update(name="other"), "other")
        self.stops(lambda s: s["looks"][0].pop("fine"), "missing or odd")
        self.stops(lambda s: s["looks"][0].update(card=1), "missing or odd")
        for answer in ({"fine": "short"}, {"couldn't check": "short"}, {"card": True}, {"card": 0}, {"card": 3}):
            self.stops(lambda s: s["looks"].__setitem__(0, dict(answer, name=LOOKS[0])), "missing or odd")
        data = good_sheet()
        data["looks"][0] = {"name": LOOKS[0], "couldn't check": "The source file was kept closed."}
        self.assertEqual(sheet.check(data, self.root)[0], [])

    def test_look_proof(self):
        data = good_sheet()
        proof = [data["rows"][0]["proof"][0], data["rows"][1]["proof"][0]]
        data["looks"][0]["proof"] = proof
        self.assertEqual(sheet.check(data, self.root)[0], [])
        wrong = {"file": "notes.txt", "quote": "explains how the sample tool stops"}
        self.stops(lambda s: s["looks"][0].update(proof=[proof[0], wrong]), "proof quote was not found")
        self.stops(lambda s: s["looks"][0].update(proof=proof[0]), "proof has to be a list")

    def test_two_rules_need_a_case_when_fine(self):
        self.stops(lambda s: s["looks"][2].pop("case"), "case needs at least eight words")
        self.stops(lambda s: s["looks"][2].update(case="No two rules cover the same input"), "case needs at least eight words")
        self.stops(lambda s: s["looks"][2].update(case=None), "case needs at least eight words")
        data = good_sheet()
        data["looks"][2]["case"] = "For a blank name, both rules say to use Friend."
        data["looks"][0]["case"] = CASE  # not needed there, and it does no harm
        self.assertEqual(sheet.check(data, self.root)[0], [])

    def test_cards_that_can_stand_alone(self):
        self.stops(lambda s: s["cards"].append({"item": "No link", "test": "missing rule", "part": "keeps"}), "card 3")
        data = good_sheet()
        data["rows"][4] = make_row(5)
        self.assertEqual(sheet.check(data, self.root)[0], [])
        data["cards"].extend([{"item": "Shorter", "test": "cleanup"}, {"item": "Old sample", "test": "bad example"}])
        self.assertEqual(sheet.check(data, self.root)[0], [])

    def test_one_location_with_two_kinds_needs_one_answer(self):
        (self.root / "helper.py").write_text("if bad and not args.extra: return store(0)\n", encoding="utf-8")
        data = good_sheet()
        data["places"] = [{"at": ["tool.py:1"], "fine": FINE}, {"at": ["helper.py:1"], "card": 1}]
        self.assertEqual(sheet.check(data, self.root)[0], [])
        data["places"][1] = {"at": ["helper.py:1"], "fine": FINE}
        self.assertTrue(any("helper.py:1" in b and "proof" in b for b in sheet.check(data, self.root)[0]))

    def test_repairs_two_slips_and_nothing_else(self):
        def run(text):
            r = subprocess.run([sys.executable, "-B", str(SCRIPTS / "sheet.py"), "-", str(self.root)], input=text.encode("utf-8"), capture_output=True)
            return r.returncode, r.stdout.decode("utf-8").splitlines(), r.stderr.decode("utf-8")

        clean = json.dumps(good_sheet(), indent=1)
        plain = run(clean)
        self.assertNotIn("Repaired", "".join(plain[1]))
        why = '"why": "This small tool does not need it."'
        self.assertIn(why + "\n  }", clean)
        comma = clean.replace(why + "\n  }", why + ",\n  }", 1)
        line = comma[:comma.index(why + ",")].count("\n") + 1
        self.assertEqual(run(comma), (0, plain[1] + [f"Repaired: an extra comma on line {line}."], ""))
        empty = good_sheet()
        empty["rows"][5]["card"] = None
        self.assertEqual(run(json.dumps(empty)), (0, plain[1] + ["Repaired: an empty card number on row 6."], ""))
        both = json.dumps(empty)[:-1] + ",}"
        self.assertEqual(run(both)[1][-1], "Repaired: an extra comma on line 1, an empty card number on row 6.")
        quoted = good_sheet()
        quoted["rows"][5]["why"] = "Keeps a list like [a, b, ] as it is."
        self.assertEqual(sheet.repair(json.dumps(quoted)[:-1] + ",}", None)[0], quoted)
        for broken in (clean[:-1], clean.replace('"size":', "size:", 1), clean.replace('"size": "small",', '"size": "small",,', 1), "[,]", "{,}", clean[:-1] + ",,}",
                       clean.replace('"size": "small",', '"size": "small"', 1), clean.replace("small", "small\n", 1), ""):
            code, out, err = run(broken)
            self.assertEqual((code, out, err.strip()), (1, [], "STOP: the sheet is not valid JSON"), broken[:40])
        odd = good_sheet()
        odd["rows"][5].update(answer=[], card=None)
        self.assertIn("answer has to be", run(json.dumps(odd))[2])
        for n, value in ((3, None), (5, 1), (5, ""), (5, 0)):  # a need without a card, and a card where none belongs
            bad = good_sheet()
            bad["rows"][n]["card"] = value
            self.assertEqual(run(json.dumps(bad))[0], 1, (n, value))
        gone = good_sheet()
        gone["rows"].pop()
        self.assertIn("missing row numbers: 28", run(json.dumps(gone)[:-1] + ",}")[2])

    def test_a_new_idea_has_only_cards(self):
        run = lambda data: subprocess.run([sys.executable, "-B", str(SCRIPTS / "sheet.py"), "-", str(self.root)], input=json.dumps(data).encode(), capture_output=True)
        good = run({"size": "idea", "cards": [{"item": "No rule for a tie", "test": "wrong result", "part": "works out"}]})
        self.assertEqual((good.returncode, good.stdout.decode().splitlines()), (0, ["Colors: 1 red.", "Counts: 1 must fix first, 0 fix soon, 0 small cleanup."]))
        self.assertEqual(run({"size": "idea", "cards": ["red"]}).returncode, 1)
        self.assertEqual(run({"size": "idea"}).returncode, 1)
        full = run(good_sheet())
        self.assertEqual(full.stdout.decode().splitlines()[0], "Can you use it now? Not yet.")
        self.assertTrue(full.stdout.decode().splitlines()[-1].startswith("Best practices: "))

    def test_rule1_rows(self):
        self.stops(lambda s: s["rows"].pop(), "missing row numbers: 28")
        self.stops(lambda s: s["rows"].append(copy.deepcopy(s["rows"][5])), "row 6 appears more than once")
        self.stops(lambda s: s["rows"][0].update(n=True), "whole number from 1 to 28")
        self.stops(lambda s: s["rows"][5].update(answer="Maybe"), "answer has to be")
        self.stops(lambda s: s["rows"][5].update(why="too short"), "at least three words")

    def test_rule2_proof_checks(self):
        self.stops(lambda s: s["rows"][0].pop("proof"), "at least one proof")
        missing_quote = "these words do not appear anywhere"
        bad = self.stops(lambda s: s["rows"][0]["proof"][0].update(quote=missing_quote), "not found")
        self.assertFalse(any(missing_quote in b for b in bad), bad)
        self.stops(lambda s: s["rows"][0]["proof"][0].update(quote="name:"), "at least 8 characters")
        self.stops(lambda s: s["rows"][5].update(proof=[{"file": "tool.py", "quote": missing_quote}]), "not found")

    def test_rule2_curly_quotes_and_long_dashes(self):
        (self.root / "word.txt").write_text("\u201cDon\u2019t send it\u201d \u2014 wait\u00a0for Marisol\u2026 a change of \u22125.00, rows 5\u201310.", encoding="utf-8")
        (self.root / "old.txt").write_bytes("Wait for the owner\u2019s yes \u2013 always.".encode("cp1252"))

        def quoted(words, name="word.txt"):
            data = good_sheet()
            data["rows"][0]["proof"] = [{"file": name, "quote": words}]
            return sheet.check(data, self.root)[0]

        for words in ("\"Don't send it\" - wait for Marisol...", "\u201cDon\u2019t send it\u201d \u2014 wait\u00a0for", "a change of -5.00, rows 5-10"):
            self.assertEqual(quoted(words), [], words)
        self.assertEqual(quoted("Wait for the owner's yes - always.", "old.txt"), [])
        for words in ("\"Don't mail it\" - wait for Marisol", "\"Do send it\" - wait for Marisol", "a change of +5.00, rows 5-10", "a change of 5.00, rows 5-10",
                      "a change of -5.01, rows 5-10", "a change of -5.00, rows 5-11", "Don't send it - wait for Marisol"):
            self.assertTrue(any("not found" in b for b in quoted(words)), words)

    def test_rule2_plain_settings_and_notes(self):
        def quoted(name, words):
            data = good_sheet()
            data["rows"][0]["proof"] = [{"file": name, "quote": words}]
            return sheet.check(data, self.root)[0]

        for name in ("desk.ini", "desk.INI", "desk.conf", "desk.properties", "notes.rst", "notes.markdown",
                     "keyboard.ini", "monkey-config.json", "turnkey.cfg", "tokenizer-settings.json", "apiKey.md", "api_key.schema.json"):
            with self.subTest(file=name):
                (self.root / name).write_text("Use safe mode by default.\n", encoding="utf-8")
                self.assertEqual(quoted(name, "Use safe mode"), [])
                self.assertTrue(any("quote was not found" in b for b in quoted(name, "Use fast mode")))

        for name in (".env", ".env.local", "login.ini", "password.conf", "secret.properties", "credentials.markdown",
                     "dbPassword.properties", "dbPASSWD.cfg", "mySecret.json", "userCredential.toml", "prelogin.txt",
                     "keystore.properties", "accesstoken.conf", "api_key.ini", "keys.conf", "api_key.json", "apiKey.toml", "keys.txt", "private-key.cfg",
                     "privatekey.ini", "accessToken.conf", "clientData.properties", "accesskeys.json",
                     "KEY.ini", "apikey.conf", "APIKEYS.txt", "app key.cfg", "app.keys.json", "key2.ini",
                     "apiKeyFile.txt", "dbPassword/desk.ini", "api_keys/desk.conf"):
            with self.subTest(file=name), patch.object(sheet, "read_text", side_effect=AssertionError("opened private file")):
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("Use safe mode by default.\n", encoding="utf-8")
                proof = {"file": name, "quote": "Use safe mode"}
                bad = sheet.check_proof(proof, "row 1", self.root, set(), {})
                self.assertTrue(any("closed or private" in b for b in bad))

        for name in ("index.html", "pages/home.htm", "style.css", "App.jsx", "App.tsx"):  # a website's own files
            with self.subTest(file=name):
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("<button>Use safe mode</button>\n", encoding="utf-8")
                self.assertEqual(sheet.check_proof({"file": name, "quote": "Use safe mode"}, "row 1", self.root, set(), {}), [])

        for name in ("data.csv", "run.log", "notes.docx", "notes.pdf", "data.db"):
            with self.subTest(file=name):
                (self.root / name).write_text("Use safe mode by default.\n", encoding="utf-8")
                with patch.object(sheet, "read_text", side_effect=AssertionError("opened data")):
                    bad = sheet.check_proof({"file": name, "quote": "Use safe mode"}, "row 1", self.root, set(), {})
                    self.assertTrue(any("not a readable code or plain text file" in b for b in bad))

    def test_rule2_paths_and_private_files(self):
        bad_dotdot = self.stops(
            lambda s: s["rows"][0]["proof"][0].update(file="../outside.txt", quote="This outside file must never be read"),
            "..",
        )
        self.assertFalse(any("outside file" in b for b in bad_dotdot), bad_dotdot)
        self.stops(lambda s: s["rows"][0]["proof"][0].update(file=str(self.root / "tool.py")), "absolute path")
        bad_env = self.stops(
            lambda s: s["rows"][0]["proof"][0].update(file=".env", quote="API_KEY=secret_token_value_12345"),
            "closed or private",
        )
        self.assertFalse(any("secret_token_value_12345" in b for b in bad_env), bad_env)
        bad_clients = self.stops(
            lambda s: s["rows"][0]["proof"][0].update(file="clients.json", quote="Acme Corp Secret Data"),
            "closed or private",
        )
        self.assertFalse(any("Acme Corp" in b for b in bad_clients), bad_clients)
        link = self.root / "link.py"
        try:
            os.symlink(self.root / "tool.py", link)
        except OSError:
            return
        self.stops(lambda s: s["rows"][0]["proof"][0].update(file="link.py"), "link")

    def test_rule3_cards(self):
        self.stops(lambda s: s["rows"][3].pop("card"), "card number")
        self.stops(lambda s: s["rows"][3].update(card=9), "card number")
        self.stops(lambda s: s["rows"][3].update(card=True), "card number")
        self.stops(lambda s: s["rows"][5].update(card=1), "only Needs it")

    def test_rule4_small_tool_cap(self):
        def needs(s, lines, color="yellow"):
            made = {}
            for k, n in enumerate(lines):
                part = "goes out" if color == "red" else ("comes in", "keeps", "goes out")[k % 3]
                if part not in made:
                    card = {"item": f"Need {n}", "test": "no yes"} if color == "red" else {"item": f"Need {n}", "test": "missing rule", "part": part}
                    s["cards"].append(card)
                    made[part] = len(s["cards"])
                s["rows"][n - 1].update(answer="Needs it", why="This needs a clear fix.", card=made[part])

        self.stops(lambda s: needs(s, (7, 17, 26)), "a small tool gets two at most")
        for lines, color, size in (((7, 17), "yellow", "small"), ((7, 17, 26), "red", "small"), ((7, 17, 26), "yellow", "one tool"),
                                   ((10, 11, 12, 13, 14, 24), "yellow", "small")):  # the last ones are problems, so none is held back
            data = good_sheet()
            data["size"] = size
            needs(data, lines, color)
            self.assertEqual(sheet.check(data, self.root)[0], [])

    def test_rule5_scripts(self):
        self.stops(lambda s: s["scripts"].pop(), "left out")
        self.stops(lambda s: s["scripts"].append(copy.deepcopy(s["scripts"][0])), "more than once")
        self.stops(lambda s: s["scripts"][1].update(file="notes.txt"), "not a code file")
        self.stops(lambda s: s.update(not_read=1), "more than")
        self.stops(lambda s: s["scripts"][0].update(breaks="only two"), "at least three words")

    def test_rule6_shapes(self):
        self.assertTrue(sheet.check([], self.root)[0])
        self.stops(lambda s: s.pop("size"), "size has to be")
        self.stops(lambda s: s.update(cards="red"), "cards has to be a list")
        self.stops(lambda s: s.update(rows="none"), "rows has to be a list")
        self.stops(lambda s: s.update(scripts={}), "scripts has to be a list")
        self.stops(lambda s: s.update(not_read=False), "whole number")
        self.stops(lambda s: s["rows"][0].update(proof="tool.py"), "proof has to be a list")

    def test_command_and_stdin(self):
        before = sorted(p.name for p in self.root.iterdir())
        s = good_sheet()
        s["rows"][5]["why"] = "The caf\u00e9 tool does not need this."
        payload = json.dumps(s, ensure_ascii=False).encode("utf-8")
        cmd = [sys.executable, "-B", str(SCRIPTS / "sheet.py")]
        via_stdin = subprocess.run([*cmd, "-", str(self.root)], input=payload, capture_output=True)
        self.assertEqual(via_stdin.returncode, 0, via_stdin.stderr.decode("utf-8", errors="replace"))
        self.assertEqual(
            via_stdin.stdout.decode("utf-8").splitlines()[-1],
            "Best practices: 3 in place, 2 needed (all in the items above), 21 not needed, 2 couldn't be checked.",
        )
        bad_proc = subprocess.run([*cmd, "-", str(self.root)], input=b"{not json", capture_output=True)
        self.assertEqual(bad_proc.returncode, 1)
        err_text = bad_proc.stderr.decode("utf-8")
        self.assertIn("STOP:", err_text)
        self.assertNotIn("Traceback", err_text)
        sheet_file = Path(self.tmp.name) / "sheet.json"
        sheet_file.write_bytes(payload)
        via_file = subprocess.run([*cmd, str(sheet_file), str(self.root)], capture_output=True)
        self.assertEqual(via_file.returncode, 0)
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), before)


if __name__ == "__main__":
    unittest.main()
