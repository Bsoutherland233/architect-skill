# Example Blueprint (Calibration Anchor - Fictional Tier 2 Upgrade)

Read this sample before Step 4 when drafting a Tier 2 or Tier 3 blueprint. Match this exact structure, brevity, and altitude.

---

### 1. Verdict Header

- **Target:** `variance-schedule-builder` (fictional example)
- **Mode:** Mode A (Upgrade Existing)
- **Tier:** Tier 2 (Single Data / Document / File Builder) - ingests trial balance exports, computes dollar and percentage variances, and outputs formatted Excel + HTML schedules.

### 2. AI vs. Code Split Table

| Moves to Deterministic Code | Stays AI Judgment | Retired / Avoided Bloat |
|---|---|---|
| Trial balance parsing, sign normalization, and penny tie-out | Proposing which unusual accounts merit management follow-up | 400 lines of prompt prose describing Excel borders and bolding |
| Materiality threshold math and variance `%` calculations | Drafting plain-English client questions for flagged accounts | Mutating a prior-year Excel template cell by cell |
| Scratch Excel/HTML rendering from semantic style tokens | Reviewing edge-case account groupings with the user | Warning-only validation checks that still exit 0 |
| All-fatal `check.py` (formulas, rounding, print fit, zero errors) | Final approval of threshold exceptions and client send | Bundling 20 MB of sample client files inside the skill zip |

### 3. Proposed Building Blocks

- **JSON Schema (`_data/`):** `trial_balance.json` (stable `ACCT-*` IDs, CY/PY balances, source SHA-256) and `flagged_variances.json` (threshold rulings, draft questions).
- **Deterministic Scripts:** `extract_tb.py` (read-only originals), `build_schedule.py` (clean template + live Excel formulas), `check.py` (all-fatal validator reading `rules.json`).
- **Rule Ledger (`rebuild/rule_ledger.csv`):** Maps every sentence trimmed from the old `SKILL.md` to `rules.json`, `check.py`, or `references/`.
- **Golden Sets (`evals/`):** 3 synthetic trials (standard, negative-balance/zero-PY edge case, 500-account scale) + 1 valid edge-case control (zero-PY `"N/A"` percentage) + 8 isolated single-defect negative tests.

### 4. Staged Build Plan

1. **Stage 1 (Safe Baseline):** Freeze working v1 on `main`, branch `upgrade-v2`, capture v1 output as an Oracle baseline. *Gate: backup verified and Oracle outputs saved.*
2. **Stage 2 (ETL + Fatal Linter):** Build `extract_tb.py`, JSON schemas, and `check.py` proven against 1 positive control and 8 planted single-defect tests. *Gate: 8/8 defects fail fatally, positive control exits 0.*
3. **Stage 3 (Clean Builder + Parity):** Build `build_schedule.py`, slim `SKILL.md` with Rule Ledger, and prove v2 matches v1 Oracle values to the penny on all 3 Golden Sets. *Gate: 0 variances vs. Oracle, 0 linter findings.*

### 5. Open Decision

Question 1: When prior-year balance is zero and current-year balance is non-zero, should the variance percentage cell display `"N/A"` (text) or `100.0%`?

Recommended answer: Display `"-"` or `"New"` via a clean `IF(PY=0, "New", (CY-PY)/ABS(PY))` formula. Showing `100.0%` misstates growth on a brand-new account, while raw `#DIV/0!` breaks the fatal formula-error linter.

---

### Bonus Sample: Tier 1 Restraint (Fictional Voice Skill)

- **Target:** `client-email-rewriter` | **Mode:** Mode A (Upgrade Existing) | **Tier:** Tier 1 (Light Text / Voice) - pure prose rewriting with zero structured data math.
- **AI vs. Code Split:** Moves to code: optional 10-line banned-dash check only. Stays AI judgment: voice, tone, clarity, and fact preservation. Avoided bloat: zero ETL, zero JSON schema, zero file builder.
- **Golden Evals:** 3 prompt evals (wordy email, fact-preservation edge case, out-of-scope refusal).
- **Question 1:** Should this skill run an optional banned-dash script or stay 100% prompt-only? Recommended answer: Stay prompt-only unless em dashes recur in evals.
