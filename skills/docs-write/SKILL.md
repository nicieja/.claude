---
name: docs-write
version: 1.0.0
description: |
  Plan and write docs, from one page or a README to a repo's whole set. Also
  reworks docs that are too long or mix several jobs. Starts from what the docs
  are for, who is most likely to read them, and what that reader can't get
  anywhere else. A page that only repeats what they know isn't written. Each
  page gets one type: index, guide, concept, principles, lookup, checklist,
  decision, or readme. Gathers each fact from the code or the page that owns
  it, and writes from that type's template. A script refuses a page that breaks
  the template, and a fresh reader rules Keep, Shorten, or Delete on each one. A
  repo's own templates and docs rules come first. Not for work plans, or for
  wording alone.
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

Write pages that tell a person something new, and that they can use without reading twice. An agent that starts from a repo's contents writes a page for each part it finds, and explains what the reader already knows. So decide first what the docs are for, who comes to read them, and what they can't get anywhere else.

Each page then has one reader and one job, and a template for that job sets its headings and its length. Without a template, an agent puts everything it learned on one page, and the reader has to find the part they came for.

The pages are for people. Detail that only an agent needs goes where the agent runs into it, such as a doc comment or a check's error message.

## Arguments

- `/docs-write <topic>`: write a page about the topic.
- `/docs-write <path>`: rework the page or the README at the path, or write it when it doesn't exist.
- `/docs-write <folder>`: write a set of docs for the folder or the repo from one brief. When it already has pages, rework them from one mapping for all of them.
- `/docs-write` (bare): the page under discussion. If there is none, ask once: "Which page should I write?"
- Steers in plain words. A type name, such as "as a guide", sets the type. `--review` / "ask first" stops after Step 2 and waits for the go-ahead. A set of docs and a repo's main README stop there anyway.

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

### Step 1: Write the brief

The brief says what the docs are for, and it comes before any list of what the repo contains. In plan mode, the brief is the plan.

**For one page,** write down who reads it, what they already know, and what they come to do. Then write the three or four questions they bring, and the page's point. Do this before you open the old page or a source, because they would otherwise set the questions. When the request leaves the reader open, infer one from where the page is. Ask only when two readers would need different pages. Then run the guide's page test on it.

**For a set of docs, or a repo's main README,** write these parts in order. Finish the first two before you open anything in the repo. When `~/.claude/context/<project>/decisions.md` has an entry for the docs, take the purpose, the reader, and the unit from it.

1. **Purpose.** What should be different because these docs exist, and for whom. One owner wants people to adopt a tool, and another wants a new teammate to deploy in their first week. Only the owner knows, so when the request doesn't say, ask once, and confirm the reader in the same question.
2. **Reader.** The person most likely to use this. To find them, ask who would want this, and which tools that person must already use every day. List what they know, because the docs leave all of it out. Don't write for the least experienced person who could find the page. They have better places to learn the basics, and the reader you want would leave.
3. **What only this has.** Now read the repo for its ideas, such as what it believes, what it does differently, and which problem made its author build it. Leave a README that you're replacing closed. Look at its closest alternatives, and rank the ideas from rare to common.
4. **Unit.** What one page of this set is, such as one idea with its evidence, or one situation the reader is in. A part of the repo, such as a folder or a feature, is a unit only on a lookup page.
5. **Pages.** One line for each, with its path and type. Add its point, which is the sentence its reader would repeat to a colleague. Run the guide's page test on each one. Then go through the repo's parts once, for an idea you missed, and expect most parts to have no page.

Then write the three or four questions that the reader brings to each page.

### Step 2: Pick the type and map the page

Pick the type from the guide by the reader's job. A second job is a second page, with a reader and questions of its own. State the type of each page, and its path.

For a rework, read the old page and print the mapping, one line for each section: the page it goes to, or the reason it's cut. Every rule, reason, and warning on the old page has a line. A fact can go to a page that already exists, and that page keeps its format. A page of type readme has no mapping, because Step 3 keeps you from reading the old one.

