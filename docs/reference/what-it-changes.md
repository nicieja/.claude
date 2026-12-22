# What it changes on your machine

Look up what the library touches, sends, or spends, and how to undo each part. [Remove it](../guides/remove.md) has the steps to take all of it out.

## How agents behave

These start with the first new session after the install, in every repo you open.

| Change | Undo |
| --- | --- |
| Your own global rules stop applying, once you move your `CLAUDE.md` aside | [Add them back](../guides/make-it-yours.md#change-the-rules) to the library's |
| Agents edit files in a git repo without asking first, then report how to undo it | Edit "When to act and when to confirm" in `AGENTS.md` |
| Skills start on their own when the conversation matches them | Delete the skill's row from the trigger map in `AGENTS.md`, or the skill |
| Agents may post signed comments on your own PRs and issues without asking | Edit the outward-facing list in "When to act and when to confirm" |
| Agents may resolve review threads and rerun a failed CI job on your own PRs, and update the status of your Linear issues | Edit the same list |
| Some commands are [refused](guards.md) before they run | Delete the hook from `settings.json` |

Saying "I'm stepping away" gives an agent more room until your next message. It then commits, pushes its own branch, and opens draft PRs. [Run without you](../guides/run-unattended.md) has the details.

## Files outside this folder

| Path | What puts it there |
| --- | --- |
| `~/.cache/agent-*` | The skills and hooks. It has backups of files before an edit, evidence such as screenshots, decision logs, and scratch work |
| `~/Library/Application Support/vale` | You, with the command `bin/setup` prints. It's a link to `vale/` in this repo |
| `~/.codex` | `bin/setup --apply`. It adds links to the rules, the config, the hooks, and each skill |
| `~/.codex/backup-*` | `bin/setup --apply`, which moves a file here before it puts a link in its place |

> [!WARNING]
> When you already have a Vale config folder, the command that `bin/setup` prints deletes it before it makes the link. Copy your config somewhere first.

`bin/setup` without `--apply` only prints what's missing. With it, the script also makes `context/` a git repo of its own, which has no remote.

## What leaves your machine

| What | Where it goes | When |
| --- | --- | --- |
| Branches and draft PRs | Your code host | After you say yes. While you're away, or when you run `/work-triage`, an agent doesn't ask |
| Signed comments on your own PRs and issues | GitHub, or your tracker | When a skill replies there |
| The folder's name, and the event that the agent stopped for | [ntfy.sh](https://ntfy.sh), a public server | After you [turn on phone pings](../guides/finish-setup.md#get-a-ping-on-your-phone). Anyone who knows the topic can read it |
| The library files a commit touches, and passages that mention them | Claude, through your own account | After each commit in this repo, once you turn on the git hooks |
| Search terms | A web search | When a skill researches something, such as `/idea-research` or `/idea-spec` |
| A written brief for a task | Codex, or a cloud agent that your project lists | When you hand work over with `/work-delegate` |

## What costs money

| What | Cost |
| --- | --- |
| Skills that start other agents, such as `/code-build` and `/work-triage` | Model usage on your plan, more than one reply takes |
| `bin/claims`, after each commit in this repo | [10 to 30 model calls](enforcement.md#the-mechanisms) for a typical commit |

## Settings in the example

`settings.json.example` is one person's full configuration. You need only its `hooks` block. The other lines with an effect are:

| Setting | Effect |
| --- | --- |
| `skipDangerousModePermissionPrompt` | Skips the dialog that asks you to confirm before a session bypasses all permission checks |
| `permissions.defaultMode: "auto"` | Starts sessions in auto mode, where a model reviews actions in place of you |
| `autoMemoryEnabled: false` | Turns off auto memory, where Claude saves what it learned for later sessions |
| `model`, `effortLevel`, `modelSettings` | Pick a model, and how long it thinks. They change what a session costs |
| `enabledPlugins`, `extraKnownMarketplaces` | Turn on plugins, one of them the prose linter. That plugin also adds a connection to Vale's own service, which asks you to sign in before its first use |

The [Claude Code settings reference](https://code.claude.com/docs/en/settings-reference) describes each key.
