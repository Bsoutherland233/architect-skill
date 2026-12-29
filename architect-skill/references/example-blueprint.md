# Example screens (made up)

Match the order, the calm look, and the plain words. Shorter is fine.

Say "app being analyzed," "agent being analyzed," or "idea being analyzed" when it is one. If a file tried to direct you, say so in one line under "What needs work." If you saw an earlier review, add one line there on what is new since then. Say "the password file," not its name. Always show a possible leak or a possible wrong send on its own card.

For a yellow risk, ask about it on its own on the card for its part.

## Example A: a small writing tool, nothing red

### The opening

> Skill being analyzed: client email tool
>
> What it does: you paste an email, and it makes it shorter and friendlier.
>
> ELI5: it's like a coworker who tidies up your note before you send it.
>
> Can you use it now? Yes. It needs two small fixes.
>
> Who does what today:
> 🤖 AI: Rewrites the email
> ⚙️ Code: Nothing, and that's fine
> 👤 You: Read it and send it
>
> After the fixes:
> 🤖 AI: Rewrites it, and asks when a date is missing
> ⚙️ Code: Nothing
> 👤 You: Read it and send it
>
> What already works: you read every email before it goes out.
>
> What needs work: it may fill in a missing fact by itself.
>
> What I found
>
> 🔴 Must fix first: 0
> 🟡 Fix soon: 1
> 🔵 Small cleanup: 1
>
> Best practices: 5 in place, 1 needed (all in the items above), 22 not needed, 0 couldn't be checked.
>
> What happens next: you decide on each item, then you get one plan. Nothing changes until you say so.
>
> How do you want to go through them?
>
> Choices: One at a time (my pick) · Show the full list in the chat · Generate an HTML page · Explain it simpler

### The first card

> Client email tool (makes your emails shorter and friendlier)
>
> 🟡 Fix-soon 1 of 1: It might make up a date
>
> What's happening: you can leave out a date, and nothing tells it to ask. I'm not sure yet that it guesses, so this needs a test.
>
> ELI5: it's like a staff person who fills in a blank on a form instead of asking you.
>
> Why it matters: a client could show up on the wrong day.
>
> The fix: it asks you when a date is missing.
>
> AI vs code:
> 🤖 Today: AI fills the gap by itself.
> 🤖 After: AI stops and asks you.
>
> Why it's better: you know the date, and the AI doesn't.
>
> Want this fix?
> 🟢 My pick: Yes, it's one line to add.
>
> Choices: 🟢 Yes (my pick) · Explain it simpler · Show me other options · No or later

### The second card

> Client email tool (makes your emails shorter and friendlier)
>
> 🔵 Small cleanup 1 of 1: Two different lengths
>
> What's happening: the instructions say three paragraphs, and the example shows five.
>
> ELI5: it's like a sample form that doesn't follow its own directions.
>
> Why it matters: your emails may come out longer than you want.
>
> The fix: the example gets cut to three paragraphs.
>
> AI vs code:
> 🤖 Today: AI has to guess which length you want.
> 🤖 After: AI sees one length in both places.
>
> Why it's better: it has nothing to guess.
>
> Want this fix?
> 🟢 My pick: Yes, it takes a minute.
>
> Choices: 🟢 Yes (my pick) · Explain it simpler · Show me other options · No or later

### The closing

> 🏁 FINAL PROCEDURES
>
> Skill reviewed: client email tool
>
> What you decided: Yes to all 2 fixes.
>
> What gets better: today it can make up a date, and the emails run long. After, it asks you, and it keeps to one length.
>
> ELI5: it's like a coworker who now asks, instead of guessing.
>
> ⚠️ Disclaimer: Save a backup and test on a copy first. Don't use the new version until it has been thoroughly tested and proven.
>
> What happens now: You have options. How do you want to fix it?
>
> Pick one, or type your own answer.
>
> Choices:
> 1. 🟢 Give me a file (my pick): An MD file you can hand to any AI. It says what to fix and how to test it.
> 2. Fix it here: Continue in this chat. I'd work on a copy, so your original stays as it is.
> 3. Fix it where it lives: Anywhere you keep it, such as a folder, GitHub, Google Drive, Notion or Obsidian. Somewhere else? Just type it.
> 4. Explain it simpler

