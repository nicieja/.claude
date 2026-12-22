# Set up a project

At the end of this guide, the skills know how one of your repos works: how to test it, what's risky, and when to stop and ask.

The skills work without this. Until a fact is written down, they take the careful reading, and treat an unknown area as one where you read the diff before a merge.

## Draft the project's notes

Open Claude Code in the repo and type:

```text
/work-bootstrap
```

The skill reads the repo for its test commands, CI, review bots, and risky paths. It asks you up to four questions about what it couldn't find. The answers go in `~/.claude/context/<project>/`, where `<project>` is the repo's folder name.

The notes are private. Git ignores them in the library, and nothing goes in your repo. [The context layer](../../context.example/README.md) describes each file.

## Read the lines that matter most

The skill marks what it doesn't know as `unknown`. Check these before you rely on the notes:

- **`stack.md`** says how to run the tests and the app, and where CI and your tracker are.
- **`risk-tiers.md`** says which paths need you. Payments, permissions, and data deletion start at the strictest tier. `/work-triage` follows it when it hands out tracker issues, and other skills don't read it.
- **`escalation.md`** says when an agent stops, and what it may post without asking.
- **`private-terms`** matters only if you publish your copy of the library. It lists words that must stay out of it, such as your employer's name. With the [git hooks](finish-setup.md#check-each-commit) on, a commit that contains one fails.

## Settle overlaps with the repo's own skills

A repo's own skills take precedence. When one of them does the same job as a library skill, the agent asks you once which to use:

| Your answer | What runs |
| --- | --- |
| The project's skill | The repo's skill, and not the library's. This is the default |
| Your skill | The library's skill |
| Compose | The repo's skill, with a note that adds a part of yours |

The answer goes in `resolutions.md`, and the agent follows it from then on. Delete the line to be asked again. Without an answer on file, a scheduled run skips that work and tells you. After you say you're stepping away, the agent uses the project's skill and logs the choice.

## Give agents a way to run the app

`/work-bootstrap` ends by running [`/test-verify`](../reference/skills.md#test-verify). It writes a private skill that launches your app and uses it the way a person would, then proves it on one feature. With it comes a map of the main features and how to reach them. If the repo already has a skill like that, it's used as it is.

If the app can't run on your machine, the report says so. Fix that before you let an agent work alone.

## Optional: enforce a rule for your agents alone

When agents keep breaking a rule in a team repo, you can add a check that runs for your agents only. Put a script in `context/<project>/checks/`, in [the format there](../../context.example/checks/README.md). If the whole team should have the check, propose it to them as a PR.

## Check that it works

```text
/work-bootstrap --check
```

It lists the files that exist, and says what each missing one would add.

## Next steps

- [Take a change from idea to PR](from-idea-to-pr.md) puts the notes to use.
- [Run without you](run-unattended.md) needs the risk tiers and a working `/test-verify`.
