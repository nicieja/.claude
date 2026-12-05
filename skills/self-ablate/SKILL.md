---
name: self-ablate
version: 1.0.0
description: |
  Audit a repo's agent-facing text (AGENTS.md, CLAUDE.md, skills, cursor
  rules, spec docs) and replace what it can with code. Classifies every claim
  as restating code, enforceable, or judgment, turns the enforceable ones into
  lints, types, or tests, and deletes the dead prose. Then a pre-registered,
  blinded ablation eval decides which of the remaining text changes what
  agents do. Fresh isolated agents run real tasks with the full text, the
  domain text only, or a minimal root. A separate judge model grades the
  blinded diffs, and the skill deletes every text set that fails the prune
  rule. Works on this library or on a project repo, always on a branch.
allowed-tools:
  - Read
  - Edit
  - Write
  - Bash
  - Glob
  - Grep
  - Agent
  - AskUserQuestion
  - Skill
---

# Self-ablate

Agent-facing text accretes. Some of it repeats what the code already says, some of it is a rule a linter could enforce, and the rest is judgment that may or may not change what an agent does. Nobody measures which. This skill converts what it can into mechanisms, then measures the rest and deletes what doesn't move the result.

Two halves, in order. **Enforce first**, because a rule with a check doesn't need prose or an eval. **Ablate second**, because what's left after enforcement is the judgment layer, and an experiment is the one way to tell whether it helps.

The harness is `~/.claude/skills/self-ablate/ablate.py`. It does the mechanics that are the same in every repo: inventory, condition worktrees, isolated replicates, the leak audit, blinding, judging, and scoring. You write what differs per repo into one `spec.json`: the tasks with their rubrics and probe tests, plus the condition manifests. Run `ablate.py --help` for the spec format.

## Arguments

- `/self-ablate` (bare): audit the current repo.
- `/self-ablate <path>`: audit the repo at that path. `~/.claude` audits this library.
- `/self-ablate enforce`: run Steps 0 to 3 only, with no eval.
- `/self-ablate eval <spec.json>`: rerun the eval from Step 5 on a spec written earlier.

## Cases for another skill

- Prose that reads machine-written but whose rules are fine → `/code-deslop`.
- A library whose files are patchy from piecemeal edits, with no question of whether they help → `/self-heal`.
- One correction to turn into a check, from this session → `/self-improve`.

## Instructions

Follow in order. Acting and confirming follow `~/.claude/AGENTS.md` ("When to act and when to confirm"). The eval is the expensive part, and the "Don't defend against what can't happen" rule applies to the harness and the probes as much as to product code.

### Step 0: Scope and branch

Resolve the target repo. Work on a branch: in a project repo, create it with `/code-worktree`. A team repo is the one place where this library edits a project's agent docs, and the PR it ends in is the proposal to the project's owners, so nothing merges without them.

State the eval's cost before you start: tasks × 3 conditions × replicates runner sessions, plus one judge call per replicate. For 2 tasks and 3 replicates, that's 18 sessions and 18 judge calls.

### Step 1: Inventory

Run `ablate.py inventory <repo>`. It lists every agent-facing file with its byte count. Read each one and split it into claims, one rule or fact per claim. Classify each:

| Class | Test | Fate |
|---|---|---|
| **Restates** | The code, a type, a config file, or a script already says it, and an agent reading the code would learn it | Delete |
| **Enforceable** | A machine could fail a change that breaks it | Convert, then delete |
| **Judgment** | Breaking it takes a person to notice, because no lint, type, or test detects it | Keep if concise, then ablate |

Cite file:line for every claim, and for a Restates claim cite the code that says it. A claim you can't place is Judgment, and the eval decides it. Show the table, grouped by file, with the byte totals per class.

### Step 2: Enforce

For each Enforceable claim, pick the strongest mechanism from the "Fix the class" ladder in `~/.claude/AGENTS.md`. Make the mistake impossible with a type or a module boundary where you can. Otherwise write a lint or a CI check whose error says the fix, and a test when neither fits. Use the repo's own linter, type checker, and test runner. A new tool is a decision for the user.

Prove each new check twice. Seed a violation and watch the check fail with a message that says the fix, then remove the seed and watch it pass. A check that never failed doesn't prove anything. Then delete the prose it replaces.

### Step 3: Prune and shrink

Delete the Restates claims. Shrink the root file (AGENTS.md or CLAUDE.md) to what no check catches. Commit per group, with the claim, its class, and its new mechanism in the message, so a reviewer can trace each deleted line.

Run the repo's full check suite. It must pass before the eval, because the eval's base commit is this one.

### Step 4: Write the spec

Write `spec.json` in a run directory under `~/.cache/agent-ablate/<repo>/<YYYYMMDD-HHMMSS>/`. Never in the repo. It has these parts:

- **Tasks.** One or two real tasks from the repo's history, such as a closed issue or a merged PR's goal, reset to the commit before it. Each has a prompt written the way a person would ask, a rubric of 0 to 10 points that a judge can score from a diff, and a probe command.
- **Probes.** Tests that check the task's result and stress its edges, written into the run directory, never into the repo. The harness copies them into each worktree after its run ends, so no replicate can read the answer key.
- **Conditions.** A is every agent-facing file left after Step 3. B keeps domain text only: the files about this codebase's architecture and rules, minus the process and workflow skills. C is a minimal root file and nothing else. Each condition is a manifest of files to drop and files to replace, relative to the base commit.
- **Prune rule.** Written before any run, with the order C, B, A and a margin of 2. Start from C, and move to each larger condition only when its median is at least 2 points above the one chosen so far. So A is compared with C whenever B isn't chosen. Change the margin only before running, and say why in the report.
- **Models.** A runner model and a judge model that differ. The harness refuses a spec where they match.
- **Allowed tools.** Every command the task needs, such as the test runner and the build. `run` stops at the first replicate that had a tool call denied, because that replicate measured the permissions.

