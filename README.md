# Architect Skill

Point it at one skill, agent, app, website, piece of code, or idea. It tells you in plain words what to fix and what to add before you build more. Then it takes the fixes one at a time, worst first, and makes them on a copy. You don't need to know AI or code. It never changes your original unless you say yes to replacing it.

## What you get

1. **The big picture.** What the tool does, an ELI5, if you can use it now, and who does what today and after the fixes: 🤖 AI, ⚙️ code, and 👤 you. Then how many things it found: 🔴 must fix, 🟡 fix soon, and 🔵 small cleanup.
2. **One card at a time, worst first.** What's happening, an ELI5, why it matters, the fix, AI vs code, and its pick. Say yes, ask for it simpler, see other options, or say no or later. You pick how: one at a time, the full list in the chat, or an HTML page you open, answer, and paste back. It makes the page only if you pick it.
3. **A short closing, called FINAL PROCEDURES.** What you decided, what gets better, and how you want to fix it: get an MD file for any AI, fix it here on a copy, or fix it where it lives, such as GitHub or Google Drive. It asks once more before it changes a copy or tests it.
4. **The results,** if it did the fixes. Before and now for each one, and what was not tested. Then it asks before it replaces anything.

## Setup

**Fastest:** paste this to Claude Code, Codex, or another coding agent:

> Clone https://github.com/Bsoutherland233/architect-skill, tell me what it does, and set it up so I can use it.

**By hand:**

- **Apps that take a skill upload:** open `architect-skill.skill` on this page and click the download button.
  - **Claude:** upload that file in the app's skills settings.
  - **ChatGPT:** pick Plugins in the sidebar, then the Skills tab, then Add, then "Upload from your computer." OpenAI's [help page](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) lists this for Business, Enterprise, Healthcare, and Edu, and your workspace can turn it off. It does not say which file types work. If `.skill` is refused, make a copy, change the ending to `.zip`, and try that. No Skills tab? Use "Anything else" below.
