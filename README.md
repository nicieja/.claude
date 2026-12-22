# .claude

**With five agents, you can babysit. With fifty, you can't.**

You can only walk away from work you trust. A better prompt won't get you there, but what you build around the agent will. This is what I built around mine, for Claude Code and Codex.

- **[Corrections become code](docs/concepts/corrections-become-code.md).** A hook or a check stops the mistake next time. A written rule is the last resort.
- **["Done" needs proof](docs/concepts/proof.md).** The agent has to run something that could show it's wrong.
- **[Mistakes spread as fast as the work](docs/concepts/mistakes-spread.md).** A bad pattern gets fixed at its source, and agents with a copy in an open pull request are told to fix it.
- **[The rules are on trial](docs/concepts/rules-on-trial.md).** You can test whether a rule changes anything, and delete it if it doesn't.
- **[Your project comes first](docs/concepts/your-project-first.md).** An agent asks before it uses my skill over one your repo already has.
- **[Then you can leave](docs/concepts/leaving.md).** You come back to finished work and the command that undoes it, with a log of what was decided.

## Set up

You need [Claude Code](https://code.claude.com/docs), `git`, and `python3`. Work on pull requests also needs `jq` and [`gh`](https://cli.github.com), signed in. I've tested the setup on macOS only.

> [!IMPORTANT]
> This changes every Claude Code session on your machine. Without asking first, agents will edit files in your repos and may post signed comments on your own pull requests and issues. Claude Code's own permission prompts still follow your settings. Before you start, read [what it changes](docs/reference/what-it-changes.md) and [how to remove it](docs/guides/remove.md).
>
> If your `~/.claude` is already a git repo, stop here. These steps would mix its history with this one. Clone the library somewhere else, and copy the parts you want.

**1. Add the library to your `~/.claude` folder.** Your history and your own skills stay where they are. The second line renames your `CLAUDE.md` if you have one. Your rules stop applying until you [add them back](docs/guides/make-it-yours.md#change-the-rules).

```bash
cd ~/.claude
[ -e CLAUDE.md ] && mv -n CLAUDE.md CLAUDE.mine.md
git init -b main
git remote add origin https://github.com/nicieja/.claude.git
git fetch origin
git checkout main
```

**2. Copy the settings.** They turn on the hooks and auto mode, and [pick the models](docs/reference/what-it-changes.md#settings-in-the-example).

```bash
cp -n ~/.claude/settings.json.example ~/.claude/settings.json
```

If you already have a `settings.json`, this leaves it alone. Add the hooks from the example to yours by hand.

**3. Try to merge something.** This hands the guard a merge command as text, and nothing gets merged:

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"gh pr merge 1"}}' | ~/.claude/bin/hooks/outward_guard.py --agent claude
```

The guard refuses, and tells the agent what to do:

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "Merging a PR needs the user's OK (AGENTS.md, \"Always my OK\"). Ask them. They can run it themselves with `! <command>`."}}
```

That tested the script on its own. To see it stop Claude Code, [try it in a new session](docs/guides/quickstart.md#check-that-it-works). The [quickstart](docs/guides/quickstart.md) has more on each step.

## Say what you want

Start a new session in one of your repos, and ask in your own words. You don't have to learn any commands. The agent picks the skill, and tells you which one it's starting.

- "Prove that a retry can't charge twice." You get [the runs behind the answer, and what is still a guess](docs/guides/prove-a-change.md).
- "You keep making this mistake. Make sure it can't happen again." You get [the strongest fix that works](docs/guides/stop-a-repeated-mistake.md), a check where one is possible.
- "I'm stepping away. Keep going until the import tests pass and a draft PR is open." You get [the work, and a log to read](docs/guides/run-unattended.md).

The rules say "I" and "me", and agents take that to mean you. Read "When to act and when to confirm" in [`AGENTS.md`](AGENTS.md) first, and [change what you don't agree with](docs/guides/make-it-yours.md).

## Find your way around

- [All the docs](docs/README.md): each idea and guide, and pages to look things up.
- [Skills and commands](docs/reference/skills.md): what you can ask for.
- [Refused commands](docs/reference/guards.md): why a hook stopped a command, and what it misses.
- [Codex and Cursor](docs/guides/use-with-codex.md): how to share the setup with them.
- [License](LICENSE): MIT.
