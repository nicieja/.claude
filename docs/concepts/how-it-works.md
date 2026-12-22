# How it works

This page explains what an agent loads and when, and which rule it follows when two disagree. Read it when an agent does something you didn't expect.

The library is a set of text files and a few scripts. The files tell an agent how to work, and the scripts stop it when it goes too far. There is no background process. A script runs when a session you opened calls it, or on a commit in `~/.claude`.

The rules are written once, in `AGENTS.md`, which most coding agents read. The hooks run in Claude Code and Codex.

## What loads, and when

| Part | When an agent gets it |
| --- | --- |
| `CLAUDE.md`, whose first line loads `AGENTS.md` | At the start of each session, in every repo |
| The name and description of each skill | At the start of each session |
| A skill's full instructions | When the skill runs |
| `context/<project>/` | When a skill needs one of its files. The notes you've recorded for a skill load at the start of a session, and again when that skill runs |
| [Hooks](../reference/guards.md) | Before each shell command and connected tool, and at a few other points |

A change to the rules applies from the next session, and a change to a skill applies right away. The rules say "I" and "me", and an agent reads that as the person whose machine it's on. In your install, that's you.

## The trigger map

The trigger map is a table in `AGENTS.md` that decides when a skill starts. Each row pairs a situation with a skill, such as "test strategy, what to test, missing coverage" with `/test-design`. You say what you want in your own words, and you don't need to know the skills' names.

When your message matches a row, the agent says which skill it's starting. To stop it there, press Esc or say so. If it picks the wrong one, say what you want instead, or type a skill's name after a slash. For a very small task, the agent may do the work without a skill.

A skill can also start another one. When you ask for a pull request and nothing has tested the change yet, the agent proves that it works first.

Some skills take a lot of your time or start many agents. For those, the agent suggests the skill in one line and waits for your yes, unless you asked for that work yourself. [The skills page](../reference/skills.md) says which ones wait, and [Make it yours](../guides/make-it-yours.md#drop-a-skill) covers how to turn one off.

## Which rule takes precedence

From strongest to weakest:

1. **A hook.** It refuses the commands it knows, whatever the rules or the conversation say. You can still run the command yourself.
2. **What you say in the session.** "Show me first" makes an agent stop and wait. "I'm stepping away" gives it more room.
3. **The project's notes** in `context/<project>/`. They can widen or narrow what an agent may do there, and they record which skill you chose when two overlap.
4. **The project's own skills.** Until you've chosen, a project's skill is the default over a library skill that does the same job. [Your project comes first](your-project-first.md) explains why.
5. **The library's rules and skills**, which cover everything else.

A repo's own `CLAUDE.md` loads next to the library's, and Claude reads both. Neither has priority when they contradict each other. Say which one you want, or change the library's rule.

## The parts together

This is a real run in a small sample repo, from this message:

```text
Refuse to place an order that has no items.
```

```mermaid
flowchart TD
    A[Your message] --> B[The agent picks a skill,<br>and its steps load]
    B --> C[The agent reads the code<br>and the project's notes]
    C --> D[It writes a failing test,<br>then the change]
    D --> E[A second agent reviews the diff]
    E --> F[The report: changed, check, undo]
    F --> G{Does it leave<br>your machine?}
    G -->|No| H[Done]
    G -->|Yes| I[The rules say if it asks you first,<br>and the hooks check the command]
```

- **The agent picked the skill.** It said `Running /code-build for this one`, and followed the steps in it. The new test failed on the old code with `OrderError not raised`, and passed after the change.
- **A second agent read the diff.** It saw only the code and the request, and had no findings.
- **The agent left an old bug alone.** It noticed that a canceled order can be placed again. Fixing that changes behavior nobody asked about, and the rules make it your call. It came back as a question.
- **The report ended with the undo**, as a command to paste:

  ```text
  git restore orders.py tests/test_orders.py
  ```

The change was left uncommitted. To push it, the agent asks first.

## See also

- [Corrections become code](corrections-become-code.md): why the library relies on scripts more than on rules.
- [Skills and commands](../reference/skills.md): what you can ask for.
- [What enforces each rule](../reference/enforcement.md): which rules have a script behind them.
- [Set up a project](../guides/set-up-a-project.md): the notes in `context/`, and how to write them.
