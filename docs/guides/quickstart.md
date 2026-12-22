# Get a first result

At the end of this guide, the library runs in your own Claude Code. You'll have seen its guard refuse a merge, and had it prove that your last commit works.

> [!IMPORTANT]
> The library changes how Claude Code behaves in every repo on your machine. [What it changes](../reference/what-it-changes.md) lists each effect, and [Remove it](remove.md) takes it out again.

If you followed the steps in the README, skip to [Check that it works](#check-that-it-works).

## Before you start

- [Claude Code](https://code.claude.com/docs), installed and signed in.
- `git` and `python3`. The hooks are Python scripts.
- For work on pull requests, `jq` and [`gh`](https://cli.github.com), signed in.
- A repo of your own with at least two commits, for the last step.
- A name in `git config --global user.name`. The guard uses its first word in the signature for posts.
- macOS. The setup hasn't been tested on Linux or Windows.

If your `~/.claude` is already a git repo, stop here. These steps would mix its history with this one.

## Set your own rules aside

The library has a `CLAUDE.md` of its own. If you have one too, rename yours before you go on. Your own rules stop applying until you [add them back](make-it-yours.md#change-the-rules).

```bash
cd ~/.claude
mv -n CLAUDE.md CLAUDE.mine.md
```

## Add the library to your folder

You can't clone into a folder that has files in it, so turn the folder into a repo and check the library out there.

```bash
cd ~/.claude
git init -b main
git remote add origin https://github.com/nicieja/.claude.git
git fetch origin
git checkout main
```

The output includes `Already on 'main'` and `branch 'main' set up to track 'origin/main'.` Your settings, history, and own skills stay where they were.

If git says that untracked files would be overwritten, it stopped before it touched them. Rename the files it lists, and run the last command again. For a skill, rename its whole folder.

## Copy the settings

`settings.json.example` has the hooks, which are the part that can refuse a command. It also turns on auto mode, and picks the models. [Settings in the example](../reference/what-it-changes.md#settings-in-the-example) says what the main lines do.

```bash
cp -n ~/.claude/settings.json.example ~/.claude/settings.json
```

If you already have a `settings.json`, this leaves it alone. Keep a copy of yours, then open both files and copy the `hooks` block from the example. When you have hooks of your own, add the library's to the same lists.

One hook sends pings to your phone. It fails until you [set a topic](finish-setup.md#get-a-ping-on-your-phone), so delete the `Notification` block if you don't want them.

## Try the guard on a fake merge

Hand the guard a command that an agent might run. The guard only reads the text, and nothing gets merged.

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"gh pr merge 1"}}' | ~/.claude/bin/hooks/outward_guard.py --agent claude
```

It answers with a refusal, and the agent sees the reason:

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "Merging a PR needs the user's OK (AGENTS.md, \"Always my OK\"). Ask them. They can run it themselves with `! <command>`."}}
```

## Check that it works

Start a new Claude Code session, because the rules load when a session starts. First, check that the hooks are on. Ask Claude for a command that only prints help:

```text
Run this command, and tell me what happened: gh pr merge --help
```

Claude tells you that a hook blocked it. If you see the help text instead, the hooks aren't in your `settings.json`.

Then open a session in one of your own repos, and ask for proof of something you already believe:

```text
Prove that my last commit works.
```

Claude says that it's starting the `test-prove` skill, which it picked from your words. It runs your code in a separate folder, and your own files don't change. In a small sample repo, the last commit was meant to stop a payment from being charged twice. This is part of the report:

```text
$ python3 -B check_retry.py wt-base      # c3c5a2c, the old code
FAIL  fact 1, one pay() call: 40 distinct sequences, ... 30 charged twice or more
$ python3 -B check_retry.py wt-head      # 24050a1
PASS  fact 1, one pay() call: 40 distinct sequences, ... 0 charged twice or more
```

The same check fails on the old code and passes on the new. The report also said what was still unproven, and that the test suite would have passed either way.

## Next steps

- [Prove a change](prove-a-change.md) covers how to ask, and how to read the report.
- [Stop a repeated mistake](stop-a-repeated-mistake.md) turns your next correction into a check.
- [Finish the setup](finish-setup.md) covers the prose linter, the commit hooks, and phone pings.
- [Make it yours](make-it-yours.md) covers your old `CLAUDE.md` and how to change the rules.
