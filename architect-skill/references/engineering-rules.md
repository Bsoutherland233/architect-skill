# Engineering rules (Step 4, Tier 2 and Tier 3)

Use only what the tier calls for. Tiers are for you, not the user. Light Tier 2 uses rules 1, 3, 4, 5, 7, and 8. Full Tier 2 adds rule 2. Tier 3 adds rule 6.

1. **Split the work.** Never change the original files. Code: reading clean files, math, sorting, layout, checks. AI: wording, proposals, judgment. A person: exceptions, approvals, sign-off, anything that goes out.
2. **Read, load, build (full Tier 2 and Tier 3).** Load the originals into one clean data file (JSON) with steady IDs and a schema, which is a written list of what each field must look like. Build the output from that file, with live formulas where people expect them.
3. **Three lanes for source files.** Clean export: code reads it. Scan or messy file: AI proposes the rows, code checks footings and tie-outs, a person settles what is left. Not readable: stop and ask.
4. **Stop or list.** Every check is one or the other. *Stop* means wrong: a total that does not tie, a missing file, a formula error. *List* means unusual but allowed: a credit balance, a new account, a large change. Nothing is hidden and nothing is only a soft warning.
5. **One script runs the show.** One command builds, checks, and gets it ready. The AI does not choose whether the check runs. If a check fails, the work is not ready. A person says yes before anything goes out. If there is no proof a check ran, say **Not reviewed**, never passed.
6. **One shared core (Tier 3).** Shared rules live in one place. If a tool must travel alone, a script copies the core in and records its fingerprint.
7. **Rules carry their proof.** Each rate, limit, and tax rule sits in a settings file with its source, year, and approver. The words point to that file and do not repeat the number. In one small tool, a note beside the number is enough. Code can stop on a rule from the wrong year, but it does not check for an approver.
8. **Know what it needs.** List every add-on and version. Test a start on a clean copy, only after a yes that names the test.

## Tests

- Made-up data only. Normal cases, one odd but correct case that must pass, and one planted mistake for each check that must fail for the right reason.
- **Before and after, for every upgrade.** Run the old and new versions on the same made-up cases, three to five to start, and count what each one catches. First block anything that could send, post, or delete, or touch any file, account, or data outside the test folder. If you can't be sure, do not run it. Keep the new one only if every safety check passes and it does as well or better on every case.
- **When AI decides part of the answer,** run a case more than once. Passing once can be luck.
- **Every real miss** becomes a made-up test case for good.

**Big builds only (full Tier 2 and Tier 3):**

- **Blind scoring.** The before and after is scored by someone who does not know which is which. Keep the score.
- **Same answer twice.** Two people run it on the same inputs with the same approved decisions. If the answers differ, a step that belongs in code is still in the instructions.

## Upgrades

- Keep a dated copy of the working version before you start.
- Write down the approved expected results. Do not treat the old output as right just because it is old. Goal: **no unexplained differences**. Each planned difference is listed and approved.
- An old version as the full answer key (an Oracle) is for Tier 3, and it follows the same rule.
- If you cut rules from the instructions, record where each one went.

## Full build (big builds only, and only when asked)

| Stage | Work | Done when |
|---|---|---|
| 1. Safe start | Backup copy, approved expected results | The backup opens and the results are signed off |
| 2. Read and check | Reader, data file, checks | Each planted mistake fails, the odd but correct case passes |
| 3. Build | Output from the data file, one command, short instructions | No unexplained differences on the practice set |
| 4. Prove it | Blind before and after score, two-person run | Same answer twice, and a person approves |
