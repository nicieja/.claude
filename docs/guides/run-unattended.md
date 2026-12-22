# Run without you

At the end of this guide, you can leave an agent working and check afterwards what it did and why.

[Set up the project](set-up-a-project.md) first. An agent that can't run your app, or doesn't know which paths are risky, isn't ready to work alone.

## Step away from a task

Tell the agent you're leaving, and give it a finish condition that passes or fails:

```text
I'm stepping away. Keep going until the import tests pass and a draft PR is open.
```

This holds until your next message. Without a condition from you, the agent states the one it will use. "Work for two hours" isn't one.

While you're away, the agent commits, pushes its own branch, and opens draft PRs. It may comment on your own PRs and issues, with a signature. Where it needs a decision from you, it picks an option that's easy to reverse, and logs it.

These still wait for you:

| Waits for you | What stops the agent |
| --- | --- |
| Merges, force pushes, and approving or requesting changes on a PR | The rules, and a [hook](../reference/guards.md) that refuses the usual commands |
| Deploys, customer messages, and changes to production | The rules in `AGENTS.md`, and your permission settings |
| Slack messages, and comments on a teammate's PR | The rules, and your permission settings |

Your project's notes tell an agent to stop at the riskiest paths, but only some skills read them. Say in your message what the agent has to leave alone, such as billing or permissions. On GitHub, turn on branch protection.

The run needs your machine awake. If Claude Code asks for a permission while you're away, the run waits until you answer, so allow what it needs in your [permission rules](https://code.claude.com/docs/en/permissions) first. [Phone pings](finish-setup.md#get-a-ping-on-your-phone) tell you when that happens.

## Read what it decided

The agent keeps a decision log in `~/.cache/agent-logs/<repo>/`, one line per decision with its reason and evidence. A second agent reads the log, the diff, and the report at the end, and flags what deserves your attention. The flags are in the Attention section at the end of the reply. Start there.

To get the same summary later, ask in the same repo:

```text
Catch me up on what you did while I was away.
```

## Optional: run a prompt on a timer

Save the prompt as a file in `~/.claude/context/<project>/routines/`, with its schedule on the first line:

```text
<!-- schedule: 0 9 * * 1-5 -->
```

Then ask for the timers:

```text
Start this project's timers.
```

A timer fires only while the session is open and idle, and it expires within 7 days. Ask again when you open a new session.

## Optional: run a loop over many items

A loop suits a campaign that takes days, such as 20 pull requests to bring to ready-to-merge.

1. Ask for it, such as "Create a loop that gets my 20 open pull requests ready to merge." Before the agent writes anything, you settle what one item is and when it counts as done. You also decide what the loop may do without you. You start the loop yourself, in the last step.
2. Read the outward actions in its report. They're the loop's permissions, word for word.
3. Try it in the mode that only reads, as in [Check that it works](#check-that-it-works).
4. Start it with the command in the report, which looks like this:

   ```text
   /loop follow ~/.claude/context/<project>/routines/<name>.md
   ```

The loop runs in that session, so keep it open and your machine awake.

After a crash, run the same command in a new session. The loop reads where each item is from your code host and trackers, and goes on from there. If it says that another session holds the loop, it stops. Run the command again once the old lock has expired, which takes three wake intervals, about an hour or more.

The loop writes down each post before it sends it, and never sends the same one twice. A post that was written down just before a crash may never go out.

A question for you pauses only the items that depend on it. When nothing but questions is left, the loop stops and says what it waits on. With phone pings on, you get one. [Routines](../../context.example/routines/README.md) has the format.

## Check that it works

Before you trust a loop, start it in the mode that only reads. Paste the command from the report, and add `reconcile only`:

```text
/loop follow ~/.claude/context/<project>/routines/<name>.md reconcile only
```

It prints a table with the state of each item, and changes none of them. Compare two rows with the real items.

## Next steps

- [Refused commands](../reference/guards.md) lists what a hook stops even while you're away.
- [Then you can leave](../concepts/leaving.md) explains the limits, and who checks the log.
