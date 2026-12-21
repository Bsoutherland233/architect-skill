# Tier Triage Matrix (Read in Step 2)

Use this matrix to right-size the architecture for ONE target. Never force Tier 2 or Tier 3 machinery onto a Tier 1 writing skill.

| Dimension | Tier 1: Light Text / Voice / Thinking | Tier 2: Single Data / Document / File Builder | Tier 3: Multi-Skill System, Agent Suite, or App |
|---|---|---|---|
| **Typical Targets** | Email drafters, review-comment writers, plain-English explainers, coaching/interview skills, Q&A assistants | Excel/PDF/Word/HTML generators, trial balance formatters, variance builders, CSV transformers, single-repo analyzers | Multi-skill plugin suites (such as QoE systems), multi-agent teams, full internal apps sharing data and templates |
| **Core Architecture** | Lean `SKILL.md` + on-demand `references/` + 1 worked example | ETL pipeline: Read-only originals -> Schema-validated JSON -> Clean template + semantic style tokens | Tier 2 + ONE DRY shared core library (`*_core/`) + stable immutable IDs across all JSON contracts |
| **Code vs. AI Split** | Mostly AI judgment & voice; optional tiny text-hygiene script only if recurring defects exist | AI classifies/drafts prose; deterministic code owns ALL extraction, math, sorting, layout, borders, and print fit | Same as Tier 2, plus shared extractors, writers, linters, and packagers owned in one core repo |
| **Enforcement / Linter** | Self-check checklist + banned-word/dash check | One all-fatal validator (`check`) driven by machine-readable rules JSON; zero warning loopholes | All-fatal `check` + opt-in safe formatting cleanup (`finish`) + content-aware `review-diff` + detached `.receipt.json` |
| **Testing / Evals** | 3 to 5 golden prompt evals (happy path + edge case + out-of-scope refusal) | 3 to 5 synthetic Golden Sets + 1 "deliberately dirty" valid positive control + isolated single-defect negative tests | Tier 2 + cross-module / out-of-order tests + `prior-version Oracle` tab-by-tab parity check + real-host canary |
| **Human Edit Safety** | Direct chat approval before sending | Originals read-only; explicit human approval for judgment calls | Clean Excel/file resaves emit zero business deltas; manual judgment changes stay proposed until explicit human approval |
| **Mode A Upgrade Guard** | Rule Ledger optional (only if trimming > 30% of prompt) | Frozen backup branch + Rule Ledger mapping removed prompt rules to code/tests | Frozen backup + external archive + rollback rehearsal + Rule Ledger + staged off-hours cutover |
| **Over-Engineering Red Flag** | Adding JSON databases, Python builders, or 12 release gates to a 2-page text skill | Building a hosted web app or microservice when one clean Python script + template solves the problem | Rewriting working code without an Oracle parity test or skipping a real-host pilot |

## Decision Tie-Breaker Rules

1. **Does it output numbers, tables, or formatted files that must tie or print cleanly?** If yes, minimum **Tier 2**.
2. **Do two or more skills/modules share the same parsers, formatting law, or deal/project state?** If yes, **Tier 3**.
3. **Is it pure language, reasoning, or conversation with no structured file output?** Keep it **Tier 1** and stay lean.
