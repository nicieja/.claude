---
name: code-refactor
version: 2.3.1
description: |
  Restructure code while its behavior stays the same. A focused refactor moves
  one idea behind a check that was seen failing, without a plan file. A port to
  a new layer, or code that grew by iteration, gets a plan file in the repo with
  a checklist of slices, and a later run continues from it. With
  `for <the next change>`, it builds the structure that makes that change
  small. With no scope, it finds the code that a refactor would pay back
  soonest. Bugs it finds wait in a list for you.
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - Grep
  - Agent
  - Skill
  - AskUserQuestion
---

# Refactor

Take code whose layout still shows how it was built, with requirements that changed and experiments that became the product, and refactor it to the same behavior in code that's easier to follow. A reader has fewer layers to trace and less state to keep in mind, and finds each rule and each concept in one place. The line count often drops too, but that isn't the goal.

Step 2 sets the size. A **focused** refactor is one idea that a reviewer can read as one change. It doesn't have a plan file. Anything bigger is **planned**, and runs from a plan file in the repo. The plan is a checklist of slices, each one commit, with the rules and the checks at the top and a log at the end. The file is the memory of the run. It is still there after a context compaction or in a new session, and the user can edit it between slices.

A planned refactor has two halves. The first half reads and plans, and the code does not change until the plan is published and committed. The second half pins the current behavior in a baseline, then changes the code one slice at a time and compares each result with the baseline. A survey can end with the verdict that a refactor is not useful here, and that is a finished result.

## Arguments

- `/code-refactor <scope>`: refactor the scope. A scope is a path or a list of files, a feature or module by name, a symbol, a branch, or a PR by number or URL. For a symbol, the scope is the files that define it or import it. For a PR, the scope is the files it changes, and the slices commit to its branch. Ask before a checkout.
- `/code-refactor <plan path>`: continue the plan at its first open slice.
- `/code-refactor for <the next change>`: build the structure that makes that change small, and leave the change itself out. The change is a sentence, an issue, or the path of its plan.
- `/code-refactor` (bare): continue the refactor plan that has open slices in the plans directory, or find targets when there's none. Say which plan you continue. **Find targets** says how to find them.
- Steers in plain words. "Focused" and "plan it" set the size before Step 2 does. "Plan only" stops after the plan is published in Step 4. "One slice" runs the next open slice and stops. "You commit" stages each slice for you to commit. `--review` / "ask first" waits for your go-ahead after Step 4, or after the target design in a focused run.

## Cases for another skill

- One pass over a diff or a file, with no plan → `/simplify`.
- Only the defensive code, or additions with no caller → `/code-simplify`.
- A pitch for a refactor that needs grilling before any work → `/idea-challenge`.
- Work that changes behavior, such as a new requirement → `/idea-spec`. A refactor that must also change behavior is two pieces of work, and this skill runs the refactor alone.

## Instructions

Follow these steps in order. Steps 0 to 2 are for every run. After them, a focused refactor follows the section **Focused run** below. For a planned one, Steps 3 and 4 plan, and the code is unchanged until Step 4 commits the plan. Steps 5 to 9 run the plan. Acting and confirming follow `~/.claude/AGENTS.md` ("When to act and when to confirm").

---

### Step 0: Preflight

1. **Resolve the scope.** State it and its size in one line. Stop outside a git repo, because each slice is a commit and each check is a diff.
   With `for`, the scope comes from the next change. Sketch that change on today's code without writing it. List each file it would touch and each branch it would add. Then find the structure that makes the list shortest, often one module or one table that defines the rule. The code that has to move to get there is the scope.
2. **Look for a plan to continue.** A plan path in the arguments means a continuation. So does a refactor plan with open slices for this scope in the plans directory, which is `docs/plans/`, `plans/`, `rfcs/`, `designs/` or `.agents/plans/` under the repo root. Read the plan and the harness, and go to Step 6 at the first open slice.
3. **Project-skill check.** Check `~/.claude/context/<project>/resolutions.md` first (`<project>` is the repo directory name). If it records a resolution for `code-refactor`, follow it silently. Otherwise scan the project's skills (`<root>/skills/`, `<root>/.claude/skills/` and `<root>/.agents/skills/`, and the plugins that the repo turns on) for one that refactors code. If one does, ask once with AskUserQuestion:
   - **Use the project's skill (Recommended)**: invoke it with the Skill tool and end here.
   - **Use this skill**: continue as normal.
   - **Compose**: this skill's process with the project skill's conventions, such as where plans go and how they look.

   Append the choice to `resolutions.md` (create it if missing) as `- code-refactor → <choice> (<date>)`, in the format of `~/.claude/context.example/resolutions.md`. Unattended runs never ask. Without a recorded resolution, they skip the work and note the conflict in the report.