For one page, continue without waiting, unless `--review` is on. For a set of docs or a repo's main README, show the brief and wait for the go-ahead. Show the point of each page, because a title doesn't tell the user what the page will say. After the yes, record the purpose, the reader, and the unit as one entry in `~/.claude/context/<project>/decisions.md`, in the format of `~/.claude/context.example/decisions.md`. An unattended run continues, and puts the brief under **Check**.

### Step 3: Gather the facts

Take each fact from its source, such as the code, a config, or the page that is its home. Read each script that the page tells a person to run, and open each file that it names.

- **For the type readme, never open the old one,** in the tree or in git history. Its stale claims would end up in the new one. A README inside a docs folder is an index, and this rule leaves it out.
- **For any other page, treat the old text as claims to check.** Look for the source of each one. When the source disagrees, the source is right. When a claim has no source, keep it on the page and list it in the report as unsourced, because the page may be its only home.
- **Advice needs a source too.** Compare each warning and recommendation with what the repo tells people to do. When the repo says the opposite, the repo is right, and your opinion goes in the report.
- **Take a guide's situation from real use.** Find out when people use the thing, and the words they ask for it with. Look in the issues, in support questions, or in the owner's own requests (`~/.claude/bin/transcripts.py search '<regex>' --days 60`). Leave anything private from there off the page.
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

Do this for a README, a guide, a new set, or any rework. Dispatch the `reviewer` agent with the guide's reader brief, the reader from Step 1 with what they know, and the questions, one for each page that has its own reader. It sees the page and what it links, and nothing about how you wrote it.

Act on its verdicts first. A page it would delete goes, unless you can say what the reader missed. For a SHORTEN, cut what it already knew and what it skipped, then look at what is left. When that's only a few lines, move them to another page and delete this one. Readers seldom ask for DELETE, because nearly every page has one new line. Then fix each guess it had to make, and reword a line before you add one, because each added line is one more to read. When the fact belongs to another page, put it there and link it. Replace a line that would soon be out of date with a link to where that fact is kept. After a fix, send a new reader, up to three rounds in all. After the third, report what is still open and leave the page as that reader saw it.

When the type is readme and the page replaced an old one, dispatch one more `reviewer` with the guide's brief for lost content. You never saw the old README, so only this reader can tell what disappeared with it. Add what the reader from Step 1 needs, and report the rest.

### Step 7: Report

- **Changed**: each page, with its type and its word count by `wc -w`. For a rework, give the old count too. For a README, `git show HEAD:<path> | wc -w` gives it without showing the text.
- **Gaps**: what the reader needs and no source gives.
- **Unsourced**: each claim you kept from the old page without a source.
- **Reader**: the last verdict on each page and the number of rounds. Add what that reader still had to guess.
- **Check**: each cut that a reader could miss, and each place where the old page and the code disagreed. For a README, add what only the old one said.
- **Undo**: `git restore <files>`, or `cp <backup> <file>` for a file that you backed up. Add `rm <new pages>`.

When the user rejects a page or a line, find the part of the brief that allowed it, and correct that first. Then judge every page against the brief again before you reply, because the line they quoted is rarely the only one. When the purpose, the reader, or the unit changed, update the entry in `decisions.md`.

When the repo doesn't check its page types, and `~/.claude/context/<project>/checks/docs-pages` doesn't exist, offer the guide's private check in one line. Write it after a yes. Record a no in `resolutions.md` as `- docs-write.check → personal; don't offer the private docs check. (<date>)`, and don't offer it again. When the check exists, delete each reworked page from its `old` list.

## Key Rules

1. **Start from what the docs are for,** and never from what the repo contains.
2. **Write for the person most likely to use this.** Leave out what they know, and what one search would tell them.
3. **Write a page only when it has something its reader can't get anywhere else.**
4. **Each page has one reader and one job.** A second job is a second page.
5. **Start from the template,** the repo's own when it has one.
6. **Never open the repo's or the package's README that you're replacing.**
7. **Report a fact without a source.** Never fill a gap from memory.
8. **Meet a limit by splitting or cutting, never by dropping a rule or its reason.**
9. **A fresh reader decides whether it works, and whether it stays.** The author doesn't.
10. **A rejected line is a fault in the brief.** Fix the brief, then recheck every page.
