"""Tests for the architect skill's one script, list_places.py. Every file here is made up.

python test_list_places.py

It builds a small pretend tool in a temporary folder, runs the script on it, and compares the whole
answer with one written out by hand. Any Python that gives a different answer fails.
"""
import importlib.util, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve()
SCRIPT = next(p for p in (HERE.parents[1] / "architect-skill/scripts/list_places.py",
                          HERE.parents[2] / "skills/architect-skill/scripts/list_places.py") if p.is_file())
SECRET = "MADE-UP-SECRET"

TOOL = r'''import argparse, os, shutil
from pathlib import Path
def never_used(): return 1
def main():
    p = argparse.ArgumentParser()
    p.add_argument("--notes")
    p.add_argument("--named")
    p.add_argument("--must", required=True)
    leaving = False
    for row in data.get("rows", []) or []:
        leaving = True
        assert row
    try:
        Path("report.txt").write_text("MADE-UP-SECRET")
        open("log.txt", "w")
        open("log.txt", "r")
    except OSError:
        pass
    if row.get("cost") is not None and row.get("profit") is not None:
        total = 1
    print(total, "\d MADE-UP-SECRET")
    os.remove("old.txt")
    server.sendmail("a", "b", "MADE-UP-SECRET")
    shutil.copy("a.txt", "b.txt")
    database.commit()
    cursor.execute("DELETE FROM rows")
main()
'''
FILES = {
    "tool.py": TOOL,
    "careful.py": 'from pathlib import Path\nif not Path("a.txt").exists():\n    Path("a.txt").write_text("x")\n',
    "scripts/deep/store.py": 'name = "a.txt"\nopen(name, mode="a")\nMACRO = "ThisComponent.store()"\n',
    "modes.py": 'import io\nfrom pathlib import Path\nopen("log.txt", mode="w")\nopen("log.txt", mode="r")\nopen("w")\nPath("log.txt").open("w")\nio.open("log.txt", "a")\nio.open("w", "r")\n',
    "page.js": 'const key = "MADE-UP-SECRET";\nfs.writeFileSync("a.txt", key);\nfs.unlinkSync("b.txt");\nfetch("/x", { method: "POST" });\n',
    "run.ps1": '$key = "MADE-UP-SECRET"\nSet-Content a.txt $key\nRemove-Item b.txt\nSend-MailMessage -Body $key\n',
    "run.sh": "echo MADE-UP-SECRET > a.txt\nrm -f b.txt\ncurl example.com\n",
    "SKILL.md": "Run tool.py --named MADE-UP-SECRET",
    "data.schema.json": '{"properties": {\n"always": {},\n"extra": {}},\n"required": ["always"]}',
    "old.schema.json": '{"properties": {"a": {}}, "required": null}',
    "short.py": "def f(): return 1\nf()\n",
    # these can't be read, so they have to be named. The two that open as text still count as scripts
    "broken.py": "def ( MADE-UP-SECRET",
    "broken.schema.json": "{ MADE-UP-SECRET",
    "empty_byte.py": "x = 1\0 # MADE-UP-SECRET",
    "not_text.py": b"\xff\xfe\xfa MADE-UP-SECRET",
    # these look private, so they stay closed
    "passwords.py": "open('MADE-UP-SECRET', 'w')",
    "api_token.js": "fs.writeFileSync('MADE-UP-SECRET')",
    "secrets.md": "If this were read, --notes would count as named. MADE-UP-SECRET",
    "send_mail.py": "open('MADE-UP-SECRET', 'w')",
    "tools/export-report.ps1": "Set-Content MADE-UP-SECRET",
    "exports/a.py": "open('MADE-UP-SECRET', 'w')",
    "Bluebird/send_mail.py": "open('MADE-UP-SECRET', 'w')",
    "exports.bluebird/a.py": "open('MADE-UP-SECRET', 'w')",
    "export_\u6771\u4eac.py": "open('MADE-UP-SECRET', 'w')",
    "client_big.py": "#" * 2_000_000,
    "bluebird_export.py": "open('MADE-UP-SECRET', 'w')",
    "export_10432.py": "open('MADE-UP-SECRET', 'w')",
    "clients/a.py": "open('MADE-UP-SECRET', 'w')",
    # an old copy is not the tool in use
    "Superseded/before.py": "open('MADE-UP-SECRET', 'w')",
    # these are too big, so they have to be named
    "big.py": "open('a.txt', 'w')\n" + "#" * 2_000_000,
    "scripts/big.schema.json": " " * 2_000_000,
    # these are data or somebody else's code, so they are not read
    "numbers.csv": "MADE-UP-SECRET",
    "node_modules/other.js": "fs.writeFileSync('MADE-UP-SECRET')",
}
WANT = """33 places in 10 script(s). Judge each one. A place on this list is not a problem yet.
13 file(s) or folder(s) stayed closed because of their names. This list does not cover them.
- closed: exports
- closed: send_mail.py
- closed: send_mail.py
- closed: tools/export-report.ps1
3 closed folder(s) hold instructions or code. If one is part of the tool, and not private or client data, run this again on that folder.
1 folder(s) of old copies were left out.
2 file(s) were too big to read. This list does not cover them.
- too big: big.py
- too big: scripts/big.schema.json

check that can be turned off
- tool.py:12 assert

check that does nothing when its list is empty
- tool.py:10 rows

deletes
- page.js:3 in a script or a text
- run.ps1:3 in a script or a text
- run.sh:2 in a script or a text
- tool.py:22 remove
- tool.py:26 in a script or a text

error that is ignored
- tool.py:17 except

field that can be left out
- data.schema.json:3 extra
- old.schema.json:1 a

input that can be left out
- tool.py:6 --notes: NOT named in the instructions
- tool.py:7 --named: named in the instructions

math or check that changes when a value is missing
- tool.py:19 cost, profit

moves or copies over
- tool.py:24 copy: no exists check anywhere in this file

saves
- careful.py:3 write_text: the file has an exists check, so see what it covers
- modes.py:3 open: no exists check anywhere in this file
- modes.py:6 open: no exists check anywhere in this file
- modes.py:7 open: no exists check anywhere in this file
- page.js:2 in a script or a text
- run.ps1:2 in a script or a text
- run.sh:1 in a script or a text
- scripts/deep/store.py:2 open: no exists check anywhere in this file
- scripts/deep/store.py:3 in a script or a text
- tool.py:14 write_text: no exists check anywhere in this file
- tool.py:15 open: no exists check anywhere in this file
- tool.py:25 commit: no exists check anywhere in this file

sends
- page.js:4 in a script or a text
- run.ps1:4 in a script or a text
- run.sh:3 in a script or a text
- tool.py:23 sendmail

value that is set but never used
- tool.py:9 leaving
- tool.py:11 leaving

written but never called
- tool.py:3 never_used

could not read: broken.py

could not read: broken.schema.json

could not read: empty_byte.py

could not read: not_text.py
"""


