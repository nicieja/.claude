---
name: docs-write
version: 1.0.0
description: |
  Write a docs page or a README, or rework one that is too long or mixes
  several jobs. Starts from the reader's questions and picks one page type:
  index, guide, concept, principles, lookup, checklist, decision, or readme.
  Gathers each fact from the code or the page that owns it, and writes from
  that type's template. A script refuses a page that breaks the template, and
  a fresh reader answers the questions from the result. A repo's own templates
  and docs rules come first. Not for plans, or for wording alone.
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

# Write docs

Write pages that a person can use without reading twice. Each page has one reader and one job, and a template for that job sets its headings and its length. Without a template, an agent puts everything it learned on one page, and the reader has to find the part they came for.

The pages are for people. Detail that only an agent needs goes where the agent runs into it, such as a doc comment or a check's error message.

## Arguments

- `/docs-write <topic>`: write a page about the topic.
- `/docs-write <path>`: rework the page or the README at the path, or write it when it doesn't exist.
- `/docs-write <folder>`: rework the pages in the folder, from one mapping for all of them.
- `/docs-write` (bare): the page under discussion. If there is none, ask once: "Which page should I write?"
- Steers in plain words. A type name, such as "as a guide", sets the type. `--review` / "ask first" stops after Step 2 and waits for the go-ahead.

## Cases for another skill

- A plan for work that isn't built → `/idea-spec`.
- Wording to tighten on a page whose structure is right → `/code-deslop`.
- A look back at finished work → `/work-retrospective`.
- An explanation in the chat, with no page to keep → `/explain`.
- Agent instructions, such as a skill or an `AGENTS.md` → `/self-heal` or `/self-ablate`.

## Instructions

Follow the steps in order. Acting and confirming follow `~/.claude/AGENTS.md` ("When to act and when to confirm"). This skill leaves its edits uncommitted, and it never pushes.

### Step 0: Find the repo's rules

1. **Project-skill check.** Read `~/.claude/context/<project>/resolutions.md` first (`<project>` is the repo directory name). Look for the key `docs-write.readme` when the target is a README, and `docs-write` otherwise. Follow a recorded resolution silently. Without one, scan the project's skills (`<root>/skills/`, `<root>/.claude/skills/`, `<root>/.agents/skills/`, and the plugins that the repo turns on) for one that writes docs. If one does, ask once with AskUserQuestion:
   - **Use the project's skill (Recommended)**: invoke it with the Skill tool and end here.
   - **Use this skill**: continue as normal.
   - **Compose**: this skill's process with the project skill's conventions.

   Append the choice to `resolutions.md` (create it if missing) as `- <the key you looked up> → <choice> (<date>)`, in the format of `~/.claude/context.example/resolutions.md`. Unattended runs never ask. Without a recorded resolution, they skip the work and note the conflict in the report.
2. **The repo's templates and docs rules.** Look for a `TEMPLATE` file or folder under the docs, a style guide, and the docs section of the repo's `AGENTS.md` or `CLAUDE.md`. Follow them, and use this skill's templates only for what they leave out. Tell the user which ones you follow.
3. **Load the guide.** Read `~/.claude/skills/docs-write/docs-guide.md` in full, on every run.

### Step 1: Pick the reader

Write down who reads the page and what they come to do, then the three or four questions they bring. Do this before you open the old page or a source, because they would otherwise set the questions. When the request leaves the reader open, infer one from where the page is. Ask only when two readers would need different pages.

### Step 2: Pick the type and map the page

Pick the type from the guide by the reader's job. A second job is a second page, with a reader and questions of its own. State the type of each page, and its path.

For a rework, read the old page and print the mapping, one line for each section: the page it goes to, or the reason it's cut. Every rule, reason, and warning on the old page has a line. A fact can go to a page that already exists, and that page keeps its format. A page of type readme has no mapping, because Step 3 keeps you from reading the old one.

Continue without waiting. With `--review`, stop here.

### Step 3: Gather the facts

Take each fact from its source, such as the code, a config, or the page that is its home. Read each script that the page tells a person to run, and open each file that it names.

