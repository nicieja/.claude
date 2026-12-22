# Your project comes first

This page explains what happens when your repo has skills of its own, and where the library keeps what it learns about your work. Read it before you use the library in a team's repo.

A repo's own skills say how that team works. Mine can't know that, so they're the fallback. The library is built to give way without being told to in each session.

## When two skills do the same job

Before a library skill runs, the agent looks for a skill in the repo that does the same job. It compares what the two produce, because the names rarely match.

When there is one, the agent asks you once which to use. You can pick either one, or combine them. The answer goes in a file for that repo, and later sessions follow it without asking.

When you've stepped away and there's no answer on file, the agent uses the repo's skill and logs the choice. A run on a schedule skips that piece of work and tells you.

## A combined answer

Combining means that the repo's skill runs, with a note from you added to it. This is one from a small sample repo, whose own review skill checks money amounts and tests:

```text
- pr-review → compose: project:review-changes; also name the one fact that makes the change safe, and how you checked it. (2026-12-22)
```

Each note stays on one line, because the hook reads the file line by line.

The agent doesn't have to look for the note, because a hook delivers it. When `review-changes` loads, the hook adds a text to what the agent reads. This is most of it:

```text
`review-changes` runs with a note from ~/.claude/context/shop/resolutions.md,
the user's standing instruction for it. Apply it on this run.
- resolution `pr-review`: also name the one fact that makes the change safe,
  and how you checked it.
```

The team's file is unchanged, and nothing is different for your teammates. In Codex, the hook adds your notes only at the start of a session.

## The mechanism is public, and the configuration is private

This repo is public, and my work isn't. The skills say how to do a job in general, and what agents need to know about one project is in `~/.claude/context/<project>/`, which git ignores.

That folder has the project's goal, its risky paths, how to run its tests, and the decisions in force. It also says when an agent has to stop and ask. Skills read what they need from it before they act.

When a decision changes, the agent edits the file in place. The folder can be [a git repo of its own](../guides/finish-setup.md#keep-a-history-of-your-project-notes) with no remote, so you can still see what the file said before.

Keeping the two apart takes more than care. I keep a list of words that don't belong in the public files, such as an employer's name. With the git hooks on, a commit that contains one fails.

## A gap means the careful choice

A missing file isn't an error. The agent asks once, and offers to draft it from what the repo shows.

Until then, it reads each gap as the riskier case. When nobody rated a path, you read the diff before it's merged. When nobody wrote down the goal, the agent asks.

## Your team's setup is theirs

Agents read a project's skills and agent docs, and they don't edit them. An improvement goes to the owners as a proposal.

[The experiment on the rules](rules-on-trial.md) is an exception, and it runs only when you say so. It edits a project's agent docs on a branch, and its pull request is the proposal.

## See also

- [Set up a project](../guides/set-up-a-project.md): how to draft the private notes, and settle an overlap.
- [The private files](../../context.example/README.md), one by one, and what goes in each.
- [How it works](how-it-works.md): which rule takes precedence when two disagree.
- [Use it with Codex and Cursor](../guides/use-with-codex.md): what each agent reads.
