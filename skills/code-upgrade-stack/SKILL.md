---
name: code-upgrade-stack
version: 1.0.0
description: |
  Move an app to a newer Ruby or Rails, one minor version per run. Checks every
  version pin, and finishes a Rails upgrade that stopped halfway before it
  starts the next one. Gets what changed from the release notes of the exact
  versions, never from memory. Works in small commits on its own branch, which
  it doesn't push, and ends with load_defaults at the new version. A default
  that changes what clients see keeps its old value until the user decides.
  `audit` stops after the report.
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - Grep
  - Skill
  - AskUserQuestion
---

# Upgrade Ruby or Rails

Most upgrades stop halfway. The gem moves and the tests pass, and then `load_defaults` stays on the old version for years, or one Dockerfile keeps the old Ruby. This skill does one minor version per run and takes it to the end.

## Arguments

- `/code-upgrade-stack rails <version>`: move Rails to that version. A minor version such as `8.1` means its newest patch.
- `/code-upgrade-stack ruby <version>`: the same for Ruby.
- `/code-upgrade-stack rails` or `/code-upgrade-stack ruby`: move to the next minor version.
- `/code-upgrade-stack` (bare): finish the Rails upgrade that stopped halfway, or ask once when there's none, "Ruby or Rails, and which version?"
- `audit` before any of these, or `--review` / "ask first": stop after the report in Step 4.

## Cases for another skill

- A patch release of Ruby or Rails, or other packages with nothing to migrate → no skill. Run the package manager.
- Code to restructure so that the upgrade gets smaller → `/code-refactor`.
- The finished branch to publish → `/pr-open`.

## Instructions

Acting and confirming follow `~/.claude/AGENTS.md` ("When to act and when to confirm"). `<project>` is the repo directory name, and `<run>` is `~/.cache/agent-upgrades/<project>/<YYYYMMDD-HHMMSS>/`.

### Step 0: Set up

1. **Project-skill check.** Read `~/.claude/context/<project>/resolutions.md` first. Follow a recorded resolution for `code-upgrade-stack` silently. Without one, scan the project's skills (`<root>/skills/`, `<root>/.claude/skills/`, `<root>/.agents/skills/`, and the plugins that the repo turns on) for one that upgrades Ruby or Rails. If one does, ask once with AskUserQuestion whether to use the project's skill (the default) or this one. The third option is this skill's process with the project skill's conventions. Append the choice to `resolutions.md` as `- code-upgrade-stack → <choice> (<date>)`, in the format of `~/.claude/context.example/resolutions.md`. Unattended runs never ask. Without a recorded resolution, they skip the work and note the conflict in the report.
2. **Load the guide.** Read `~/.claude/skills/code-upgrade-stack/upgrade-guide.md` in full, on every run.

### Step 1: Read the version pins

List every place that sets the Ruby or Rails version, from "Where versions are pinned" in the guide. Record the file, the line, and the value. Pins that disagree go at the top of the report.

### Step 2: Pick the one upgrade for this run

- **A Ruby request upgrades Ruby.** When a Rails upgrade is also unfinished, only name it under **Next** in the report.
- **For Rails, an unfinished upgrade comes first.** Compare the version in `config.load_defaults` with the installed Rails. When the defaults are behind, this run moves them one minor version, and the gem stays where it is. When only a `new_framework_defaults` file is left, this run is short. Move each old value that the file sets to `config/application.rb`, delete the file, and go on with Steps 3, 6, and 7. The version the user asked for waits for the next run, and the report says so.
- **One minor version per run.** When the target is further away, take the next minor version and say what comes after it.
- **Get the notes now.** Run `~/.claude/skills/code-upgrade-stack/fetch-notes.py rails <from> <to> <run>/notes`, or the same with `ruby`. `<from>` is the installed version. To finish an earlier upgrade, it's the version in `load_defaults`, and `<to>` is the installed version, or the next minor version when the installed one is further ahead. A source that fails twice stops the run, so say which one it was.
- **Ruby before Rails.** The script prints the oldest Ruby that the new Rails accepts. When the app's Ruby is older, this run is the Ruby upgrade.

### Step 3: Start from passing tests

With `audit` or `--review`, do this step in `<run>/copy/`, a throwaway copy of the whole repo, and put a failure in the report. Otherwise, or after the go-ahead, start with `/code-worktree`, with the completion condition "the upgrade is merged and deployed", and work in that checkout from here on.

1. Run the project's tests, linter, and security checks. When a test fails or the app doesn't boot in production mode, stop and report it, because its failures would look like the upgrade's. Findings of the linter and the security checks don't stop the run. Save them, so that you can tell new ones apart. A check that can't start goes in the report.
2. Count the deprecation warnings that the tests print. When there are no tests, send the requests from the next item to a development server, and count them in its log.
3. When the app has no tests, record how it behaves now, as "An app without tests" in the guide describes, to `<run>/before/`. Tell the user that this covers less than tests do.

### Step 4: Find what breaks, and report

