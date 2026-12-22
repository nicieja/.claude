# Use it with Codex and Cursor

At the end of this guide, Codex loads the same rules and skills as Claude Code, and the same guards stop it. Cursor has the rules.

Start from a working [install](quickstart.md).

## Link the library into Codex

```bash
~/.claude/bin/setup --apply
```

This links the rules, the config, the hooks, and each skill into `~/.codex`. Because they're links, a change in `~/.claude` reaches Codex too. 

> [!WARNING]
> Your own Codex rules, config, and hooks stop applying. The script moves them to a dated `~/.codex/backup-*` folder and links the library's in their place. Copy what you still need into `~/.claude/AGENTS.md`, and into the config, hooks, and `rules/` in `~/.claude/codex/`. Your sign-in and sessions aren't touched.

The new config comes from [`config.toml.example`](../../codex/config.toml.example). It picks a model and a reasoning effort, and lets a model review approvals in place of you. Edit `~/.claude/codex/config.toml` to change that.

## Trust the hooks

Codex doesn't run a hook until you say you trust it. Start Codex, type `/hooks`, and trust the ones from the library. Codex asks again after each change to `hooks.json`.

## Decide on phone pings

`hooks.json` also pings your phone at the end of each turn, because Codex has no event for an idle session. The hook needs a topic, and fails on every turn without one. [Create the topic](finish-setup.md#get-a-ping-on-your-phone), or delete the `Stop` entry from `~/.claude/codex/hooks.json`.

## Optional: add the rules to Cursor

Cursor has no file for global rules. Add a User Rule in its settings with this text:

```text
Read ~/.claude/AGENTS.md at the start of every task.
```

Cursor doesn't run the hooks. Its merges and force pushes wait for you only because the rules say so, with nothing to enforce it.

## Know what Codex can't do

| Part | In Codex |
| --- | --- |
| Rules and both [guards](../reference/guards.md) | Work the same |
| Skills | Work, up to a step that needs a tool Codex doesn't have |
| Commands, such as `/explain`, and the agents in `agents/` | Don't load |
| Notes for a project's skills | Load when a session starts, and not again when a skill runs |
| The prose linter | Runs only on commits in this repo |

Scheduling a wake-up is one such tool. Codex stops at that step, and says that the rest needs Claude Code. If you sent the work to Codex with `/work-delegate`, type [`/work-delegate check`](../reference/skills.md#work-delegate) in Claude Code to finish it. Otherwise, start the skill again there.

## Optional: hand work to Codex

[`/work-delegate`](../reference/skills.md#work-delegate) writes a brief for a task and picks who builds it. Codex is one of the choices only in projects that list it in `context/<project>/delegation.md`, and it works in a checkout of its own. The [template](../../context.example/delegation.md) shows how to list it.

## Check that it works

```bash
~/.claude/bin/setup
```

The lines under `Codex` all say `ok`. That covers the links only. To check that the hooks run, give Codex the same test as in the [quickstart](quickstart.md#check-that-it-works). If you see the help text, trust the hooks with `/hooks`.

## Next steps

- [Refused commands](../reference/guards.md) explains each refusal.
- [What it changes](../reference/what-it-changes.md) lists the files outside `~/.claude`.
