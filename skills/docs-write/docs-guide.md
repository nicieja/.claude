# Docs guide

The page types, the signs that a page mixes two of them, and the rules for what goes on a page. `/docs-write` reads this file on every run.

## Page types

Pick the type by what the reader comes to do, and not by the topic. The same topic can need a concept page and a guide.

| Type | The reader wants to |
| --- | --- |
| index | Find the right page in a folder |
| guide | Get one job done, step by step |
| concept | Understand how a thing fits together, and why it's built that way |
| principles | Learn the rules of an area, and the reason for each |
| lookup | Look up a name they already have, such as an error or a setting |
| checklist | Go through items at one moment, and tell which ones pass |
| decision | Learn why a choice was made, and what would reopen it |
| readme | Learn what a repo or a package is, and get to a first working result |

A README inside a docs folder is an index, whatever its filename suggests. When no type fits, the page usually has two jobs, so split it first.

`LIMITS` in `check-page.py` has the word limits for each type. Read them before you write. They're defaults, and a repo's own limits come first. Meet a limit by moving a second job to its own page or by cutting what the rules below cut. Never meet it by dropping a rule, a reason, or a warning that the reader needs. When a page with one job is still too long, split it where a reader would stop, or report that it can't be split.

## Signs of a second job

| On the page | Where it goes |
| --- | --- |
| Steps, in a page of rules or ideas | A guide |
| Rules that hold for every job in an area, in a guide to one of them | A principles page |
| A table of names or settings, inside an explanation | A lookup page, generated from the code when a script can |
| The case for a choice, and the options that lost | A decision |
| Progress and plans, and words such as "yet" or "for now" | The tracker, or a dated record |
| Paths, signatures, props, and defaults that the code states | Nowhere. The code is their home |
| Detail that only an agent needs while it edits | A doc comment, a check's error message, or a skill |
| A fact that another page also gives | A link to that page |

## What goes on a page

- **Give each fact one home.** Copies drift apart, and the reader can't tell which one is right. Link the home from everywhere else.
- **Leave out what the code states.** The code changes without the page. Write what the code can't say, such as the reason behind it or when to pick one way over another.
- **Describe the present.** A reader wants to know how it works now. What it used to be goes in a dated record, such as a decision or a commit.
- **Say what the page is for in its first line.** A reader who came to the wrong page finds out there.
- **Leave status out of a README.** Nobody updates a README when a milestone is done. Link the page that tracks it.
- **Give each rule its reason.** A reader who knows the reason can handle the case that the rule didn't foresee.
- **Put the list of rules before their detail.** Most readers need only the list.
- **Prefer one real example to a general description.** Take it from the repo, and check that it works.
- **When the page and the code disagree, the code is right.** Fix the page, and say so in the report.

## The reader's brief

Leave out how the page was written, because its real reader won't know either. Fill in this brief for the `reviewer` agent:

```text
You are <the reader>, and you came to <the job>. Start from <path>. You may
open what it links, including code. Open nothing else in the docs, and never
an earlier version of the page from git.

Answer each question. Give the file and the line behind each answer:
1. <question>

Then list:
- what you had to guess, or couldn't find
- each sentence you read twice
- each line that will soon be out of date, such as a count or a status
- each part you skipped because your job didn't need it
```

## The brief for lost content

```text
<path> was rewritten without its author seeing the old version. Read the old
one with `git show HEAD:<path>`, then the new one.

List each license term, warning, reason, and instruction that only the old one
gives. Leave out what is wrong today, and what the code states. For each item,
quote the old line, and say whether another file in the repo states it.
```

## The private check

It makes the templates binding in one repo, without changing the repo's own checks. Write it to `~/.claude/context/<project>/checks/docs-pages`, and make it executable. Set the folder and the pages' extension, and fill `old` from `git ls-files` with the pages that aren't on a template.

```bash
#!/bin/bash
# Refuses a changed docs page that breaks the template for its type.
# Pages in `old` predate the templates. Delete a page's line once it's reworked.
old="
docs/<page>.md
"
failed=0
for file in "$@"; do
  if [ ! -f "$file" ] || grep -qxF "$file" <<<"$old"; then continue; fi
  case "$file" in
    docs/*.md) ~/.claude/skills/docs-write/check-page.py "$file" || failed=1 ;;
    README.md | */README.md) ~/.claude/skills/docs-write/check-page.py --type readme "$file" || failed=1 ;;
  esac
done
exit "$failed"
```

Then add a row for the check to the project's `rules.md`.
