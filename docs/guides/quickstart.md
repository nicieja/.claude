# Get a first result

At the end of this guide, the library runs in your own Claude Code. You'll have seen its guard refuse a merge, and read its guide to a real pull request.

> [!IMPORTANT]
> The library changes how Claude Code behaves in every repo on your machine. [What it changes](../reference/what-it-changes.md) lists each effect, and [Remove it](remove.md) takes it out again.

If you followed the steps in the README, skip to [Check that it works](#check-that-it-works).

## Before you start

- [Claude Code](https://code.claude.com/docs), installed and signed in.
- `git`, `python3`, and `jq`. The hooks are Python scripts.
- [`gh`](https://cli.github.com), signed in. The last step reads a pull request with it.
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

If git says that untracked files would be overwritten, it stopped before it touched them. Rename the files it lists, and run the last command again.

## Turn on the hooks

The hooks are the part that can refuse a command. They're listed in `settings.json.example`, and they work once they're in your own `settings.json`.

If you don't have a `settings.json` yet, create one with `echo '{}' > settings.json`. Then add the hooks:

```bash
[ ! -e settings.mine.json ] &&
  merged=$(jq -s '.[0] + {hooks: (reduce (.[1].hooks | del(.Notification) | to_entries[]) as $new (.[0].hooks // {}; .[$new.key] += $new.value))}' settings.json settings.json.example) &&
  cp settings.json settings.mine.json &&
  printf '%s\n' "$merged" > settings.json
```

It prints nothing when it works. Hooks of your own are still there, and your old settings are in `settings.mine.json`. If `jq` prints an error, your settings are unchanged, and the error says which line to fix. The command leaves out the hook for phone pings, which fails until you [set a topic for it](finish-setup.md#get-a-ping-on-your-phone).

> [!WARNING]
> Don't copy the rest of `settings.json.example`. It is one person's configuration, and [some of it skips a safety prompt](../reference/what-it-changes.md#settings-in-the-example).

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

Then ask for help with a public pull request. Claude reads it and doesn't change it:

```text
Help me read https://github.com/nicieja/.claude/pull/1 before I review it.
```

Claude says that it's starting the `pr-guide` skill, which it picked from your words. You get the pull request as numbered sections, with the core of the change first. In one run, the first section began like this:

```text
## Test concepts for drift
01 / 06

The concept review now checks that each existing concept a change touches
still means what its name says, using a new list of drift signs in its guide
(`design-guide.md`).
```

Now try it on a pull request of your own.

## Next steps

- [Review a pull request](review-a-pr.md) goes from this guide to findings and proof.
- [Finish the setup](finish-setup.md) adds the prose linter, the commit hooks, and phone pings.
- [Make it yours](make-it-yours.md) covers your old `CLAUDE.md` and how to change the rules.
- [How it works](../concepts/how-it-works.md) explains how an agent picks a skill.