### They pick "Fix it here"

> Client email tool (makes your emails shorter and friendlier)
>
> I'll make a dated copy next to the one you use and test it as it is, on made-up emails. Then I'll make your 2 fixes on the copy and run the same test again. The one you use stays as it is. You get the file too.
>
> OK to start?
>
> Choices: 🟢 Yes, start (my pick) · Explain it simpler · Not now

### They say yes: the results

> Your client email tool: 2 of 2 fixed
>
> The fixes are on the copy, next to the one you use. The one you use has not changed.
>
> 1. Missing date. Before: "See you Tuesday." Now: "What day is the meeting?"
> 2. Length. Before: five paragraphs. Now: three.
>
> Tested on the same 4 made-up cases, before and after.
> Right answers: 1 of 1 before, 1 of 1 after
> Planted mistakes caught: 0 of 2 before, 2 of 2 after
> Odd but correct cases passed: 1 of 1 before, 1 of 1 after
> Same result every time: 4 of 4 before, 4 of 4 after
> Verdict: Better.
>
> Not tested: a very long email.
>
> Want me to swap it in? I'll back up the old one first, next to it.
>
> Choices: Yes, swap it in · Not yet · Explain it simpler

## Example B: a tool that makes a schedule, with red items

### The opening

> Skill being analyzed: schedule tool
>
> What it does: it compares this year's numbers with last year's. Then it emails the schedule to the client.
>
> ELI5: it's like a staff person who does the math, then mails the letter before you read it.
>
> Can you use it now? Not yet. It needs small fixes, not a rebuild.
>
> Who does what today:
> 🤖 AI: Writes the note
> ⚙️ Code: Does the math, then sends it
> 👤 You: See it after it's gone
>
> After the fixes:
> 🤖 AI: Writes the note
> ⚙️ Code: Does the math, then makes a draft
> 👤 You: Read it and press send
>
> What already works: code does the math, and that is the right job for code.
>
> What needs work: nobody checks the schedule before the client gets it.
>
> What I found
>
> 🔴 Must fix first: 3
> 🟡 Fix soon: 1
> 🔵 Small cleanup: 0
>
> Best practices: 6 in place, 6 needed (all in the items above), 15 not needed, 1 couldn't be checked. To add: golden set (made-up test cases with approved answers).
>
> One run may not find everything.
>
> Not opened: last year's schedule, because it could have client data, and the password file.
>
> What happens next: you decide on each item, then you get one plan. Nothing changes until you say so.
>
> How do you want to go through them?
>
> Choices: One at a time (my pick) · Show the full list in the chat · Generate an HTML page · Explain it simpler

### If they pick the full list

> Schedule tool (shows what changed since last year and emails it)
>
> 🔴 Must fix first
> 1. It emails without a yes.
> 2. Growth looks like a drop. A zero last year stops it.
> 3. Two different limits.
>
> 🟡 Fix soon
> 4. A blank heading stops it.
>
> Where do you want to start?
>
> Choices: The worst one first (my pick) · Pick a number · Explain it simpler · Not now

### The first card

> Schedule tool (shows what changed since last year and emails it)
>
> 🔴 Must-fix 1 of 3: It emails without a yes
>
> What's happening: the tool builds the schedule, then sends it to the client by itself.
>
> ELI5: it's like a letter that mails itself while you're still reading it.
>
> Why it matters: if a number is wrong, the client sees it before you do.
>
> The fix: it makes a draft and stops. You press send.
>
> AI vs code:
> ⚙️ Today: Code sends it right away.
> 👤 After: Code makes a draft, and you press send.
>
> Why it's better: you can fix a draft, but you can't take back an email.
>
> Want this fix?
> 🟢 My pick: Yes, before you use it again.
>
> Choices: 🟢 Yes (my pick) · Explain it simpler · Show me other options · No or later

