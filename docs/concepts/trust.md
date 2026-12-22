# Why it's built this way

This page explains the problem that this library solves, and why it relies on checks more than on prompts. Read it before you decide whether the approach suits you.

Working with coding agents, I spent most of my time watching them, reading every turn and correcting course. When I stepped away, the work drifted. More agents wouldn't have fixed that.

I can't hand an agent a task and leave until I trust the result, and that trust has to come from the environment the agent works in. A better prompt won't supply it. Each part of this repo builds a piece of that environment.

## Skills hold the judgment

Verification shows that a feature works. It can't show whether the code is any good. That judgment used to work only while I watched, so I wrote it down. Each skill is one of my playbooks, such as how I review a diff or debug an incident.

The skills run when the conversation matches them, and nobody has to remember to call one. Most heavy users of agents keep a library like this by now, and little in mine is unusual.

A repo's own skills encode that project's law, and they take precedence over mine. When one of mine overlaps with one of theirs, the agent asks once which to use, and remembers the answer for that repo.

## The mechanism is public, and the configuration is private

Everything specific to one project is in a private directory for that repo. It says what the project is aiming for, which work is safe to automate, and when an agent has to stop and ask. Skills read what they need from it before they act.

It also has the project's stack, and the decisions in force. A changed decision is an edit there, because git keeps what the file said before.

A missing file isn't an error. The agent asks once, and offers to draft the file from what the repo shows. Until then it reads every gap conservatively. An unknown risk is a high risk, and an unknown metric means ask.

## A claim counts only after something checked it

That holds for the work, and for the rules the agent works under.

An agent proves a change by running it, because reading a diff proves little. Each project I set up gets a harness that launches the app and drives it the way a user would, and collects evidence the same way in every session.

A feature map beside it records what each feature does and how a user reaches it. An agent handed a vague bug report can look up which screen it's about.

Every claim in a report says how the agent knows it: measured, inferred, or a guess. When running something would settle a question about behavior or timing, the agent runs it before it asks me.

## A rule needs a mechanism

A rule written in prose works only when an agent reads it and follows it. A rule with a mechanism fails when someone breaks it, whichever agent or person did. Each correction I give goes to the strongest level that can enforce it:

1. Make the mistake impossible, with one source of truth, a type, a module boundary, or a hook.
2. Add a check whose error message says the fix, such as a lint rule, CI, or a commit hook.
3. Add a test.
4. Write prose in a skill or a rules file, last.

The codebase is stronger than all four, because agents copy what they see. A workaround becomes the pattern the next agent extends. So does a guard against a state that can't happen, or a comment that excuses a hack. That makes the skills that delete needless armor and comments enforcement too.

My own review is the weakest layer, since I can't read every line. A correction I give in review points to a gap in a stronger layer. When the same correction comes back, [`/self-improve`](../reference/skills.md#self-improve) moves its rule up a level.

Prose gets the same treatment. A linter checks the Markdown that Claude writes, in the turn it writes it, and flags the fingerprints of machine-written text. It checks wording only. Whether a passage contains any information is still a skill's job, [`/code-deslop`](../reference/skills.md#code-deslop).

In a team repo, I can't rework the architecture or add CI for my agents alone. Private checks fill that gap. They run for my agents only, and moving one into the team's repo is a proposal to its owners.

## What's hard to take back waits for me

Everything above exists so I can leave.

An agent acts on what it finds, then reports what changed and what I should check. Each report ends with the exact command that undoes it.

The agent asks first only when the undo costs real work, such as a history rewrite, or before an outward action that isn't cleared. My rules clear a few, like a signed comment on my own PR, and each project can widen or narrow that list.

Merges, deploys, and production changes always wait for me. A hook stops a merge, a force push, or an approving review before it runs. It also stops a comment that would go out under my name without saying that an agent wrote it.

The hook knows the usual commands, and there are ways around it. An ordinary push, a deploy, or a production change has only the rule.

Some calls are mine, like a failure policy or a behavior change I didn't ask for. They get batched into one set of questions at the end, and the rest of the work doesn't stall behind them.

When I say I'm stepping away, the agent sets a finish condition, a check that passes or fails, and gets more room. It commits, pushes its own branch, and opens draft PRs. For each of my decisions it picks a reversible default, and logs it with its reason.

## Loops

Routines are the longest unattended runs. A loop works through a campaign one wake at a time, such as a stack of PRs to bring to ready-to-merge.

Each wake rebuilds its view from the sources I'd check myself, which are the code host and the trackers. There's no separate memory, and a ledger records only what those sources don't. After a restart, the loop picks up where the last wake stopped.

The loop also takes a lock, which stops a second session from running it. A question for me pauses only the items that depend on it. When nothing is left but my questions, the loop stops, and my phone gets a push.

## The same limits apply in both agents

The rules are written once, in the file most coding agents read. The guards run in Claude Code and Codex. The commit hooks, once turned on, check every commit to this library, whoever makes it.

## See also

- [How it works](how-it-works.md): what loads when, and which rule takes precedence.
- [What enforces each rule](../reference/enforcement.md): the mechanism behind each rule that has one.
- [Run without you](../guides/run-unattended.md): how to step away, and how a loop restarts.
- [Get a first result](../guides/quickstart.md): try it on your own machine.
