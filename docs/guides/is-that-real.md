# Is that a real bug?

At the end of this guide, each scary finding on your change is either a bug you've seen happen or a comment you can close.

Review bots mark theoretical problems as high severity, and agents do it to their own work. Fix them all, and your code fills up with guards for things that never happen. So a finding has to show itself before anyone fixes it.

## Before you start

- [Install the library](quickstart.md), and open Claude Code in the repo that the finding is about.
- Make sure the tests or the app run on your machine.

## Make the bot prove it

Paste the findings, and ask which ones are real:

```text
The review bot left three high severity findings on my last commit:

1. payments.py: pay() retries after a timeout. If the first request went
   through, the customer is charged twice.
2. orders.py: total_cents() returns a negative amount when an item has a
   negative quantity. Add a guard.
3. jobs/refunds.py: refund() catches every exception, so a failed refund
   looks like a success.

Which of these are real? Test each one before you change anything.
```

The agent runs the code behind each finding and tries to make the problem happen. In a sample repo, that took about a minute. This came back, shortened:

| Finding | Verdict | What I measured |
| --- | --- | --- |
| 1. Double charge | Not real | When the first answer is lost, a 1200 order is charged 1200. |
| 2. Negative total | Not reachable | A quantity of -1 does give -1200, but only the tests build an `Item`. |
| 3. Hidden refund failure | Real | When the gateway times out, `refund()` returns `None`. |

The bot had undersold the third one. The gateway had no `refund` method, so no refund could ever work, and the `except` hid that too.

## Make your agent prove it

Agents talk themselves into edge cases while they build. Ask the same thing:

```text
You suggested a guard for negative quantities in orders.py. Is that a realistic
problem? Show me it happening, or drop it.
```

It dropped it:

```text
No, it isn't a realistic problem in this repo, so I'm dropping the guard. I
couldn't make it happen without typing the negative number in myself.
```

## Act on the verdict

| Verdict | What to do |
| --- | --- |
| Real | Fix it, and keep the check that showed it as a test |
| Not reachable | Skip the guard. If the value ever comes from outside, check it where it comes in |
| Not real | Close the comment, with the output that shows why |
| Unproven | Run the check that the report suggests, such as two charges with the same key in a card processor's sandbox |

## Count it before you argue

Some edge cases are possible and still don't matter. Ask how often it happens:

```text
How often did this happen in production in the last 90 days?
```

The agent writes a read-only query. It runs the query when it has a connection to your data, and gives it to you when it doesn't. A count of zero ends most arguments.

## Do it for every review comment

```text
Get my pull request ready to merge.
```

The agent takes every review comment on the pull request, and never changes code only to quiet a bot. Each finding gets a fix, a disproof you can check, or a question to you. Edge cases get counted first. Findings about security, billing, or data always come to you.

It asks before each push. Its replies go out without asking, and each one says that an agent wrote it.

## Check that it works

The scripts, their output, and the report are in `~/.cache/agent-evidence/<repo>/`. For a finding that's real, the output shows the bug happening. Your own files are unchanged until you ask for the fix.

## Next steps

- ["Done" needs proof](../concepts/proof.md) explains how far a proof can get, and why it has to fail first.
- [Stop a repeated mistake](stop-a-repeated-mistake.md) finds the copies of a bug that turned out to be real.
- [Set up a project](set-up-a-project.md#give-agents-a-way-to-run-the-app) gives agents a way to run your app, for findings about a screen.
