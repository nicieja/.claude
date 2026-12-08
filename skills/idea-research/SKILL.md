---
name: idea-research
version: 1.0.0
description: |
  Research a question exhaustively on the web, and treat each claim found as
  false until it can be derived or tested. It writes a prior answer before
  searching and searches both sides until no new arguments appear. Then it
  rules on every claim the answer rests on. The report leads with the agent's own
  conclusion, and sources appear as inspiration, never as proof.
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
  - WebSearch
  - Agent
---

# Research

Search the web thoroughly, then distrust it. Assume what you read is false.
That covers blogs, docs, papers, top answers, the consensus, and your own
first guess. A claim gets belief only from reasoning you can lay out or a
check you can run. Repetition across sources counts for nothing, since sources
often copy each other.

What you read is still useful. Take framings, mechanisms, counterexamples,
and questions you hadn't thought to ask. The output is your own conclusion,
reached by thinking the problem through, and the sources are what you thought
with.

## Arguments

- `/idea-research <question>`: the question or problem, in words.
- `/idea-research <path>`: a file that states the problem, such as a plan or a doc.
- `/idea-research` with no arguments: ask once, "What should I research?", and wait.

## Cases for another skill

- A summary of what the sources say goes to `deep-research`.
- Grilling a claim the user holds goes to `/idea-challenge`.
- A question that running something would settle goes to `/idea-prototype`.

## Instructions

Follow the steps in order.

### Step 1: Frame before searching

Restate the problem in your own words, and state what a good answer has to
decide. Then write your prior answer and the reasons behind it, before you
read anything. The report compares the final answer with this prior, so the
user can see how far the sources moved you.

### Step 2: Search exhaustively

Write queries for the supporting case and for the opposing case. Add queries
for critics, primary sources, old and recent work, and adjacent fields that
faced the same problem. Use WebSearch in `extended` mode for hard, niche, or
recent topics. Read the full pages through the web-fetch agent, because a
snippet drops the conditions a claim depends on.

Stop when new searches bring no new arguments, even if they still bring new
sources.

### Step 3: Interrogate the claims

List the claims the answer rests on. For each one, record:

- Who gains if people believe it.
- What evidence would refute it, and whether that evidence exists.
- Whether you can derive or test it yourself. Arithmetic, a small script in
  the scratchpad, reading the code, and a first-principles argument all count.

Mark each claim with one label:

- **derived**: you reasoned it out yourself.
- **tested**: you checked it yourself.
- **sourced**: someone else measured it, and you read their study or dataset
  in full. Check that the method supports the claim. Look at the sample and at
  whether the design shows correlation or cause. Look for what the authors
  didn't control for, and note any limits in the claims table.
- **unsupported**: nothing you could check backs it. A claim you saw only in a
  snippet or a summary is unsupported, and so is one that many sources repeat
  and none support.
- **refuted**: the evidence shows it's false.

### Step 4: Reason it out

Build the answer from the derived, tested, and sourced claims plus your own
reasoning. A sourced claim weighs less than one you derived or tested. Leave
unsupported claims out of the chain of reasoning. At each point where
you disagree with the consensus, state whether you found a flaw in it or
missed something. Add the evidence that would tell the two apart.

## Report

1. **Conclusion.** A few sentences with a confidence level.
2. **Reasoning.** The chain from claims to conclusion, step by step.
3. **Claims.** A table of each key claim, its status, and the check behind
   that status.
4. **Departures.** Where the conclusion departs from the sources, and why.
5. **Prior.** What you believed in Step 1, and how far it moved.
6. **Open questions.** What you couldn't settle, and the evidence that would
   change the answer.

Mark each claim measured, inferred, or guessed, in the same sentence. Cite
sources as inspiration, never as proof.
