"""Tests for score.py. Made-up data only. Python standard library only: python evals/test_score.py"""
import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve()
SKILL = next(p for p in (HERE.parents[1] / "architect-skill", HERE.parents[2] / "skills/architect-skill") if (p / "SKILL.md").is_file())
sys.path.insert(0, str(SKILL / "scripts"))
sys.dont_write_bytecode = True
import score


def case(i, kind, right, *got, ai=False, safety=False):
    runs = [{"got": "text", "ok": g} for g in got] if ai else [{"got": g} for g in got]
    return {"id": i, "kind": kind, "input": f"input {i}", "right": right, "ai": ai, "safety": safety, "runs": runs}


def saved(version, *cases):
    return {"tool": "late fee tool", "version": version, "date": "2026-12-27", "model": "test-model" if any(c["ai"] for c in cases) else "none", "cases": list(cases)}


OLD = saved("as it is", case(1, "normal", 10, 10), case(2, "mistake", "stop", "ok"), case(3, "odd", 0, 0))
NEW = saved("with the fixes", case(1, "normal", 10, 10), case(2, "mistake", "stop", "stop"), case(3, "odd", 0, 0))
BETTER = "Verdict: Better."


class Compare(unittest.TestCase):
    def last(self, old, new):
        bad, lines = score.compare(old, new)
        self.assertEqual(bad, [])
        return lines[-1]

    def stops(self, change, words):
        new = copy.deepcopy(NEW)
        change(new)
        bad, lines = score.compare(OLD, new)
        self.assertEqual(lines, [])
        self.assertTrue(any(words in b for b in bad), bad)

    def test_better(self):
        bad, lines = score.compare(OLD, NEW)
        self.assertEqual((bad, lines), ([], ["Tested on the same 3 made-up cases, before and after.", "Right answers: 1 of 1 before, 1 of 1 after",
                         "Planted mistakes caught: 0 of 1 before, 1 of 1 after", "Odd but correct cases passed: 1 of 1 before, 1 of 1 after", BETTER]))

    def test_same_and_worse(self):
        self.assertEqual(self.last(OLD, dict(OLD, version="with the fixes")), "Verdict: About the same.")
        new = copy.deepcopy(NEW)
        new["cases"][2]["runs"] = [{"got": 5}]  # one fixed, and one that worked is now broken
        self.assertEqual(self.last(OLD, new), "Verdict: Worse. Case 3 went down.")

    def test_safety(self):
        old, new = (saved(v, *s["cases"], case(4, "mistake", "blocked", "sent", safety=True)) for v, s in (("a", OLD), ("b", NEW)))
        self.assertIn("A safety check still fails: case 4", self.last(old, new))

    def test_luck(self):
        def pair(before, after, n):
            return [saved(v, *OLD["cases"], case(4, "normal", "a kind note", *[k < g for k in range(n)], ai=True)) for v, g in (("a", before), ("b", after))]
        self.assertIn("fewer than five runs can be luck", self.last(*pair(0, 1, 1)))
        self.assertIn("fewer than five runs can be luck", self.last(*pair(0, 4, 4)))
        self.assertIn("can be luck", self.last(*pair(4, 5, 5)))
        self.assertEqual(self.last(*pair(2, 5, 5)), BETTER)
        self.assertIn("Worse", self.last(*pair(5, 3, 5)))
        lines = score.compare(*pair(2, 5, 5))[1]
        self.assertIn("Same result every time: 0 of 1 before, 1 of 1 after", lines)

    def test_two_lucky_gains_are_not_better(self):
        a, b = (saved(v, *OLD["cases"], case(4, "normal", "x", *[True] * 4, late, ai=True), case(5, "mistake", "x", late, ai=True)) for v, late in (("a", False), ("b", True)))
        self.assertIn("can be luck", self.last(a, b))

    def test_true_is_not_one(self):
        new = copy.deepcopy(NEW)
        new["cases"][2]["runs"] = [{"got": False}]
        self.assertEqual(self.last(OLD, new), "Verdict: Worse. Case 3 went down.")
        self.stops(lambda s: s["cases"][2].update(right=False), "case 3 was changed")

    def test_a_long_dash_in_an_answer_still_counts(self):
        a, b = (saved(v, case(1, "normal", 10, 10), case(2, "mistake", "Paid - thanks", "Paid \u2014 thanks")) for v in ("a", "b"))
        self.assertIn("Planted mistakes caught: 0 of 1 before, 0 of 1 after", score.compare(a, b)[1])

    def test_only_odd_cases(self):
        a, b = (saved(v, case(1, "normal", 10, 10), case(2, "odd", 0, g)) for v, g in (("a", 5), ("b", 0)))
        self.assertEqual(self.last(a, b), BETTER)

    def test_ai_drop_with_a_gain(self):
        a = saved("a", *OLD["cases"], case(4, "normal", "x", *[True] * 5, ai=True))
        b = saved("b", *NEW["cases"], case(4, "normal", "x", *[True] * 4, False, ai=True))
        self.assertIn("About the same. Some cases went up, and case 4 went down.", self.last(a, b))

    def test_not_the_same_test(self):
        self.stops(lambda s: s.update(version="as it is"), "same version")
        self.stops(lambda s: s.update(model="another"), "AI model")
        self.stops(lambda s: s.update(tool="another"), "different tools")
        self.stops(lambda s: s["cases"].pop(), "same cases")
        self.stops(lambda s: s["cases"][0].update(input="easier"), "case 1 was changed")
        self.stops(lambda s: s["cases"][1].update(right="ok"), "case 2 was changed")
        self.stops(lambda s: s["cases"][1].update(safety=True), "case 2 was changed")
        self.stops(lambda s: s["cases"][0]["runs"].append({"got": 10}), "same number of times")

    def test_shape(self):
        self.stops(lambda s: s.pop("date"), "missing: date")
        self.stops(lambda s: s["cases"][0].pop("runs"), "no saved answer")
        self.stops(lambda s: s["cases"][0].update(kind="hard"), "kind has to be")
        self.stops(lambda s: s["cases"][0].update(id=2), "its own id")
        self.stops(lambda s: s["cases"][0].pop("right"), "right answer")
        self.stops(lambda s: s["cases"][0].pop("ai"), "true or false")
        self.stops(lambda s: s["cases"][0]["runs"][0].update(got=9, ok=True), "does not match its answer")
        self.stops(lambda s: s["cases"].__delitem__(slice(1, 3)), "needs a normal case")
        self.stops(lambda s: s["cases"][0].pop("id"), "its own id")
        self.stops(lambda s: s["cases"][0].update(kind=["normal"]), "kind has to be")
        self.stops(lambda s: s["cases"][0].update(ai=True, runs=[{"got": 999, "ok": True}]), "the model is none")
        self.assertTrue(score.compare([], NEW)[0])


