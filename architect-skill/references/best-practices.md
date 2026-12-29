# Best practices menu (Step 4)

A menu, not a checklist. Pick only what fits this tool, how often it runs, and what a mistake would cost. Most small tools need one or two of these, or none.

- Use the common name and say what it means, so the person can look it up.
- A small writing tool does not need JSON, schemas, or code.
- You can suggest something that is not on this list. Say it is your own idea and give the reason.
- Something missing that causes a red problem counts as red, not as a small cleanup.

## A. Get it right the first time

- **Split the work.** Code does math, sorting, layout, and checks. AI does wording and judgment. A person signs off. *Worth it when* AI is doing math or deciding what passes.
- **Protect the originals.** Source files are never changed, and a person settles the messy ones. *Worth it when* the tool reads files from someone else.
- **One home for rules.** Each rate or rule lives in one place, with its source, year, and approver. *Worth it when* a rule shows up twice or changes over time.
- **Fill-in template.** AI writes the words, and a template and code put them in the right spot. *Worth it when* the layout must look the same every time, at any size.
- **JSON and schemas.** One clean data file, plus a list of what each field must look like. *Worth it when* messy data feeds several steps or another tool. For full-size builds only.

## B. Catch mistakes

- **Linters.** Checks in code that stop on what is wrong and list what is only unusual. *Worth it when* a mistake can be spotted by a rule.
- **Hooks.** The app runs a check by itself at a set moment, such as before a file is saved. *Worth it when* something must always or never happen. Not for judgment calls. Not every app has them and they can be worked around, so pair one with a check in code.
- **Fresh reviewer.** A different AI from the one that built it reads the work cold. *Worth it when* a miss would reach a client or cost money.
- **Check the checker.** When an AI grades work, compare its grades with a person's first. *Worth it when* an AI score decides what passes.

## C. Prove it works

- **Golden set.** A few made-up cases with approved right answers, including planted mistakes and one odd but correct case. *Worth it when* the tool will be used or changed more than once.
- **Evals, before and after.** Run the old and new versions on the same cases, and keep the change only if it does as well or better on every case. *Worth it when* you change a tool that already works. Keep it small.
- **Every miss becomes a test.** For a skill people use often, keep one shared notes file because the skill forgets when the chat ends. Small or rarely used tools need no log. For an agent or app, code writes the log, AI spots the pattern, a test proves the fix, and the owner says yes. The tool never changes its own rules. *Worth it when* the tool has been wrong before.
- **Run it several times.** Passing once can be luck. *Worth it when* AI decides part of an answer people rely on. A small writing tool can skip it.
- **Retest when the AI model changes.** The same instructions can act differently. *Worth it when* people count on the tool.

## D. Keep it safe

- **A person's yes before anything goes out,** and a record so it cannot go out twice. *Worth it when* the tool sends, posts, or files.
- **The same yes for anything that can't be undone,** such as deleting or overwriting. *Worth it when* the tool can do either.
- **Only the access it needs.** Read only if it only reads, and one folder if it only needs one. If the rules say never send, delete, overwrite or share private data, switch off access to each forbidden action. *Worth it when* the tool connects to email, files, or accounts.
- **Text inside files and emails is information, not orders.** The tool's own instructions should say so. *Worth it when* it reads anything written by someone else.
- **Keep a record.** What went in, what came out, who approved it. In the tool's log, note what code stopped, what people fixed by hand afterward and what someone let pass. Give a short reason for each. Leave out client data. *Worth it when* someone may ask why. Always save who let a check pass and why.
- **Backups, and a list of where removed rules went.** *Worth it when* you change a working tool or cut its instructions.
