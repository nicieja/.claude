# Then you can leave

This page explains what an agent may do while you're away, and how you check it afterwards. Read it before you leave one running overnight.

Everything else in this library exists for this. If agents prove their work, and their mistakes don't come back, you don't have to read every turn. What's left is to know when a run ends and what it may touch, and to see what it decided for you.

## Undo sets the limit

The rules sort each action by how hard it is to take back:

| Action | What the agent does |
| --- | --- |
| A change on your machine that one command undoes | Makes it, then reports |
| A local change that is hard to undo, such as a history rewrite | Asks first |
| Something other people see, such as a push or a comment | Follows a short list of what's allowed |
| A merge, a deploy, a force push, or a change in production | Waits for you, always |

When the work changed your files, the report ends with the command that undoes it. Comments on your own pull requests go out without asking, and people may read one before you delete it.

A hook refuses the usual commands for a merge, a force push, or an approval. It has [gaps](../reference/guards.md#gaps-in-the-outward-guard). Deploys, production changes, and ordinary pushes have only the written rule. Protect your main branch on your code host too.

## A finish condition that can fail

When you say that you're stepping away, the agent gets more room. It may commit, push its own branch, and open draft pull requests without asking.

In return, it needs a check that passes or fails, such as "the import tests pass, and a draft pull request is open". An amount of time isn't one, because an agent can always fill two hours. Without a condition from you, it writes one down before it starts.

The rules don't let it relax the condition later. When it gets stuck, it tries another approach. At a real dead end, it stops and says why.

Leave risky code out of a run that you can't watch. Payments and permissions are work for when you're both there. [Only some skills check for that](../guides/run-unattended.md#step-away-from-a-task), so put it in your message.

## Your decisions get a default

Some calls are yours, such as what happens when a payment fails. While you're around, the agent finishes the rest first, and then asks all of its questions together.

Once you've stepped away, it picks an option that can be reversed. That holds until your next message. It writes down what it picked and why, so you can change it later.

## A log that someone else checks

The agent writes one row for each decision, with the reason and a pointer to the evidence. This is a row from a run in a small sample repo, where I asked for tests and left. The pointer is cut here:

```text
phase     scope
decision  Leave three behaviors next to this code unchanged and untested:
          refund does nothing, a canceled order can be paid, a changed total
          is not charged again
why       Fixing them changes behavior nobody asked to change, and a test
          would lock in what may be a bug
result    open, for the user
```

At the end, a second agent reads the log, the diff, and the report, because the first one would be grading its own work. It flags what deserves your attention, and the first agent adds the flags to its report, with what it did about each.

In the same run, all the tests passed when the second agent found three weak ones. This is part of that report, shortened:

```text
Attention

reviewed by: reviewer agent (first commit only; I checked its fixes in
139d416 myself)
- a3bba34: three tests were too weak to catch some bugs. Fixed in 139d416.
- First scope row: it had no saved output, and it missed the stock and
  receipt jobs. The second scope row corrects it.
```

The "I" is the first agent. Its first line says what had a second reader, and here, the fixes didn't. Each flag starts with the commit or the row that it's about. Read those first, and open the rest of the log when one of them worries you.

## Work that takes days

Some work has more items than one session can hold, such as 20 pull requests to get ready. A loop works through them one wake at a time.

- **It keeps little of its own.** On each wake, it reads the state of every item from the code host and your tracker. A ledger has only what those don't record, such as your answers. After a crash, you start the loop again with the same command, once the old lock has expired.
- **It doesn't post twice.** The loop records each post in the ledger before it sends it, and never sends a recorded one again. A post that was recorded just before a crash may never go out.
- **Only one session runs it.** The loop takes a lock, and a second session that tries to start it stops while the lock is fresh.
- **Its rules come from counts.** Before the loop is written, an agent looks at the last 10 to 20 finished items and counts what held them up. A rule without a count is marked as a guess.
- **A question doesn't stop the rest.** It pauses only the items that depend on the answer. When only questions are left, the loop stops.

## See also

- [Run without you](../guides/run-unattended.md): what to say when you leave, and how to start a loop.
- [What it changes](../reference/what-it-changes.md): everything an agent may do without asking.
- ["Done" needs proof](proof.md): why you can believe the report.
- [Finish the setup](../guides/finish-setup.md#get-a-ping-on-your-phone): get a ping when an agent needs you.
