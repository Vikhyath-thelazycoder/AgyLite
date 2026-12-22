# Four prompt templates

Copy one and replace everything in brackets with your own words; the text in brackets is only a hint or an example. If
you do not know something, write "I don't know" instead of leaving the example in.

Each template says four things: what you want, how you will know it worked (`Done when`), what must stay as it is
(`Do not change`) and how the agent should check its work (`Check`). If you only have time for one extra line, write
`Done when`.

They work with any coding agent. With Agylite you do not have to name a skill: on Claude Code, Agylite suggests skills
from your words; in other tools the agent runs `agylite route` to do the same. If it does not, ask it to.

## Fix a bug

```text
Fix this bug: [what goes wrong, and where].
Steps: [1. … 2. … 3. …]
Expected: [what should happen]. Actual: [what happens, with the exact error message].
Done when: those steps give the expected result.
Do not change: [how the other pages work, the saved data, anything not needed for this fix].
Check: write a test that fails before the fix and passes after it, then run the tests for the parts you changed.
```

Paste the error itself instead of describing it. If you do not know the steps, say so, and ask the agent to reproduce the
bug before it edits anything.

## Make something faster

```text
[The orders page] is slow: it takes [4 seconds] with [2,000 orders].
Done when: it takes under [1 second] with the same data.
Do not change: [what the page shows, the order of the results].
Check: measure first, tell me the biggest cause and fix that one. Measure again and show both times. Keep the change
only if it is clearly faster and the tests pass.
```

No numbers yet? Say what feels slow, and write "Done when: measure it, suggest a target, and wait for my OK before you
change anything."

## Add a feature

```text
Add [what] so that [who] can [do what].
It should: [the 2 to 5 things it must do].
Not now: [related things you do not want yet].
Done when: [one example a person can try, with the result they should see].
Do not change: [existing behaviour, dependencies, data].
Check: test the parts you changed, then run the full test suite once at the end.
```

The "Not now" line keeps the change small.

## Make something people will see

For a page, a README, a slide or a release note.

```text
Make [the page or text] for [who reads it, and what they know already].
After seeing it they should [the one thing they do or understand].
Use: [your real text, images, brand colours, a link or screenshot you like].
Done when: [it works on a phone and a laptop, every link works, nothing on it is invented].
Do not change: [the logo, the prices, the other pages].
Check: open it at phone and laptop size and try every link. Then ask a new agent that has not seen this work to review
it. Fix the real problems and stop after two reviews. If you cannot start a new agent, tell me.
```

## The second round

"Make it better" leaves the agent guessing. Name the changes, and say what already works:

```text
Keep [what you like]. Change these: 1. [heading too long] 2. [the button is hard to find] 3. […]
```

If you cannot name them, ask for a list of three to five possible changes and pick from it.
