# Pick a size (Step 3)

| | Tier 1: words only | Tier 2: one tool | Tier 3: a system |
|---|---|---|---|
| **Fits** | Email drafters, coaches, explainers, review comments, one-page handouts in plain words | One tool that makes numbers or files that must be right: schedules, imports, reports | Several tools or agents that share rules, parsers, or data, or an app with many parts |
| **Build** | Lean instructions, side files read when needed, one worked example | **Light (start here):** one script that stops on a failed check, one settings file, a few edge case tests. **Full:** add a JSON data file with a schema and a clean template | Full Tier 2, plus one shared core that every tool uses and nobody copies by hand |
| **Checks** | A short self-check. A tiny script only for a mistake that keeps coming back | Stop on what is wrong. List what is only unusual for a person | Same, plus file fingerprints kept in a separate receipt |
| **Tests** | 3 to 5 practice prompts: normal, odd, and out of scope | 3 to 5 made-up cases, one odd but correct case, one planted mistake for each check | Same, plus tests across tools and a tab by tab compare with the old version |
| **Upgrade safety** | Dated backup copy. A Rule Ledger only if you cut more than 30% of the words | Dated backup copy. A Rule Ledger if you cut rules from the instructions | Backup branch, outside archive, a practice rollback, a Rule Ledger |
| **Sign of too much** | A database or code for a two-page writing skill | A web app, or a five-stage plan, where one script will do | Rewriting code that works, with nothing to compare against |

**Rule Ledger:** a list that shows where each removed rule went: into code, a test, or a side file.

## At every tier

- A person says yes before anything is sent, posted, or filed. If the tool does the sending, a send record stops it going out twice. If a person presses send, no record is needed.
- Tax, legal, and policy rules carry their source, the year they apply to, and who approved them. Code that enforces last year's rule is wrong with a green check mark.
- No real client data in tests, examples, or packages.

## Tie-breakers

1. **Numbers that must tie, or a layout that must match exactly?** Tier 2. A nice-looking page of plain words is still Tier 1.
2. **Two or more tools share the same rules or data?** Tier 3.
3. **Light or full Tier 2?** Light, unless it runs often for many people, feeds another system, or a wrong answer would reach a client before a person sees it.
4. **Still unsure?** Take the smaller one, and say so.
