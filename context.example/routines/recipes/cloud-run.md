# Recipe: run a loop in scheduled cloud sessions

This recipe says where a loop runs, and leaves what it does to its routine. It goes on top of any plan, such as `error-watch.md`. `/work-create-loop` applies it when its Step 1 settles on the cloud. For a loop that already runs on my machine, only the adapter and the state repo are new.

A cloud session differs from one on my machine in three ways, and the rules below follow from them:

- The container is new on each run, and its disk is lost at the end.
- Nobody is there to answer a permission prompt.
- `~/.claude` is empty, so my rules, skills and hooks are missing until something puts them there.

The counts below come from one project's first three weeks. A rule without a count comes from the design.

## The design every project keeps

- **One tick per session.** The schedule starts each run. A run does one wake of the routine, then stops. It doesn't arm `Monitor` or call `ScheduleWakeup`.
- **The routine stays the source of truth.** `cloud/<name>.md` is the adapter. It says "follow the routine, with these changes", and lists each change under the routine step it replaces. It never restates a step. When two loops need the same change, one adapter states it, and the other points to it.
- **The state is in a private repo,** called the state repo here. It holds `context/<project>/`, the decision logs, and `cloud/`. On my machine, `~/.claude/context/<project>` is a link into a clone of it. Check that the repo is private before the first push.
- **Loops share the state repo.** Each one commits only its own `routines/<name>/` and its logs, plus the shared files its adapter names. A change to any other shared file is a proposed edit in the report.
- **One place at a time.** Pause the schedule before you run the same loop on my machine, and pull first.

## A tick

1. **Set up.** Find or clone the repos, then run `cloud/bootstrap` and read all of its output.
2. **Prove the guard is wired,** as "The guard" says. When the proof fails, stop and report it.
3. **Pull** the state repo with a rebase.
4. **Take the lock and push it.** Run `lock.py` with a few minutes less than the schedule's interval, so a run that crashed doesn't block the next one. Commit the lock alone, and push it. When the push is rejected, fetch, reset to the remote's branch, and run `lock.py` again, because another run may hold the loop now. In `reconcile only`, skip the lock.
5. **Run the routine's steps,** with the adapter's changes. Push the ledger with an outward action's key in it before you send the action. A key that was only on the container's disk can't stop a second send. One push can include the keys of several actions.
6. **Commit the state,** after the library clone's `bin/check --context <state repo>/context` passes. Then run `lock.py --release <lock file>`, commit that, pull with a rebase, and push. When the push is rejected, pull and push once more. After a second rejection, report the commit's SHA and stop.
7. **Report.** The run's last message is the notification. Its first line says what happened and what waits on me. When nothing happened and nothing waits, the report is that one line.

A failed step ends the run. The report quotes the failed command with its error, and says which step it was in. The run releases the lock first if it holds it. A run never works around a denied call.

A tick can take longer than its lock allows. In one project, worker restarts stretched a tick past its 50 minutes, and the next run took the lock while the first one was still open. So pull and run `lock.py` again before the first outward action, which also renews the lock, and push it. Do the same before the final commit. When it says that another session holds the loop, or prints `took over from`, stop and report it.

## Nobody answers a prompt

One permission prompt stopped 11 hourly ticks in a row, and each left only a lock commit. So before the schedule starts:

- List every tool the loop calls that writes something, and the push to the state repo's default branch. Try each one in a cloud session started the way the schedule starts it.
- Approve each in the place that session reads. A cloud session ignores the `allow` rules in a repo's `.claude/settings.json`, and a connector's permissions are in the account's settings.
- When a tool always asks, replace it or take its step out of the loop.

## The guard

Hooks in a repo's `.claude/settings.json` load when that repo is the only one attached to the session. With several repos attached, or in a project thread, they're skipped without an error. So `cloud/bootstrap` adds them to the session's own `~/.claude/settings.json`, which a running session reloads `(guess)`. Run both checks after it:

- **The script works.** Pipe a forced push to `cloud/guard` as hook input. It must print a deny.
- **The hook is wired.** In an empty scratch repo, use the session's own Bash tool to force push to a remote that doesn't exist. The push fails even without a guard, so the test is safe. The hook's denial passes. An error from git means that no hook ran, and the tick stops.

The first check passes in a session with no hooks, so it never replaces the second.

## Questions for the project

Step 1 of `/work-create-loop` asks these too:

- **The state repo.** A new private repo, or one that other loops already use.
- **The schedule.** The interval has to be longer than a normal tick. Start with hourly `(guess)`.
- **What the cloud has no access to,** such as a local database, a keychain, a VPN, or a repo that isn't attached. For each routine step that needs one, choose a replacement, a skip, or a hold for me.
- **The executor.** Who builds the items when no session on my machine can take one over.
- **Reports and answers.** Where the report arrives, and where the loop reads my answers. The ledger's "Questions for me" rows always work.
- **How far it may go alone.** An unattended run follows "Unattended runs never guess" in `~/.claude/AGENTS.md`, unless I grant the wider steer in words. The adapter quotes the grant and its date.

## Files the recipe adds

All of them go in the state repo:

- **`cloud/<name>.md`** is the adapter. It has the setup steps and the changes by routine step. It also says what to do when a step fails.
- **`cloud/bootstrap`** builds the home the routine expects. The routine's paths then work unchanged. It's safe to run twice.
  - It clones the library, and links its skills, agents, commands and `AGENTS.md` into `~/.claude`.
  - It links `context/`, the project's checkout, and the directory of the decision logs.
  - It copies the hooks instead of linking them, because the guard finds `context/` from its own path.
  - It prints `AGENTS.md`, because a session that has already started won't load it.
  - It deepens a shallow clone when the routine reads history.
- **`cloud/guard <hook>`** runs one hook, and blocks the call when the hook is missing or can't run. It gives the guard a git config with my name, because the container's config has the agent's name.
- **`.claude/settings.json`** lists the hooks: `bootstrap` at session start, and `guard` before tool calls. `bootstrap` copies the tool hooks from here into the session's own settings, and keeps what those already have.
- **`.gitignore`** doesn't list `lock`. The local context repo ignores lock files, and a cloud loop has to commit them.

A script that calls something the cloud lacks gets a fallback inside the script. The routine then reads the same in both places.

## Builds in the same run

A loop whose items need code can build them in the same run, after the tick has pushed and released its lock. Give it a queue file, with one line per build:

- The tick appends `queued <item>`.
- A run claims the first queued line by rewriting it to `claimed <session id> <time> <item>`, and pushes the queue file alone. When the push is rejected, it fetches, resets to the remote's branch, and picks again.
- One file says how many builds a run does, and the others point to it.
- A line still queued after three ticks goes in the report.

## The proof

Step 5 of `/work-create-loop` proves the routine on my machine. The cloud needs its own proof, which I start:

1. Run the adapter once in `reconcile only`, from the scheduled task itself. The status table must match the one from my machine, and both guard checks must pass.
2. Try each approved write once, on an item I name.
3. Start the schedule, and read the first report. Check that the lock file is gone from the state repo.
