# How it works

`AGENTS.md` and the skills say what an agent should do. The hooks and checks run whether it read them or not, at fixed points in a session and in a commit.

## In a session

```mermaid
flowchart TD
    A["<b>The session starts</b><br>compose_notes.py adds<br>this repo's notes"] --> B["<b>A skill loads</b><br>compose_notes.py adds<br>the note for that skill"]
    B --> C["<b>The agent calls a tool</b><br>outward_guard.py and<br>comment_gate.py read it first"]
    C -->|allowed| D["The call runs"]
    C -->|refused| E["The agent gets the reason,<br>and what to do next"]
    E --> C
    D --> F["<b>The agent waits for you</b><br>notify_phone.py pings<br>your phone"]
```

| Script | Runs on | What it does |
| --- | --- | --- |
| `outward_guard.py` | `PreToolUse`, for Bash and connected tools | Refuses a merge, a force push, an approval, or an unsigned post. It also refuses a post whose text it can't read, and a pull request description that leaks your private context |
| `comment_gate.py` | `PreToolUse`, for Bash | Refuses a push when the branch adds comment lines that haven't been reviewed |
| `compose_notes.py` | `SessionStart`, `UserPromptExpansion`, and `PostToolUse` for skills | Hands a skill the note you recorded for it, and repeats them all after `/compact` |
| `conversation_mode.py` | `UserPromptExpansion` and `UserPromptSubmit` | Repeats the rules for short replies on every prompt, while that mode is on |
| `notify_phone.py` | `Notification` | Pings your phone when an agent waits for you |

[Refused commands](../reference/guards.md) has each refusal, and what to do about it. Codex [runs the same two guards](../guides/use-with-codex.md#know-what-carries-over).

## On a commit

With the [git hooks](../guides/finish-setup.md#check-each-commit) on, a commit to the library goes through three more:

| Git hook | What it runs |
| --- | --- |
| `pre-commit` | `bin/check` on every file, with the tests for the hooks, and Vale on the Markdown you changed |
| `commit-msg` | Vale and the search for private words, on the message |
| `post-commit` | `bin/claims`, which asks a model whether your change contradicts another file |

`bin/check` and `bin/claims` go further than a linter:

- **The docs can't show a command that the guard refuses.** `bin/check` takes every `gh`, `git`, and `gt` example out of the Markdown files and passes it to the real `outward_guard.py`. If the guard refuses it, so does the commit.
- **The model has to quote its evidence.** `bin/claims` drops a contradiction when a quote it gives from your files isn't there, word for word.

## Which rule takes precedence

From strongest to weakest:

1. **A hook.** It refuses the commands it knows, whatever the rules or the conversation say. You can still run the command yourself.
2. **What you say in the session.** "Show me first" makes an agent stop and wait. "I'm stepping away" gives it more room.
3. **The project's notes** in `context/<project>/`. They can widen or narrow what an agent may do there, and they record which skill you chose when two overlap.
4. **The project's own skills.** Until you've chosen, a project's skill is the default over a library skill that does the same job. [Local overrides global](local-overrides-global.md) explains why.
5. **The library's rules and skills**, which cover everything else.

A repo's own `CLAUDE.md` loads next to the library's, and Claude reads both. Neither has priority when they contradict each other. Say which one you want, or change the library's rule.

## See also

- [Corrections become code](corrections-become-code.md): why a check is stronger than a written rule.
- [What enforces each rule](../reference/enforcement.md): every rule here that has a script behind it.
- [Make it yours](../guides/make-it-yours.md): change a rule, or turn a skill off.
