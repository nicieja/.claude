# Make it yours

At the end of this guide, the library follows your rules and has the skills you want, in a fork that can still merge updates.

The rules were written by one person about their own work. Agents read "I" and "me" in them as you, which makes it your job to change what you don't agree with.

## Point it at your own fork

Fork [the repo](https://github.com/nicieja/.claude) on GitHub, so your changes have somewhere to go. Then keep the original as `upstream`:

```bash
cd ~/.claude
git remote rename origin upstream
git remote add origin git@github.com:<you>/.claude.git
git push -u origin main
```

> [!WARNING]
> A fork of a public repo is public. Your own files in `~/.claude` can show up in `git status`, and `git add -A` would stage them. Add each file by its path.

## Change the rules

- **`AGENTS.md`** has the rules for every agent. "When to act and when to confirm" is the section to read first, because it decides what happens without you.
- **`CLAUDE.md`** has the rules for Claude Code alone. Keep its first line, `@AGENTS.md`, because that's what loads the shared rules. Add what you want to keep from your old `CLAUDE.md` here, or in `AGENTS.md` if Codex should follow it too.

Both files are public once you push your fork. Keep anything about one project or your employer in `~/.claude/context/<project>/`, which git ignores and skills read when they need it.

To have a check catch a slip, list the words to keep out in `context/<project>/private-terms`, one per line. With the [git hooks](finish-setup.md#check-each-commit) on, a commit that contains one fails. The check matches whole words with the same capitals, so list each form.

The change applies from your next session.

The prose linter has rules of its own. `vale/.vale.ini` turns them on and off, and `vale/styles/deslop/` has the ones written for this library.

## Drop a skill

1. Run `git rm -r skills/<name>`.
2. Delete its row from the trigger map in `AGENTS.md`.
3. Run `bin/docs`, which updates [the skills page](../reference/skills.md).
4. Run `bin/check`. It lists each file and line that still has the skill's name as a command. Other mentions, such as a path to its folder, take a search for its name.
5. For Codex, `bin/setup --apply` removes the skill's link.

To keep a skill and stop it from running on its own, delete only its row. Then add its name to `TRIGGER_EXEMPT` in `bin/check`, and run `bin/docs`. It then runs when you type its name after a slash, or when another skill starts it.

## Add a skill

1. Create `skills/<name>/SKILL.md`. Start from a copy of a short one, such as [`work-log`](../../skills/work-log/SKILL.md). It has the parts that `bin/check` asks for, such as a `version`.
2. Add a row for it to the trigger map. The first column says when it runs.
3. Run `git add skills/<name>`, then `bin/docs` and `bin/check`. The skills page lists only skills that git tracks.

Start the name with a prefix the library already has, such as `code-` or `test-`. A new prefix needs a section of its own in `bin/docs`, and `bin/check` tells you so.

## Get updates

An update brings new rules, and hook scripts that run on your machine. Read what changed before you merge it:

```bash
cd ~/.claude
git fetch upstream
git diff main...upstream/main
```

Commit your own changes, then merge:

```bash
git merge --no-ff upstream/main
bin/docs
bin/check
```

If the merge stops on a conflict in `docs/reference/skills.md`, take either side. `bin/docs` writes that page again. A skill you deleted conflicts whenever the original edits it, and `git rm` on its folder keeps it deleted.

A merge doesn't change your `settings.json`, because it's your own copy. When `settings.json.example` has a new hook, add it by hand. For Codex, `bin/setup --apply` links new skills. If its hooks changed, trust them again with `/hooks`.

## Check that it works

`bin/check` prints nothing when the library is consistent. Then start a new session, and ask Claude to quote the rule you changed. You get your version back.

## Next steps

- [Finish the setup](finish-setup.md#check-each-commit) so that `bin/check` runs on each commit.
- [What enforces each rule](../reference/enforcement.md) shows which rules have a check behind them.
- When an agent repeats a mistake, ask it to [turn your correction into a rule or a check](../reference/skills.md#self-improve).
- [Remove it](remove.md) takes the library out.
