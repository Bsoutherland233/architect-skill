"""Plant one mistake at a time and make sure the check catches it. Run: python evals/test_check_skill.py"""
import shutil, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.dont_write_bytecode = True
from check_skill import ROOT, check

S, Y, E, T = "SKILL.md", "agents/openai.yaml", "references/example-blueprint.md", "references/tier-matrix.md"
PLANT = {
    "refuses": (S, "license: MIT", "license: MIT\nrisk: low"),
    "description must": (S, "Read-only check", "Read-only check " + "x" * 400),
    "long dash": (S, "## Ground rules", "## Ground rules \u2014"),
    "not there": (S, "references/tier-matrix.md", "references/tiers.md"),
    "short_description": (Y, "See what is broken", "See everything that might possibly be broken in it"),
    "over 1,200": (S, "## Ground rules", "word " * 700 + "\n## Ground rules"),
    "person column": (E, "A person decides and signs", "Human"),
    "zero prior year": (E, '"N/A"', '"New"'),
    "locks in": (E, "match the approved results", "match v1 to the penny on all three"),
    "missing file": ("LICENSE", None, None),
    "the name label": (S, "name: architect-skill\n", ""),
    "name label must": (S, "name: architect-skill\n", "name: Architect Skill!!\n"),
    "header line that": (S, "description: Read-only", 'description: "Read-only'),
    "breaks the upload": (S, "  risk: low", "\trisk: low"),
    "changed in SKILL.md: 4.": (S, "**Do not open**", "**Open**"),
    "changed in SKILL.md: **Read": (S, "and delete nothing", "and delete what you like"),
    "changed in SKILL.md: open": (S, "Never open a password file.", ""),
    "changed in SKILL.md: Sign": (S, "and anything that goes out sit", "sit"),
    "changed in SKILL.md: Tier 1": (S, "Tier 2 600", "Tier 2 6000"),
    "changed in SKILL.md: give": (S, "give the plan and stop", "start building"),
    "tier-matrix.md: A person": (T, "- A person says yes before anything is sent, posted, or filed.", "-"),
    "example-blueprint.md: `=IF": (E, 'IF(CY=0,0,"N/A"),(CY-PY)/ABS(PY)', '"N/A",(CY-PY)/PY'),
}
fails = 0
if check(ROOT / "architect-skill"):
    print("FAIL the real skill does not pass"); fails += 1
for want, (f, a, b) in PLANT.items():
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "architect-skill"
        shutil.copytree(ROOT / "architect-skill", d)
        if a is None:
            (d / f).unlink()
        else:
            x = (d / f).read_text(encoding="utf-8")
            assert a in x, (want, "plant did not fit")
            (d / f).write_text(x.replace(a, b), encoding="utf-8")
        got = check(d)
        ok = any(want in g for g in got)
        fails += not ok
        print("PASS" if ok else "FAIL", want, "" if ok else got)
sys.exit(bool(fails))