A task has to turn on the text under test. Keep out of the prompt anything the text supplies, such as the name a naming skill would pick. The rubric then scores the behavior the text prescribes. When every replicate gets the same score, `score` refuses to give a verdict, and the tasks need rewriting.

When the repo's agents read AGENTS.md and the repo has no CLAUDE.md, give every condition the same one-line CLAUDE.md that imports `@AGENTS.md`. The runner then loads what the repo's agents load. When the repo keeps skills where Claude Code doesn't load them, as this library does at `skills/<name>/SKILL.md`, set `place` to move them, such as `{"skills/": ".claude/skills/"}`.

Show the spec to the user in one message: tasks, rubrics, conditions, and the prune rule. Then go on.

### Step 5: Run

Run `ablate.py setup <spec>`, then `ablate.py run <spec>`. `setup` records the hash of the spec, the probes, and the replacement files. `run` and `score` refuse when any of them changed, so the prune rule and the tests are fixed before the first result exists. A run that stopped partway resumes with another `run`.

Each replicate runs `claude -p` in a new one-commit repo under `$TMPDIR`, built with `git archive`. It has no history, so the runner can't read the dropped text or the task's merged fix from git. The flags are `--setting-sources project,local`, `--strict-mcp-config`, and `--add-dir <repo>`. That loads the tree's own CLAUDE.md and `.claude/skills` and none of the user's. A repo under `~` would pick up `~/.claude/CLAUDE.md` as an ancestor's project memory.

### Step 6: Leak audit

Run `ablate.py audit <spec>`. It lists, per replicate, the agent-facing files the runner opened and the ones that were only present, and it flags a replicate that opened a file its condition dropped. A replicate that loaded user settings is a leak too: a skill, agent, command, plugin, or MCP server from outside the tree in the session's init record. So is any tool call that reached into the source repo. Rerun each flagged replicate with `run --redo <id>`, log the leak, and audit again. `score` refuses until the latest audit of the current replicates is clean.

Files that no replicate opened in any condition go to the report. A skill never opened is either never triggered or not needed, and the scorecard says which.

### Step 7: Blind and grade

Run `ablate.py blind <spec>`, then `ablate.py judge <spec>`. `blind` strips commit SHAs, the repo and worktree paths, the run name, and replicate IDs from each diff, and drops its changes to the text under test. Each diff keeps only its random replicate ID as a label. `judge` sends the judge model one blinded diff at a time with the task and its rubric, with no tools. The probes already ran at the end of each replicate, and the key file stays with the harness.

### Step 8: Decide

Run `ablate.py score <spec>`. It prints the median per condition and task, the probe pass rates, and the condition whose text to keep. Apply it as printed: delete on the branch what the larger conditions add, whatever its author meant it for. A gain inside the margin keeps the smaller text, because the larger one costs context in every session and didn't raise the score by enough.

### Step 9: Turn failures into checks

Read the transcripts of the low-scoring replicates. Take each failure mode that recurs in 2 or more replicates, in any condition. Turn it into a test or a lint through the Step 2 ladder, and prove it red then green. It never becomes new prose, because prose is what this run just measured.

### Step 10: Report

**Audit and eval results:**

- Bytes per class in the inventory, before and after.
- Each Enforceable claim and the check that replaced it.
- Median, spread, and probe pass rate per condition and task, and the condition the prune rule kept.
- Files never opened, per condition.
- Where extra text helped and where it hurt, each with the replicate transcripts that show it.
- Leaks found and rerun.
- Recurring failures and the checks they became.

Mark each finding measured, inferred, or a guess.

- **Changed**: per file, what was deleted, replaced, or added.
- **Check**: a deleted rule whose check covers less than the prose did. Also a Judgment claim deleted on a narrow task set, or a task whose rubric a judge could game.
- **Undo**: `git revert <sha>` per commit, or delete the branch. The run directory is `~/.cache/agent-ablate/<repo>/<ts>/`.

## Key Rules

1. **Enforce before you ablate.** A rule with a check doesn't need prose or an eval.
2. **Every new check fails once.** Seed a violation, watch it fail with the fix in its message, then pass.
3. **Pre-register.** `setup` hashes the spec, the probes, and the replacement files, and a change to any of them stops the run and the score.
4. **Isolate the runs.** History-free repos outside `~`, with `--setting-sources project,local` and `--strict-mcp-config`, and conditions that differ only in the text under test.
5. **Blind the judge.** A different model from the runner grades diffs with no labels, and the probes stay out of the worktree until the run ends.
6. **The rule decides.** Apply the kept condition as printed, and a gain inside the margin goes to the smaller text.
7. **A recurring failure turns into a test or a lint.** Prose is what the run just measured, so it doesn't get more.
8. **Branch and PR, always.** In a team repo the PR is the proposal, and nothing merges without the owners.