4. **Load the guide.** Read `~/.claude/skills/code-refactor/refactor-guide.md` in full before the survey, on every run. It has the catalog of refactor targets and the slice order, plus the harness recipe and the plan template. Read the Drift section and the decision table in `~/.claude/skills/idea-primitive/design-guide.md` too.
5. **Check the tree.** If the scope has uncommitted changes, ask before you go on, because the baseline must be of committed code.

---

### Step 1: Survey

1. **Read all of it.** Read every file in scope and its tests in full, and tell the user the line count. Do not skim, and do not hand the reading to a subagent. The slices depend on details that a summary drops.
2. **Read the history.** Run `git log --stat -- <scope>`, and read the finished plans that touched the scope. They show which requirements changed and which code still serves the old ones. When a finished plan chose the layout that the user now wants changed, follow the request, and say so in the report.
3. **Run the suite and the linter.** A red suite on a clean tree is a precondition. Find its cause now, such as a generated file that is out of date, because slice 0 fixes it. A focused run fixes it first, in a commit of its own. Leave a failure that this work can't fix, such as a tool that isn't installed here. Save its output, and require the same output after the refactor.
4. **Map what pins the behavior.** The tests pin part of it. List the outputs outside the tests too, such as generated files and script output, or pages and API payloads. Mark the code with few tests, such as the UI, because its slices need a manual check.
5. **Hunt with the catalog.** Go through the marks in the guide and the drift signs in the design guide, and confirm each one in the code with a file and a line. Write down the behavior bugs that you see on the way. They become findings for later, and the refactor leaves them unfixed.
6. **Rule on the mutable state.** List each field and module variable in scope that something writes after it's created, with the code that writes it and the code that reads it. Give each one a verdict. Model it when a structure from the design guide's decision table would delete branches or make an invalid state impossible. Otherwise leave it, and say why. State that is clear and local gets left.

---

### Step 2: Verdict

Tell the user whether a refactor is useful here, and give the marks that the history left, each with a file. A focused refactor needs one concrete mark, and a planned one three to five. Then set the size:

- **Not useful**: give the reason and stop. That is a finished result, and it does not need a plan.
- **Focused**: one idea that a reviewer can read as one change, however many files it touches. Parts belong to one idea when they end up in the same function or module, or when one can't land without the other. Follow the section **Focused run** in place of Steps 3 to 9.
- **Planned**: several ideas, or a port or a rewrite. Go to Step 3. When the trigger map started this run and the user didn't ask for a refactor, stop here and suggest the plan in one line, because a planned run takes their time.

---

### Step 3: Write the plan

Use the plans directory from Step 0. Read any README, AGENTS, CLAUDE or TEMPLATE file inside, and follow its conventions. When the repo sorts plans by status, such as `active/` and `completed/`, use the folder for work in progress. When the repo has no plans directory, ask once whether to create `docs/plans/` or to keep the plan untracked in the harness directory.

Write the plan from the template in the guide, as `<plans dir>/<area>-refactor.md`. The area is two or three words for the scope.

- **Context** tells how the code got to its current state and lists the marks from the survey. The goal is the same behavior in code that's easier to follow, with each concept in one module.
- **Target** gives the modules, the types, and the calls between them that the code would have if you built it today, with every current requirement known. When the target moves code across a module boundary, sketch two designs, and say why one lost. Each slice is a step toward it.
- **Rules for every slice** are the rules of the template, plus the rules of this project, such as a key order that an output depends on.
- **The checks** fit the recipe in the guide to this code. State the inputs of the probe, the slices that need a manual check, and the step that needs the network.
- **Slices** start with slice 0, the baseline. The planned slices follow in the order of the guide. Each one is one idea that a reviewer can read as one commit, and the tree is green after it. A second-look slice comes after them, and a docs slice is last. A slice that must change an output states the exact change. A slice that touches code with few tests states its manual check.
- **Findings for later** start with the bugs from the survey, each with what shows it.
- **Log** starts empty.

---

### Step 4: Publish the plan

Print the plan in one message. Give the path and a table of the slices, with the number, the title and the change of each. Then list the planned output changes and the preconditions, and the findings for later so far. Tell the user that they can edit or reorder the plan file at any time, because each slice reads it again first.

Set the commit policy without asking:

- On the default branch, create a new branch and commit each slice there.
- On any other branch, commit each slice on it.
- On the "you commit" steer, each slice stops with its changes staged, and the user commits.

Slice 0 fixes each precondition the survey found, as its first commit, and the report says so.

On "plan only", stop here. With `--review`, wait for the go-ahead. Otherwise commit the plan alone as the first commit, and continue to Step 5.

---

### Step 5: Slice 0, the baseline

