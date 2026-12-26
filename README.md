# Architect Skill

Point it at one skill, agent, workflow, repo, or idea. It tells you what is broken today, what should be code, what should stay AI, what a person must sign, and the smallest version worth building. It only reads. It changes nothing.

## Setup

**Fastest:** paste this to Claude Code, Codex, or another coding agent:

> Clone https://github.com/Bsoutherland233/architect-skill, tell me what it does, and set it up so I can use it.

**By hand:**

- **Apps that take a skill upload** (Claude, ChatGPT): open `architect-skill.skill` on this page, click the download button, then upload that file in the app's skills settings.
- **Tools that read a skills folder:** copy the *inner* `architect-skill` folder, the one with `SKILL.md` directly inside it. Claude Code: `.claude/skills` in your home folder. Codex: `.agents/skills` in your home folder. On Windows, your home folder is `C:\Users\` plus your user name. If the skills folder is not there, create it. Other tools: check their help page.
- **In Codex,** type `$architect-skill` to be sure it starts.
- **Anything else:** give your agent `architect-skill/SKILL.md` and keep the `references` folder next to it.

## Try it

- "Run architect-skill on `./my-variance-skill`. It keeps drifting on rounding."
- "Architect this: I want a tool that turns a trial balance into a list of client questions."
- "Code-first audit on my follow-up email skill. Does any of it need code?"

## Keep your files safe

- It is told not to open spreadsheets, data exports, or PDFs without your yes, and never to open password files. **That is an instruction, not a lock.** Run it on a copy, or give your tool read-only access.
- It does not need client data. Test with made-up data, and check your firm's AI rules before you use any tool on client files.
- It does not replace professional judgment. A licensed person reviews, decides, and signs.

## See if your changes worked

Keep a copy of the old version. Run the old and new versions on the same made-up cases, some with planted mistakes. Have someone score them without knowing which is which.

This repo includes practice cases so you can do the same. `evals/practice` holds five made-up tools, most with planted mistakes, `evals/answer_key.json` says what a good answer finds, and `evals/check_skill.py` checks the skill's own files. None of that is in the upload file. Copy one case folder somewhere else before you test on it, so the AI cannot read the answers.

## What changed in 1.1.0

- Finds what is broken today before it plans anything.
- Leads with the smallest version worth building and what to skip.
- New column for what a person decides and signs. A yes before anything goes out, at every size.
- Lists file names first and leaves data and password files closed.
- Puts unusual but normal items on a review list. Stops only on real errors.
- Upgrades match approved answers, not whatever the old version did.
- Fixes the setup steps, the upload error, and the places where the files disagreed.

Thanks to the AI Lab for Accountants members who tested 1.0.0.

## License

MIT. See [LICENSE](LICENSE).