### They ask for other options

> Schedule tool (shows what changed since last year and emails it)
>
> 🔴 Must-fix 1 of 3: It emails without a yes
>
> Two other ways to fix it:
>
> 1. Ask you first, then send. It's quicker, but it's easy to click past.
> 2. Just save the schedule. It's the safest, but you write each email.
>
> Which one do you want?
> 🟢 My pick: Make a draft. You see it before the client does.
>
> Choices: 🟢 Make a draft (my pick) · Ask me, then send · Just save it · Explain it simpler

### They say yes: the next card

> Schedule tool (shows what changed since last year and emails it)
>
> 🔴 Must-fix 2 of 3: Growth looks like a drop
>
> What's happening: sales went from $100 to $120, but the schedule shows a drop. A zero last year stops it.
>
> ELI5: it's like a scale that says you lost weight when you gained it.
>
> Why it matters: someone could make a decision from the wrong direction.
>
> The fix: flip the sign for sales. Show N/A if only last year is zero. Show 0 if both are zero. Test both.
>
> AI vs code:
> ⚙️ Today: Code shows sales with the sign backward.
> ⚙️ After: Code shows growth and handles zero.
>
> Why it's better: growth shows as growth, and one zero won't stop the rest.
>
> Want this fix?
> 🟢 My pick: Yes, the schedule is wrong without it.
>
> Choices: 🟢 Yes (my pick) · Explain it simpler · Show me other options · No or later

### A real choice

> Schedule tool (shows what changed since last year and emails it)
>
> 🔴 Must-fix 3 of 3: Two different limits
>
> What's happening: the tool flags any number that moved a lot. The instructions say "a lot" is 10%, but the code uses 5%. Rent went from $1,000 to $1,080, up 8%. The code flags it. The written rule would not.
>
> ELI5: it's like two speed limit signs on the same road.
>
> Why it matters: one of them is wrong, and nobody gets told.
>
> The fix: one limit, written down once.
>
> AI vs code:
> ⚙️ Today: Code uses 5%, and the instructions say 10%.
> ⚙️ After: Code uses the one you pick.
>
> Why it's better: there is only one number to check and change.
>
> Which one do you want?
> 🟢 My pick: Use 10%. It's what people are told. Check with the limit's owner.
>
> Or type "later."
>
> Choices: 🟢 Use 10% (my pick) · Use 5% · Ask each time · Explain it simpler

### They ask for it simpler

> Schedule tool (shows what changed since last year and emails it)
>
> 🔴 Must-fix 3 of 3: Two different limits
>
> Rent went up 8%.
>
> The 5% rule says: look at it.
> The 10% rule says: skip it.
>
> Same rent, two answers. We pick one rule and write it down once.
>
> Which one do you want?
> 🟢 My pick: Use 10%, because that is what people are told.
>
> Or type "later."
>
> Choices: 🟢 Use 10% (my pick) · Use 5% · Ask each time · Explain it simpler

The yellow card is "Fix-soon 1 of 1." Ask for the missing heading before starting.

### The closing

> 🏁 FINAL PROCEDURES
>
> Skill reviewed: schedule tool
>
> What you decided: Yes to all 4 fixes.
>
> What gets better: today the client gets a schedule nobody checked, and growth can look like a drop. After, the numbers point the right way, and nothing goes out until you send it.
>
> ELI5: it's like a staff person who now hands you the letter, instead of mailing it.
>
> ⚠️ Disclaimer: Save a backup and test on a copy first. Don't use the new version until it has been thoroughly tested and proven.
>
> What happens now: You have options. How do you want to fix it?
>
> Pick one, or type your own answer.
>
> Choices:
> 1. 🟢 Give me a file (my pick): An MD file you can hand to any AI. It says what to fix and how to test it.
> 2. Fix it here: Continue in this chat. I'd work on a copy, so your original stays as it is.
> 3. Fix it where it lives: Anywhere you keep it, such as a folder, GitHub, Google Drive, Notion or Obsidian. Somewhere else? Just type it.
> 4. Explain it simpler