1. Fix each precondition in a commit of its own.
2. Write the harness from the recipe in the guide, in a git-ignored directory inside the repo. Confirm the ignore with `git check-ignore`. When no ignored directory fits, add one line to `.git/info/exclude`, which git does not track, and tell the user.
3. Run every generator on the unchanged code. A diff at this point is drift from before the refactor, and it gets a slice of its own.
4. Save the baseline outputs, and run the check. It must pass.
5. Mutation-test the check as the guide describes. It must fail on the change and pass after the revert.
6. Record the timings, tick the box, write the log line with the hash of the commit that the baseline comes from, and commit.
7. For a port or a rewrite, add the contract pin from the guide's *Ports and rewrites* section, committed by itself once it passes on the old code.

---

### Step 6: Run the slices

Take the open slices in file order, one after another. The run pauses between slices only under the "You commit" policy, where each slice waits for the user's commit. For each slice:

1. **Read the plan again.** Read the rules and this slice, and the last lines of the log. After a compaction or in a new session, the file is the only state that counts, and the user's edits to it win over your memory of it.
2. **Break each rule that the slice moves.** Change the rule on purpose in the code as it is now, and run the check, which must fail. When it passes, its inputs never reach that rule. Add inputs that do, save their output to the baseline, and break the rule again. Then restore the code.
3. **Make the change.** Use a script for an edit repeated across many files, as the guide's "Repeated edits" says. A test changes only when the code it tests moves or gets a new name, and a moved test keeps its notes. After a move, search for unused imports and for names without a definition. After a rename, search the whole repo for the old name, because uses in strings, test names, and docs don't fail a build. Read the lint config to learn what the linter checks, because a config without `no-undef` misses an undefined name.
4. **Update the harness with the API.** When a probe or a script in the harness calls an API that the slice changes, update it in the same slice. Its outputs must still match the baseline.
5. **Run the whole check**, one step after another, and let it stop at the first failure. To make it pass, fix the code and leave the baseline as it is.
6. **Keep the slice only when the code is easier to follow.** Say what a reader no longer has to follow. It can be a layer or a piece of mutable state. A second name for one concept counts, and so does a second place to edit for one rule. When the slice took nothing away, revert it, and log it as dropped with the reason. Slice 0 and the docs slice are exempt.
7. **Apply planned output changes to the baseline.** When the slice declares an output change, apply exactly that change to the baseline, and require equality with the new output. Then save the new output as the baseline, and write the change in the log.
8. **Handle surprises.**
   - When a slice grows past one idea, split it. Add a sub-slice, such as 2b, right after it in the plan.
   - Write a bug in the findings for later with what shows it, and leave the bug as it is.
   - When a tool changes data as a side effect, such as a refresh that rewrites a value, restore the file and write the change in the findings. The side effect is never part of a slice commit.
   - A question that only the user can answer stops the run. Ask it, and continue after the answer.
9. **Close the slice.** Tick its box (`### - [x]`), for a dropped slice too. Add the log line with the date, what the slice found or deferred, and any measurement. The line leaves out the hash, because a commit cannot contain its own hash, and `git log -- <plan>` finds it. Commit the code and the plan together, as the policy says.

On "one slice", stop after the first closed slice.

For a port, the parity run from the guide comes after the last code slice and before the second look.

---

### Step 7: Second look

After the planned slices, dispatch the `reviewer` agent (`subagent_type: "reviewer"`) for one pass over the code in scope. It runs in its own context and reads the result without the history of the run, and that is the reason for this step. Its brief contains these parts.

- The file list, and the plan path to read first.
- The instruction to load `~/.claude/skills/code-refactor/refactor-guide.md` as its reference. Its job is to find code that is longer or more layered than it needs to be, or a rule kept in several places.
- The rules of the plan, and this rule word for word: "Don't defend against what can't happen. Validate at the boundary and trust what you find inside. Do not propose guards, fallbacks, retries or try/catch for states no caller can produce. Prefer a crash with a clear message, and report existing defensive code of that kind as a finding."
- The idioms of the codebase, such as its comment density and its naming.
- The findings for later, which it must not report again.
- The instruction to report only and to edit no file.
- The report format. Each finding gives the file and line and the change, and why the change is simpler and what it risks. The most valuable finding comes first. Leave out a finding too small for its own slice. Behavior bugs go in a separate list.

Its findings become new slices before the docs slice, each marked "From slice N", or findings for later. Run the new slices with Step 6. Keep your own judgment. A finding that changes behavior goes to the findings for later, even when the agent calls it a cleanup.

---

### Step 8: Docs slice (last)

Update the docs that point to moved or renamed code. If the repo keeps finished plans in a folder of their own, move the finished plans for this scope there, this plan included. Close the slice as in Step 6. The harness directory is still in the repo and ignored, and the user can delete it.

---

### Step 9: Report

Report in one message:

- the commits, and whether they are pushed;
- the changes by area, with what a reader no longer has to follow, and the test count before and after;
- each dropped slice, and why;
- each piece of mutable state from Step 1 and its verdict;
- with `for`, the files and the branches that the next change would touch, before and after;
- each measured gain in the form that matters to its reader, such as the gzipped size of a bundle next to the raw size;
- the checks of each slice, the broken rules that made them fail, and each manual check with its limits;
- the findings for later, one line each, for the user to decide;
- **Check**: the slice with the weakest checks. Also list each planned output change, because behavior moved there on purpose;
- **Undo**: the command that removes the run. On a new branch, that is deleting the branch. On the current branch, it is `git revert <first>^..<last>`.

---

## Focused run

One idea, with no plan file. Steps 0 to 2 have already read the code and set the scope.

1. **Pin the behavior.** Write down what each caller relies on. Then take the cheapest check that sees what will move, from "What to pin" in the guide. It can be a test that's already there or a new one, or a harness in the scratch directory. Break each rule you're about to move, watch the check fail, and restore the code, as Step 6 says. The type checker and the linter don't count as a pin. A new test gets its own commit before the move, so a reviewer can see it pass on the old code.
2. **State the target.** In a few lines, give the modules, the types, and the calls that the code would have if you built it today. When it moves code across a module boundary, sketch two designs, and say why one lost. Print it and go on. With `--review`, wait here.
3. **Delete first.** Remove the dead code and inline the wrappers with one caller, in a commit of its own when there is any.
4. **Move in small steps**, and run the pin after each one. An edit repeated across many files goes through a script, as the guide says.
5. **Move every caller, and delete the old API in the same change**, with no alias left under the old name. An API that code outside the repo calls is a contract, so ask before you change it. After a rename, search for the old name as Step 6 says. Merging copies can force a small output change, such as one message for a crash that had three. Apply exactly that change to the baseline, and report it. Ask first when a user or an outside caller would notice it.
6. **Keep the change only when the code is easier to follow**, by the test in Step 6. Otherwise revert it, and report that.
7. **Prove it and commit.** Run the pin, the suite, and the linter, and commit under the policy in Step 4.
8. **Report** as Step 9 says, with the target design and the pin in place of the slices. Bugs go under findings for later.

A second idea is a finding for later. When the first idea can't land without it, the refactor is planned, so go to Step 3.

---

## Find targets

This section is for a bare run when the repo doesn't have an open refactor plan.

1. Run `~/.claude/skills/code-refactor/hotspots.py` in the repo. It lists the files that change often and are long, and the pairs of files that keep changing together. Give it paths when part of the repo is out of scope, such as throwaway code, and more `--days` than the default 60 when the repo is quiet.
2. Read the files and the pairs at the top against the drift signs in `~/.claude/skills/idea-primitive/design-guide.md`. A place on the list is only a lead. A sign with its evidence makes it a candidate.
3. Print up to 5 candidates in a table, with the sign, the `file:line` evidence, the commits in the window, and the size from Step 2. The code that changed most goes first, because a refactor pays back on each later change. When no candidate holds, say so, and that is a finished result.
4. Ask which one to refactor, and start at Step 0 with it as the scope. An unattended run stops at the table.

---

## Key Rules

1. **The baseline decides.** Behavior does not change, and a diff against the baseline of slice 0 decides it. A planned output change is checked as exactly that change. The public surface only gets smaller or clearer, and a new abstraction proves its reuse with a second caller.
2. **The plan file is the state of a planned run.** Read it before each slice, and tick and log after it. The user's edits to it win.
3. **The code waits for the plan.** In a planned run, the code is unchanged until Step 4 publishes the plan, and the plan is the first commit. In a focused run, it waits for the pin and the target design.
4. **Each slice is one commit on a green tree.** The check runs whole and serially, and it stops at the first failure.
5. **Trust a check after it fails for the rule you move.** Slice 0 mutation-tests the harness, and each slice breaks its own rules before it moves them.
6. **Bugs wait for the user.** A bug that the refactor finds goes to the findings for later, unfixed. Each finding says what shows it, such as a failing test or a reproduction, and a bug found by reading says so.
7. **Tests move with their code.** Edit an existing test only when the code it tests moves or gets a new name. When the pin needs a new test, commit it before the move.
8. **Do not write defensive code.** Validate at the boundaries and trust the data inside. Keep the crashes that exist, and put this rule in every agent brief.
9. **Push only on request.** Commit as the policy from Step 4 says, and push only when the user asks.
10. **Git ignores the harness.** It is in an ignored directory inside the repo, and it is never committed. A focused run can keep it in the scratch directory, because no later session continues from it.
11. **Load `refactor-guide.md` every run.** The catalog and the recipe come from that file and never from memory.
12. **Keep what's easier to follow, and revert the rest.** Revert a change that leaves a reader with as much to follow as before, even when the code got shorter.
