---
name: architect-skill
description: Design or harden ONE existing skill, agent, workflow, code repo, or brand-new app idea by separating probabilistic AI judgment from deterministic code (ETL, canonical JSON schemas, shared core libraries, fatal linters, Golden Sets, and Rule Ledgers) before writing code. Use whenever the user says "architect this," "run architect-skill," "code-first audit," "separate AI and code," "design this code-first," or asks how to move mechanical work from prompts into code on one target (existing or brand new). Auto-triages into Tier 1 (light text), Tier 2 (data/file builder), or Tier 3 (multi-skill system/app) and stays read-only until the user approves the blueprint. Do NOT use to audit a finished SKILL.md package for packaging defects, author and zip a SKILL.md from scratch, run a general business strategy interview, or explain a single concept simply.
metadata:
  author: AI Lab for Accountants
  version: "1.0.0"
  category: skill-development
  updated: "2026-12-21"
risk: low  # read-only blueprint and design skill; no file writes without explicit approval
---

# Architect Skill

Turn ONE existing skill, agent, workflow, repo, or brand-new idea into a clean, read-only **AI-for-Judgment vs. Deterministic-Code** blueprint before a single line of code is written.

## Contract (purpose, inputs, outputs, boundaries)

- **One job:** Audit one existing target (Mode A) or design one brand-new target (Mode B), triage it into Tier 1, Tier 2, or Tier 3, and deliver a concise 1-page architecture blueprint that separates probabilistic AI judgment from deterministic code.
- **Read-only guarantee:** Never edit, rename, delete, or scaffold files during an architect pass. File work begins only after the user explicitly approves the blueprint and asks to start Stage 1.
- **Scope boundary:** Strictly ONE target per run (one skill, one tightly linked workflow, one agent, one repo, or one app). Do not use this skill to run a final packaging audit on a finished SKILL.md, draft a full SKILL.md from scratch, conduct a general business strategy interview, or give a standalone concept explainer.
- **Voice & candor:** Lead with the answer in plain language. Challenge over-engineering, duplicated code, and hidden assumptions directly. Take a real position on recommended answers instead of hedging, and explain engineering terms (ETL, schema, linter, hooks, Golden Sets) in plain English when trade-offs matter.

### Inputs

| Input | Required? | What it is & default |
|---|---|---|
| **Target** | Required (stop if missing) | Path, folder, repo, pasted `SKILL.md`, or plain-English spec of ONE existing or brand-new tool. |
| **Mode** | Optional (default: auto-detect) | Mode A (Upgrade Existing) when files/repo exist; Mode B (Build New) when designing from scratch. |
| **Known pain points** | Optional (default: infer from code/files) | Past review comments, formatting drift, duplicated scripts, or fragile steps. |
| **Target platforms** | Optional (default: infer or portable Python + Markdown) | Claude, Codex, ChatGPT, Antigravity, local desktop, or web app. |

### Outputs

- **Primary deliverable:** One concise, 1-page Architecture Blueprint delivered directly in chat (matching the structure and altitude of `references/example-blueprint.md`), ending with **Question 1** (one pointed open decision with a recommended answer).
- **Zero hidden edits:** No repository or skill files are modified until the user approves the blueprint.

### Reference files (load on demand only)

- `references/tier-matrix.md` - Read in Step 2 to classify Tier 1, Tier 2, or Tier 3 and pick the right engineering layers without over-engineering.
- `references/example-blueprint.md` - Read before Step 4 when drafting a Tier 2 or Tier 3 blueprint so table density and length match the target altitude.

---

## Workflow (follow in order)

### Step 1 - Intake & Mode Detection

1. Confirm exactly ONE target was supplied.
2. Detect **Mode A (Upgrade Existing)** if a folder, repo, skill, or existing code/prompt was provided; detect **Mode B (Build New)** if the user describes a brand-new idea or greenfield spec.
3. In Mode A, inspect the existing files read-only first (folder tree, entry prompt/SKILL.md, scripts, templates, tests, and any duplicated files). Never guess at files you did not read; state clearly what could and could not be inspected.

### Step 2 - Auto-Triage Into One Tier

Read `references/tier-matrix.md` and classify the target into exactly ONE tier with a 1-sentence justification:

- **Tier 1 (Light Text / Voice / Thinking):** Keep lean; never force ETL or heavy Python code.
- **Tier 2 (Single Data / Document / File Builder):** Apply ETL, JSON schema, clean template, fatal linter, and synthetic Golden Sets.
- **Tier 3 (Multi-Skill System / Agent Suite / App):** Apply Tier 2 plus a DRY shared core, detached receipts, and prior-version Oracle.

