# .claude

This is a library of skills, rules, and hooks for Claude Code and Codex. It's for engineers who already use one of them, and who want to hand over a whole task instead of watching each turn. You say what you want done in your own words, and the agent picks the skill for it.

The rules tell an agent to act first, then report what it did and how to undo it. It edits files in your repos, and may post signed comments on your own pull requests and issues, without asking. [What it changes](docs/reference/what-it-changes.md) has the full list. Claude Code's own permission prompts still work the way your settings have them.

Merges, deploys, and force pushes wait for you. A script refuses the usual commands for a merge or a force push before they run. It has [gaps](docs/reference/guards.md#gaps-in-the-outward-guard), and a deploy has only the rule.

## What you need

- [Claude Code](https://code.claude.com/docs), installed and signed in. Codex comes after it, as an [extra step](docs/guides/use-with-codex.md).
- `git`, `python3`, and `jq`.
- macOS. The setup hasn't been tested on Linux or Windows.
- [`gh`](https://cli.github.com), signed in, for the skills that work on pull requests. The setup below runs without it.

## Set up

These steps make your `~/.claude` folder a checkout of this repo, and add hooks to its `settings.json`. From your next session, the rules, skills, and hooks apply in every repo you open. Your settings, history, and own skills stay where they are.

Before you start, read [what it changes on your machine](docs/reference/what-it-changes.md). [Remove it](docs/guides/remove.md) has the steps to undo it.

> [!IMPORTANT]
> If your `~/.claude` is already a git repo, stop here. These steps would mix its history with this one.

**1. Set your own rules aside.** The library has a `CLAUDE.md` of its own. Rename yours before you go on, or skip this step if you don't have one. Your own rules stop applying until you [add them back](#make-the-rules-yours).

```bash
cd ~/.claude
mv -n CLAUDE.md CLAUDE.mine.md
```

**2. Add the library to your folder.**

```bash
cd ~/.claude
git init -b main
git remote add origin https://github.com/nicieja/.claude.git
git fetch origin
git checkout main
```

The output includes `Already on 'main'` and `branch 'main' set up to track 'origin/main'.` If git says instead that untracked files would be overwritten, it hasn't changed them. Rename the files it lists, and run the last command again.

**3. Turn on the library's hooks.** Without a `settings.json`, run `echo '{}' > settings.json` first. The command below adds the hooks beside any of your own, and keeps your old settings in `settings.mine.json`. Run it in `~/.claude`:

```bash
[ ! -e settings.mine.json ] &&
  merged=$(jq -s '.[0] + {hooks: (reduce (.[1].hooks | del(.Notification) | to_entries[]) as $new (.[0].hooks // {}; .[$new.key] += $new.value))}' settings.json settings.json.example) &&
  cp settings.json settings.mine.json &&
  printf '%s\n' "$merged" > settings.json
```

It prints nothing when it works. If `jq` prints an error, your settings are unchanged, and the error says which line to fix. The command leaves out one hook, for [phone pings](docs/guides/finish-setup.md#get-a-ping-on-your-phone), which needs more setup.

> [!WARNING]
> Don't copy the rest of `settings.json.example`. It is one person's configuration, and [some of it skips a safety prompt](docs/reference/what-it-changes.md#settings-in-the-example).

**4. Try the guard on a fake merge.** The guard is the hook that refuses merges. This hands it a command as text, and nothing gets merged:

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"gh pr merge 1"}}' | ~/.claude/bin/hooks/outward_guard.py --agent claude
```

It works when you see this refusal, which is what an agent would get:

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "Merging a PR needs the user's OK (AGENTS.md, \"Always my OK\"). Ask them. They can run it themselves with `! <command>`."}}
```

The [quickstart](docs/guides/quickstart.md#check-that-it-works) goes on to check the hooks in a live session.

## Read a pull request

Start a new Claude Code session, because the rules load when a session starts. Then ask for help with a pull request:

```text
Help me read https://github.com/nicieja/.claude/pull/1 before I review it.
```

You get the pull request as numbered sections, with the core of the change first. The agent only reads it. [Review a pull request](docs/guides/review-a-pr.md) goes on to finding problems and proving that a change works.

## Build a change

Open Claude Code in one of your repos, and describe a small change:

```text
Refuse to place an order that has no items.
```

The agent leaves a new feature uncommitted, and its report ends with the command that undoes it. [From an idea to a pull request](docs/guides/from-idea-to-pr.md) covers the plan before it and the pull request after it.

There are no skill names to learn. The agent goes by what you ask for, and says which skill it's starting. For a very small change, it may do the work without one.

## Make the rules yours

The rules were written by one person about their own work, and agents read "I" and "me" in them as you. Read "When to act and when to confirm" in [`AGENTS.md`](AGENTS.md) first, because it decides what happens without you.

Claude Code doesn't load `CLAUDE.mine.md`. Copy what you still want from it into `CLAUDE.md`. [Make it yours](docs/guides/make-it-yours.md) also covers dropping a skill and getting updates.

## Find your way around

- [Skills and commands](docs/reference/skills.md): what you can ask for, and what the agent runs when you do.
- [All the docs](docs/README.md): guides by the job you want to do, and pages to look things up.
- [Refused commands](docs/reference/guards.md): why a hook stopped a command, and what to do next.
- [How it works](docs/concepts/how-it-works.md): what loads when, and which rule takes precedence.
- [Why it's built this way](docs/concepts/trust.md): the problem it solves, and the reasons behind it.
- [License](LICENSE): MIT.
