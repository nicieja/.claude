# Refused commands

Look up why an agent's command was refused, and what to do next.

The [outward guard](../../bin/hooks/outward_guard.py) reads each command before the agent runs it, and covers posts, merges, and PR descriptions. The [comment gate](../../bin/hooks/comment_gate.py) covers new comments in pushed code. Both are hooks in Claude Code and in Codex. They stop the agent, and they don't apply to a command you run yourself.

To see a refusal without risk, use the test input in the [quickstart](../guides/quickstart.md#try-the-guard-on-a-fake-merge).

## It needs your OK

The message says that something "needs the user's OK". Telling the agent yes in the chat doesn't lift the refusal. If you want the action to happen, run the command yourself. In Claude Code, start the line with `!`. For an action in Linear, do it in Linear.

| The message starts with | What the agent tried |
| --- | --- |
| Merging a PR | Merge through `gh`, through the GitHub API, or by turning on auto-merge |
| Merging a stack | Merge stacked PRs through `gh stack` or Graphite's `gt` |
| Marking PRs to merge when ready | Submit a Graphite stack that merges itself later |
| An approving or change-requesting review | Approve a PR, or request changes on it. A review that only comments is allowed with a signature |
| A force push | Overwrite a remote branch, `--force-with-lease` included |
| `merge_diff` or `submit_diff_review` | Merge or review through Linear's tools |

## It needs a signature

A comment, a review, or a message that goes out under your name has to say that an agent wrote it. The last line must be this one, with the agent's name and your first name:

```text
Posted by Claude on Ada's behalf
```

The refusal gives the agent the exact line. The agent adds it and tries again, without your help.

| Covered | Where |
| --- | --- |
| Comments and reviews | `gh pr`, `gh issue`, the GitHub API, and Graphite |
| Comments and notes | The tools for Linear, Intercom, and Better Stack that the guard lists by name |
| Messages | Slack and Gmail tools |

A tool that isn't on this list isn't checked. Add its name to `POSTING_TOOLS` in the outward guard.

## The guard can't read it

The guard refuses what it can't check. The agent has to send the same post in a form that the guard can read.

| The message says | What fixes it |
| --- | --- |
| A post's body can't come from a command substitution or a shell variable | Write the text to a file, and pass the file |
| A body read from stdin can't be checked | Write the text to a file, and pass the file |
| Needs a body passed with `--body` or `--body-file` | Pass the text in the command instead of opening an editor |
| Couldn't read the body file | Check the path |
| The `--input` file isn't valid JSON | Fix the file |
| Couldn't parse the command to check it | Fix the quoting |
| Couldn't find the text field | Add the tool's field name to `BODY_KEYS` in the outward guard |
| Your `git config --global user.name` is empty | Set your name in git, because the signature uses it |

## The PR description leaks your context

A reviewer can't see your files or your conversation. The guard refuses a description with any of these, and lists each one it found:

| Found | Why |
| --- | --- |
| Your first name | A reviewer needs the reason, and not who gave it |
| A path on your machine | Nobody else can open it |
| A cite of a private decision log | Nobody else can read it |
| A label such as "(measured)" or "(unconfirmed)" | It belongs in the agent's report to you |
| More than 600 words | It hides what the reviewer needs |

A project can add words of its own with a check at `context/<project>/checks/pr-description`.

## The branch adds comments nobody reviewed

The message says that the branch adds comment or suppression lines that `/code-uncomment` hasn't ruled on. It stops a push or a new PR until [`/code-uncomment`](skills.md#code-uncomment) has read them.

The agent runs that skill and commits what it leaves before it pushes again. The skill also records the comments it kept, and those pass from then on. A push of the default branch isn't checked.

## Gaps in the outward guard

The outward guard knows the usual commands and a list of tool names. It doesn't stop these:

| Allowed | What to use instead |
| --- | --- |
| A normal push, to your default branch too | Branch protection on GitHub |
| Deleting a remote branch or a repository, and a mirror push, which overwrites every branch | Branch protection, and permission rules in Claude Code |
| A merge through another program such as `curl`, with a flag between `pr` and `merge`, or through a connected tool that isn't on the guard's list | Branch protection on GitHub |
| Linear's newer tools, such as `MergePullRequest` and `PostComment`. The guard has only the older names | Claude Code's [permission rules](https://code.claude.com/docs/en/permissions) |
| Deploys, and changes to production | Permission rules, and credentials that the agent doesn't have |
| A PR description that `gh` fills in from the commits | Reading it yourself |

For these, the agent has only the rule in `AGENTS.md`.

## Turn a guard off

In the `hooks` block of `~/.claude/settings.json`, delete each command that runs the guard's script. For Codex, do the same in `~/.claude/codex/hooks.json`.

| Guard | Commands to delete |
| --- | --- |
| Outward guard | Both that run `outward_guard.py`, one for shell commands and one for connected tools |
| Comment gate | The one that runs `comment_gate.py`. It's in the same list as the outward guard for shell commands |

The rule in `AGENTS.md` still asks the agent to wait for you. Without the hook, following it is up to the agent.
