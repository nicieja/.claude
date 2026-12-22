# Review a pull request

At the end of this guide, you know what a pull request does, what's wrong with it, and whether it works.

Each step starts with a sentence from you. Use your own words, because the agent picks the skill by what you ask for. The steps leave your code and the pull request as they are, and posting a review is up to you.

## Before you start

- [Install the library](quickstart.md).
- Sign in to GitHub's `gh` tool, and open Claude Code in a clone of the repo.

## Read it in order

```text
Help me read PR 123 before I review it.
```

Use the number or the URL of the pull request. Without either, the agent takes your current branch. Say that you're about to review it. If you only ask to be walked through it, you get a plain explanation instead.

The guide splits the diff into a few sections, with the core of the change first. Each one has two sentences on what the part does, then its code. This is the start of the guide for [this repo's first pull request](https://github.com/nicieja/.claude/pull/1):

```text
Test concepts for drift
01 / 06

The concept review now checks that each existing concept a change touches
still means what its name says, using a new list of drift signs in its guide
(design-guide.md).
```

## Find the problems

```text
Review PR 123.
```

The review looks for what tests miss, such as a bug in a rare case or a design that will be hard to undo. It gives a list of findings and a recommendation. In a small sample repo, a change that refuses empty orders got this:

```text
Recommendation: approve. The guard is in the right place, next to the rule it
resembles in cancel(), and it uses the same OrderError.

Suggestion
- FYI: orders.py:28, place() ignores the current status. Calling it on a
  canceled or shipped order sets the status back to placed and returns the
  total (measured, by running it from each status).
```

Each finding points to a file and a line, and a problem comes with its fix. The level says how serious it is:

| Level | Meaning |
| --- | --- |
| Blocking | Fix it before the merge |
| Should fix | It will cost you later |
| Suggestion | The author decides |
| Praise | Something done well |

A finding marked `Unverified` depends on data that the review couldn't see.

## Prove that it works

```text
Prove that PR 123 works.
```

This time the agent runs the code, in a separate checkout. It states the one fact that makes the change safe, then tries to break it. For a bug fix, it also runs the old code, to show that the bug was real. For the same sample change, it printed this:

```text
old code   FAIL | place() refuses    | observed: returned 0
new code   PASS | place() refuses    | observed: OrderError: An order with no items can't be placed
```

You can also ask about one claim, such as "Prove that a retry can't charge twice."

## Post your review

Write the review yourself, from what you found. An agent can post a comment on a teammate's pull request if you ask for it, and the comment says that an agent wrote it. It can't approve or request changes, because [a hook refuses that](../reference/guards.md#it-needs-your-ok).

## Check that it works

The review gives one recommendation, such as approve or request changes. The proof lists what it left unproven, and the cheapest check for each. Its scripts and output are in `~/.cache/agent-evidence/`.

## Next steps

- [Set up the project](set-up-a-project.md), so that an agent knows how to run your app.
- [From an idea to a pull request](from-idea-to-pr.md) covers your own changes.
- [Skills and commands](../reference/skills.md) lists what else you can ask for.
