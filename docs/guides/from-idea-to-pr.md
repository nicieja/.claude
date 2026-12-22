# From an idea to a pull request

At the end of this guide, a rough idea is a tested change in a pull request with passing CI and an answer to each review comment.

Each step is a skill you type, and each one stops with a report. You can start at any of them. To review someone else's work, see [Review a pull request](review-a-pr.md).

## Before you start

- [Install the library](quickstart.md), and sign in to GitHub's `gh` tool.
- Open Claude Code in the repo you want to change.

## Optional: turn the idea into a plan

Skip this for a change to one or two files.

```text
/idea-spec let customers cancel an order themselves
```

The skill reads your code and searches the web. Then it asks you about one decision at a time. The result is a plan file in your repo, and no code. Read its "Open questions" and "Out of scope" sections before you go on.

## Build it

Give the skill the plan's path, or describe the change:

```text
/code-build refuse to place an order that has no items
```

It reads the surrounding code first and matches its style. A bug fix starts with a test or a script that shows the bug. Before it reports, another agent reviews the diff.

It leaves a new feature uncommitted, for you to read. For a bug fix, it commits the failing test first, so switch to a new branch before you start. The report has three parts to look at closely. This is from a run in a small sample repo:

```text
Check
- place() can now raise an error. Nothing in this repo calls it outside the
  tests (measured), but any caller elsewhere needs to handle OrderError.

Needs you
- Should place() accept only open orders? Today a canceled or shipped order
  that has items can be placed again (measured by the reviewer).

Undo
- git restore orders.py tests/test_orders.py
```

## Open the pull request

To see the commits and the description before anything leaves your machine, start with a dry run. It makes real commits on your branch, and pushes nothing:

```text
/pr-open dry run
```

If nothing has proven the change in this session yet, the skill does that first. Then it makes small commits, with only the files that belong to the change. On your default branch, it creates a new branch for them.

It writes the description for a reviewer who wasn't there. Its "Scope" section says what the pull request leaves out.

When you're happy with it, type `/pr-open`. It asks before it pushes, then opens a draft. If you want it open for review right away, type `/pr-open ready`.

## Get it ready to merge

```text
/pr-babysit
```

The skill waits for CI and reads the review comments. Each problem ends as a commit that fixes it or an explanation of why it's fine. When it can't tell, it asks you.

It asks before each push. Replies on your own pull request go out without asking, and each one says that an agent wrote it. The skill may also rerun a failed CI job once, and resolve the comments it fixed.

Taking the pull request out of draft is up to you, and so is the merge. [A hook refuses](../reference/guards.md#it-needs-your-ok) the usual merge commands.

## Check that it works

The last report from `/pr-babysit` starts with a status. `Ready` means that CI passes on the latest commit, the branch has no conflicts, and each review comment has a fix or an answer. Comments that it answered without a fix are still open, for you to resolve. `Blocked` comes with the one thing that would let it continue.

## Next steps

- [Run without you](run-unattended.md) lets an agent do these steps while you're away.
- [Set up the project](set-up-a-project.md), so that the skills know your tests and your risky paths.
- [Skills and commands](../reference/skills.md) has the other skills, such as `/code-simplify` for cutting what a change doesn't need.
