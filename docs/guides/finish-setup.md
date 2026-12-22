# Finish the setup

At the end of this guide, `bin/setup` has nothing left to report. Every part is optional, and you can stop after the ones you want.

Start from a working [install](quickstart.md).

## See what's missing

```bash
~/.claude/bin/setup
```

The script only reads. It prints `ok` or `miss` for each part, and the command that fixes a miss:

```text
Vale
  ok    binary
  miss  marketplace
        claude plugin marketplace add vale-cli/agent-tools
```

Run the commands it prints for the parts you want. Each machine needs this once, because these settings aren't in git. The next sections say what each part does, and what to know before you run them.

## Lint your prose

[Vale](https://vale.sh) checks each Markdown or text file that Claude writes, right after it writes it. Claude gets the errors back in the same turn. The rules flag wording that reads as machine-written, such as stock phrases and chatbot sign-offs.

Run the commands under `Vale` in the report.

> [!WARNING]
> If you already use Vale, look at the `config symlink` command first. It deletes your existing config folder, and then links this repo's `vale/` in its place. Copy your config somewhere else before you run it.

The linter starts with your next session.

> [!NOTE]
> The linter works in every repo you open. Where a repo has no Vale config of its own, these rules apply to its Markdown too, and Claude rewrites the lines they flag. Where a repo has one, both can apply. The plugin also adds a connection to Vale's online service, which you don't need to sign in to.

## Check each commit

You need this only if you change the library. [Install Vale](#lint-your-prose) first, because every commit fails without it. Then run the command under `git hooks` in the report. From then on, a commit in `~/.claude` runs these:

- `bin/check` and Vale before the commit. A failure stops it, and the message says the fix.
- Vale and a check for private words on the commit message.
- `bin/claims` after the commit. It asks a model whether the files you changed still agree with the rest, which takes [10 to 30 calls for a typical commit](../reference/enforcement.md#the-mechanisms).

`bin/check` also reads skills of your own that you keep in `~/.claude/skills`. Each one needs a `version` in its front matter and a row in the trigger map. [Make it yours](make-it-yours.md#add-a-skill) has the steps. To keep a skill private, add its folder to `~/.claude/.git/info/exclude`, and the check skips it.

To skip the checks that run before a commit, use `git commit --no-verify`.

## Get a ping on your phone

An agent can send a push to your phone when it stops for you. Claude Code sends one when it waits for a permission, or has been idle at its prompt for about a minute.

1. Create a topic. Its name works like a password, because anyone who knows it can read your pings:

   ```bash
   echo cc-$(openssl rand -hex 8) > ~/.claude/ntfy-topic
   ```

2. Install the [ntfy](https://ntfy.sh) app, and subscribe to the topic in that file.
3. Turn on the hook, which the quickstart left out:

   ```bash
   cd ~/.claude
   merged=$(jq -s '.[0].hooks.Notification += .[1].hooks.Notification | .[0]' settings.json settings.json.example) &&
     printf '%s\n' "$merged" > settings.json
   ```

   It adds the hook beside any of your own. Use it instead of the advice that `bin/setup` prints for phone pings, which is to copy the whole `hooks` block.

A ping has the folder's name and the event, and never what you or the agent wrote. Git ignores the topic file, and `bin/check` fails a commit that contains the topic. Use the same topic on each of your machines.

## Keep a history of your project notes

What the library learns about each of your projects goes in `~/.claude/context/`, which git ignores here. The next command makes that folder a git repo of its own, on your machine only. Then you can see and undo what an agent wrote there:

```bash
~/.claude/bin/setup --apply
```

> [!WARNING]
> The same command sets up [Codex](use-with-codex.md), whether or not you use it. Your own files in `~/.codex` move to a backup folder there, and the library's take their place.

## Check that it works

Run `~/.claude/bin/setup` again. When everything is in place, it ends with this:

```text
Nothing to do.
```

To test the linter's rules, run it on one of the library's own pages. For the ping, leave a session idle for a minute.

```bash
vale ~/.claude/docs/guides/quickstart.md
```

## Next steps

- [Set up a project](set-up-a-project.md) fills in the notes for one of your repos.
- [Use it with Codex and Cursor](use-with-codex.md) explains the links that `--apply` made.
- [What it changes](../reference/what-it-changes.md) lists what each part touches.