- **Tools that read a skills folder:** copy the *inner* `architect-skill` folder, the one with `SKILL.md` directly inside it. Claude Code: `.claude/skills` in your home folder. Codex: `.agents/skills` in your home folder. Your home folder is `C:\Users\` plus your user name on Windows, and `/Users/` plus your user name on a Mac. Folders that start with a dot are hidden on a Mac. Press Command, Shift, and the period key in Finder to see them. If the skills folder is not there, create it. Other tools: check their help page.
- **In Codex,** type `$architect-skill` to be sure it starts.
- **Anything else:** give your agent `architect-skill/SKILL.md` and keep the `references`, `schemas`, and `scripts` folders next to it.
- **Pop up questions** show up only in apps that have them. Anywhere else, it asks in the chat.
- **Moving up from an older version?** Replace the whole folder, or if you uploaded the `.skill` file, remove the old one and upload the new one. Four files in `references`, six in `scripts`, and one in `schemas` are new since 1.1.0.

## Try it

- "Run architect-skill on `./my-variance-skill`. It keeps drifting on rounding."
- "Architect this: I want a tool that turns a trial balance into a list of client questions."
- "Code-first audit on my follow-up email skill. Does any of it need code?"

## Keep your files safe

- It is told to leave your original alone. New files go in a separate folder, after your yes. Replacing the original takes its own yes.
- It is told not to open spreadsheets, data exports, PDFs, Word files, logs, databases, or output folders without your yes, and never to open password or key files. **That is an instruction, not a lock.** The script that lists places goes by file names too: it reads code, instructions, schemas, plain settings, and a `.json` or `.yaml` file that your own code uses to decide if it stops. It skips some names that look private, but it can still read a file named for keys, or a private file with an ordinary name. Take those out first. Your app may also show a file on screen while it is being read. Run it on a copy, or give your tool read-only access.
- **If you upload or paste files,** the app has them as soon as you send them. Leave out data files, PDFs, mail, passwords, and client data.
- **The HTML page** is a file on your computer. It asks Google for its typeface, and uses your computer's own if it can't. It does not upload your answers. Your browser may keep them, and copying puts them on your clipboard. Don't share a page that shows a client's name.
- It does not need client data. Test with made-up data, and check your firm's AI rules before you use any tool on client files.
- It does not replace professional judgment. A licensed person reviews, decides, and signs.

## See if your changes worked

Keep a copy of the old version. First turn off or disconnect ("block") anything that could send, post, or delete, or touch any file, account, or data outside your test folder. If you can't be sure, don't run it. Then run the old and new versions on the same made-up cases, some with planted mistakes. Count what each one catches, and keep the new one only if every safety check passes and it does as well or better on every case. For a big build, have someone score them without knowing which is which.

This repo includes practice cases so you can do the same. `evals/practice` holds seven made-up tools, most with planted mistakes, `evals/answer_key.json` says what a good answer finds, and `evals/check_skill.py` checks the skill's own files. None of that is in the upload file. Copy one case folder somewhere else before you test on it, so the AI cannot read the answers.

## What changed in 1.5.0

**How far it is tested:** only on made-up tools, most with planted mistakes. ChatGPT or Gemini did the reviews, and another ChatGPT model graded them without knowing which run it had. One person also ran it on a real agent, and the fixes from that run are in this version.

- **The final version:** 20 reviews of nine tools: five skills, three agents, and one app. Every planted must-fix was found and marked red in every review. 18 of the 20 passed. The other two, on one agent, found every planted problem, but one treated a choice as a mistake and one gave work to an AI that the tool does not have.
- **After those 20,** one repair to the code, with no change to the instructions: a website's own files now count as proof.
- **Earlier drafts of 1.5.0** were run on more tools and one new idea. Those runs found gaps that are now fixed. They are not a test of the final wording.
- **Not tested:** most of the 28 best practices have no made-up tool of their own, and no website was tested by itself.

**What it still gets wrong:**

- **Some cards are stricter than they need to be.** It often marks a fix-soon item as must-fix. It can also ask for more than a small tool needs, such as a script for a sum a person can check. You can say no.
- **It can split one problem into two cards,** and once in a while a card number is off. When a tool's files disagree about where it runs, it can treat one side as the mistake. Check which one you meant before you say yes.
- **It can leave a real problem off its cards.** For a tool that matters, run it twice.
- **It normally leaves data files closed,** though its script can read some `.json` and `.yaml` files that your code uses. It can tell you that a missing number turns into a 1. It won't tell you which order that happens to.
- **The script that lists places to check is a help, not a promise.** It misses some ways to skip a check, so the AI looks for itself too.

**New in this version:**

- It says what kind of tool it is looking at, and where it runs, before anything else. A skill, an agent, an app, code, and an idea each get their own questions.
- If a part is missing, it shows you what it has, names the missing part, and goes on. It stops only if the main instructions are missing.
- Folders of old copies are left out and counted, so old scripts don't show up as problems.
- It checks 28 best practices for the code and the AI on every tool that exists, without being asked: a golden set, a schema, hooks, and more. Most small tools need only a few, and it says why the rest are not needed.
- It asks itself ten fixed questions about every tool that exists, such as who can skip a check and if anyone writes that down. You see only what needs a fix.
- Each "has it" needs a quote from your files, and code checks that the quote is really there when it can run on your tool's folder. If it can't, the AI checks by hand.
- It looks at every script it may read: what it does, what breaks it, and what would make it better.
- If you say yes to a test and it can run safely, it tests a copy of your tool before the fixes, then runs the same test after them. You see both scores. It is told never to say "better" without both.
- "Explain it simpler" now tells a short story with a name and real numbers or words, and says what happens today. If a card is still not clear, you can go on in the chat.

## What changed in 1.4.0

- It opens with the big picture, not a list of problems. It says what AI, code, and you each do today, and after the fixes.
- Then one card at a time, worst first, with everything you need inside the pop-up.
- "Explain it simpler" and "Show me other options" are on every card.
- Three ways to go through them: one at a time, the full list in the chat, or an HTML page. The page has the same cards and choices. You answer on it, copy your answers, and paste them in the chat. At the end you get a before and after page with the fixes you said yes to.
- Code builds the page and checks it first, so it looks the same every time and nothing gets dropped.
- It reads the whole tool before it shows you a list. If a main part is missing, or it may not be the copy you use, it asks first.
- On bigger tools, it takes a second look for red items only before it shows you the counts. A small script lists the places to check, such as every spot that saves over a file. It only reads.
- Each card says what the fix is, and its pick sits right under the question, with a 🟢.
- The end is one short pop-up: what you decided, what gets better, a reminder to test first, and four choices. The first is an MD file you can hand to any AI.
- For a tool that runs on rules, it compares the rules with each other first. At the end you can type "rules page" to see them all on one page.
- On all but the smallest tools, it says that one run may not find everything.
- Each emoji has one meaning: 🔴 🟡 🔵 🤖 ⚙️ 👤 🟢. The closing adds 🏁 and ⚠️.
- The counts match what you see after them.
- Each screen is one pop-up with everything in it, the opening too. Some apps hide text that comes before a pop-up. Without pop-ups, it asks in the chat.

## What changed in 1.3.0

- One screen and one question, in place of a card for every suggestion.
- One yes never covers a red item, or a possible leak of client data, a password, or a key. Each gets its own question.
- Every screen starts with the tool's name and what it does, and keeps the colors and plain words to the end.
- The long plan goes in a file. You don't have to read it.
- When a check must always run, it suggests code first, not a reminder to the AI.
- It asks if a closed file is free of client data and passwords, not if it is "clean."

## What changed in 1.2.0

- The first screen is now short, with colors, in plain words. No tables, file names, or tiers.
- It walks through each suggestion with you, one at a time, with a recommended pick first.
- It ends with one plan. You pick where it goes: fix it here on a copy, a new chat, or a file.
- New "Worth adding" list, from a menu of best practices, such as golden sets (made-up cases with known answers), linters (code that checks the work), hooks (checks that start by themselves), and evals (scored tests).
- "Create nothing" is now "never change the original," so it can save a plan or unzip a copy after your yes.
- Small tools stay small. Blind scoring and two-person runs are for big builds only.
- It never repeats a password it finds. It says where it is and suggests changing it.
- Writing tools get checked for an unclear request, a missing fact, and a request to turn down.
- One length rule: a short first screen that always shows every red item.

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