### The file

⚠️ **Disclaimer:** Save a backup and test on a copy first. Don't use the new version until it has been thoroughly tested and proven.

**1. The big picture.** The schedule tool turns a trial balance into a schedule of changes. We're fixing it so the numbers are right and nothing goes out without a yes.

**2. The changes**

1. **Draft only.** Take out the sending in `send.py`. *Done when it makes a draft and cannot send.*
2. **Fix the sign.** Flip credit accounts so growth is positive. *Done when a made up sales increase shows as an increase.*
3. **One limit.** Put 10% in one settings file with its source, year, and approver. *Done when the instructions and the code both use that file.*
4. **Zero last year.** Show `"N/A"` when only last year is zero, and 0 when both are. The formula is `=IF(PY=0,IF(CY=0,0,"N/A"),(CY-PY)/ABS(PY))` after credit accounts are flipped. *Done when a zero no longer crashes it.*
5. **Headings.** Ask for a missing heading before starting. *Done when a blank heading brings up the question.*

**3. Leave alone.** The original folder, last year's schedule, and the password file. Not worth building: a web app or a database.

**4. Prove it.** Save a backup. Block sending in both versions first. Run both copies on three made up trial balances. Try a sales increase, a zero last year, an 8% change and a blank heading. Expect the 8% change to stop being flagged at 10%. Check that all three match the approved results. List every difference from the old version. Keep the new one only if every safety check passes and it does as well or better on every case. Not opened: last year's schedule and the password file.

**5. Your part**

1. Say yes to the 10% limit and the three answers.
2. Say yes before the copy and the test, and again before the original is replaced.
3. Sign the finished schedule, then read each draft and say yes to sending it.

**6. Background.** The tool is in `Documents/variance-tool`. I read the instructions and both scripts. Code: the math, the limit, the layout, and the total check. AI: suggests which changes deserve a question. A person: the limit, exceptions, and every send.

The real file also has the words for the next AI, right after the disclaimer. They are in `references/walk-through.md`.

## Example C: a new idea

### The opening

> Idea being analyzed: sales tax reminder
>
> What it would do: list each client's due dates and draft a reminder.
>
> ELI5: it's like a wall calendar that also writes the note for you.
>
> Is it worth building? Yes, as one tool. Start with one state, and skip the web app for now.
>
> Who would do what today:
> 🤖 AI: Nothing
> ⚙️ Code: Nothing
> 👤 You: Look up dates and write each note
>
> With the tool:
> 🤖 AI: Drafts the reminder
> ⚙️ Code: Works out the dates
> 👤 You: Approve each rule and press send
>
> What's already good: you already want a person to send each one.
>
> What needs work: an old due date looks just like a good one.
>
> What I found
>
> 🔴 Settle first: 2
> 🟡 Settle soon: 1
> 🔵 Nice to have: 0
>
> What happens next: you decide on each item, then you get one plan. Nothing changes until you say so.
>
> How do you want to go through them?
>
> Choices: One at a time (my pick) · Show the full list in the chat · Generate an HTML page · Explain it simpler

### The first card

> Sales tax reminder idea (would list due dates and draft reminders)
>
> 🔴 Settle-first 1 of 2: An old due date
>
> What's happening: the tool would keep a list of due dates. A state could change one, and the list would still look fine.
>
> ELI5: it's like last year's calendar still hanging on the wall.
>
> Why it matters: a client could file late because of your reminder.
>
> The fix: code stops when a rule is old, and shows its source and year.
>
> AI vs code:
> 👤 Today: You look up each date.
> ⚙️ After: Code works out each date from an approved rule.
>
> Why it's better: nobody can spot an old date just by looking.
>
> Want this fix?
> 🟢 My pick: Yes, a late filing costs more than a stop.
>
> Choices: 🟢 Yes (my pick) · Explain it simpler · Show me other options · No or later

### The first change in the file

1. **One state, three made up clients.** Code works out each date, and a person approves the rule. *Done when the dates match ones a person worked out by hand, including one on a weekend, and a missing or old rule stops it.*
