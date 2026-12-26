# Example plans (made up)

Match the order and the plain words. The word limits in `SKILL.md` are upper limits, so shorter is fine.

## Example A: Tier 2 upgrade

### 1. Short answer

`variance-schedule-builder`, upgrade, **Tier 2 light**. It turns a trial balance into a schedule of changes, so the numbers must be right.

- **Do this:** stop sending without a yes, fix the sign and zero rules, and settle the threshold.
- **Skip this:** a web app, a database, and a five-stage rebuild.

### 2. What is broken today

| Where | What goes wrong | How sure |
|---|---|---|
| `send.py` | Sends with no one's yes, and twice if run twice | Seen in the files |
| `build.py`, revenue | Revenue is stored as a credit, so growth shows as a drop. No message | Seen in the files |
| Instructions say 10%, `build.py` uses 5% | One of them is wrong, and nobody is told | Seen in the files |
| `build.py`, percent change | A prior year of zero crashes the run | Seen in the files |

**Not opened:** `prior_year.xlsx` (could hold client data) and `.env` (could hold a password).

### 3. Who does what

| Code | AI judgment | A person decides and signs | Skip or retire |
|---|---|---|---|
| Read the export, tie it out, flip credit accounts so growth is positive | Suggest which changes deserve a question | Set the threshold and approve exceptions | Prompt text about borders and bold |
| Dollar and percent change, the threshold test, layout | Write the client questions in plain words | Approve the schedule and say yes to sending | Editing last year's file by hand |
| Stop if the total does not tie. List new accounts and credit balances | | | |

### 4. Smallest version worth building

1. **Stop the sending and fix the math.** On a dated copy, make it draft only, then fix the sign and zero rules. *Done when each fix has a test that failed before and passes now.*
2. **One settings file.** It holds the approved threshold, its source, and its approver. *Done when three made-up trial balances match the approved results, with every difference from the old version listed, and a list shows where each removed instruction went.*
3. **Turn sending back on, with a yes.** *Done when it will not send without a name and a date, and will not send twice.*

**Later, only if needed:** a written list of what each data field must look like, and a clean template, if a second tool starts using this data.

### 5. Question 1

Which threshold is right, 10% or 5%?

Recommended answer: 10%, because the instructions are what people read and approved. Have the owner confirm it.

**Other open decisions:**

- What to show when last year is zero. I suggest `N/A`, using `=IF(PY=0,IF(CY=0,0,"N/A"),(CY-PY)/ABS(PY))` after credit accounts are flipped. Needed before step 1.
- Who says yes to each send.

## Example B: Tier 1, almost nothing to do

### 1. Short answer

`client-email-rewriter`, upgrade, **Tier 1**. It only rewrites words, and a person sends the email.

- **Do this:** make the example match the instructions.
- **Skip this:** code, a database, and a log of what was sent.

### 2. What is broken today

| Where | What goes wrong | How sure |
|---|---|---|
| Instructions say three paragraphs, the example shows five | They disagree, so nobody can tell which length is right | Seen in the files |

Checked the instructions and both examples. Nothing else found.

### 3. Who does what

| Code | AI judgment | A person decides and signs | Skip or retire |
|---|---|---|---|
| Nothing | Tone, clarity, keeping the facts | Reads it and presses send | Any script or database |

### 4. Smallest version worth building

1. **Fix the example.** *Done when three practice emails come out right: a wordy one, one with a date and an amount that must survive, and one it should refuse.*

**Later, only if needed:** nothing.

### 5. Question 1

Three paragraphs or five?

Recommended answer: three, because people read these on a phone.

## Example C: a new idea

### 1. Short answer

Sales tax due date list, new, **Tier 2 light**. A wrong date costs money, so the dates must be right.

- **Do this:** start with one state, and have a person approve each due date rule.
- **Skip this:** a web app, and all 50 states on day one.

### 2. What could go wrong

| Step | What could go wrong | What the plan does |
|---|---|---|
| Read the client list | Client details end up in a tool the firm has not approved | Tests use made-up clients. The real list goes only into a tool the firm approved |
| Look up the rule | It is out of date, and the list looks fine | Each rule shows its source, its year, and who approved it. The script stops if the year is old |
| Work out the date | It lands on a weekend or holiday | The approved rule says which way to move it. Tested on made-up cases |
| Send reminders | A wrong or repeated reminder | The tool only drafts. A person sends |

### 3. Who does what

| Code | AI judgment | A person decides and signs | Skip or retire |
|---|---|---|---|
| Work out each date, stop on a missing or old rule | Find the state's page and suggest the rule. Draft the reminder | Approve each rule against the state's page. Send the reminder | Sending by itself |

### 4. Smallest version worth building

1. **One state, three made-up clients.** *Done when the dates match ones a person worked out by hand, including one that falls on a weekend, and both a missing rule and an old rule stop the script.*

**Later, only if needed:** drafted reminders, once the dates are right. More states, once the first has run for a full quarter without a wrong date.

### 5. Question 1

Which state comes first?

Recommended answer: the one where most of your clients file.
