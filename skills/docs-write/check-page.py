#!/usr/bin/env python3
"""Refuses a docs page that breaks the template for its type.

Usage: check-page.py [--type TYPE] <file>...

A page's type is the `type:` line in its front matter. --type gives it for
files that have no front matter, such as a README. Each failure prints as
`path:line: problem. Fix: ...`, and the exit code is 1 when anything fails:
- the type is missing or unknown
- a heading that template-<type>.md requires is missing. A template's heading
  is required unless it's a <placeholder> or the comment under it starts with
  "Optional"
- the page, or a block in it, has more words than LIMITS allows. Code blocks
  and HTML comments don't count
- an inline link with a relative path points to a file that doesn't exist
- the first paragraph describes the page, as in "This page explains"

Stdlib only. Writes nothing.
"""
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

LIMITS = {
    "index": {"page": 500, "paragraph": 60, "list item": 25, "table cell": 25},
    "guide": {"page": 800, "paragraph": 60, "list item": 60, "table cell": 75},
    "concept": {"page": 1200, "paragraph": 60, "list item": 60, "table cell": 75},
    "principles": {"page": 800, "paragraph": 60, "list item": 40, "table cell": 75},
    "lookup": {"paragraph": 60, "list item": 60, "table cell": 75},
    "checklist": {"page": 900, "section": 120, "paragraph": 60, "list item": 60, "table cell": 75},
    "decision": {"page": 1000, "paragraph": 60, "list item": 60, "table cell": 25},
    "readme": {"page": 800, "paragraph": 60, "list item": 60, "table cell": 75},
}

TYPE = re.compile(r"""type:\s*["']?([\w-]+)""")
# A comment, or a code span, which may show "<!--" as text.
COMMENT = re.compile(r"`[^`\n]*`|<!--.*?-->", re.S)
QUOTE = re.compile(r"^\s*(?:>\s?)+")
# A code block may open on a list item's line.
FENCE = re.compile(r"\s*(?:(?:[-*+]|\d+[.)])\s+)?(`{3,}(?=[^`]*$)|~{3,})(.*)")
HEADING = re.compile(r"#{1,6}\s")
ITEM = re.compile(r"\s*(?:[-*+]|\d+[.)])\s+")
TABLE_RULE = re.compile(r"\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)+\|?\s*$")
CELL_BREAK = re.compile(r"(?<!\\)\|")
CODE_SPAN = re.compile(r"`[^`]*`")
OPENER = re.compile(r"(?:this|these) (?:page|guide|document|doc|section|article)s? "
                    r"(?:explain|cover|describe|list|show|walk|tell|collect|is about|are about)", re.I)
# The target may contain a pair of parentheses, as in app/(marketing)/page.tsx.
LINK = re.compile(r"""\]\((?!<)((?:[^()\s]|\([^()\s]*\))+)(?:\s+"[^"]*")?\)""")
# A URL, an anchor on the same page, or an address on the docs site.
NOT_RELATIVE = re.compile(r"[a-z][a-z+.-]*:|[#/]", re.I)


def template(kind):
    return Path(__file__).resolve().parent / f"template-{kind}.md"


def required_headings(kind):
    lines = [line for line in template(kind).read_text(encoding="utf-8").splitlines() if line]
    return [line for line, below in zip(lines, lines[1:] + [""])
            if line.startswith("## ") and not line.startswith("## <")
            and not below.startswith("<!-- Optional")]


def split_front_matter(lines):
    """The front matter's lines, and the number of lines before the body."""
    if lines[:1] != ["---"] or "---" not in lines[1:]:
        return [], 0
    end = lines.index("---", 1)
    return lines[1:end], end + 1


def prose(text, skip):
    """The text of each line after the first `skip`, by line number, without code blocks."""
    kept = {}
    opening = None
    for n, line in enumerate(text.splitlines(), 1):
        line = QUOTE.sub("", line, count=1)
        fence = FENCE.match(line)
        if opening is None and fence:
            opening = fence.group(1)
        elif opening is None:
            if n > skip:
                kept[n] = line
        elif fence and fence.group(1).startswith(opening) and not fence.group(2).strip():
            opening = None
    return kept


def without_comments(text):
    """The text with its comments blanked, on the same line numbers."""
    return COMMENT.sub(lambda m: "\n" * m.group().count("\n") if m.group().startswith("<!--")
                       else m.group(), text)


def blocks(lines):
    """Each heading, paragraph, list item, and table cell, as [line, kind, text]."""
    found = []
    in_table = False
    for n, line in lines.items():
        continues = lines.get(n - 1, "").strip() != ""
        in_table = in_table and continues and "|" in line
        opens_table = "|" in line and TABLE_RULE.match(lines.get(n + 1, ""))
        if not line.strip():
            continue
        if not in_table and HEADING.match(line):
            found.append([n, "heading", line.strip()])
        elif in_table or opens_table:
            in_table = True
            row = line.strip().removeprefix("|")
            found += [[n, "table cell", cell] for cell in CELL_BREAK.split(row)]
        elif ITEM.match(line):
            found.append([n, "list item", ITEM.sub("", line, count=1)])
        elif continues and found[-1][1] in ("paragraph", "list item"):
            found[-1][2] += " " + line
        else:
            found.append([n, "paragraph", line])
    return found


def words(text):
    return sum(any(char.isalnum() for char in word) for word in LINK.sub("]", text).split())


def sizes(found):
    """The word count of the page, and of each section and block, as [line, what, count]."""
    page = [1, "page", 0]
    section = [1, "section", 0]
    counted = [page]
    for n, kind, text in found:
        count = words(text)
        page[2] += count
        if text.startswith("## ") and kind == "heading":
            section = [n, "section", 0]
            counted.append(section)
            continue
        section[2] += count
        if kind != "heading":
            counted.append([n, kind, count])
    return counted


def problems(path, kind):
    """Each problem with the page at the path, as (line, problem, fix)."""
    text = path.read_text(encoding="utf-8")
    front, skip = split_front_matter(text.splitlines())
    kind = kind or next((m.group(1) for m in map(TYPE.match, front) if m), None)
    if kind not in LIMITS:
        yield (1, f"the type is {kind!r}" if kind else "the front matter has no type",
               f"set `type:` to one of {', '.join(LIMITS)}, and follow {template('<type>')}")
        return

    lines = prose(without_comments(text), skip)
    found = blocks(lines)
    headings = {text for _, block, text in found if block == "heading"}
    for heading in required_headings(kind):
        if heading not in headings:
            yield (1, f"type {kind} needs the heading `{heading}`",
                   f"add it, with what {template(kind)} says goes under it")
    first = next((block for block in found if block[1] != "heading"), None)
    if first and OPENER.match(first[2]):
        yield (first[0], "the first line describes the page",
               "open with the idea itself, or with what the reader has at the end")
    for n, what, count in sizes(found):
        most = LIMITS[kind].get(what)
        if most and count > most:
            yield (n, f"the {what} has {count} words, and type {kind} allows {most}",
                   "cut what the reader doesn't need, or move a second job to a page of its own type")
    for n, line in lines.items():
        for target in LINK.findall(CODE_SPAN.sub("", line)):
            if NOT_RELATIVE.match(target):
                continue
            if not (path.parent / unquote(re.split("[?#]", target)[0])).exists():
                yield n, f"the link to {target} points to no file", "correct the path, or drop the link"


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--type", choices=LIMITS)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args(argv)
    failed = False
    for path in args.files:
        for line, problem, fix in sorted(problems(path, args.type)):
            print(f"{path}:{line}: {problem}. Fix: {fix}.")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
