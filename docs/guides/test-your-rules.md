# Test your rules

At the end of this guide, you know whether your rules made a difference on one or two real tasks. You also have a branch without the text that didn't.

This works on any repo with an `AGENTS.md`, a `CLAUDE.md`, or skills of its own. [The rules are on trial](../concepts/rules-on-trial.md) explains the method and its limits. I haven't published a result from it yet.

## Before you start

- [Install the library](quickstart.md), and open Claude Code in the repo you want to test.
- Commit your work. The agent makes its changes on a new branch.
- Think of one or two finished changes that your rules should have helped with. They become the tasks.
- Expect to pay for 18 agent sessions and 18 gradings when you use two tasks. The agent states the number before it starts.

## Turn rules into checks first

This half is cheaper, and you can stop after it:

```text
Turn the rules in AGENTS.md that a script could check into checks, and delete the ones the code already states.
```

The agent sorts each rule and shows you the table. It proves each new check by breaking the rule on purpose, then deletes the text that the check replaces.

## Start the experiment

```text
Test which of the rules in AGENTS.md change what agents do. Show me the plan before you run it.
```

Keep the second sentence. Without it, the agent shows you the plan and starts.

## Read the plan

Once the runs begin, the plan is fixed, and the script refuses to score a changed one. Check these first:

- **The tasks** are work that your rules should affect. A task that any agent gets right can't tell two sets of rules apart.
- **The prompts** don't give away what the rules say. When a rule sets the name of a file, the prompt can't mention that name.
- **The list of points** rewards the behavior you want, and not only working code.
- **The margin** is how much better a longer set has to score before it's kept. The default is 2 points.

## Read the result

You get the middle score of each set of rules, and how often the hidden tests passed. Then comes the set that the plan says to keep, and the agent deletes the rest on the branch.

Read the deleted rules one by one. A rule for a rare case scores nothing when neither task needed it, and you can put it back.

In a team's repo, the agent asks before it opens a pull request from the branch, and the owners decide.

## Check that it works

A run doesn't count when it saw rules that its set leaves out. The script checks for that, and it doesn't give a score until each run is clean. The report says so.

If every run got the same score, there isn't a result. The tasks were too easy or didn't depend on the rules, so pick others.

## Next steps

- [Stop a repeated mistake](stop-a-repeated-mistake.md) turns one correction into a check.
- [Make it yours](make-it-yours.md#change-the-rules) covers the rules that came with this library.
- [What `self-ablate` does](../../skills/self-ablate/SKILL.md) has every step that the agent follows.