def run(*args, seed="0", warnings="default"):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", env={**os.environ, "PYTHONHASHSEED": seed, "PYTHONWARNINGS": warnings, "PYTHONIOENCODING": "utf-8"})


class ListPlaces(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        for name, text in FILES.items():
            (cls.root / name).parent.mkdir(parents=True, exist_ok=True)
            (cls.root / name).write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        cls.before = cls.snapshot()
        cls.result = run(cls.root)

    @classmethod
    def snapshot(cls):
        return {p.relative_to(cls.root).as_posix(): p.read_bytes() if p.is_file() else None for p in cls.root.rglob("*")}

    def test_whole_answer(self):
        """Every kind of place, the closed count, and the files it could not read."""
        self.assertEqual(self.result.stdout, WANT)

    def test_same_answer_every_time(self):
        self.assertEqual({run(self.root, seed=s).stdout for s in ("1", "2", "3")}, {WANT})

    def test_warnings_do_not_hide_a_file(self):
        """tool.py has an odd backslash that newer Pythons warn about. It still has to be read, quietly."""
        result = run(self.root, warnings="error")
        self.assertEqual((result.stdout, result.stderr, self.result.stderr), (WANT, "", ""))

    def test_links_are_left_alone(self):
        """Many Windows computers do not allow real links, so this one only pretends that two things are links."""
        spec = importlib.util.spec_from_file_location("list_places", SCRIPT)
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "exports").mkdir()
            (Path(folder) / "send_mail.py").write_text("open('a.txt', 'w')", encoding="utf-8")
            self.assertEqual(sorted(script.list_places(folder)[3]), ["exports", "send_mail.py"])
            with mock.patch.object(Path, "is_symlink", lambda p: p.name in ("exports", "send_mail.py")):
                self.assertEqual(script.list_places(folder)[3], [])

    def test_private_names_are_counted_but_not_named(self):
        for name in ("passwords", "api_token", "clients", "secrets", "bluebird", "10432", "\u6771", "client_big"):
            self.assertNotIn(name, (self.result.stdout + self.result.stderr).lower())

    def test_finds_a_save_whose_mode_has_a_label(self):
        """open("log.txt", mode="w") saves. open("log.txt", mode="r"), open("w") and io.open("w", "r") do not."""
        self.assertEqual([n for n in range(1, 9) if f"modes.py:{n} open" in self.result.stdout], [3, 6, 7])

    def test_names_a_closed_file_when_the_name_is_harmless(self):
        for line in ("- closed: send_mail.py", "- closed: tools/export-report.ps1", "- closed: exports"):
            self.assertIn(line, self.result.stdout.splitlines())

    def test_a_tool_with_client_in_its_name(self):
        """The folder stays closed from outside, but the answer says it holds code. Run on that folder, everything is read."""
        with tempfile.TemporaryDirectory() as folder:
            inner = Path(folder) / "client-info-form"
            inner.mkdir()
            (inner / "SKILL.md").write_text("Make a form.", encoding="utf-8")
            (inner / "form.py").write_text("open('a.txt', 'w')", encoding="utf-8")
            self.assertIn("1 closed folder(s) hold instructions or code.", run(Path(folder)).stdout)
            self.assertNotIn("client", run(Path(folder)).stdout.replace("private or client data", ""))
            self.assertIn("- form.py:1 open", run(inner).stdout)

    def test_names_a_file_that_is_too_big(self):
        for line in ("- too big: big.py", "- too big: scripts/big.schema.json"):
            self.assertIn(line, self.result.stdout.splitlines())

    def test_no_line_of_a_file_is_printed(self):
        shown = self.result.stdout + self.result.stderr
        self.assertNotIn(SECRET, shown)
        for name, text in FILES.items():
            for line in ([] if isinstance(text, bytes) else text.splitlines()):
                if len(line.strip()) > 7:
                    self.assertNotIn(line.strip(), shown, name)

    def test_it_changes_nothing(self):
        self.assertEqual(self.snapshot(), self.before)

    def test_it_only_lists(self):
        """Finding places is not a failure, so it never says pass or fail."""
        self.assertEqual(self.result.returncode, 0)
        self.assertNotRegex(self.result.stdout.upper(), r"\b(PASS|FAIL)")

    def test_no_folder_is_an_error(self):
        for args in ((), (self.root / "not-here",), (self.root / "tool.py",), (self.root, self.root)):
            result = run(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Give one folder", result.stderr)

    def test_empty_folder(self):
        with tempfile.TemporaryDirectory() as empty:
            result = run(empty)
        self.assertEqual((result.returncode, result.stdout),
                         (0, "0 places in 0 script(s). Judge each one. A place on this list is not a problem yet.\n"))

    def scan(self, files):
        with tempfile.TemporaryDirectory() as folder:
            for name, content in files.items():
                path = Path(folder) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            result = run(folder)
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            self.assertNotIn(SECRET, result.stdout)
            return result.stdout

    def test_switches_used_in_conditions(self):
        out = self.scan({"go.py": """
parser.add_argument("--skip-step", action="store_true")
parser.add_argument("--no-check", action="store_false", dest="verify")
parser.add_argument("--assume-ok", action="store_const", const=1)
parser.add_argument("--force", action="store_true")
parser.add_argument("--allowance", action="store_true")
if args.skip_step or not args.verify: go()
if args.assume_ok: go()
if args.allowance: go()
"""})
        self.assertIn("6 places in 1 script", out)
        self.assertIn("go.py:5 --force", out)  # nothing in the file uses it in an if, and it can still let a check pass
        self.assertIn("go.py:2 --skip-step", out)
        for place in ("go.py:2", "go.py:3", "go.py:4", "go.py:7", "go.py:8"):
            self.assertIn(place, out)

    def test_switches_without_a_stop(self):
        out = self.scan({"go.py": """if not settings.skip_checks: validate()
if config.get("force"): go()
if opts["allow_extra"]: go()
if approved: go()
if not opts.other: go()
if row.get("force"): go()
"""})
        self.assertIn("4 places", out)
        for n in range(1, 5):
            self.assertIn(f"go.py:{n} ", out)

    def test_stops_and_the_switch_that_lets_them_pass(self):
        out = self.scan({"go.py": """parser.add_argument("--force", action="store_true")
args = parser.parse_args()
if bad and not args.force: raise ValueError()
if not args.extra and bad: exit()
if bad and args.mode != "MADE-UP-SECRET": sys.exit()
if "normal" != settings["mode"] and bad: parser.error("bad")
if bad and not os.getenv("LOCAL"): return
if not os.environ.get("LOCAL") and bad: continue
mode = config.get("mode")
if bad and mode != 1: return
"""})
        self.assertIn("7 places in 1 script", out)
        for n in (3, 4, 5, 6, 7, 8, 10):
            self.assertIn(f"go.py:{n} ", out)
        self.assertNotIn("go.py:1 ", out)

    def test_ordinary_values_and_non_stops(self):
        out = self.scan({"go.py": """if not path.exists(): return
if a and not b: raise ValueError()
if a and b != 0: exit()
if bad and not row.ready: continue
if bad and not args.extra: print("check")
if bad or not args.extra: return
if bad and not path.exists(): return
parser.add_argument("--forceful", action="store_true")
if args.forceful: go()
"""})
        self.assertIn("0 places", out)

    def test_option_and_environment_aliases(self):
        out = self.scan({"go.py": """parser.add_argument("--approved", action="store_true")
opts = parser.parse_args()
ok = opts.approved
if failed and not ok: return
mode = os.environ["MODE"]
if mode != "regular" and failed: return
""", "notes.md": "Try --approved.\n"})
        self.assertIn("2 places in 1 script", out)
        self.assertIn("go.py:4 ", out)
        self.assertIn("go.py:6 ", out)

    def test_named_switch_without_a_parser(self):
        out = self.scan({"go.py": "if failed and not approved: return\nif failed and not approval: return\n"})
        self.assertIn("1 places", out)
        self.assertIn("go.py:1 ", out)

    def test_boolean_arguments_and_a_parsed_namespace(self):
        out = self.scan({"go.py": """def main(mode: bool, extra=False):
    options = parser.parse_args()
    if failed and not mode: return
    if not extra and failed: return
    if failed and not options.other: return
"""})
        self.assertIn("3 places", out)
        for n in (3, 4, 5):
            self.assertIn(f"go.py:{n} ", out)

    def test_no_data_values_as_switches(self):
        out = self.scan({"go.py": """def main(a, b):
    if a and not b: return
    if bad and not row.get("force"): return
    if bad and not path.exists(): return
    if bad and not entry.ready: return
""", "plain.json": '{"label":"--skip", "text":"\\"force\\": true"}',
            "local.ini": "# no = true\nname = skip\n",
        })
        self.assertIn("0 places", out)

    def test_other_scripts_and_instructions(self):
        out = self.scan({
            "go.ps1": "Run -Force\nif ($SkipCheck) { Run }\n",
            "go.sh": "run --force\nrun --skip-x\n",
            "go.js": 'run("--no-verify")\n',
            "go.ts": 'run("--assume-ok")\n',
            "guide.md": "Use --force and --skip-x.\nAllow an override.\nTry `--ignore-limit`.\n--forceful --allowance\n",
        })
        self.assertIn("7 places in 4 script", out)
        for place in ("go.ps1:1", "go.ps1:2", "go.sh:1", "go.sh:2", "go.js:1", "go.ts:1", "guide.md:3"):
            self.assertIn(place, out)
        self.assertNotIn("guide.md:1", out)

    def test_data_stays_closed(self):
        names = ("payroll.json", "data.yaml", "data.yml", "misconfiguration.json",
                 "settings/payroll.json")
        with tempfile.TemporaryDirectory() as folder:
            for name in names:
                path = Path(folder) / name
                path.parent.mkdir(exist_ok=True)
                path.write_text('{"force": true}', encoding="utf-8")
            spec = importlib.util.spec_from_file_location("list_places", SCRIPT)
            script = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(script)
            with mock.patch.object(Path, "read_text", side_effect=AssertionError("opened data")):
                self.assertEqual(script.list_places(folder)[0], [])

    def test_settings_used_to_stop(self):
        out = self.scan({
            "go.py": """OPT = json.load(open("options.json"))
if not OPT["skip_checks"] or OPT.get("halt"): raise SystemExit("stop")
prefs = json.loads(Path("prefs.json").read_text())
ready = prefs.get("ready")
if bad and ready: exit()
rules = yaml.safe_load(Path(__file__).with_name("rules.yaml").read_text())
if rules.get("run_now") or good: go()
else: exit()
folder = Path(__file__).parent
more = yaml.safe_load((folder / "more.yml").read_text())
if not more["go_now"]:
    if bad: exit()
if OPT["unused"]: go()
if OPT["number"]: exit()
if OPT["nested"]: exit()
""",
            "options.json": '{"skip_checks": true, "halt": false, "unused": false, "number": 1, "data": {"nested": true}}',
            "prefs.json": '{\n  "ready": false\n}',
            "rules.yaml": "run_now: OFF # comment\nother: yes\n",
            "more.yml": "go_now: 'yes'\n",
        })
        self.assertIn("8 places", out)
        for at in ("options.json:1", "prefs.json:2", "rules.yaml:1", "more.yml:1"):
            self.assertIn(f"- {at} a setting\n", out)
        for n in (2, 5, 7, 11):
            self.assertIn(f"- go.py:{n} a switch or setting\n", out)
        for word in ("skip_checks", "halt", "ready", "run_now", "go_now", "unused", "true", "false", "OFF", "yes"):
            self.assertNotIn(word, out)

    def test_boolean_comparison_lists_both_lines(self):
        out = self.scan({
            "go.py": """opt = json.load(open(Path("sub") / "options.json"))
if False == opt.get("ready"): exit()
""",
            "sub/options.json": '{\n  "ready": false\n}',
        })
        self.assertIn("- go.py:2 a switch or setting\n", out)
        self.assertIn("- sub/options.json:2 a setting\n", out)

    def test_only_read_files_used_for_a_stop(self):
        spec = importlib.util.spec_from_file_location("list_places", SCRIPT)
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("data.json", "client_options.json", "unused.yaml", "options.json", "payroll.json"):
                (root / name).write_text('{"paid": true}', encoding="utf-8")
            (root / "go.py").write_text("""rows = json.load(open("data.json"))
for row in rows:
    if not row["paid"]: continue
opt = json.load(open("client_options.json"))
if opt["paid"]: exit()
opt = json.load(open("options.json"))
if opt["paid"]: exit()
for folder in Path("incoming").iterdir():
    payroll = json.load(open(folder / "payroll.json"))
    if payroll["paid"]: exit()
box = Path(".")
box, _ = Path("incoming"), 0
payroll = json.load(open(box / "payroll.json"))
if payroll["paid"]: exit()
""", encoding="utf-8")
            read = Path.read_text

            def guarded(path, **kwargs):
                self.assertIn(path.name, ("go.py", "options.json"))
                return read(path, **kwargs)

            with mock.patch.object(Path, "read_text", guarded):
                self.assertEqual(script.list_places(root)[0], [
                    (script.WAY, "go.py", 7, "a switch or setting"),
                    (script.WAY, "options.json", 1, "a setting"),
                ])
            self.assertEqual(list(script.files(root, [], [])), [root / "go.py"])

    def test_only_labels_are_printed(self):
        files = {f"local.{ext}": "skip_Pine = true\n" for ext in ("ini", "cfg", "conf", "toml")}
        files.update({
            "app-config.yaml": "allow_Pine: yes\n",
            "mySettings.yml": "  - approved_Pine: true\n",
            "preferences.json": '{"label": "skip", "bypass_Pine": true}',
            "go.ps1": "Run -ForcePine\nif ($SkipPine) { Run }\n",
            "guide.md": "Try --ignore-Pine.\n",
            "go.py": """def go():
    if settings.skip_Pine: go()
""",
            "apiKey-config.json": '{"force": true}',
            "dbPassword/other.ini": "force = true",
            "accessToken.cfg": "force = true",
        })
        out = self.scan(files)
        self.assertNotIn("Pine", out)
        self.assertEqual(out.count(" a setting\n"), 7)
        self.assertEqual(out.count(" a switch\n"), 3)
        self.assertIn("go.py:2 a switch or setting", out)
        for word in ("apiKey", "dbPassword", "accessToken"):
            self.assertNotIn(word, out)

    def test_off_settings(self):
        out = self.scan({
            "local.ini": "force = FALSE\nskip_checks = no\nallow = off\nignore = 0\n",
            "local.toml": 'override = "None"\nbypass = ""\n',
            "preferences.yaml": "skip: null\nforce: # empty\nchecks: OFF # disabled\n",
            "setting.yml": "verify: no\nvalidate: false\nrequire: 0\n",
            "preferences.json": '{"skip": false, "force": null, "allow": "", "rules": {"check": 0}}',
            "configuration.json": '{"label": "\\"skip\\":true", "validation": "false"}',
            "other-settings.json": '{"check": null, "verify": "", "validate": "none", "require": true}',
        })
        self.assertIn("6 places", out)
        for at in ("preferences.yaml:3", "setting.yml:1", "setting.yml:2", "setting.yml:3",
                   "preferences.json:1", "configuration.json:1"):
            self.assertIn(at + " a setting", out)


if __name__ == "__main__":
    unittest.main()
