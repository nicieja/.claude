# What enforces each rule

Look up which script or hook enforces a rule, and where the rule is written.

A rule in prose works only when an agent reads it and follows it. These rules
also have a mechanism that fails when someone breaks them, whichever agent or
person did it. Rules without a mechanism stay in `AGENTS.md` and the skills,
and aren't listed here.

When a correction recurs, `/self-improve` moves its rule up a level: from prose
to a test or a check, and then to a structure that makes the mistake
impossible. Add a row here when a rule gets its mechanism.

| Rule | Stated in | Enforced by |
|---|---|---|
| Prose has no AI tells: em dashes, stock vocabulary, tricolons, and the rest of the `ai-tells` rules | `docs/guides/finish-setup.md`, "Lint your prose" | Vale, through the Claude Code edit hook and `.githooks/pre-commit` |
| A commit message has no AI tells | `docs/guides/finish-setup.md`, "Lint your prose" | `.githooks/commit-msg`, with Vale's commit-message rules |
| Every backticked `/<skill>` reference names a skill, a command, or a known built-in | This file | `bin/check` |
| The trigger map and the skills directory agree, in both directions | `AGENTS.md`, "Trigger map" | `bin/check` |
| A skill's frontmatter `name` matches its directory, and an agent's matches its file | This file | `bin/check` |
| A `~/.claude/skills/<skill>/<file>` path that a file cites exists | This file | `bin/check` |
| Every `gh`, `git`, or `gt` command that a Markdown file shows is one the outward guard allows | This file | `bin/check`, which passes each one to `bin/hooks/outward_guard.py` |
| What a file says about another file is true, and still is after either one changes | This file | `bin/claims`, which `.githooks/post-commit` runs. It only warns |
| Tracked files don't contain project- or employer-specific words | `AGENTS.md`, "The context layer" | `bin/check` and `.githooks/commit-msg`, with the words from each `context/<project>/private-terms` |
| Tracked files and commit messages don't contain the ntfy topic | `docs/guides/finish-setup.md`, "Get a ping on your phone" | `bin/check` and `.githooks/commit-msg`, with the topic from `ntfy-topic` |
| Tracked files outside `docs/notes/` don't credit where an idea came from | `AGENTS.md`, "The context layer" | `bin/check` |
| A command in the trigger map has no `allowed-tools` line, because the model can't load such a command through the Skill tool | This file | `bin/check` |
| A skill that acts, then reports (its Instructions open with "Acting and confirming follow"), has Check and Undo parts in its report | `AGENTS.md`, "When to act and when to confirm" | `bin/check` |
| A comment or message posted under my account ends with the signature line | `AGENTS.md`, "When to act and when to confirm" | `bin/hooks/outward_guard.py`, a pre-tool hook in Claude Code and Codex |
| Merges, stacked merges included, approving or change-requesting reviews, and force pushes wait for my OK | `AGENTS.md`, "When to act and when to confirm" | `bin/hooks/outward_guard.py` |
| A PR description stays under 600 words and leaves out my name, private decision cites, local paths and report marks | `AGENTS.md`, "Write PRs for a reader who wasn't there" | `bin/hooks/outward_guard.py` on `gh pr create` and `gh pr edit`, plus the project's `context/<project>/checks/pr-description` when it exists |
| A pushed branch doesn't add a comment or lint suppression that `/code-uncomment` hasn't ruled on | `skills/code-uncomment/SKILL.md`, Step 6 | `bin/hooks/comment_gate.py`, a pre-tool hook in Claude Code and Codex |
| Each hook with a test table does what its docstring says, on those cases | This file | `bin/hooks/test_hooks.py`, which `bin/check` runs |
| A compose note in `context/<project>/resolutions.md` applies whenever its project skill runs, and a personal note whenever my skill runs | `AGENTS.md`, "Project skills take precedence" | `bin/hooks/compose_notes.py`, which adds the notes at session start, after `/compact`, and when the skill loads |
| In conversation mode, every reply is short | `commands/conversation.md` | `bin/hooks/conversation_mode.py`, which repeats the rules on every prompt while the mode is on |
| A docs page has the headings its type's template requires, at a length within the type's limits, and its relative links resolve | `skills/docs-write/SKILL.md`, Steps 4 and 5 | `skills/docs-write/check-page.py`, which `/docs-write` runs. In a project, `context/<project>/checks/docs-pages` runs it when that check exists |
| A page in this repo's docs is in the folder for its type, and follows that type's template | This file | `bin/check`, which runs `check-page.py` with the type the folder gives |
| `docs/reference/skills.md` matches the skills, the commands, and the trigger map | This file | `bin/docs --check`, which `bin/check` runs |
| A project's `decisions.md` states the calls in force, one entry under a topic for each, and other files cite an entry by its heading | `context.example/decisions.md` | `bin/check --context`, which the context repo's pre-commit hook runs. Plain `bin/check` lints the template |

## The mechanisms

- **`bin/check`** reads the tracked files, plus new files that git doesn't ignore. Run it by hand, or let the
  pre-commit hook run it.
- **`bin/docs`** writes `docs/reference/skills.md`. Run it after you change the
  description of a skill or a command, the trigger map, or the list of skills to
  suggest first.
- **`bin/claims`** asks Sonnet whether a file contradicts the passages that mention
  it, and prints a quote from both sides. A typical commit takes 10 to 30 model
  calls, at about 2 cents each. A disagreement between files that don't mention
  each other gets past it.
- **A `bin/claims` warning** can be wrong, so check it before acting on it. In the
  script's trial it caught 18 or 19 of 20 planted contradictions, and 8 of its 12
  warnings on the library were real.
- **`.githooks/`** runs on every commit in this repo once `core.hooksPath`
  points at it. `bin/setup` reports when it doesn't. `git commit --no-verify`
  skips it. `.githooks/context/` does the same for the context repo, where
  `bin/setup --apply` sets it.
- **The outward guard** is configured per tool. Claude Code loads it from
  `settings.json`, whose `hooks` block is in `settings.json.example`. Codex loads
  it from `~/.codex/hooks.json`, a symlink to `codex/hooks.json`, after you trust
  it with `/hooks`, and again after each change to the file. Cursor has no hook yet, so the prose rule is its only
  guard.
- **The comment gate** runs before each Bash call, from the same `hooks`
  block and from `codex/hooks.json`. It compares the branch with its merge base
  on the default branch, and passes a comment whose hash is in
  `~/.cache/agent-uncomment/<repo>`, which `/code-uncomment` writes when it ends.
- **The compose-notes hook** runs in Claude Code on SessionStart,
  UserPromptExpansion, and PostToolUse for the Skill tool, from the same
  `hooks` block. Codex runs it on SessionStart only, from `codex/hooks.json`.
  Cursor has no hook. There, the AGENTS.md rule is the only guide. A line it can't
  parse goes into the context at session start, for the agent to quote to me.
- **The conversation-mode hook** runs in Claude Code only, from the same
  `hooks` block. `/conversation` turns the mode on or off for one session, and
  the mode is on while `~/.cache/agent-modes/conversation/<session_id>` exists.