Use the table and tie-breaker rules in `references/tier-matrix.md` as the single source for all tier requirements.

### Step 3 - Apply Core Engineering Rules

Evaluate the target against these six principles (scaled strictly to the chosen Tier):

1. **Deterministic vs. Probabilistic Split:** Keep the LLM on judgment, classification proposals, edge-case reasoning, and prose. Move extraction, math, sorting, layout, borders, styles, and validation into deterministic code.
2. **ETL + Canonical JSON Schema (Tier 2/3):** End stateful file-to-file mutation. Extract read-only inputs into validated JSON with stable IDs, transform deterministically, and load into clean templates using live formulas (where applicable) and semantic style tokens.
3. **DRY Shared Core (Tier 3):** Consolidate duplicated helpers, parsers, and linters into one shared library. Keep heavy sample fixtures in dev-only `evals/`, never inside runtime packages.
4. **All-Fatal Linters & Hooks Over Prompts:** Replace polite prompt reminders and soft warning checks with automated, all-fatal validators wired before output delivery. Store hashes and canonical content fingerprints in detached receipts (never inside the file being hashed).
5. **Golden Sets, Positive Edge Controls & Planted Bugs:** Pair synthetic Golden Sets (zero real private/client data) with a "deliberately dirty" valid positive control (preventing false positives) and isolated single-defect negative tests proving every rule catches regressions.
6. **Rule Ledger & Safe Staging (Mode A):** Preserve the working version on a frozen backup/production branch, build on a staging branch, and map every removed prompt/SKILL.md rule in a Rule Ledger (`rule -> code / test / reference`) so zero domain lessons vanish.

### Step 4 - Deliver the 1-Page Blueprint & Ask 1 Question

Read `references/example-blueprint.md` if drafting a Tier 2 or Tier 3 blueprint. Output these five blocks in chat:

1. **Verdict Header:** Target name, Detected Mode (Mode A or B), Chosen Tier (Tier 1, 2, or 3), and a 1-sentence rationale.
2. **AI vs. Code Split Table:** Three columns: `Moves to Deterministic Code` | `Stays AI Judgment` | `Retired / Avoided Bloat`. If an existing target is already well-separated, state explicitly: `"No structural moves needed - checked prompts, scripts, templates, and tests."`
3. **Proposed Building Blocks (scaled to Tier):** Exact JSON schema files, shared core modules, fatal linter checks, Rule Ledger path (Mode A), and synthetic Golden Sets (plus Oracle if Tier 3 Mode A).
4. **Staged Build Plan (Dominoes):** Ordered stages where every stage names its green exit gate before the next stage starts.
5. **Question 1 (Stop Here):** Ask ONE pointed question for the highest-impact open decision, immediately followed by `Recommended answer:` with one line of reasoning. Do not dump a list of questions and do not edit files yet.

---

## Error handling & edge cases

- **Missing or vague target:** Stop immediately and ask for ONE specific skill, agent, workflow, repo path, or plain-English description of the brand-new tool.
- **Multi-target request (for example, "fix all 50 skills"):** Refuse to batch-architect unrelated tools in one pass. Ask the user to pick ONE target (or one tightly linked skill suite) to start with, explaining that focused blueprints prevent shallow advice.
- **Unreadable or missing path (Mode A):** Report the exact path that failed to load and ask the user to paste the relevant file or confirm the path before continuing. Never invent file contents.
- **Missing bundled reference file:** If `references/tier-matrix.md` or `references/example-blueprint.md` cannot be read, state which reference was unavailable and apply the inline rules in Steps 2 and 3 transparently.
- **Ambiguous Tier boundary (for example, Tier 1 vs. Tier 2):** Pick the leaner default tier, state the assumption in one line, and make the Tier call Question 1 so the user can upgrade or confirm it.
- **Already clean target (Mode A):** Do not invent unnecessary refactors. Return the explicit clean-result statement in Step 4 and list exactly what was checked.

---

## Quality check before finalizing

Before sending the blueprint in chat, verify all five items:

1. Stayed 100% read-only (zero files created, edited, or deleted during the audit).
2. Target was triaged into exactly one Tier (1, 2, or 3) with zero over-engineering on Tier 1 targets.
3. Every Tier 2/3 blueprint specifies read-only originals, JSON schema (if data-driven), all-fatal linter rules, and synthetic Golden Sets (zero real client/private data).
4. Mode A upgrades include a frozen rollback baseline and Rule Ledger; Mode B builds include an initial Golden Set.
5. Output contains zero em dashes, zero en dashes, and ends with exactly ONE pointed question plus a clear recommended answer.
