"""Tests for the HTML page: check.py, make_page.py, and the schema. Every review here is made up.

python test_page.py

It plants one mistake at a time in a good review, or in a good page, and makes sure the check stops it.
"""
import contextlib, copy, io, json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve()
SKILL = next(p for p in (HERE.parents[1] / "architect-skill", HERE.parents[2] / "skills/architect-skill") if (p / "SKILL.md").is_file())
sys.path.insert(0, str(SKILL / "scripts"))
import check, make_page  # noqa: E402

CLEAN = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
GOOD = json.loads((HERE.parent / "page_review.json").read_text(encoding="utf-8"))
RED, SIGN, CHOICE, HEADING = range(4)


def changed(*path, to=None, drop=False, base=GOOD):
    """A copy of the good review with one thing changed."""
    review = copy.deepcopy(base)
    spot = review
    for key in path[:-1]:
        spot = spot[key]
    if drop:
        del spot[path[-1]]
    else:
        spot[path[-1]] = to
    return review


def item(n, key, **how):
    return changed("items", n, key, **how)


class BeforePage(unittest.TestCase):
    def stops(self, review, words, after=False):
        bad = check.check_review(review, after)
        self.assertTrue(any(words in b for b in bad), (words, bad))

    def test_good_review_passes(self):
        self.assertEqual(check.check_review(GOOD), [])
        self.assertEqual(check.check_review(GOOD, after=True), [])

    def test_shape(self):
        for review, words in [
            ([], "needs: object"),
            (changed("works", drop=True), "is missing: works"),
            (changed("extra", to="x"), "does not belong: extra"),
            (changed("big", to="yes"), "big has the wrong kind of value. It needs: boolean"),
            (changed("kind", to="robot"), "kind has to be one of"),
            (changed("steps", to=GOOD["steps"][:1]), "steps needs 2 to 6"),
            (changed("items", to=[]), "items needs 1 to 60"),
            (item(RED, "why", to="  "), "why has to be 10 to 220 characters"),
            (item(RED, "color", to="green"), "color has to be one of"),
            (changed("steps", 1, "items", to=[True, 2]), "needs: integer"),
        ]:
            with self.subTest(words):
                self.stops(review, words)

    def test_words(self):
        for text, words in [("It sends the schedule \u2014 by itself.", "long dash"), ("The password is hunter2-abc for the site.", "password or a key"),
                            ("The key AKIAABCDEFGHIJKLMNOP is in the code.", "password or a key"), ("The code in send.py sends it by itself.", "file name or a tier"),
                            ("This is a Tier 2 tool that sends by itself.", "file name or a tier"), ("The login is kept in .env for anyone to read.", "file name or a tier"), ("\U0001F534 It sends the schedule by itself.", "has an emoji")]:
            with self.subTest(words):
                self.stops(item(RED, "what", to=text), words)

    def test_talking_about_passwords_is_fine(self):
        self.assertEqual(check.check_review(item(RED, "what", to="The password is saved in the settings, where anyone can read it.")), [])

    def test_rules(self):
        swapped = copy.deepcopy(GOOD)
        swapped["items"].insert(0, swapped["items"].pop())
        self.stops(swapped, "red, then yellow, then blue")
        self.stops(item(SIGN, "title", to=GOOD["items"][RED]["title"].upper()), "same title")
        self.stops(changed("opening", "use_now", to="Yes, go ahead."), "has to start with \"Not yet\"")
        self.stops(changed("steps", 0, "items", drop=True), "step 1:")
        self.stops(changed("steps", 1, "items", drop=True), "step 2:")
        self.stops(changed("steps", 1, "items", to=[6]), "step 2:")
        self.stops(changed("steps", 1, "items", to=[0]), "step 2:")
        self.stops(changed("steps", 1, "state", to="yellow"), "match its worst item")
        self.stops(changed("steps", 1, "items", to=[4]), "match its worst item")
        self.stops(item(RED, "what", to="word " * 82), "Keep a card to 150")
        self.stops(item(RED, "after", drop=True), "both today and after")
        missing = item(RED, "picture", to=GOOD["items"][SIGN]["picture"])
        del missing["items"][RED]["today"], missing["items"][RED]["after"]
        self.stops(missing, "both today and after")
        self.stops(item(CHOICE, "options", to=["Use 10%", "use 10%"]), "different real answers")
        self.stops(item(CHOICE, "options", to=["Use 10%", "Later"]), "different real answers")
        self.stops(item(CHOICE, "pick", to="Use 5%."), "the pick has to start with \"Use 10%\"")
        self.stops(item(RED, "pick", to="No, leave it."), "the pick has to start with \"Yes\"")

    def test_no_red_means_yes(self):
        review = copy.deepcopy(GOOD)
        review["items"] = [i for i in review["items"] if i["color"] != "red"]
        review["steps"] = [{**{k: v for k, v in s.items() if k != "items"}, "state": "ok"} for s in review["steps"]]
        self.stops(review, 'no red item, so "Can you use it now?" has to start with "Yes"')
        review["opening"]["use_now"] = "Yes. It needs two small fixes."
        self.assertEqual(check.check_review(review), [])

    def test_curly_marks_in_the_line_and_the_answer(self):
        line = GOOD["opening"]["practices"]
        self.assertEqual(check.check_review(changed("opening", "practices", to=line.replace("'", "\u2019"))), [])
        self.stops(changed("opening", "practices", to=line.replace("couldn't", "could")), "best practices line")
        review = item(CHOICE, "answer", to="Use\u00a010%")
        self.assertEqual((check.check_review(review), check.answered(review["items"][CHOICE])), ([], "yes"))
        self.stops(item(CHOICE, "answer", to="Use 11%"), "is not an answer")

    def test_headline_comma(self):
        for end, words in ((", after two small fixes.", "</mark>, after two"), ("after two small fixes.", "</mark> after two")):
            review = copy.deepcopy(GOOD)
            review["verdict"]["end"] = end
            self.assertIn(words, make_page.review_page(review))

    def test_practices_and_settings(self):
        self.assertIn("Best practices: 6 in place", make_page.review_page(GOOD))
        self.stops(changed("opening", "practices", to="Best practices: all good here, nothing to add."), "best practices line")
        self.stops(changed("opening", "practices", drop=True), "best practices line")
        page = make_page.review_page(changed("opening", "settings", to="You can set: length, 1 to 5. Default: 3."))
        self.assertIn("You can set: length, 1 to 5. Default: 3.", page)

    def test_new_idea(self):
        idea = changed("kind", to="idea")
        self.stops(idea, "does not get the line")
        idea["big"], idea["opening"]["use_now"] = False, "Yes, as one tool."
        self.stops(idea, "A new idea has none")
        del idea["opening"]["practices"]
        self.assertEqual(check.check_review(idea), [])
        page = make_page.review_page(idea)
        for words in ("Settle first", "Settle-first 1 of 3", "Is it worth building?", "With the tool"):
            self.assertIn(words, page)
        for words in ("Must fix", "Can you use it now?", "One run may not find everything."):
            self.assertNotIn(words, page)

    def test_answers(self):
        for answer in ("Explain it simpler", "Show me other options", "No or later", "yes"):
            self.stops(item(RED, "answer", to=answer), "is not an answer")
        self.stops(item(CHOICE, "answer", to="Yes"), "is not an answer")
        self.stops(item(CHOICE, "answer", to="Use 7%"), "is not an answer")
        self.stops(item(RED, "answer", drop=True), "item 1 has no answer yet", after=True)
        self.stops(changed("end", drop=True), "is missing: end", after=True)
        none = copy.deepcopy(GOOD)
        for i in none["items"]:
            i["answer"] = "No"
        self.stops(none, "nothing got a yes", after=True)

    def test_what_they_decided(self):
        self.assertEqual(check.decided(GOOD), "Yes to 3, no to 0, later to 1.")
        self.assertEqual(check.decided(item(RED, "answer", to="No")), "Yes to 2, no to 1, later to 1. One red item is still open, so don't use the tool yet.")
        two = changed("items", SIGN, "answer", to="Later", base=item(RED, "answer", to="No"))
        self.assertIn("2 red items are still open", check.decided(two))
        every = copy.deepcopy(GOOD)
        for i in every["items"]:
            i["answer"] = i.get("options", ["Yes"])[0]
        self.assertEqual(check.decided(every), "Yes to all 4 fixes.")