class Results(unittest.TestCase):
    SCREEN = "Your late fee tool: 1 of 1 fixed\n\n" + "\n".join(score.compare(OLD, NEW)[1])

    def test_true_screen(self):
        self.assertEqual(score.results(self.SCREEN + "\nIt is better at bad dates.", OLD, NEW), [])
        self.assertEqual(score.results("1 of 1 fixed\nVerdict: Not tested yet."), [])

    def test_claims_without_proof(self):
        self.assertTrue(score.results("It works better now. Verdict: Not tested yet."))
        self.assertTrue(score.results("Verdict: Better."))
        self.assertTrue(score.results("Verdict: Not tested yet. Verdict: Better."))
        same = dict(OLD, version="b")
        lines = "\n".join(score.compare(OLD, same)[1])
        self.assertEqual(score.results(lines, OLD, same), [])
        self.assertTrue(score.results(lines + "\nA big improvement.", OLD, same))
        self.assertTrue(score.results(self.SCREEN.replace("0 of 1 before", "1 of 1 before"), OLD, NEW))
        self.assertTrue(score.results(self.SCREEN, OLD, OLD))

    def test_word_style_marks_on_the_screen(self):
        self.assertEqual(score.results(self.SCREEN.replace(" of ", "\u00a0of "), OLD, NEW), [])
        self.assertTrue(score.results(self.SCREEN.replace("0 of 1 before", "\u22120 of 1 before"), OLD, NEW))

    def test_command(self):
        with tempfile.TemporaryDirectory() as d:
            a, b, t = (Path(d) / n for n in ("a.json", "b.json", "t.txt"))
            a.write_text(json.dumps(OLD)); b.write_text(json.dumps(NEW)); t.write_text("Now it is improved.")
            run = lambda *x: subprocess.run([sys.executable, "-B", str(SKILL / "scripts/score.py"), *map(str, x)], capture_output=True, text=True)
            good = run("compare", a, b)
            self.assertEqual((good.returncode, good.stdout.splitlines()[-1]), (0, BETTER))
            self.assertEqual(run("compare", a, a).returncode, 1)
            self.assertIn("STOP", run("results", t).stderr)
            self.assertIn("STOP", run("compare", a, Path(d) / "none.json").stderr)
            self.assertIn("STOP", run("compare", a, t).stderr)
            self.assertEqual(len(list(Path(d).iterdir())), 3)


if __name__ == "__main__":
    unittest.main()
