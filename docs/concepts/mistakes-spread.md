# Mistakes spread as fast as the work

This page explains why one bad line in a repo turns into many, and how the library stops that. Read it if agents write a lot of your code.

I once let my agents work on top of an experiment. By the time I noticed that the design was more than I needed, they had built a lot on it. Taking it out again was a project of its own.

Nobody told them to do that. They read the code, and the code said that this is how things are done.

## Code is the strongest instruction

An agent reads the nearest example and follows it. The example is right there, and it runs, so it has more effect than any rule I write.

So a workaround becomes the pattern for the next agent, and so does a guard against something that can't happen, or a comment that excuses a hack. Deleting one of these does more than writing a rule against it.

## Follow a mistake to its source

When an agent finds a mistake, it assumes there are copies. This is a real run in a small sample repo, after I pointed at one file that hid its errors:

1. **It described the mistake**, which was to catch every error and return nothing.
2. **It traced the source.** The receipts job came first. The stock and refund jobs were copies of it, added in a commit called "Add stock and refund jobs, like receipts".
3. **It sorted the look-alikes.** The settings file also catches an error, and that one is right, because most machines don't have local settings.
4. **It fixed the three jobs**, and added a test that fails when the pattern comes back.

Taking out the hidden error showed that refunds had never worked. The code called a function that didn't exist, and nobody could see it.

## The copies that aren't merged yet

A repo with several agents at work has more copies than its main branch shows. The others are in open pull requests, where the next merge brings the mistake back.

So the search covers my open pull requests, and those of agents that work for me. My own branch gets a commit, and an agent's pull request gets a message to that agent. A teammate's pull request is only reported.

## Cut the extras

Agents add more than you ask for, and each addition is one more thing to copy. An agent looks for these in its own work before it hands it over. It misses some, so you can [ask for a pass that does nothing else](../guides/from-idea-to-pr.md#cut-what-it-doesnt-need):

| What agents add | What happens to it |
| --- | --- |
| A guard for something that no caller can cause | It's deleted, or changed to raise an error |
| A setting or parameter that nothing uses | It's deleted |
| A comment, unless it's on a short list, such as a license or a limit that an outside API sets | It's deleted. An explanation of your own code goes too, and the code gets a clearer name |
| A test that checks the framework, or repeats another test | It's deleted |

A hook backs this up for comments. When a branch adds one that hasn't been reviewed, the hook refuses the push. It misses comments at the end of a line, some file types, and pushes from the default branch.

A silent guard is worse than no guard. It turns a crash with a clear message into a wrong number that nobody notices.

## Names go stale too

Some mistakes spread without any bad line. A concept gets reused a little at a time, until its name stops being true. Each change looks like sensible reuse, so a review of one diff doesn't catch it.

Take a `Customer` that starts to hold leads who never bought anything. Every report that counts customers is now wrong.

You can ask about that directly, as in "Does Order still mean what its name says after this change?" The answer compares what the concept was made for with how it's used now, and gives the evidence when the name doesn't fit anymore.

## See also

- [Stop a repeated mistake](../guides/stop-a-repeated-mistake.md): find the copies, and keep new ones out.
- [Corrections become code](corrections-become-code.md): how the guard gets picked.
- [From an idea to a pull request](../guides/from-idea-to-pr.md): where the cutting happens in your own work.
- [Skills and commands](../reference/skills.md#write-and-clean-up-code): the skills that do this.
