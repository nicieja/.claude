---
name: pr-guide
version: 1.0.1
description: |
  Print a review guide for a PR or a branch in the console, the way Linear's
  Guide tab lays one out. The diff is split into a few numbered sections in
  reading order, with the core of the change first and the supporting
  changes in a later section. Each section has a short imperative title, two
  plain sentences on what the part does and what follows from it, and its
  hunks quoted from the diff. Read-only. Reviewing is left to the user and
  pr-review.
allowed-tools:
  - Read
  - Bash
  - Glob
  - Grep
---

# Guide a review

A guide lays a PR out in the order a reviewer can follow in one sitting. The core of the change comes first, then the parts that build on it, then the supporting changes. Each section explains what its part of the change does and what follows from it, next to the hunks that make it up, so the reviewer has the intent before reading the code.

The guide describes the change and stops there. Reviewing it is the user's job, or `/pr-review`'s.

## Arguments

- `/pr-guide` (bare): the current branch, from `git merge-base origin/<default> HEAD` to the working tree. Uncommitted changes count. When the branch has a PR, its body gives the why.
- `/pr-guide <PR number | url>`: that PR. Read it with `gh pr view <arg> --json number,url,title,body,author,baseRefName,headRefName,commits,files` and `gh pr diff <arg>`. To read code around a hunk without a checkout, run `git fetch origin pull/<n>/head`, then `git show FETCH_HEAD:<path>`.
- `/pr-guide <branch>`: `git fetch origin <branch>`, then the diff against its merge base with the default branch.
- A path after any form limits the guide to that path.

## Cases for another skill

- Findings, severity, and a merge recommendation → `/pr-review`.
- How the code works, explained in prose without the diff → `/explain`.
- Proof that the change works, by running it → `/test-prove`.

## Instructions

### Step 0: Resolve the target and read the intent

Per **Arguments**. Record the title, the author, and `<base> ← <head>`. Read the PR body and the commit messages for why the change exists, and when the body is thin and points to an issue, read the issue. Describe what the diff does, and take the reasons from them.

### Step 1: Sort the files

`.gitattributes` decides first when it sets an attribute, through `git check-attr linguist-generated linguist-documentation review-generated review-documentation review-test -- <paths>`. Otherwise the path decides:

- **Tests:** `test/`, `spec/`, `__tests__/`, `*_test.*`, `*_spec.*`, `*.test.*`, `*.spec.*`.
- **Generated:** lockfiles, minified bundles, source maps, and protobuf output such as `*.pb.go`. A schema dump such as `db/schema.rb` is code, unless `.gitattributes` marks it.
- **Docs:** `*.md` and `docs/`.
- **Code:** the rest.

The header's line count covers code only. Tests, generated files, and docs appear in the guide as one line each, unquoted, unless the PR changes nothing else.

### Step 2: Group the hunks into sections

Each section covers one part of the change that a reviewer could name in a few words.

- **A new concept comes with what defines it.** The code that defines it, its data, the flag or config entry that registers it, and the schema dump its migration changed go in one section. Code that starts calling it goes in the section about what that code does.
- **Group by what the code does, not by layer.** A tool, the operation behind it, and the command they share stay in one section when they change for one reason. Directories are evidence, and a part often spans several of them.
- **Split a file when its hunks serve different parts.** A hunk appears in one section only.
- **Put the supporting changes in their own section, after the core.** These are the same edit repeated at call sites, renames, import changes, formatting, and comment edits. A PR needs one such section at most, and often none.
- **Use one to six sections.** A change with one part gets one section.
- **Tests, docs, and generated files go under the section they belong to.** A test goes under the section whose behavior it proves.

### Step 3: Order the sections and their files

1. **The core goes first.** It's the section the others need to make sense. That's usually a new concept. When the change defines nothing new, it's the entry point.
2. **A section comes after the sections it builds on.**
3. **Flow breaks ties.** Among sections that could go either way, follow the path a request or a job takes through the code.
4. **The supporting section goes last.**

Inside a section, the file the prose is mostly about goes first, then the files it calls or reads, and the schema dump last.

### Step 4: Write the guide and print it

Print the guide as the reply itself, in markdown, because command output doesn't reliably reach the user. The guide follows this template:

~~~markdown
# <PR title>
<author> · <base> ← <head> · <repo>#<n> · +<a> −<d>

## <Title>
01 / 05

<What this part does.>

<What follows from it.>

**<file name>** · <directory>/ · +<a> −<d>
```diff
@@ -<old> +<new> @@ <context>
<the hunk, copied exactly>
```

Tests: `<path>` +<a> −<d>
~~~

- **Title:** two to five words, imperative, about the behavior rather than the file. "Add a main session" and "Scope and cancel check-ins" set the register.
- **Prose:** two short paragraphs of one sentence each, in plain words. The first says what the part does. The second says what follows from it, such as a limit it sets or a behavior it keeps. Leave class and method names to the hunks, and point to a file with a plain phrase and its name, as in "in the mention route (`route.rb`)". When the part depends on an existing concept the reader may not know, one more sentence says what it is. Take that sentence from the code, not from the name.
- **File cards:** the file name and its directory, then its counts. Leave out a count that is zero.
- **Hunks:** the section's hunks, quoted out of the diff with their `@@` header. Shorten a long run of unchanged context to `⋯ <n> unchanged lines`, and copy each changed line exactly. When the same edit repeats at many call sites, quote the first and list the rest as `path:line`.

Before printing, check that each changed file appears in a section and that no hunk appears twice.

## Key Rules

1. **Describe and stop.** The prose says what the diff does and what follows from it. Whether the change is right, risky, or complete is for the user or `/pr-review` to judge.
2. **Core first, supporting changes last.**
3. **A hunk appears once,** and each changed file appears in the guide.
4. **Quote hunks exactly.** A changed line is never retyped from memory.
5. **Keep each section's prose to its two sentences.** The guide's length comes from the hunks it quotes.
6. **Read-only.** The skill doesn't post, edit, or switch the checkout. `git fetch` is its only write.
