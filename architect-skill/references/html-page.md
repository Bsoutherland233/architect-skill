# The HTML page, only when they pick it

One page a person can open, read, and answer. It has the same items, counts, and choices as the cards in the chat. It looks the same every time, for any kind of tool.

**Never make it unless they pick it.** Picking it is the yes to the page and the small file it is made from. It is not a yes to any fix.

## Make the page

1. **Pick the place.** Make a new folder next to the tool, but outside its folder, named "[tool's plain name] review." If that folder is already there, add a number to the new one, so an earlier review is never written over. No folder to put it next to, such as a new idea? Ask where to save it. Never put it in a place other people can see without asking first.
2. **Write the words** in `review.json` in that folder, to fit this skill's own `schemas/page.schema.json`. Use the opening you already showed and the card for each item: the same words, colors, and counts. The page goes red, then yellow, then blue. Inside each color, put possible leaks and wrong sends first, then real choices. A shared card in the chat is one card here too.
   - **Prove each card first,** the same way as in the chat. The code checks the shape, not the truth.
   - **`steps`** is the picture at the top: the tool's work, first to last, in two to six steps. A red or yellow step gives the numbers of the items that fix it, and takes the color of the worst one.
   - **`picture`** is only for a card that is easier to see than to read, such as two numbers side by side. Leave it out of the rest.
   - **`big`** is true for Tier 2 and Tier 3. **`second_look`** is false only when it was due and you could not take it.
   - **`practices`** in the opening is the best practices line, word for word. A new idea has none. **`settings`** is the line about what they can set, only when there is one.
   - **Leave out `answer` and `end`.** They come later.
3. **What stays out:** passwords, keys, file names, and anything from a file Step 1 keeps closed. One exception to "no client data is repeated": a client's name that is part of the tool's own rules can stay, because the page is for the person running this.
4. **Run it:** `python scripts/make_page.py <review.json> <that folder>`. It checks the words and the page, and saves nothing if a check fails. Fix what it names in `review.json`, and run it again. Never write or change the page by hand, and never skip the check.
5. **Say this in the chat, in a few lines:** where the page is, that they open it with a double-click, and that "Copy my answers" makes a list to paste back here. Say nothing has changed. If it shows a client's name, say not to share it. Make this the last thing in your turn, and wait.

**It can't be made?** Ask how to go through them again, with the other choices only. Say why in one line on top, inside that pop-up. Don't repeat the opening.

## When they paste their answers

- **Match each line to an item in `review.json`.** Use its color, number, and title. If a line fits no item, say so on top of the next card or the closing, and do not act on it.
- **A yes, or one of the answers to a real choice,** counts as that item's own answer. Each one had its own card.
- **"Explain it simpler" and "Show me other options" are not a yes.** Open that card in the chat, and ask again. For "Explain it simpler," do what `references/walk-through.md` says about it: a named scenario, not the same card in fewer words. If they pick another option there, change that item to match it, so the last page shows what they chose: its fix, its better, and its after if it has one. Take out its picture. If a step at the top names that item, change that step's after too. Then the answer is Yes.
- **"No or later" is later,** unless they say it is a no.
- **Not answered yet?** Show those cards in the chat, one at a time, red first. No answer is never a yes.
- **An answer clashes, or a red one got a no or later?** Do what `references/walk-through.md` says under "The card for one item" and "What the answers do."

## The before and after page

Make this at the end, only if they picked the page, once every item has an answer.

1. Put each `answer` in `review.json`: Yes, No, or Later. For a real choice, use the words of the one they picked. If that was not your pick, change that item and its step to match, the same way as for another option above. Add `end`: what gets better, and its ELI5. Change nothing else.
2. Run `python scripts/make_page.py <review.json> <that folder> --after`. It shows only the fixes that got a yes, today and after, side by side. Then it lists what they saved for later and what they said no to.
3. Then show the closing, word for word, as always. Say where the new page is in one line on top, inside the same pop-up. The page has the same words, but they pick here, not on the page.

**No yes at all?** There is no second page. If every answer is no, say no file is needed, and stop. If some are later, go straight to the closing.

## The rules page

For a tool that runs on rules, and only when they type "rules page" at the closing. It helps a person see how the tool decides. Write it yourself as one HTML file, "Rules at a glance," next to the tool but outside its folder. Ask first if other people can see that place. Never write over a file that is there.

1. **Say this first, at the top:** "This page is for reading only. It is not the approval page, and nothing on it is a yes."
2. **Then one picture:** the path a case takes, first to last, in two to six boxes. Mark each box 🤖 AI, ⚙️ code, or 👤 you.
3. **Then the rules,** from the list you made before the opening, grouped by what they decide. Each one is a short line in everyday words, and a made-up number where it helps. Show limits as a simple bar or scale.
4. **Show each rule as it is today.** If it is an item in the review, put its color on it and what they decided: yes, no, later, or the answer they chose. Never show a fix as if it were done.
5. **Keep it high level.** What stays out is the same as under "Make the page." Use the same calm look: plain HTML and CSS, no script, and nothing loaded from the internet.

No code checks this page, so check it yourself before you say where it is: every rule against its place in the files, and no password, key, file name, or script anywhere in it. If it shows a client's name, say not to share it.
