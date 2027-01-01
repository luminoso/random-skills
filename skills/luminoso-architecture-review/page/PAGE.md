# The page

Copy `content.py` to the notes folder, replace its example with the audit, and build:

```sh
python3 build.py <notes>/content.py <notes>/audit.html   # refuses broken references and AI punctuation
python3 check.py <notes>/audit.html <scratch>            # layout checks and screenshots, needs Chrome
```

`content.py` is the only source of the page: edit it and rebuild. If the project has a design system, override the colors through `TOKENS`.

## What goes on it

- Headline: the finding in one sentence ("The model is the main wait, and we add to it by saving first"), never "Audit of X".
- Lede: two or three sentences a manager can act on. Then a stamp with the date, the commit and "nothing was changed".
- Facts: up to four numbers that carry the argument, each with its unit and sample.
- The owner's questions, each with a direct answer and the items that follow from it. Skip the section if they asked none.
- Items, numbered: title as an instruction, rank (`Do first`, `Next`, `Later`, `Your choice`), size, gain, why, a diagram where one helps, the change, then proof and limits. `Your choice` means it has a price for users or costs a decision; state the price.
- Order of work, already good, checked and rejected, not checked. "Already good" stops the next audit from redoing the work, and "rejected" stops someone proposing it again.

## Diagrams

One figure, one claim, stated in the caption. Draw today against after, and mark only what differs. Skip the figure when a sentence is faster. The helpers `box`, `line`, `txt` and `fig` cover flows, before and after rows and bars. SVG text never wraps: about 6 px per character, one list entry per line.

## Words

Write for someone who has never opened the code. Short sentences, everyday words, each technical term explained once, no em dashes or curly quotes. Give the case before the cause: what a user or developer sees, then why. Use the anti-ai-writing skill if installed.

## Before you hand it over

1. `check.py` prints `ok`.
2. Look at every screenshot it lists: desktop, dark and phone, cut into slices. Fix what they show and build again.
3. Every number on the page traces to `verification.md`.
4. Publish as a private artifact if that tool exists and read its page rules first; otherwise give the owner the file's full path. Say who can open it.
