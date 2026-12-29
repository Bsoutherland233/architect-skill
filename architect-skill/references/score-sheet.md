# Score sheet (Step 4)

Fill this in on every tool that exists, before the opening. The person never has to ask for it. **A new idea** has no tool to check yet: skip the 28 lines, and pick from `best-practices.md`. Still give the code its items: `{"size": "idea", "cards": [...]}`.

## How to answer

Every line gets one answer and a reason in plain words.

- **Has it:** you can point to it. The proof is the exact words from a file.
- **Needs it:** you can name the mistake it would stop, and the files show how it can happen the way the tool is used now. "It may change one day" is not enough. It goes on the card for that problem.
- **Not needed:** say why. This is the usual answer for most lines in a small tool.
- **Couldn't check:** say what you could not see. Never guess.

**Needed means it is on a card.** Would the need not make it onto a card under "Fit the fix to the tool" in `walk-through.md`? Then the answer is Not needed.

**Missing is not the same as needed.** If you can't name the mistake, the answer is Not needed. A small tool gets no schema, hook, or linter to fill a line. A healthy one needs nothing. For a small tool, lines 8, 16 to 22, and 26 to 28 are Not needed, unless the files show a mistake that already happened, instructions that keep changing, or a result that goes out to other people unread. A real problem is never left out. A need gets its color the same way as every other item: from the color test.

**Use the real name on the card,** with the plain words beside it, so the person can look it up. Pick how to fix it from `best-practices.md`.

## The code

No code in the tool? Lines 1 to 9 are about code, so most are Not needed. If AI does work here that code should do, that is line 10.

1. **One engine:** does the same script do the job every time?
2. **Settings:** are names, dates, folders, and amounts kept out of the code?
3. **Schema** (a list of what each record must have): is there one, and does code stop when a record doesn't fit?
4. **Odd inputs:** does it handle a blank, text, a minus, a zero, a repeat, and an exact limit?
5. **Rules match:** does it do what each written rule says?
6. **Totals and cents:** do totals tie to the source, and are cents exact?
7. **Linters** (code that checks the result and stops): does one stop on what is wrong, with no way to skip it?
8. **Pinned versions:** are the versions of the language and add-ons written down?
9. **Safe to run again:** can a second run overwrite, delete, or repeat something?

## The AI

10. **Right split:** is AI kept away from math, limits, and exact layout?
11. **One home for rules:** are the instructions short, with each rule in one place?
12. **Examples:** is there a good example of the finished work, and does it follow the rules?
13. **Missing facts:** does it say what to do when something is missing or unclear?
14. **Outside text:** is text in emails and files treated as information, never as an order?
15. **Checked by code:** does code check what AI made, where a mistake would be hard to see?
16. **Model changes:** is it tested again when the AI model changes?

## Same answer every time

17. **Golden set** (made-up test cases with approved answers): is one saved with the tool? The cases from the before and after test can become it, so it costs little.
18. **Planted mistakes:** does each check have a mistake it must catch?
19. **Evals** (the old and new version run on the same cases): are they run before a change goes live?
20. **Repeat runs:** does the AI part give the same result several times in a row?
21. **Misses become tests:** does the tool have a test to catch the same mistake next time? A short log and a test that proves the fix are enough. Mention the log only on the problem's card, never on the first page. If the files show no repeat mistakes, hand fixes or checks someone let pass, mark Not needed and leave it out.
22. **Separate grader:** is the work graded by someone who didn't build it?

## Safety and control

23. **Hooks** (steps the app runs by itself): are the must-always rules run by code or the app, not left to the AI's memory?
24. **A person's yes:** does a person say yes before anything is sent or deleted?
25. **Least access:** can the tool do only what it needs to do? If its rules say never send, delete, overwrite or share private data, switch off access to each forbidden action.
26. **A record:** what went in, what came out, and who approved it? What did code stop? What did people fix by hand? Why? For one small tool, a name and a date on the finished result is enough for sign-off. A check someone let pass goes under `let pass`. It needs its own record, not a send record.
27. **When to stop:** does it stop after a set number of tries?
28. **An owner:** is one person responsible for it?

## Ten questions

`fine` is an answer for the sheet only. Never show the ten questions to the person.

- **missing or odd:** What happens with a missing or odd input?
- **orders in text:** Can text give orders? Check pasted notes and files too.
- **two rules, one case:** For each pair of rules, compare the largest, smallest and oddest case both cover.
  A length or size limit is a rule too. Only here, `fine` needs `case` (at least eight words). Give the hardest case you tried and each rule's answer, or write "No two rules cover the same input here."
- **copied by AI:** Does AI retype a number, name or fact that no code compares with the source?
- **written over or lost:** Can it write over or lose anything?
- **done twice:** Can it do the same work twice?
- **let pass:** Can someone let a check pass? Does it save who and why?
- **a person's yes:** Does a person say yes before anything goes out or is deleted?
- **private details:** Can anyone see private details they should not see?
- **access it should not have:** Can it do anything its rules forbid?

