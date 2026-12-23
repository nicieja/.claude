<!-- Written by bin/docs. Edit the skill or AGENTS.md, then run bin/docs. -->

# Skills and commands

Look up what you can ask for, and what the agent runs when you do.

You don't need these names. Say what you want done, and the agent picks the skill and
tells you which one it's starting. To pick one yourself, type its name after a slash. The
linked skill lists the options it takes.

| Section | Skills |
| --- | --- |
| Improve this library | [self-ablate](#self-ablate), [self-heal](#self-heal), [self-improve](#self-improve) |
| Test and prove | [test-design](#test-design), [test-prove](#test-prove), [test-prune](#test-prune), [test-verify](#test-verify) |
| Write and clean up code | [code-build](#code-build), [code-deslop](#code-deslop), [code-refactor](#code-refactor), [code-simplify](#code-simplify), [code-sweep](#code-sweep), [code-uncomment](#code-uncomment), [code-upgrade-stack](#code-upgrade-stack), [code-worktree](#code-worktree) |
| Run longer work | [work-bootstrap](#work-bootstrap), [work-create-loop](#work-create-loop), [work-delegate](#work-delegate), [work-firefight](#work-firefight), [work-log](#work-log), [work-retrospective](#work-retrospective), [work-triage](#work-triage) |
| Plan and decide | [idea-challenge](#idea-challenge), [idea-goal](#idea-goal), [idea-moonshot](#idea-moonshot), [idea-primitive](#idea-primitive), [idea-prototype](#idea-prototype), [idea-research](#idea-research), [idea-slice](#idea-slice), [idea-spec](#idea-spec) |
| Open and review PRs | [pr-babysit](#pr-babysit), [pr-guide](#pr-guide), [pr-open](#pr-open), [pr-review](#pr-review) |
| Debug production | [production-incident](#production-incident), [production-query](#production-query) |
| Position and launch | [market-launch](#market-launch), [market-pitch](#market-pitch), [market-rehearse](#market-rehearse) |
| Write docs | [docs-write](#docs-write) |
| Commands | [ack](#ack), [conversation](#conversation), [explain](#explain), [prompt](#prompt), [setup](#setup), [trace-requirement](#trace-requirement) |

## Improve this library

### self-ablate

Audit a repo's agent-facing text (AGENTS.md, CLAUDE.md, skills, cursor rules, spec docs) and replace what it can with code.

Suggested when the conversation involves agent-facing text (AGENTS.md, skills, rules, spec docs) to convert into checks, or to measure by ablation for whether it changes what agents do.

Waits for your yes before it starts, unless you asked for that work yourself.

[Read the instructions](../../skills/self-ablate/SKILL.md)

### self-heal

Sweep the prompt library (every skill, command, and agent, self-heal included) for accretion debt.

Runs when the conversation involves skill/command/agent prompts gone patchy from piecemeal edits; consolidating the library, or a project's context layer.

Waits for your yes in one case: over the whole library.

[Read the instructions](../../skills/self-heal/SKILL.md)

### self-improve

Turn the current session, or the corrections that recur across past sessions, into durable harness improvements.

Runs when the conversation involves self-improvement, "what did we learn this session, update the skills".

[Read the instructions](../../skills/self-improve/SKILL.md)

## Test and prove

### test-design

Decide what to test and why, then write tests that protect the behaviors users depend on.

Runs when the conversation involves test strategy, what to test, missing coverage, flaky tests.

[Read the instructions](../../skills/test-design/SKILL.md)

### test-prove

Prove that a diff works by running it, not by reading it.

Runs when the conversation involves proving a change works by running it: reproducing a bug, checking what changed on the running app, "what could this break?".

[Read the instructions](../../skills/test-prove/SKILL.md)

### test-prune

Cut the tests a slice added that don't protect a behavior.

Runs when the conversation involves tests an agent added on a branch or diff that look like more than the behavior needs (duplicates, framework checks, tests of internals).

[Read the instructions](../../skills/test-prune/SKILL.md)

### test-verify

Give a project a scripted way to prove its behavior.

Runs when the conversation involves a project with no scripted way to run the app and prove a feature works, or a feature map that is missing or has drifted.

[Read the instructions](../../skills/test-verify/SKILL.md)

## Write and clean up code

### code-build

Build a slice of code from a plan, a spec, or a request, in the style of the codebase that receives it.

Runs when the conversation involves building a feature or a slice of code from a plan, a spec, or a request.

[Read the instructions](../../skills/code-build/SKILL.md)

### code-deslop

Strip AI-slop from prose, restoring information density and honesty, without changing meaning.

Runs when the conversation involves prose that reads AI-generated (verbose, jargon-stuffed, hedged, em-dash-ridden).

[Read the instructions](../../skills/code-deslop/SKILL.md)

### code-refactor

Restructure code while its behavior stays the same.

Runs when the conversation involves code to restructure while a check pins its behavior, from one concept or rule to put right up to code that grew by iteration or a port to a new layer. Also "what should I refactor?", or the structure to build first so that a coming change is small.

Waits for your yes in one case: when it needs a plan file.

[Read the instructions](../../skills/code-refactor/SKILL.md)

### code-simplify

Cut what a change doesn't need.

Runs when the conversation involves code that guards states that can't happen, or adds parameters, fields, flags, or fallbacks no caller needs: needless rescues, retries, armor I didn't ask for.

[Read the instructions](../../skills/code-simplify/SKILL.md)

### code-sweep

Treat a mistake found in one PR or file as a class.

Runs when the conversation involves a mistake found in one PR or file that agents could have copied elsewhere, to find and fix in every open PR and on the default branch.

[Read the instructions](../../skills/code-sweep/SKILL.md)

### code-uncomment

Delete the comments and lint suppressions that code doesn't need, and flag the code they were covering for.

Runs when the conversation involves code or a diff stuffed with comments, or lint suppressions such as `rubocop:disable` and `@ts-ignore`.

[Read the instructions](../../skills/code-uncomment/SKILL.md)

### code-upgrade-stack

Move an app to a newer Ruby or Rails, one minor version per run.

Runs when the conversation involves an app to move to a newer Ruby or Rails, or an upgrade that stopped halfway, such as `load_defaults` behind the installed Rails.

[Read the instructions](../../skills/code-upgrade-stack/SKILL.md)

### code-worktree

Give a task that writes code its own git checkout, and keep it until the task is done.

Runs when the conversation involves a task that needs its own checkout, or a worktree to release or audit once the task is done.

[Read the instructions](../../skills/code-worktree/SKILL.md)

## Run longer work

### work-bootstrap

Set a project up so agents can work in it with little hand-holding.

Suggested when the conversation involves a repo with no `context/<project>/` yet, or setting a project up so agents can work in it with little hand-holding.

Waits for your yes before it starts, unless you asked for that work yourself.

[Read the instructions](../../skills/work-bootstrap/SKILL.md)

### work-create-loop

Create a restartable loop routine for a campaign of many items that runs over days, one wake at a time.

Suggested when the conversation involves a campaign of many items to drive to done over days, or a new restartable loop routine.

Waits for your yes before it starts, unless you asked for that work yourself.

[Read the instructions](../../skills/work-create-loop/SKILL.md)

### work-delegate

Hand a task to another executor, and pick up what comes back.

Runs when the conversation involves work to hand to a cloud agent, `codex exec`, or a background subagent, or a check on work handed off earlier.

[Read the instructions](../../skills/work-delegate/SKILL.md)

### work-firefight

Pair with the human on a weekly firefighting rotation.

Suggested when the conversation involves a firefighting rotation session, with urgent fires, the support backlog, the dead job queue, and Sentry triage.

Waits for your yes before it starts, unless you asked for that work yourself.

[Read the instructions](../../skills/work-firefight/SKILL.md)

### work-log

Keep a decision log for a long or unattended run, so the user can audit it afterwards instead of rereading the whole transcript.

Runs when the conversation involves a long or unattended run I'll review later, or "catch me up on what you did".

[Read the instructions](../../skills/work-log/SKILL.md)

### work-retrospective

Run a retrospective on a PR, commit, Linear issue, or freeform piece of work.

Runs when the conversation involves looking back on a completed PR/commit/issue, lessons learned, waste, debt.

[Read the instructions](../../skills/work-retrospective/SKILL.md)

### work-triage

Fetch Linear issues with no PR attached, orchestrate parallel subagents through staged pipelines (understand → design → build → verify → review), auto-advance T0 to T2 issues and collect user feedback between stages on T3 (or run unattended with tiers and recorded resolutions), and push draft PRs when complete.

Suggested when the conversation involves tracker issues already shaped and ready to build, which need dispatching and no more planning.

Waits for your yes before it starts, unless you asked for that work yourself.

[Read the instructions](../../skills/work-triage/SKILL.md)

## Plan and decide

### idea-challenge

Apply rigorous, anti-sycophantic pushback to engineering claims, proposals, RFCs, refactor pitches, and design decisions.

Suggested when the conversation involves an engineering claim, refactor pitch, library/tech choice, or design decision that needs grilling, or a strategic bet or roadmap call that needs executive grilling.

Waits for your yes before it starts, unless you asked for that work yourself.

[Read the instructions](../../skills/idea-challenge/SKILL.md)

### idea-goal

Turn a vague goal into a measurable one, and a product question (build, rank, launch, or kill) into one recommendation backed by evidence.

Runs when the conversation involves a vague goal, or a build / rank / launch / kill call that needs a measurable target and one recommendation.

[Read the instructions](../../skills/idea-goal/SKILL.md)

### idea-moonshot

Generate the 10x version of a plan, spec, PR, ticket, UX flow, or architecture proposal.

Runs when the conversation involves "What would the platonic ideal of this look like?", ambition gap, stretching a plan.

[Read the instructions](../../skills/idea-moonshot/SKILL.md)

### idea-primitive

Review a design, plan, RFC, or diff for the concept underneath the feature.

Runs when the conversation involves designing or reviewing a new module, resource, or abstraction, naming a concept, a technology choice, coupling concerns.

[Read the instructions](../../skills/idea-primitive/SKILL.md)

### idea-prototype

Settle one design or behavior question by building something throwaway and watching it run.

Runs when the conversation involves a design or behavior question that running something would answer, such as which layout or whether it's fast enough.

[Read the instructions](../../skills/idea-prototype/SKILL.md)

### idea-research

Research a question exhaustively on the web, and treat each claim found as false until it can be derived or tested.

Runs when the conversation involves a question to research on the web whose answer must be reasoned out instead of copied out of the sources, such as "research X" or "dig into whether Y".

[Read the instructions](../../skills/idea-research/SKILL.md)

### idea-slice

Slice an epic, a feature, or a plan into stories that each deliver value on their own.

Runs when the conversation involves an epic, feature, or plan to break into stories or milestones that each deliver value.

[Read the instructions](../../skills/idea-slice/SKILL.md)

### idea-spec

Take a half-formed task idea, research the codebase and the open web, settle its open questions by prototype, data check, or a question to the user, and produce a refined plan in the project's plans/ directory, where each slice states its proof.

Suggested when the conversation involves a half-formed task idea, "how should we approach X", refining scope before coding.

Waits for your yes before it starts, unless you asked for that work yourself.

[Read the instructions](../../skills/idea-spec/SKILL.md)

## Open and review PRs

### pr-babysit

Take my own open PR, or my branch with no PR, to ready-to-merge.

Runs when the conversation involves my own open PR whose CI, bot reviews, or review threads need work to reach ready-to-merge, or my branch that lacks a PR or CI and needs rounds of local review.

[Read the instructions](../../skills/pr-babysit/SKILL.md)

### pr-guide

Print a review guide for a PR or a branch in the console, the way Linear's Guide tab lays one out.

Runs when the conversation involves a PR to digest before reviewing it, or many PRs to get through, as a guide of explained sections with the core of the change first.

[Read the instructions](../../skills/pr-guide/SKILL.md)

### pr-open

Publish the current branch as a pull request.

Runs when the conversation involves a finished branch to publish as a PR.

[Read the instructions](../../skills/pr-open/SKILL.md)

### pr-review

Review a diff, a branch, or a PR for problems that compilers and tests miss, such as a design that doesn't belong, a security hole, or a decision that is expensive to undo.

Runs when the conversation involves reviewing a meaty code change before merge, mine or a teammate's, a second opinion on a diff (correctness, security, performance).

[Read the instructions](../../skills/pr-review/SKILL.md)

## Debug production

### production-incident

Investigate production issues by exploring the codebase and generating read-only diagnostic queries, executed directly through a confirmed query MCP (Metabase, a Postgres connector) when the session has one, or as console scripts the user runs by hand (Rails console by default, unless the project's stack.md names another).

Runs when the conversation involves a production issue that needs diagnosing: errors, a stuck job, data that looks wrong.

[Read the instructions](../../skills/production-incident/SKILL.md)

### production-query

Generate one read-only diagnostic script (Rails console, SQL, EXPLAIN) to verify or refute a specific claim about runtime state.

Runs when the conversation involves one claim about live runtime state to verify, such as a count, a flag, or whether a row exists.

[Read the instructions](../../skills/production-query/SKILL.md)

## Position and launch

### market-launch

Choose the channel and plan the launch.

Runs when the conversation involves channel choice, traction, a launch plan.

[Read the instructions](../../skills/market-launch/SKILL.md)

### market-pitch

Make a product understood and bought through positioning, category, story, proof, and copy.

Runs when the conversation involves positioning, category naming, a pitch, a landing page, launch copy.

[Read the instructions](../../skills/market-pitch/SKILL.md)

### market-rehearse

Rehearse a pitch, a frame, or a draft on simulated buyers before it meets a real one.

Suggested when the conversation involves testing a pitch, a frame, or a draft on a simulated buyer before it meets a real one.

Waits for your yes before it starts, unless you asked for that work yourself.

[Read the instructions](../../skills/market-rehearse/SKILL.md)

## Write docs

### docs-write

Plan and write docs, from one page or a README to a repo's whole set.

Runs when the conversation involves docs to plan or write, from one page to a repo's whole set. Also existing docs that are too long or mix several jobs.

Waits for your yes in one case: over a whole folder.

[Read the instructions](../../skills/docs-write/SKILL.md)

## Commands

### ack

Acknowledge external file changes.

The agent might not pick this one by itself. To run it, type `/ack`.

[Read the instructions](../../commands/ack.md)

### conversation

Turn conversation mode on or off, for short back-and-forth replies.

The agent might not pick this one by itself. To run it, type `/conversation`.

[Read the instructions](../../commands/conversation.md)

### explain

Explain something plainly, from restating the last reply to walking through code, a PR, a plan, or a commit.

Runs when the conversation involves "Say that plainer", or walking me through a PR, a plan, or how some code works.

[Read the instructions](../../commands/explain.md)

### prompt

Write a prompt for another model to execute a plan from this session.

The agent might not pick this one by itself. To run it, type `/prompt`.

[Read the instructions](../../commands/prompt.md)

### setup

Arm this session's scheduled routines, and print the start command for each loop.

The agent might not pick this one by itself. To run it, type `/setup`.

[Read the instructions](../../commands/setup.md)

### trace-requirement

Trace each requirement in a plan, spec, brief, PR, or existing code to the person who made it, then question it.

Runs when the conversation involves a plan, spec, brief, PR, or existing code whose requirements need an owner, or "where did this requirement come from?".

[Read the instructions](../../commands/trace-requirement.md)
