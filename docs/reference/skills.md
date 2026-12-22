<!-- Written by bin/docs. Edit the skill or AGENTS.md, then run bin/docs. -->

# Skills and commands

Look up what a skill does, when it runs, and what to type.

Most skills run on their own when the conversation matches them. You can also type any of
them. Each entry lists the forms you can type. Many skills take options too, such as
`--review` to stop and ask first, and the linked skill lists them.

In this text, "I" and "me" are the person running the agent, so that's you.

| Section | Skills |
| --- | --- |
| Plan and decide | [idea-challenge](#idea-challenge), [idea-goal](#idea-goal), [idea-moonshot](#idea-moonshot), [idea-primitive](#idea-primitive), [idea-prototype](#idea-prototype), [idea-research](#idea-research), [idea-slice](#idea-slice), [idea-spec](#idea-spec) |
| Write and clean up code | [code-build](#code-build), [code-deslop](#code-deslop), [code-refactor](#code-refactor), [code-simplify](#code-simplify), [code-sweep](#code-sweep), [code-uncomment](#code-uncomment), [code-upgrade-stack](#code-upgrade-stack), [code-worktree](#code-worktree) |
| Test and prove | [test-design](#test-design), [test-prove](#test-prove), [test-prune](#test-prune), [test-verify](#test-verify) |
| Open and review PRs | [pr-babysit](#pr-babysit), [pr-guide](#pr-guide), [pr-open](#pr-open), [pr-review](#pr-review) |
| Debug production | [production-incident](#production-incident), [production-query](#production-query) |
| Write docs | [docs-write](#docs-write) |
| Run longer work | [work-bootstrap](#work-bootstrap), [work-create-loop](#work-create-loop), [work-delegate](#work-delegate), [work-firefight](#work-firefight), [work-log](#work-log), [work-retrospective](#work-retrospective), [work-triage](#work-triage) |
| Position and launch | [market-launch](#market-launch), [market-pitch](#market-pitch), [market-rehearse](#market-rehearse) |
| Improve this library | [self-ablate](#self-ablate), [self-heal](#self-heal), [self-improve](#self-improve) |
| Commands | [ack](#ack), [conversation](#conversation), [explain](#explain), [prompt](#prompt), [setup](#setup), [trace-requirement](#trace-requirement) |

## Plan and decide

### idea-challenge

Apply rigorous, anti-sycophantic pushback to engineering claims, proposals, RFCs, refactor pitches, and design decisions.

Suggested when the conversation involves an engineering claim, refactor pitch, library/tech choice, or design decision that needs grilling, or a strategic bet or roadmap call that needs executive grilling.

Waits for your yes before it starts.

- `/idea-challenge`: challenge whatever the user has been working on or just claimed in the conversation
- `/idea-challenge <claim>`: challenge the specific claim or proposal in the argument

[Read the skill](../../skills/idea-challenge/SKILL.md)

### idea-goal

Turn a vague goal into a measurable one, and a product question (build, rank, launch, or kill) into one recommendation backed by evidence.

Runs when the conversation involves a vague goal, or a build / rank / launch / kill call that needs a measurable target and one recommendation.

- `/idea-goal <goal | proposal | question>`: shape that goal or decision.
- `/idea-goal` (bare): use the proposal under discussion.

[Read the skill](../../skills/idea-goal/SKILL.md)

### idea-moonshot

Generate the 10x version of a plan, spec, PR, ticket, UX flow, or architecture proposal.

Runs when the conversation involves "What would the platonic ideal of this look like?", ambition gap, stretching a plan.

- `/idea-moonshot <path>`: a file path (a `/idea-spec` plan, spec, design doc, PR description saved locally)
- `/idea-moonshot <ticket-id>`: a Linear ticket ID matching `[A-Z]+-\d+` (e.g., `ENG-1234`)
- `/idea-moonshot <url>`: a Linear URL or GitHub PR URL
- `/idea-moonshot <text>`: freeform description of what to stretch, in quotes or unquoted
- `/idea-moonshot` with no args: ask once, "What should I stretch?"

[Read the skill](../../skills/idea-moonshot/SKILL.md)

### idea-primitive

Review a design, plan, RFC, or diff for the concept underneath the feature.

Runs when the conversation involves designing or reviewing a new module, resource, or abstraction, naming a concept, a technology choice, coupling concerns.

- `/idea-primitive`: review the design or proposal under discussion in the conversation.
- `/idea-primitive <path | PR | branch>`: review the plan file or design doc at the path, or the diff of the PR or branch.
- `/idea-primitive <text>`: review the proposal in the argument.
- `/idea-primitive design <concept | request>`: design the concept, or rename a settled one across layers (see **Design**).

[Read the skill](../../skills/idea-primitive/SKILL.md)

### idea-prototype

Settle one design or behavior question by building something throwaway and watching it run.

Runs when the conversation involves a design or behavior question that running something would answer, such as which layout or whether it's fast enough.

- `/idea-prototype <question>`: the question to settle, such as "which of these two layouts for the settings page" or "is the batch export fast enough on 60k rows".
- `/idea-prototype` (bare): the open question under discussion.

[Read the skill](../../skills/idea-prototype/SKILL.md)

### idea-research

Research a question exhaustively on the web, and treat each claim found as false until it can be derived or tested.

Runs when the conversation involves a question to research on the web whose answer must be reasoned out instead of copied out of the sources, such as "research X" or "dig into whether Y".

- `/idea-research <question>`: the question or problem, in words.
- `/idea-research <path>`: a file that states the problem, such as a plan or a doc.
- `/idea-research` with no arguments: ask once, "What should I research?", and wait.

[Read the skill](../../skills/idea-research/SKILL.md)

### idea-slice

Slice an epic, a feature, or a plan into stories that each deliver value on their own.

Runs when the conversation involves an epic, feature, or plan to break into stories or milestones that each deliver value.

- `/idea-slice <epic | plan path | ticket | URL>`: slice that work.
- `/idea-slice` (bare): slice the work under discussion.

[Read the skill](../../skills/idea-slice/SKILL.md)

### idea-spec

Take a half-formed task idea, research the codebase and the open web, settle its open questions by prototype, data check, or a question to the user, and produce a refined plan in the project's plans/ directory, where each slice states its proof.

Suggested when the conversation involves a half-formed task idea, "how should we approach X", refining scope before coding.

Waits for your yes before it starts.

- `/idea-spec <seed>`: shape the proposal in the seed (a sentence, a paragraph or a Slack pitch with URLs)
- `/idea-spec`: with no args, ask once: "What's the idea you want to shape?"

[Read the skill](../../skills/idea-spec/SKILL.md)

## Write and clean up code

### code-build

Build a slice of code from a plan, a spec, or a request, in the style of the codebase that receives it.

Runs when the conversation involves building a feature or a slice of code from a plan, a spec, or a request.

- `/code-build <plan path>`: build the plan in that file.
- `/code-build <request>`: build what the request describes.
- `/code-build` (bare): build the plan or request under discussion.

[Read the skill](../../skills/code-build/SKILL.md)

### code-deslop

Strip AI-slop from prose, restoring information density and honesty, without changing meaning.

Runs when the conversation involves prose that reads AI-generated (verbose, jargon-stuffed, hedged, em-dash-ridden).

- `/code-deslop <text>`: deslop the pasted text (prose).
- `/code-deslop <file path>`: read a prose file and deslop it.
- `/code-deslop <PR number | url | branch>`: fetch the PR with `gh`, then deslop its description.
- `/code-deslop` (bare): deslop the text or file under discussion.

[Read the skill](../../skills/code-deslop/SKILL.md)

### code-refactor

Restructure code while its behavior stays the same.

Runs when the conversation involves code to restructure while a check pins its behavior, from one concept or rule to put right up to code that grew by iteration or a port to a new layer. Also "what should I refactor?", or the structure to build first so that a coming change is small.

Waits for your yes in one case: when it needs a plan file.

- `/code-refactor <scope>`: refactor the scope.
- `/code-refactor <plan path>`: continue the plan at its first open slice.
- `/code-refactor for <the next change>`: build the structure that makes that change small, and leave the change itself out.
- `/code-refactor` (bare): continue the refactor plan that has open slices in the plans directory, or find targets when there's none.

[Read the skill](../../skills/code-refactor/SKILL.md)

### code-simplify

Cut what a change doesn't need.

Runs when the conversation involves code that guards states that can't happen, or adds parameters, fields, flags, or fallbacks no caller needs: needless rescues, retries, armor I didn't ask for.

- `/code-simplify` (bare): the uncommitted diff, `git diff HEAD`, or the branch's diff when the tree is clean.
- `/code-simplify <file path>`: read the file and audit its guards.
- `/code-simplify <PR number | url | branch>`: fetch with `gh` and audit what the diff **adds**.

[Read the skill](../../skills/code-simplify/SKILL.md)

### code-sweep

Treat a mistake found in one PR or file as a class.

Runs when the conversation involves a mistake found in one PR or file that agents could have copied elsewhere, to find and fix in every open PR and on the default branch.

- `/code-sweep <finding>`: a link or a `file:line` for the mistake.
- `/code-sweep` (bare): the finding under discussion.

[Read the skill](../../skills/code-sweep/SKILL.md)

### code-uncomment

Delete the comments and lint suppressions that code doesn't need, and flag the code they were covering for.

Runs when the conversation involves code or a diff stuffed with comments, or lint suppressions such as `rubocop:disable` and `@ts-ignore`.

- `/code-uncomment` (bare): the current branch, from its merge base with the default branch to the working tree.
- `/code-uncomment <paths>`: those files, every comment in them.
- `/code-uncomment <PR number | url>`: that PR's diff, when its branch is checked out at its head.

[Read the skill](../../skills/code-uncomment/SKILL.md)

### code-upgrade-stack

Move an app to a newer Ruby or Rails, one minor version per run.

Runs when the conversation involves an app to move to a newer Ruby or Rails, or an upgrade that stopped halfway, such as `load_defaults` behind the installed Rails.

- `/code-upgrade-stack rails <version>`: move Rails to that version.
- `/code-upgrade-stack ruby <version>`: the same for Ruby.
- `/code-upgrade-stack rails` or `/code-upgrade-stack ruby`: move to the next minor version.
- `/code-upgrade-stack` (bare): finish the Rails upgrade that stopped halfway, or ask once when there's none, "Ruby or Rails, and which version?"

[Read the skill](../../skills/code-upgrade-stack/SKILL.md)

### code-worktree

Give a task that writes code its own git checkout, and keep it until the task is done.

Runs when the conversation involves a task that needs its own checkout, or a worktree to release or audit once the task is done.

- `/code-worktree <task>`: start the task in its own checkout, or resume it when a worktree locked for this task exists.
- `/code-worktree done`: release the task's checkout.
- `/code-worktree list`: a read-only audit of every worktree.

[Read the skill](../../skills/code-worktree/SKILL.md)

## Test and prove

### test-design

Decide what to test and why, then write tests that protect the behaviors users depend on.

Runs when the conversation involves test strategy, what to test, missing coverage, flaky tests.

- `/test-design` (bare): the current diff, `git diff HEAD`.
- `/test-design <file | feature | PR | branch>`: design tests for that target.
- `/test-design suite [path]`: audit an existing suite and find its highest-leverage gap.

[Read the skill](../../skills/test-design/SKILL.md)

### test-prove

Prove that a diff works by running it, not by reading it.

Runs when the conversation involves proving a change works by running it: reproducing a bug, checking what changed on the running app, "what could this break?".

- `/test-prove` (bare): the diff against the base.
- `/test-prove <PR number | url | branch | sha>`: that change, read with `gh` or `git` and run in a scratch worktree at its head.
- `/test-prove "<claim>"`: a claim in words, such as "prove the retry can't charge twice" or "prove the orders API still returns prices in cents".

[Read the skill](../../skills/test-prove/SKILL.md)

### test-prune

Cut the tests a slice added that don't protect a behavior.

Runs when the conversation involves tests an agent added on a branch or diff that look like more than the behavior needs (duplicates, framework checks, tests of internals).

- `/test-prune` (bare): the current branch, from its merge base with the default branch to the working tree.
- `/test-prune <branch | PR number | PR url | range | sha>`: that slice.

[Read the skill](../../skills/test-prune/SKILL.md)

### test-verify

Give a project a scripted way to prove its behavior.

Runs when the conversation involves a project with no scripted way to run the app and prove a feature works, or a feature map that is missing or has drifted.

- `/test-verify` (bare): create the verify skill for the current repo, or report that one exists.
- `/test-verify maintain`: check an existing private verify skill against the app (see **Maintain**).
- `/test-verify promote`: copy the private skill into the repo's skills directory on a new branch.

[Read the skill](../../skills/test-verify/SKILL.md)

## Open and review PRs

### pr-babysit

Take my own open PR, or my branch with no PR, to ready-to-merge.

Runs when the conversation involves my own open PR whose CI, bot reviews, or review threads need work to reach ready-to-merge, or my branch that lacks a PR or CI and needs rounds of local review.

- `/pr-babysit` (bare): the PR for the current branch, or the branch itself in local mode when it has no PR.
- `/pr-babysit <number | url | branch>`: that PR, or that branch in local mode when it has no PR.
- `/pr-babysit <PR> <PR>...`: several PRs in one run, as "Several PRs and stacks" says.

[Read the skill](../../skills/pr-babysit/SKILL.md)

### pr-guide

Print a review guide for a PR or a branch in the console, the way Linear's Guide tab lays one out.

Runs when the conversation involves a PR to digest before reviewing it, or many PRs to get through, as a guide of explained sections with the core of the change first.

- `/pr-guide` (bare): the current branch, from `git merge-base origin/<default> HEAD` to the working tree.
- `/pr-guide <PR number | url>`: that PR.
- `/pr-guide <branch>`: `git fetch origin <branch>`, then the diff against its merge base with the default branch.

[Read the skill](../../skills/pr-guide/SKILL.md)

### pr-open

Publish the current branch as a pull request.

Runs when the conversation involves a finished branch to publish as a PR.

- `/pr-open` (bare): the current branch, against the default branch.
- `/pr-open <base>`: against another base, such as the branch below this one in a stack.

[Read the skill](../../skills/pr-open/SKILL.md)

### pr-review

Review a diff, a branch, or a PR for what compilers and tests miss.

Runs when the conversation involves reviewing a meaty code change before merge, mine or a teammate's, a second opinion on a diff (correctness, security, performance).

- `/pr-review` (bare): the current branch against the default branch, from `git merge-base origin/<default> HEAD` to the working tree.
- `/pr-review <PR number | url>`: fetch it with `gh pr view` and `gh pr diff`.
- `/pr-review <branch>`: `git fetch origin <branch>`, then the diff against its merge base with the default branch.
- `/pr-review <file path>` with no diff on that file: review the whole file, for when something feels off.

[Read the skill](../../skills/pr-review/SKILL.md)

## Debug production

### production-incident

Investigate production issues by exploring the codebase and generating read-only diagnostic queries, executed directly through a confirmed query MCP (Metabase, a Postgres connector) when the session has one, or as console scripts the user runs by hand (Rails console by default, unless the project's stack.md names another).

Runs when the conversation involves a production issue that needs diagnosing: errors, a stuck job, data that looks wrong.

- `/production-incident <description>` takes an issue description, ticket URL, or bug report
- `/production-incident` with no args: ask the user to describe the issue

[Read the skill](../../skills/production-incident/SKILL.md)

### production-query

Generate one read-only diagnostic script (Rails console, SQL, EXPLAIN) to verify or refute a specific claim about runtime state.

Runs when the conversation involves one claim about live runtime state to verify, such as a count, a flag, or whether a row exists.

- `/production-query <claim>`: the specific claim to verify.
- `/production-query` with no args: ask once, "What claim do you want to verify?"

[Read the skill](../../skills/production-query/SKILL.md)

## Write docs

### docs-write

Write a docs page or a README, or rework one that is too long or mixes several jobs.

Runs when the conversation involves a docs page or a README to write, or existing docs that are too long or mix several jobs.

Waits for your yes in one case: over a whole folder.

- `/docs-write <topic>`: write a page about the topic.
- `/docs-write <path>`: rework the page or the README at the path, or write it when it doesn't exist.
- `/docs-write <folder>`: rework the pages in the folder, from one mapping for all of them.
- `/docs-write` (bare): the page under discussion.

[Read the skill](../../skills/docs-write/SKILL.md)

## Run longer work

### work-bootstrap

Set a project up so agents can work in it with little hand-holding.

Suggested when the conversation involves a repo with no `context/<project>/` yet, or setting a project up so agents can work in it with little hand-holding.

Waits for your yes before it starts.

- `/work-bootstrap` (bare): the current repo.
- `/work-bootstrap --check`: list the context files that exist and the ones that are missing, with what each missing one would say.

[Read the skill](../../skills/work-bootstrap/SKILL.md)

### work-create-loop

Create a restartable loop routine for a campaign of many items that runs over days, one wake at a time.

Suggested when the conversation involves a campaign of many items to drive to done over days, or a new restartable loop routine.

Waits for your yes before it starts.

- `/work-create-loop <name>`: create the loop `<name>` for the current repo's project.
- `/work-create-loop <name> <plan path>`: start from a plan that `/idea-spec` or I wrote.

[Read the skill](../../skills/work-create-loop/SKILL.md)

### work-delegate

Hand a task to another executor, and pick up what comes back.

Runs when the conversation involves work to hand to a cloud agent, `codex exec`, or a background subagent, or a check on work handed off earlier.

- `/work-delegate <task | issue id | plan file>`: write the brief and dispatch it.
- `/work-delegate check`: pick up the delegated work that came back (see **Pickup**).

[Read the skill](../../skills/work-delegate/SKILL.md)

### work-firefight

Pair with the human on a weekly firefighting rotation.

Suggested when the conversation involves a firefighting rotation session, with urgent fires, the support backlog, the dead job queue, and Sentry triage.

Waits for your yes before it starts.

- `/work-firefight`: start or resume a rotation session.
- `/work-firefight <issue>`: add one issue to the session.

[Read the skill](../../skills/work-firefight/SKILL.md)

### work-log

Keep a decision log for a long or unattended run, so the user can audit it afterwards instead of rereading the whole transcript.

Runs when the conversation involves a long or unattended run I'll review later, or "catch me up on what you did".

- `/work-log <slug>`: start a log for this run, or continue the newest log with that slug.
- `/work-log catch me up` or `/work-log review`: read the newest log for this repo, then write the Attention section (Step 3).

[Read the skill](../../skills/work-log/SKILL.md)

### work-retrospective

Run a retrospective on a PR, commit, Linear issue, or freeform piece of work.

Runs when the conversation involves looking back on a completed PR/commit/issue, lessons learned, waste, debt.

- `/work-retrospective <PR URL>`: retro a GitHub pull request
- `/work-retrospective <commit SHA>`: retro one commit (7+ hex chars)
- `/work-retrospective <Linear ID>`: retro a Linear issue (e.g. `ENG-1234`) or `linear.app/...` URL
- `/work-retrospective <description>`: retro a freeform piece of work
- `/work-retrospective` (bare): ask once, "What work do you want to retro?"

[Read the skill](../../skills/work-retrospective/SKILL.md)

### work-triage

Fetch Linear issues with no PR attached, orchestrate parallel subagents through staged pipelines (understand → design → build → verify → review), auto-advance T0 to T2 issues and collect user feedback between stages on T3 (or run unattended with tiers and recorded resolutions), and push draft PRs when complete.

Suggested when the conversation involves tracker issues already shaped and ready to build, which need dispatching and no more planning.

Waits for your yes before it starts.

- `/work-triage`: fetch and work on all eligible issues
- `/work-triage ENG-123`: work on one specific issue
- `/work-triage ENG-123 ENG-456`: work on specific issues
- `/work-triage --unattended` (optionally with issue IDs): non-interactive run for schedules.

[Read the skill](../../skills/work-triage/SKILL.md)

## Position and launch

### market-launch

Choose the channel and plan the launch.

Runs when the conversation involves channel choice, traction, a launch plan.

- `/market-launch <product>`: rank the channels and plan the launch.
- `/market-launch` (bare): plan for the product under discussion.

[Read the skill](../../skills/market-launch/SKILL.md)

### market-pitch

Make a product understood and bought through positioning, category, story, proof, and copy.

Runs when the conversation involves positioning, category naming, a pitch, a landing page, launch copy.

- `/market-pitch <product or asset>`: build the frame and write the asset, such as a landing page or a sales email.
- `/market-pitch` (bare): pitch the product under discussion.

[Read the skill](../../skills/market-pitch/SKILL.md)

### market-rehearse

Rehearse a pitch, a frame, or a draft on simulated buyers before it meets a real one.

Suggested when the conversation involves testing a pitch, a frame, or a draft on a simulated buyer before it meets a real one.

Waits for your yes before it starts.

- `/market-rehearse <asset or hypothesis>`: rehearse that asset, or the asset that tests that hypothesis.
- `/market-rehearse` (bare): rehearse the frame or draft under discussion.

[Read the skill](../../skills/market-rehearse/SKILL.md)

## Improve this library

### self-ablate

Audit a repo's agent-facing text (AGENTS.md, CLAUDE.md, skills, cursor rules, spec docs) and replace what it can with code.

Suggested when the conversation involves agent-facing text (AGENTS.md, skills, rules, spec docs) to convert into checks, or to measure by ablation for whether it changes what agents do.

Waits for your yes before it starts.

- `/self-ablate` (bare): audit the current repo.
- `/self-ablate <path>`: audit the repo at that path.
- `/self-ablate enforce`: run Steps 0 to 3 only, with no eval.
- `/self-ablate eval <spec.json>`: rerun the eval from Step 5 on a spec written earlier.

[Read the skill](../../skills/self-ablate/SKILL.md)

### self-heal

Sweep the prompt library (every skill, command, and agent, self-heal included) for accretion debt.

Runs when the conversation involves skill/command/agent prompts gone patchy from piecemeal edits; consolidating the library, or a project's context layer.

Waits for your yes in one case: over the whole library.

- `/self-heal` (bare): sweep the whole library (every `skills/*/SKILL.md` and its companions, `commands/*.md`, `agents/*.md`) and rank by accretion debt.
- `/self-heal <name | path>`: focus one artifact.
- `/self-heal skills | commands | agents`: sweep one type only.
- `/self-heal context [<project>]`: sweep one project's context layer, every `*.md` under `~/.claude/context/<project>/`.
- `/self-heal audit`: run the usage audit (Step 1) alone, then stop.

[Read the skill](../../skills/self-heal/SKILL.md)

### self-improve

Turn the current session, or the corrections that recur across past sessions, into durable harness improvements.

Runs when the conversation involves self-improvement, "what did we learn this session, update the skills".

- `/self-improve`: harvest the current session.
- `/self-improve <hint>`: focus the harvest on one thread of the session.
- `/self-improve history [topic]`: look across past sessions and recent PRs for corrections that recur (see **History mode**).

[Read the skill](../../skills/self-improve/SKILL.md)

## Commands

### ack

Acknowledge external file changes.

Runs only when you type it.

- `/ack`

[Read the command](../../commands/ack.md)

### conversation

Turn conversation mode on or off, for short back-and-forth replies.

Runs only when you type it.

- `/conversation`

[Read the command](../../commands/conversation.md)

### explain

Explain something plainly, from restating the last reply to walking through code, a PR, a plan, or a commit.

Runs when the conversation involves "Say that plainer", or walking me through a PR, a plan, or how some code works.

- `/explain [question | PR number | plan file | path] [step by step]`

[Read the command](../../commands/explain.md)

### prompt

Write a prompt for another model to execute a plan from this session.

Runs only when you type it.

- `/prompt [plan-file] [base-branch]`

[Read the command](../../commands/prompt.md)

### setup

Arm this session's scheduled routines, and print the start command for each loop.

Runs only when you type it.

- `/setup`

[Read the command](../../commands/setup.md)

### trace-requirement

Trace each requirement in a plan, spec, brief, PR, or existing code to the person who made it, then question it.

Runs when the conversation involves a plan, spec, brief, PR, or existing code whose requirements need an owner, or "where did this requirement come from?".

- `/trace-requirement [plan file | PR number | issue id | code path | behavior in words]`

[Read the command](../../commands/trace-requirement.md)
