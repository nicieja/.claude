# From an idea to a pull request

At the end of this guide, a rough idea is a tested change in a pull request with passing CI and an answer to each review comment.

Each step starts with a sentence from you and stops with a report. The sentences here are examples. Use your own words, because the agent picks the skill by what you ask for. You can start at any step. To review someone else's work, see [Review a pull request](review-a-pr.md).

## Before you start

- [Install the library](quickstart.md), and sign in to GitHub's `gh` tool.
- Open Claude Code in the repo you want to change.

## Optional: turn the idea into a plan

Skip this for a change to one or two files.

```text
Customers should be able to cancel an order themselves. Help me plan it.
```

The agent reads your code and searches the web. Then it asks you about one decision at a time. The result is a plan file in your repo, and no code. Read its "Open questions" and "Out of scope" sections before you go on.

## Build it

Point the agent at the plan:

```text
Build the plan in plans/cancel-orders.md.
```

Without a plan, describe the change:

```text
Refuse to place an order that has no items.
```

The agent reads the surrounding code first and matches its style. A bug fix starts with a test or a script that shows the bug. Before it reports, another agent reviews the diff.

It leaves a new feature uncommitted, for you to read. For a bug fix, it commits the failing test first, so switch to a new branch before you start. The report has three parts to look at closely. The request about empty orders gave this in a small sample repo:

```text
Check
- Before this, Order().place() returned 0 and marked the order placed
  (measured). Nothing in this repo relies on that, but any outside code that
  does will now get an OrderError.

Needs you
- Should place() also refuse orders that aren't open? I'd say yes, as a
  separate change.

Undo
- git restore orders.py tests/test_orders.py
```

## Cut what it doesn't need

Agents add guards and settings that nobody asked for. Take them out before anyone reviews the change:

```text
Cut what this change doesn't need.
```

A guard goes when no code can cause the problem it guards against. One that hides an error is changed to raise it. Where the right behavior is up to you, such as whether to retry a failed payment, the agent asks.

Comments and tests get a pass of their own. Ask for the ones you need:

```text
Remove the comments this change doesn't need.
Remove the tests this branch doesn't need.
```
 [Mistakes spread as fast as the work](../concepts/mistakes-spread.md#cut-the-extras) explains why the extras matter.

A hook also refuses to push [most new comments](../concepts/mistakes-spread.md#cut-the-extras) that haven't been reviewed. The refusal tells the agent to review them first.

## Open the pull request

To see the commits and the description before anything leaves your machine, ask for those alone. The agent makes real commits on your branch, and pushes nothing:

```text
Show me the commits and the description for a pull request, but don't push anything yet.
```

If nothing has proven the change in this session yet, the agent does that first. Then it makes small commits, with only the files that belong to the change. On your default branch, it creates a new branch for them.

It writes the description for a reviewer who wasn't there. Its "Scope" section says what the pull request leaves out.

When you're happy with it, say "Open the pull request." The agent asks before it pushes, then opens a draft. If you want it open for review right away, say that too.

## Get it ready to merge

```text
Get my pull request ready to merge.
```

The agent waits for CI and reads the review comments. Each problem ends as a commit that fixes it or an explanation of why it's fine. When it can't tell, it asks you. Comments about security, billing, or data always come to you.

It asks before each push. Replies on your own pull request go out without asking, and each one says that an agent wrote it. The agent may also rerun a failed CI job once, and resolve the comments it fixed.

Taking the pull request out of draft is up to you, and so is the merge. [A hook refuses](../reference/guards.md#it-needs-your-ok) the usual merge commands.

## Check that it works

The last report starts with a status. `Ready` means that CI passes on the latest commit, the branch has no conflicts, and each review comment has a fix or an answer. Comments that the agent answered without a fix are still open, so that the reviewer can judge the answer.

`Blocked` comes with the one thing that would let the agent continue. In a repo without CI, `Ready (local)` means that the tests pass, and that no other person has reviewed the branch.

## Next steps

- [Prove a change](prove-a-change.md) goes deeper on a risky part.
- [Run without you](run-unattended.md) lets an agent do these steps while you're away.
- [Set up the project](set-up-a-project.md), so that an agent knows your tests and your risky paths.
- [Skills and commands](../reference/skills.md) lists what else you can ask for.
