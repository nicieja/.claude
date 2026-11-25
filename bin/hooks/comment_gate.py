#!/usr/bin/env python3
"""Pre-tool hook that keeps unreviewed comments out of a pushed branch.

It denies `git push`, `gh pr create` and `gh stack submit` when the branch
adds a comment or a lint suppression that /code-uncomment hasn't ruled on.
"Adds" means a line in the diff from the branch's merge base with the default
branch to HEAD. The skill ends by running this file with --record, which
stores a hash of each comment it left in place, in
~/.cache/agent-uncomment/<repo>. A comment written after that run isn't in
the store, so the next push is denied until the skill runs again.

Every other call passes with no output, and so does a push from the default
branch or from a repo with no default branch to compare with.

Usage in a hook config: comment_gate.py
Usage at the end of /code-uncomment: comment_gate.py --record [<repo dir>]
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from outward_guard import PREFIXES, segments, strip_heredocs  # noqa: E402

HASH = {".rb", ".rake", ".gemspec", ".py", ".sh", ".bash", ".zsh", ".ex", ".exs", ".pl", ".tf"}
SLASH = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".go", ".java", ".kt", ".swift", ".rs",
         ".c", ".cc", ".cpp", ".h", ".hpp", ".cs", ".scss", ".php"}
COMMENT = {
    **{ext: re.compile(r"^\s*#(?![!{])") for ext in HASH},
    **{ext: re.compile(r"^\s*(//|/\*)") for ext in SLASH},
    ".erb": re.compile(r"^\s*<%#"),
}
SUPPRESSION = re.compile(r"rubocop:(disable|todo)|eslint-disable|biome-ignore|@ts-ignore|"
                         r"@ts-expect-error|#\s*noqa\b|#\s*type:\s*ignore")
# Lines a tool reads, which the skill's keep list always keeps.
DIRECTIVE = re.compile(r"frozen_string_literal:|^\s*#\s*typed:|-\*-\s*coding|^\s*#\s*syntax=|"
                       r"^\s*//\s*@ts-check|^\s*//go:|^\s*//\s*\+build")
GENERATED = re.compile(r"(^|/)(schema\.rb|structure\.sql|[^/]*_schema\.rb|[^/]*\.lock)$")
STORE = Path.home() / ".cache" / "agent-uncomment"
SHOWN = 5


def git(cwd, *args):
    done = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def store(cwd):
    common = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return STORE / Path(common).parent.name


def digest(text):
    return hashlib.sha1(text.strip().encode()).hexdigest()


def added_comments(cwd, head=("HEAD",)):
    """The comment and suppression lines the branch adds, as (path, text) pairs.

    `head` is what the merge base is compared with: the commit a push sends,
    or nothing, for the working tree the skill has just edited.
    """
    default = git(cwd, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if not default or git(cwd, "rev-parse", "--abbrev-ref", "HEAD") == default.split("/", 1)[1]:
        return []
    base = git(cwd, "merge-base", "HEAD", default)
    if not base:
        return []
    found, path, pattern = [], None, None
    for line in (git(cwd, "diff", "-M", "-U0", base, *head) or "").splitlines():
        if line.startswith("+++ "):
            path = line[6:]
            pattern = None if GENERATED.search(path) else COMMENT.get(Path(path).suffix)
        elif line.startswith("+") and pattern:
            text = line[1:]
            if (pattern.search(text) or SUPPRESSION.search(text)) and not DIRECTIVE.search(text):
                found.append((path, text.strip()))
    return found


def unruled(cwd):
    file = store(cwd)
    kept = set(file.read_text().split()) if file.exists() else set()
    return [(path, text) for path, text in added_comments(cwd) if digest(text) not in kept]


def record(cwd):
    file = store(cwd)
    file.parent.mkdir(parents=True, exist_ok=True)
    kept = set(file.read_text().split()) if file.exists() else set()
    now = {digest(text) for _, text in added_comments(cwd, head=())}
    file.write_text("".join(f"{line}\n" for line in sorted(kept | now)))
    print(f"recorded {len(now)} comment lines for {file.name}")


def publishes(tokens):
    """The directory a publishing command runs in, when `tokens` is one. None otherwise."""
    program, args = os.path.basename(tokens[0]), tokens[1:]
    where = "."
    if program == "git":
        while args and args[0].startswith("-"):
            if args[0] == "-C" and len(args) > 1:
                where = args[1]
            args = args[2:] if args[0] in ("-C", "-c") else args[1:]
        pushing = args[:1] == ["push"] and not {"--delete", "-d", "--dry-run", "-n"} & set(args)
        return where if pushing else None
    if program == "gh" and (args[:2] == ["pr", "create"] or args[:2] == ["stack", "submit"]):
        return where
    return None


def check_shell(command, cwd):
    """The reason to deny `command`, or None."""
    if not re.search(r"\b(git\s.*push|gh\s+(pr\s+create|stack\s+submit))\b", command, re.S):
        return None
    try:
        parts = list(segments(strip_heredocs(command)))
    except ValueError:
        return None
    for tokens in parts:
        while tokens and (tokens[0] in PREFIXES
                          or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", tokens[0])):
            tokens = tokens[1:]
        if not tokens:
            continue
        if tokens[0] == "cd" and len(tokens) > 1:
            cwd = os.path.join(cwd, os.path.expanduser(tokens[1]))
            continue
        where = publishes(tokens)
        if where is None:
            continue
        repo = os.path.join(cwd, os.path.expanduser(where))
        if git(repo, "rev-parse", "--git-dir") is None:
            continue
        open_ = unruled(repo)
        if open_:
            shown = "\n".join(f"  {path}: {text[:100]}" for path, text in open_[:SHOWN])
            more = f"\n  and {len(open_) - SHOWN} more" if len(open_) > SHOWN else ""
            return (f"This branch adds {len(open_)} comment or suppression lines that "
                    f"/code-uncomment hasn't ruled on:\n{shown}{more}\n"
                    "Run /code-uncomment on the branch, commit what it leaves, then push again. "
                    "Its last step records the comments it kept, and this check passes once "
                    "every added comment is recorded.")
    return None


def main():
    if "--record" in sys.argv:
        rest = sys.argv[sys.argv.index("--record") + 1:]
        record(rest[0] if rest else os.getcwd())
        return 0
    event = json.load(sys.stdin)
    if event.get("tool_name") != "Bash":
        return 0
    command = (event.get("tool_input") or {}).get("command", "")
    if isinstance(command, list):
        command = " ".join(command)
    reason = check_shell(command, event.get("cwd") or os.getcwd())
    if reason:
        json.dump({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                          "permissionDecision": "deny",
                                          "permissionDecisionReason": reason}}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
