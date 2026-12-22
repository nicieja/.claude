# Corrections become code

This page explains where a correction goes, so that you don't have to give it twice. Read it if you keep telling agents the same thing.

What you say in chat lasts until the session ends. You can write it down as a rule, but a rule works only when an agent reads it and follows it. When an agent skips it, nothing fails, and you find out in review.

So when I correct an agent, it fixes the mistake, and then it has to stop the mistake from coming back.

## The strongest fix that works

The agent picks from this list, starting at the top. To settle for a lower level, it has to say why the ones above it won't work.

1. **Make the mistake impossible.** Use a type, a module boundary, a hook, or one source of truth.
2. **Add a check whose error says the fix.** A lint rule, a CI job, or a commit hook can do this.
3. **Add a test.**
4. **Write the rule down.** This comes last, because an agent can skip it.

The error message matters as much as the check. After "too long", an agent has to guess what to cut. When the message says what to keep, the agent can fix it without me.

## One correction, from start to end

My agents used to write pull request descriptions that ran to thousands of words. Where a reason belonged, they pointed at my private notes, which no reviewer can open.

The skill that opens pull requests already asked for about 40 lines, and that wasn't enough.

Now a hook reads the description when an agent opens or edits a pull request with `gh`. It refuses one that is too long, or that has a path on my machine in it. This is the main part of its answer to a test description of 640 words:

```text
This PR description is written for someone who shares your context. A reviewer
has none of it, so say what changed and why, with each reason explained.

- It runs 640 words, over 600. Keep what a reviewer needs to judge the change:
  what changed, why, the risk, and how it was checked. Cut test-by-test lists,
  repeated tables, file inventories and run logs.
```

The agent gets this before the description is posted, so it can rewrite it and try again. That's level 1 on the list, for the commands that the hook knows.

The hook can count words and spot a private path. It can't tell whether a reason is any good. That part is still a written rule in [`AGENTS.md`](../../AGENTS.md), and the two work together.

Prose works the same way. When an agent edits a Markdown file, [a linter](../guides/finish-setup.md#lint-your-prose) flags phrases that sound machine-written, and the agent rewrites them in the same turn. The linter only knows wording. A skill or a person still has to say whether the page helps anyone.

## A repeat moves up a level

When a correction comes back, a second copy of the rule won't help. The agent first finds out why the first one failed:

- The skill that has the rule never loaded.
- Another rule said the opposite.
- The rule no longer matched the code.
- The agent read it and skipped it.

Only the last one calls for a stronger level. The others need their own repair first, because a check built on a wrong rule enforces the wrong thing.

You don't have to notice the repeats yourself. An agent can search your past sessions, and also the reverts and review comments in a repo. A mistake counts once it has happened in two sessions or two pull requests.

## A new check has to catch the original mistake

Before the agent keeps a check, it runs it on the commit or the file where the mistake happened. A check that doesn't report that mistake is wrong, and it gets fixed or dropped. So does one that flags code that was right.

A check that has only ever passed may be looking at nothing. That's also why [proof of a code change](proof.md) starts with a failure.

## In a project's repo

When a mistake belongs to one repo, its check starts out private. It's a script in `~/.claude/context/<project>/checks/`, and the skills that build a change or get it ready to merge run it on the changed files. The repo and its CI don't change, and neither does anything for the team.

It has a weakness. An agent that works outside those skills can skip it. Moving the check into the repo fixes that, and that move is my call. In a team's repo, I propose it in a pull request.

## What is left for me

My own review is the weakest layer, because I can't read every line. When I correct something in review, that points to a gap in a stronger layer.

Some rules can't become code, because following them takes judgment. Those stay in prose, and [they have to show that they help](rules-on-trial.md).

## See also

- [Stop a repeated mistake](../guides/stop-a-repeated-mistake.md): what to say to an agent, and what you get back.
- [What enforces each rule](../reference/enforcement.md): each rule here that has a script behind it.
- [Refused commands](../reference/guards.md): what each refusal means.
- [Mistakes spread as fast as the work](mistakes-spread.md): why fixing one copy isn't enough.
