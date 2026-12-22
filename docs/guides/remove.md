# Remove it

At the end of this guide, the library's rules, skills, and hooks are gone from `~/.claude`, and your own files are still there.

Follow the steps in order. The hooks go first, because Claude Code runs them before each command and their scripts are about to leave.

## Take the hooks out of your settings

Open `~/.claude/settings.json` and delete each hook that runs a script from `.claude/bin/hooks/`. The others in the `hooks` block are your own, so keep them. If the whole file is a copy of the example, delete the file.

## Take the library's files out

Git removes the files it tracks, and leaves the rest alone. If you committed skills of your own to this repo, copy their folders somewhere else first.

This switches to an empty branch, which removes them, then puts git's own folder aside:

```bash
cd ~/.claude
git switch --orphan removed
mv .git ../claude-library.git
```

If git refuses because of local changes, you edited one of the library's files. Commit the edit first. Your commits are in the folder you put aside, and this lists what you changed:

```bash
git --git-dir ~/claude-library.git diff origin/main main
```

If you moved to your own fork, use `upstream/main` in place of `origin/main`.

## Put your own rules back

If you had a `CLAUDE.md` before the install, give it its name back:

```bash
mv CLAUDE.mine.md CLAUDE.md
```

If you renamed other files during the install, give them their old names back.

## Optional: undo the links outside the folder

You have these only if you [finished the setup](finish-setup.md) or [set up Codex](use-with-codex.md).

1. Delete the link at `~/Library/Application Support/vale`.
2. Delete the links in `~/.codex` and `~/.codex/skills` that point into `~/.claude`.
3. Move your old Codex files back from `~/.codex/backup-*`, and your old Vale config from where you copied it.
4. Remove the linter with `claude plugin uninstall vale@agent-tools`.

## Check that it works

Start a new session and ask Claude which skills it has. The library's skills, such as `pr-guide`, are gone from the list.

Your settings, history, and own skills are still in `~/.claude`. A few files that git ignored are too, and you can delete the ones you don't need:

| Left in `~/.claude` | What it is |
| --- | --- |
| `context/` | The notes on your projects, with their history |
| `ntfy-topic` | The topic for phone pings |
| `codex/config.toml` | Your Codex config, if you set up Codex |
| `vale/styles/` | The linter's downloaded rules |

To bring the library back, follow the [quickstart](quickstart.md) again.

## Next steps

- [What it changes](../reference/what-it-changes.md) lists what's outside `~/.claude`, such as the cache folders.
- [Make it yours](make-it-yours.md) covers dropping one skill or one rule instead of everything.