class PageItself(unittest.TestCase):
    def run_it(self, review, folder, *more):
        source = Path(folder) / "review.json"
        source.write_text(json.dumps(review), encoding="utf-8")
        return subprocess.run([sys.executable, str(SKILL / "scripts/make_page.py"), str(source), str(folder), *more], capture_output=True, text=True, encoding="utf-8", env=CLEAN)

    def test_both_pages_pass(self):
        self.assertEqual(check.check_page(GOOD, make_page.review_page(GOOD)), [])
        self.assertEqual(check.check_page(GOOD, make_page.after_page(GOOD), after=True), [])

    def test_planted_in_the_page(self):
        page, after = make_page.review_page(GOOD), make_page.after_page(GOOD)
        for text, old, new, words, late in [
            (page, "Why it matters</dt>", "Why it matters \u2014</dt>", "long dash", False),
            (page, "<main>", '<main><img src="https://example.com/x.png">', "points somewhere", False),
            (page, "<main>", '<main><p onclick="x()">', "points somewhere", False),
            (page, "default-src &#x27;none&#x27;" if "default-src &#x27;" in page else "default-src 'none'", "default-src *", "keeps it from sending", False),
            (page, "form-action", "connect-src *; form-action", "keeps it from sending", False),
            (page, "display=swap", "display=swap&amp;note=1", "points somewhere", False),
            (page, "<main>", "<main><script>1</script>", "script that does not belong", False),
            (page, 'class="item yellow"', 'class="item blue"', "cards on the page do not match", False),
            (page, "It makes a draft and stops. You press send.", "", "item 1 is missing its fix", False),
            (page, "Someone could make a decision from the wrong direction.", "", "item 2 is missing its why", False),
            (after, "until it has been thoroughly tested", "until it has been tested", "the closing is missing", True),
            (after, "Fix it here:", "Fix a copy here:", "the closing is missing", True),
            (after, "Yes to 3, no to 0, later to 1.", "Yes to all 4 fixes.", "the closing is missing", True),
            (after, "A blank heading stops it", "", "item 4 is missing its title", True),
            (after, 'class="card red"', 'class="box red"', "cards on the page do not match", True),
        ]:
            with self.subTest(words + new[:20]):
                self.assertIn(old, text)
                bad = check.check_page(GOOD, text.replace(old, new), late)
                self.assertTrue(any(words in b for b in bad), (words, bad))

    def test_odd_text_is_only_text(self):
        odd = '<img src=x onerror="alert(1)"></script><script>alert(2)</script> & "quotes"'
        review = item(RED, "what", to=odd)
        review["name"], review["items"][CHOICE]["options"][1] = 'A "<b>" & \'c\'', '"><script>'
        review["items"][CHOICE]["answer"] = '"><script>'
        self.assertEqual(check.check_review(review), [])
        self.assertEqual(check.check_page(review, make_page.review_page(review)), [])
        self.assertEqual(check.check_page(review, make_page.after_page(review), after=True), [])

    def test_the_after_page_shows_only_the_yes_answers(self):
        page = make_page.after_page(GOOD)
        cards = re.findall(r'<article class="card \w+"><h3>. (.*?)</h3>', page)
        self.assertEqual([c for c in cards], ["It emails without a yes", "Growth looks like a drop", "Two different limits"])
        self.assertIn("You picked: Use 5%.", page)
        self.assertRegex(page, r"Saved for later</h2><ul class=\"good\"><li>. A blank heading stops it</li></ul>")
        refused = make_page.after_page(item(HEADING, "answer", to="No"))
        self.assertRegex(refused, r"You said no</h2><ul class=\"good\"><li>. A blank heading stops it</li></ul>")
        steps = re.findall(r'<li class="s-(\w+)">', page)
        self.assertEqual(steps, ["yellow", "new", "new", "new"])
        partial = make_page.after_page(item(CHOICE, "answer", to="Later"))
        self.assertIn("\U0001F534 Partly fixed", partial)
        none = make_page.after_page(item(SIGN, "answer", to="Later", base=item(CHOICE, "answer", to="No")))
        self.assertIn("\U0001F534 Shows growth as a drop", none)
        self.assertNotIn("Partly fixed", none)

    def test_lines_that_come_and_go(self):
        page = make_page.review_page(GOOD)
        self.assertIn("One run may not find everything.", page)
        self.assertNotIn("second look", page)
        small = make_page.review_page(changed("second_look", to=False, base=changed("big", to=False)))
        self.assertNotIn("One run may not find everything.", small)
        self.assertIn("I could not take the second look for red items, so there may be more than these.", small)
        self.assertNotIn("Not opened", make_page.review_page(changed("not_opened", drop=True)))

    def test_saves_two_pages_and_never_over_a_file(self):
        with tempfile.TemporaryDirectory() as folder:
            for more in ([], ["--after"], []):
                done = self.run_it(GOOD, folder, *more)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            names = sorted(p.name for p in Path(folder).iterdir())
            self.assertEqual(names, ["Schedule tool before and after.html", "Schedule tool review 2.html", "Schedule tool review.html", "review.json"])
            look = lambda page: subprocess.run([sys.executable, str(SKILL / "scripts/check.py"), str(Path(folder) / "review.json"), str(page)], capture_output=True, text=True, encoding="utf-8")
            for name in names[:3]:
                self.assertEqual(look(Path(folder) / name).returncode, 0, name)
            gone = look(Path(folder) / "not here.html")
            self.assertIn("FAIL could not read the page", gone.stderr)
            last = Path(folder) / names[0]
            last.write_text(last.read_text(encoding="utf-8").replace("Fix it here:", "Fix it now:"), encoding="utf-8")
            self.assertIn("the closing is missing", look(last).stdout)
        self.assertFalse((SKILL / "scripts/__pycache__").exists())

    def test_a_failed_check_saves_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            for review, more in [(item(RED, "fix", drop=True), []), (item(RED, "answer", drop=True), ["--after"])]:
                done = self.run_it(review, folder, *more)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertIn("No page was saved.", done.stdout)
            (Path(folder) / "review.json").write_text("{not json", encoding="utf-8")
            broken = subprocess.run([sys.executable, str(SKILL / "scripts/check.py"), str(Path(folder) / "review.json")], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(broken.returncode, 1)
            self.assertNotIn("Traceback", broken.stderr)
            self.assertEqual([p.name for p in Path(folder).iterdir()], ["review.json"])

    def test_a_one_letter_choice(self):
        review = item(CHOICE, "options", to=["5", "10"])
        review["items"][CHOICE].update(pick="5, because it is written down.", answer="5")
        self.assertEqual(check.check_review(review, after=True), [])

    def test_a_review_that_names_the_closing(self):
        """A tool can have FINAL PROCEDURES in its own words. That does not make this the last page."""
        words = 'It says FINAL PROCEDURES and <section class="final"> at the end.'
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(self.run_it(item(RED, "what", to=words), folder).returncode, 0)
            page = str(Path(folder) / "Schedule tool review.html")
            both = subprocess.run([sys.executable, str(SKILL / "scripts/check.py"), str(Path(folder) / "review.json"), page], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(both.returncode, 0, both.stdout + both.stderr)

    def test_a_page_that_lost_something_is_not_saved(self):
        whole = make_page.review_page
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "review.json"
            source.write_text(json.dumps(GOOD), encoding="utf-8")
            with mock.patch.object(make_page, "review_page", lambda r: whole(r).replace(GOOD["items"][HEADING]["fix"], "")), \
                    mock.patch.object(sys, "argv", ["make_page.py", str(source), folder]), contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertEqual(make_page.main(), 1)
            self.assertIn("item 4 is missing its fix on the page", said.getvalue())
            self.assertEqual([p.name for p in Path(folder).iterdir()], ["review.json"])

    def test_a_name_with_odd_marks_stays_in_the_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            done = self.run_it(changed("name", to="../../A: B?"), folder)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertEqual(len(list(Path(folder).glob("*.html"))), 1)

    def test_the_closing_is_the_one_in_the_instructions(self):
        walk = (SKILL / "references/walk-through.md").read_text(encoding="utf-8")
        for words in [check.DISCLAIMER, *check.ASK, *check.WAYS]:
            self.assertIn(words, walk)
        for words in ("One red item is still open, so don't use the tool yet.", "One run may not find everything.",
                      "I could not take the second look for red items, so there may be more than these."):
            self.assertIn(words, walk)


if __name__ == "__main__":
    unittest.main()