1. Read the notes. Turn each removal, rename, and changed behavior into a search over the app, and add the searches in the guide.
2. Sort each match with its `file:line` into the first list that fits: fix **before** the bump, when the current version accepts the new form too. Fix **with** the bump, when it doesn't. Fix **after**, when the old form still works and warns.
3. Rule on each new default. It's an **Act** when only the inside of the app changes. It's an **Ask** when what a client receives changes, or the way bad input fails, or when a server on the old version can't read what the new one writes. A default of a framework that the app doesn't load is a **Skip**, with how you know. Ruby has no defaults to set, so rule on each changed behavior in its release notes. When the right value depends on stored data, such as columns encrypted by an earlier version, settle it with `/production-query`.
4. Check each gem in the lockfile at its locked version, by the Ruby or Rails versions it accepts. When it refuses this run's target, find the first release that accepts both the current version and the target, and list that move under **before**. A gem without a release for the target blocks the upgrade.
5. Try the bump in a throwaway copy of the whole repo with its own `BUNDLE_PATH`, and load every file with the command in Step 6. A gem that accepts the target can still crash on it, and this finds the crash before you report. Move such a gem to its next release that loads on both versions. When Step 3 recorded replies, record them from the copy too, first with the old defaults and then with the new ones. Put what breaks in the three lists. When the new Ruby isn't installed, say in the report that the trial didn't run.
6. Write the report to `<run>/report.md`, and print it. It has the pins and the three lists, then each default with its ruling, then the blockers. A change that clients can see goes in the report too when it has no setting, or when its setting turns off more than that change.

With `audit` or `--review`, stop here.

### Step 5: Upgrade in small commits

Each commit passes the tests and has only the findings that you saved in Step 3.

**For Rails:**

1. The fixes from before the bump, one commit per kind.
2. The bump. Set the version in the `Gemfile`, run `bundle update rails --conservative`, and fix what fails. Check that the lockfile has the release from Step 2, because another locked gem can hold Rails back. Skip this commit when only the defaults move.
3. The config files. Read `<run>/notes/new-app.diff`, and by hand, take what the new version renamed or removed. Leave out new gems and anything a client would see. `bin/rails app:update` replaces whole files, so don't run it. When the app uses Active Storage, run `bin/rails active_storage:update`, which copies its new migrations.
4. The deprecations.
5. The defaults. Set `config.load_defaults` to the new version. For each Ask, add its old value as one line below, in `config/application.rb`. Delete each `new_framework_defaults` file for this version or an older one. When an Act breaks a test, fix the code that relied on the old value. If a client could notice the difference, it was an Ask.

**For Ruby:**

1. The fixes that the current Ruby accepts. Move the gems that refuse the new Ruby, with `bundle update <gems> --conservative`. Add a `Gemfile` line for each library that Ruby stops loading by default.
2. The bump, with every pin from Step 1 in one commit. When the `Gemfile` has a `ruby` line, run `bundle update --ruby` too.
3. The other fixes.

Don't write a shim that keeps the old behavior alive, such as a version check or a patch of the old API. Change the callers.

Each Ask is the user's call. Ruby has no setting that keeps an old behavior, so an Ask in a Ruby upgrade stops the run before the bump. A new gem is the user's call too, and so is another gem that has to move by a major version. A library that the old Ruby loaded by itself isn't a new gem. When the upgrade can't go on without such a gem, stop and ask.

### Step 6: Prove it

- Run the checks from Step 3 again, and compare the count of deprecation warnings. Without tests, record the same requests to `<run>/after/`, and explain every difference from `<run>/before/`.
- Load every file the way production does, with `RAILS_ENV=production SECRET_KEY_BASE=dummy bin/rails runner 'Rails.application.eager_load!; puts [RUBY_VERSION, Rails.version]'`.
- Start the server, and request the health check and one page or endpoint that reads the database. Then stop the server you started.
- Search the repo for the old version's own number, such as `3\.3`, and check each pin from Step 1. None has the old version. The number in `Migration[8.0]` isn't a pin, so it stays.

### Step 7: Report

- **Changed**: each commit. List each gem that moved in the lockfile too, with both versions.
- **Your decisions**: each Ask, with its old and new behavior and what in this app would notice. To accept the new default, delete its line in `config/application.rb`. When old servers can't read what the new default writes, say that the line goes in a later deploy, once every server runs the new version. Add the other changes that clients can see, from the report, and each deprecation that only a gem's next major version fixes.
- **Proof**: what ran, and what it showed.
- **Next**: the version that follows, or the upgrade that this run put off.
- **Check**: the places where the tests are thin and the upgrade changed something.
- **Undo**: `cd <primary checkout> && git worktree unlock <path> && git worktree remove <path> && git branch -D <branch>`.

## Key rules

1. **One minor version per run, taken to the end.** An unfinished Rails upgrade comes before a new one.
2. **Facts come from the notes of the exact versions,** never from memory.
3. **An Ask keeps its old value** until the user decides, as one line they can delete.
4. **The branch isn't pushed.** `/pr-open` publishes it.
