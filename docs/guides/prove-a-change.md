# Prove a change

At the end of this guide, you know whether a change does what it should, and which parts of that are still a guess.

Say what you want in your own words, because the agent picks the skill by what you ask for. It doesn't edit your code while it proves something. When it breaks code on purpose, it does that in a separate copy. ["Done" needs proof](../concepts/proof.md) explains the idea behind the report.

## Before you start

- [Install the library](quickstart.md), and open Claude Code in the repo you want to check.
- Make sure the tests or the app run on your machine.
- For someone's pull request, sign in to GitHub's `gh` tool.

## Ask about one claim

The best question is a sentence that could turn out to be false:

```text
Prove that a retry can't charge twice.
```

The agent finds the code behind the claim, and runs it in ways that could break it. A narrow claim gets a stronger answer than "Is this safe?"

## Or ask about a whole change

Without a claim from you, the agent works out what has to be true for the change to be safe:

```text
Prove that this change works.
```

That covers your uncommitted changes and the commits on your branch. For someone else's work, give the number of the pull request, as in "Prove that PR 123 works." The agent checks it out in a separate folder.

For a bug fix, the agent also runs the old code, to show that the bug was real. You can say so:

```text
Prove that this fix works, and that the old code had the bug.
```

If the old code passes the same check, the fix is unproven, however good it looks.

## Read the report

Start with the answer and its limits. In a small sample repo, the question about retries got this:

```text
On the code in this repo, a retry can't charge an order twice. I measured that
against your in-memory Gateway. It's unproven for a real card processor, because
the repo doesn't have one.
```

Then look for these:

- **What failed.** The report shows the same check failing on the old code, or on code that the agent broke on purpose. Without a failure, a pass doesn't tell you much.
- **What's unproven.** Each item has the cheapest check that would settle it. The one above came with "send the same key twice to its sandbox and count the charges".
- **How the agent knows.** "Measured" means that it ran. "Inferred" means that the agent read it in the code, and "a guess" has nothing behind it yet.
- **What else it found.** In the same run, that was a refund job that had never worked.

## Optional: give agents a way to run the app

A check on a screen, or on a flow through several services, needs the app itself:

```text
Give agents a way to run this app and check that a feature works.
```

The agent writes a private skill that says how to start your app and use it as a person would, then tries it on one feature. It's in your private folder for the repo, so your team doesn't see it. When the repo has such a skill already, the agent uses that one.

## Check that it works

Run `git status` in your repo, and you see the same changes as before. The scripts and their output are in `~/.cache/agent-evidence/<repo>/`. Open the output, and you find the numbers from the report.

## Next steps

- [Stop a repeated mistake](stop-a-repeated-mistake.md) when the proof finds a bug that may have copies.
- [From an idea to a pull request](from-idea-to-pr.md) has this step built in.
- [Test strategy](../reference/skills.md#test-design) covers which of these checks should become tests.