## Look at each script

For every script you may read, say what it does, what goes in and comes out, what breaks it, and what would make it better. "Nothing to improve" is a fine answer. Anything worth fixing goes on a card. Count the ones you did not read. This list goes in the file, and in the chat if they ask.

## Let code check it

Do this before the opening, whichever way they pick to go through the items. Give the sheet, as JSON, to `scripts/sheet.py - <the tool's folder>` on standard input, so nothing is saved. Fix what it stops on, and run it again. Was the tool pasted into the chat? Then there is no folder to check: do it by hand, as below.

Here is a short example. Fill in the rest of the rows and looks.

```json
{"size": "one tool", "cards": [{"item": "No record of a skipped check", "test": "missing rule", "part": "keeps"}], "not_read": 0,
 "rows": [{"n": 7, "answer": "Needs it", "why": "A person can skip the check.", "card": 1},
          {"n": 13, "answer": "Has it", "why": "It asks when a date is missing.", "proof": [{"file": "SKILL.md", "quote": "If a date is missing, ask."}]}],
 "places": [{"at": ["run.py:8", "local.ini:2"], "card": 1},
            {"at": ["run.py:12"], "fine": "It asks before replacing the file."}],
 "looks": [{"name": "let pass", "card": 1},
           {"name": "two rules, one case", "fine": "Both rules start a new log at midnight.", "case": "At midnight, the guide says to start a new log and the script opens one."},
           {"name": "done twice", "fine": "A repeat run replaces the total once approved."},
           {"name": "private details", "couldn't check": "The sample file stayed closed."}],
 "scripts": [{"file": "run.py", "does": "Adds up the hours.", "in_out": "Hours in, one total out.", "breaks": "A blank stops it.", "improve": "Save who skipped it and why."}]}
```

- **`size`:** small for Tier 1, one tool for Tier 2, system for Tier 3. **`not_read`:** the number of scripts you did not read.
- **`cards`:** give each item a short name and the first test that fits in `walk-through.md`. Never write a color. The code works it out. At most one `bad example`, one `worth adding`, and one `cleanup`. A row, place or look must point to each card except `bad example`, `worth adding` and `cleanup`.
- **Leave out `part`** for `private data`, `outside text`, `no yes`, `bad example`, `worth adding` and `cleanup`. `bad example`, `worth adding` and `cleanup` get one card at most. The first three share a card only when one single change fixes both. A send with no yes that outside text can reach goes on `outside text` alone.
- **`part`** goes on the other cards. Take the first that fits. Use one card per part, red or yellow. Put yellow problems on its red card.
  - **`comes in`** covers a missing, odd or unclear value, file, message or request, even if the tool fills it in or adds it up.
  - **`keeps`** covers what gets lost, written over, deleted, left unwritten or lets something happen twice.
  - **`goes out`** covers what is sent, shown or shared.
  - **`works out`** covers a wrong answer from a rule, limit, total or choice with good input. Give each red rule its own card and name the rule. With only yellow, use one card.
- **`rows`,** all 28. `answer` is one of the four, word for word. `card` is only for a need: its place in `cards`, counting from 1.
- **`places`** lists each `file:line` from `scripts/list_places.py` once in `at`. Group places with the same answer.
- **`looks`** answers each question once by its exact `name`. Here you can also say `couldn't check` and add a `proof` list. Every quote needs eight characters or more.
- In both, give `card` one number or a list like `[1, 2, 3]`. For `fine` or `couldn't check`, give a reason in at least five words.
- For `a way past a check`, `fine` needs `proof` too. Quote the file and say where it saves who and why, or what shows no one gets past a check. A card here must cover the check. Leave out `cleanup`, `bad example` and `worth adding`.
- **`scripts`,** one for each: `file`, `does`, `in_out`, `breaks`, `improve`. Use three words or more for each of the last four.

**Use what it prints, and never change it:** the answer to "Can you use it now?", the color of each item, and the three counts. Then put the Best practices line on the opening, word for word, right under the counts. Can't run code here? Read the colors from the table, count them and the answers yourself, write the line below, and end it with "Not checked by code."

> Best practices: [number] in place, [number] needed (all in the items above), [number] not needed, [number] couldn't be checked. To add: [names].

"To add" names only these, in this order, four at most: golden set, evals, schema, linter, hook, pinned versions, repeat runs. Each gets its plain words beside it. None needed? Leave "To add" out. No needs at all? Write "0 needed" and leave out the words in brackets after it.

Put the rows and scripts in the file, and in the chat if they ask. Code can prove that every line has an answer and that every quote is real. It can't prove that an answer is right.
