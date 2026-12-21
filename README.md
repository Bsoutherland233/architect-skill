# Architect Skill

A read-only Agent Skill that turns **one** existing skill, workflow, repo, or brand-new tool idea into a 1-page **AI-for-Judgment vs. Deterministic-Code** architecture blueprint before a single line of code is written.

## What this does

- Inspects one existing skill, agent, workflow, or repo read-only (Mode A), or scopes a brand-new tool idea from scratch (Mode B).
- Auto-triages the target into **Tier 1** (light text/voice), **Tier 2** (single file/data builder), or **Tier 3** (multi-skill system/app) so simple tools do not get over-engineered.
- Draws a clear line between what stays **AI judgment** (reading nuance, proposing classifications, drafting plain English) and what moves to **deterministic code** (parsing, math, formatting, tie-outs, all-fatal validation).
- Delivers a 1-page blueprint with a staged build plan ("dominoes" with green exit gates) and stops at **Question 1** with a recommended answer.

## What this does not do

- Does **not** write, edit, rename, delete, or scaffold files during an architect pass.
- Does **not** batch-audit 20 unrelated tools in one pass (strictly one target per run).
- Does **not** replace professional judgment, review, or sign-off on any accounting, audit, or tax workpaper. The licensed practitioner reviews, decides, and signs.

## What it can read or change

- **Reads:** Only the single target folder, file, or spec you point it to, plus its own `references/` files.
- **Changes:** Nothing. It is strictly read-only until you explicitly approve the blueprint and ask to begin Stage 1.

## Setup

New to GitHub or want the fastest start? Paste this one line to Claude (or your coding agent):

> Claude, clone this repo, tell me what it does, and set it up so I can use it.

Or install manually:
- **Claude / ChatGPT / Codex / Antigravity:** Import `architect-skill.skill` from this repo (or copy the `architect-skill/` folder into your platform's `skills/` directory).
- **Any Markdown-based agent:** Point your agent at `SKILL.md` and keep `references/` alongside it.

## Try it out (sample prompts)

- **Upgrade an existing skill or repo (Mode A):**
  > "Run architect-skill on `./my-variance-skill`. It keeps drifting on Excel borders and rounding."
- **Design a brand-new tool (Mode B):**
  > "Architect this: I want a skill that takes a trial balance export and builds a formatted client variance request workbook plus a summary HTML."
- **Check if a writing skill even needs code:**
  > "Code-first audit on my client follow-up email skill. Should any of this move to Python?"

## Data handling

This skill runs on your local skill/code files or plain-English descriptions. It does **not** need real client data. When building or testing Tier 2 and Tier 3 tools, use synthetic or anonymized sample data (Golden Sets) and confirm your firm's AI data boundary before running any tool on client files.

## License

MIT. See [LICENSE](LICENSE).
