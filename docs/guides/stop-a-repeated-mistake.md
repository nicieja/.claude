# Stop a repeated mistake

At the end of this guide, a mistake that agents keep making has the strongest guard that works, and the copies in your code are fixed.

[Corrections become code](../concepts/corrections-become-code.md) explains why a written rule is the last resort. The sentences here are examples, so use your own words.

## Before you start

[Install the library](quickstart.md). Its rules and hooks are in your `~/.claude`, and that's what most of these changes edit.

## Say that it's a repeat

An agent should do this after any correction. It can still miss one, so say it in the session where the mistake happened:

```text
You keep rewriting a test in the same commit as the code it checks. Make sure it can't happen again.
```

The agent turns your example into a general rule, and picks the strongest way to enforce it. It commits the result in `~/.claude`, and the commit says what was learned and where each part went. This is a real one from this repo, shortened:

```text
Lesson: PR descriptions pointed at private decisions instead of giving the
reason, and ran to thousands of words. A reviewer has none of that context.

- bin/hooks/outward_guard.py (hook): a gh pr create or edit body is refused
  when it mentions the user by name or runs over 600 words.
- AGENTS.md (prose): new section, Write PRs for a reader who wasn't there.
```

A check for one repo goes in `~/.claude/context/<project>/checks/`. The repo itself doesn't change until you ask for that.

## Read the new rule

A bad rule makes every later session worse, so read what was added. The report quotes each new rule under "Check", and gives the command that undoes it under "Undo".

To see the change before it's made, add "show me first" to your message.

## Find the repeats you didn't notice

```text
Look through my past sessions for corrections I keep repeating, and fix them for good.
```

The agent searches your Claude Code sessions from the last 60 days. In the current repo, it also reads the reverts and the review comments on your last 20 pull requests. A mistake counts once it has happened in two sessions or two pull requests. Sessions in Codex and Cursor aren't included.

## Fix the copies in your code

A mistake in code has usually been copied. Point at one instance:

```text
jobs/receipts.py hides its errors. Find every copy of that mistake, and fix them all.
```

The report says which file came first, and which commit spread the mistake. It also lists similar code that was right and stayed. This is part of one from a small sample repo:

```text
The mistake was in three files: receipts.py and two copies, refunds.py and
stock.py. All three jobs now raise when they fail, and the full test suite
passes. Nothing is committed.

Left alone
- settings.py:9 catches only FileNotFoundError, and its docstring says most
  machines have no such file.
```

Read the fixes with `git diff`. The agent asks before it pushes them. It also looks in open pull requests. Your own branch gets a commit, and an agent's pull request gets a message to that agent. A copy in a teammate's pull request is only reported.

## Check that it works

The agent runs a new check on the mistake it was made for, and the check has to fail there. Ask to see that:

```text
Show me the new check failing on the original mistake.
```

If it passes there, it's checking the wrong thing. It also has to pass on similar code that's right, so ask for that too.

## Next steps

- [Test your rules](test-your-rules.md) when a rule can't become a check.
- [What enforces each rule](../reference/enforcement.md) lists the checks that came with the library.
- [Mistakes spread as fast as the work](../concepts/mistakes-spread.md) explains where the copies come from.
