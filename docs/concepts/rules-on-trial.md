# The rules are on trial

This page explains how the library finds out which of its own rules help. Read it if your rules file only ever grows.

Every rule takes up part of an agent's attention in every session, whether it helps or not. Rules written months apart start to contradict each other. And few people delete one, because nobody can say which ones matter.

I treat a rule like any other claim. It has to show that it does something.

## First, turn rules into checks

Each statement in a rules file or a skill is one of three kinds:

| Kind | How to tell | What happens to it |
| --- | --- | --- |
| It repeats the code | An agent would learn it by reading the repo | It's deleted |
| A script could check it | Something could fail when a change breaks it | It becomes a check, and the text is deleted |
| It takes judgment | Only a person would notice that it was broken | It goes to the experiment |

You can stop after this half. [A check works even when an agent doesn't read it](corrections-become-code.md), which is more than the text did.

## Then run an experiment

Agents do one or two real tasks from the repo's past, starting from the commit before the real change. They do each task under three sets of text:

- all the rules and skills that are left
- only the text about this codebase, without the ones about how to work
- a short root file and nothing else

Each task runs three times per set. A different model then grades every result against a list of points, without knowing which set it came from. The agents never see the tests that also check their work.

The decision is made before the first run. In the experiment's file, it's one line:

```json
"prune_rule": {"order": ["C", "B", "A"], "margin": 2}
```

`C` is the shortest set and `A` is the full one. If someone changes the tasks or that line after the start, the script refuses to give a score.

A result gets up to 10 points for its grade, and a few more when it passes the hidden tests. The script keeps the shortest set unless a longer one scores at least 2 points higher.

The agent then deletes the text that only the losing sets had. It does that on a branch, so you can read the result before you merge it.

## Limits of the experiment

- **I haven't published a result yet.** The method and the script are here, and the numbers aren't.
- **The sample is small.** With a few runs per set, chance can hide a small gain, and then the script deletes text that helped. A rule for a rare case also looks useless when no task needs it. The report lists each deleted rule, so you can put one back.
- **The grade depends on the list of points.** An agent can meet the points and still write poor code.
- **It costs money.** For two tasks, that's 18 agent sessions and 18 gradings. An agent suggests it and waits for your yes, unless you asked for it.

## Between experiments, look for contradictions

A second check runs after each commit to this library, once you [turn on the git hooks](../guides/finish-setup.md#check-each-commit). When a passage describes a skill or a script, and the commit changed either one, a model reads the two side by side. It says whether they disagree, and quotes both.

In a trial with 20 planted contradictions, it caught 18 or 19 in each of three runs. On the real library, 8 of its 12 warnings were right. It only warns, because a third of the time it's wrong.

It caught one in these docs. A page said to update the skills list after a change to a skill's arguments, and the list had stopped using them.

It misses some, too. It reads only what a page says about a skill, a command, an agent, or a script. A contradiction about anything else gets past it, such as one between two docs pages.

## A rewrite accounts for every rule

Files that agents edit a line at a time turn patchy, and the cure is to rewrite them whole. A rewrite can drop a rule without anyone noticing.

I ask for that rewrite when a skill gets hard to follow. Before the agent starts, it lists everything that the old text makes an agent do. Then it goes through the new text against that list. When a rule looks out of date, it comes back to me as a question.

When I ask for a sweep of the whole library, it also counts how often each skill ran in past sessions, and asks which of the unused ones to remove.

## See also

- [Test your rules](../guides/test-your-rules.md): run the experiment on your own repo.
- [What enforces each rule](../reference/enforcement.md): the rules that became checks.
- [Corrections become code](corrections-become-code.md): how a rule gets its check.