- **For the type readme, never open the old one,** in the tree or in git history. Its stale claims would end up in the new one. A README inside a docs folder is an index, and this rule leaves it out.
- **For any other page, treat the old text as claims to check.** Look for the source of each one. When the source disagrees, the source is right. When a claim has no source, keep it on the page and list it in the report as unsourced, because the page may be its only home.
- **When the reader needs a fact that neither the sources nor the old page gives, report the gap.** Never fill it from memory. What a tool or a framework does is a fact too, so check its docs or run it.

### Step 4: Write

1. Find the files this step will overwrite or delete. Back up each one that has uncommitted changes or isn't tracked, at the path in `~/.claude/AGENTS.md`. Then copy the type's template to the page's path with `cp`. It's the repo's own, or `template-<type>.md` in `~/.claude/skills/docs-write/`. The copy replaces an old README without showing it to you. For any other page, `git show HEAD:<path>` or the backup still has the old text.
2. Fill it in. Keep its headings and their order. Delete each comment, and each optional heading that you don't use.
3. Set `type:` in the front matter. The type readme has none, because the code host would show it as a table. Put the title where the repo puts it, in the front matter or in an H1.
4. Delete the old page when its content moved. Then update the index that lists it, and each link that pointed to it or to one of its headings. Find them with `git grep`. The project's skills and agent docs aren't yours to edit, so keep a heading that one of them links to, with a line that leads to the new page.

### Step 5: Check

1. Run `~/.claude/skills/docs-write/check-page.py <pages>`, with `--type readme` or `--type index` for a README without front matter. When the repo has its own page types, run its check instead.
2. Run the repo's own docs checks, and Vale on each page where it's set up. Fix what they report.
3. When Step 2 made a mapping, go through it again. Each rule, reason, and warning is on its new page, or its cut has a reason.
4. Run each command that the page tells a reader to type, unless it changes something outside the checkout. Stop a server once you've seen its output. Say which commands you didn't run.

### Step 6: Test it on a fresh reader

Do this for a README, a guide, or any rework. Dispatch the `reviewer` agent with the guide's reader brief and the questions from Step 1, one for each page that has its own reader. It sees the page and what it links, and nothing about how you wrote it.

Fix each guess it had to make. When the fact belongs to another page, put it there and link it. Replace a line that would soon be out of date with a link to where that fact is kept. After a fix, send a new reader, up to three rounds in all. After the third, report what is still open and leave the page as that reader saw it.

When the type is readme and the page replaced an old one, dispatch one more `reviewer` with the guide's brief for lost content. You never saw the old README, so only this reader can tell what disappeared with it. Add what the reader from Step 1 needs, and report the rest.

### Step 7: Report

- **Changed**: each page, with its type and its word count by `wc -w`. For a rework, give the old count too. For a README, `git show HEAD:<path> | wc -w` gives it without showing the text.
- **Gaps**: what the reader needs and no source gives.
- **Unsourced**: each claim you kept from the old page without a source.
- **Reader**: the rounds it took, and what the last reader still had to guess.
- **Check**: each cut that a reader could miss, and each place where the old page and the code disagreed. For a README, add what only the old one said.
- **Undo**: `git restore <files>`, or `cp <backup> <file>` for a file that you backed up. Add `rm <new pages>`.

When the repo doesn't check its page types, and `~/.claude/context/<project>/checks/docs-pages` doesn't exist, offer the guide's private check in one line. Write it after a yes. Record a no in `resolutions.md` as `- docs-write.check → personal; don't offer the private docs check. (<date>)`, and don't offer it again. When the check exists, delete each reworked page from its `old` list.

## Key Rules

1. **Each page has one reader and one job.** A second job is a second page.
2. **Start from the template,** the repo's own when it has one.
3. **Never open the repo's or the package's README that you're replacing.**
4. **Report a fact without a source.** Never fill a gap from memory.
5. **Meet a limit by splitting or cutting, never by dropping a rule or its reason.**
6. **A fresh reader decides whether it works,** and the author doesn't.
