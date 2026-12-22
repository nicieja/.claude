# "Done" needs proof

This page explains what an agent has to show before it says that a change works. Read it to judge a report, or to see why an agent spends time breaking its own code.

An agent sounds just as sure when it only read the code as when it ran it. Its tests can mislead you too, because it may have written them to match what it built. So the agent has to prove a change by running it, and its report shows how far that proof got.

You don't always have to ask. An agent does this before it opens a pull request, or runs the closest test when a proof doesn't fit the change. When it builds something, it also checks the result that a user would get, in the cheapest place that shows it.

## One fact to prove

Most changes that look risky are safe for one reason. The agent states that reason as a sentence that could turn out to be false, before it runs anything.

Take a payment that gets retried after a timeout. It's safe if every attempt sends the same key, and the card processor charges a key once. When both hold, a lost reply can't cause a second charge. A list of ten possible problems, each checked a little, would tell you less.

When the agent can't find such a fact, that's the first thing it reports.

## How far the proof got

Each fact climbs as far as is cheap, and the report says where it stopped:

| Level | What the agent has | What to call it |
| --- | --- | --- |
| 1. Stated | A sentence, and no evidence | A guess |
| 2. Cited | The line of code that shows it | Inferred |
| 3. Walked | The failure traced through the code, up to the line that prevents it | Inferred |
| 4. Ran | A script that calls the real code, and fails when the sentence is false | Measured |
| 5. Reproduced | The behavior seen in the running app | Measured |

Each claim in a report should have one of these labels. That's a written rule, so an agent can forget it. Treat a claim without a label as a guess. A proof also lists whatever stopped below level 4 as unproven.

## A pass counts only after a failure

A check that can't fail doesn't prove anything. So the agent first runs it on the old code, or on a copy that it broke on purpose, and watches it fail.

I asked for proof in a small sample repo, where the last commit made every attempt send the same key. The agent ran the real payment code through every sequence of lost, late, and answered requests:

| Code | Double charges when the app calls `pay()` once (40 sequences) | When it calls `pay()` again after an error (1,093 sequences) |
| --- | --- | --- |
| Before the fix | 30 | 1,074 |
| **After the fix** | **0** | **0** |
| Broken on purpose: a new key for each `pay()` call | 0 | 1,014 |
| Broken on purpose: a processor that forgets keys | 30 | 1,074 |

The other rows give the zeros their meaning, because they show that the check can fail. The third row looks safe until the app calls `pay()` again, which one column wouldn't have shown. The last row shows what the fix depends on, and the report listed it as unproven for a real card processor.

It found two more things. The test suite passed on the old code too, so no test protected the fix. And refunds in that repo had never worked. The code called a function that didn't exist, and hid the error.

## The app, the way a user reaches it

The highest level needs a way to run the app. Unless your repo already has one, an agent can write a private skill for it. The skill says how to launch the app and use a feature the way a person would, and what to save as evidence. Each session then does it the same way.

A map comes with it, which lists what the main features do and how a person gets to each. An agent with a vague bug report can look up which screen it's about. If a feature has two entry points, a proof through one of them is incomplete.

Apps change, and maps go stale. You can ask an agent to compare the map with the code, and to try each feature again.

## The same rule for words

The library treats other people's claims this way too.

- **Research.** A source is never proof. The agent writes down its own answer before it searches, and then counts a claim when it can derive it or test it. A study that it read in full counts for less than either, and a claim that is only repeated doesn't count. Sites that agree may have copied each other.
- **Requirements.** Each one needs the name of a person who can say whether it still holds, and "the business" isn't a person.
- **Questions.** When running something would settle a question, the agent runs it before it asks me.

## What proof leaves out

Proof here means running the code. It covers the cases that ran, and it isn't a mathematical guarantee for all of them.

It also can't show whether the code is any good. That takes judgment, and the review skills are where I wrote mine down. They look for things like a design that will be hard to undo.

## See also

- [Prove a change](../guides/prove-a-change.md): what to ask for, and how to read the report.
- [Set up a project](../guides/set-up-a-project.md#give-agents-a-way-to-run-the-app): give agents a way to run your app.
- [Corrections become code](corrections-become-code.md): checks have to fail first too.
- [Review a pull request](../guides/review-a-pr.md): the part that proof leaves out.
