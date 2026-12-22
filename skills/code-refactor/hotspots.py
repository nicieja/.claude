#!/usr/bin/env python3
"""Lists the code in a git repo that a refactor would pay back soonest.

Usage: hotspots.py [path...] [--days 60]

Run it inside the repo. It prints two lists for the paths given, or for the
whole repo, from the commits of the last days:
- Hotspots are files that change often and are long, ranked by commits times
  lines. The subjects of a file's last commits show whether its changes share
  one reason.
- Pairs are files in different directories that keep changing in the same
  commit, which can mean that both encode one rule. A commit that touches more
  than 12 paths doesn't count, because a wide edit pairs everything it touches.
  With paths given, a pair is listed when either file is in them.

Only code files that git tracks now are listed, without tests, so a renamed
file starts its count again under the new name. Stdlib only. Writes nothing.
"""
import argparse
import itertools
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bin/hooks"))
from comment_gate import COMMENT  # noqa: E402

TEST = re.compile(r"(^|/)(tests?|spec|__tests__)/|(^|/)test_[^/]*$|[._-](test|spec)\.[^/]+$")
SHOWN = 15
SUBJECTS = 5
WIDEST_COMMIT = 12
FEWEST_SHARED = 3


def git(*args):
    return subprocess.run(["git", "-c", "core.quotePath=false", *args],
                          stdout=subprocess.PIPE, text=True, check=True).stdout


def is_code(path):
    return Path(path).suffix in COMMENT and not TEST.search(path)


def line_counts():
    """The number of lines in each code file of the repo, by path from its root."""
    rows = (row.rpartition(":") for row in
            git("grep", "--full-name", "-c", "", "--", ":/").splitlines())
    return {path: int(count) for path, _, count in rows if is_code(path)}


def commits(days):
    """The subject and the changed paths of each commit of the last days, newest first."""
    log = git("log", f"--since={days}.days", "--name-only", "--format=%x00%s")
    for entry in log.split("\0")[1:]:
        subject, *paths = entry.splitlines()
        yield subject, [path for path in paths if path]


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="*", default=[":/"])
    parser.add_argument("--days", type=int, default=60)
    args = parser.parse_args(argv)

    lines = line_counts()
    scope = set(git("ls-files", "--full-name", "--error-unmatch", "--", *args.paths).splitlines())
    subjects = {path: [] for path in lines}
    shared = Counter()
    for subject, paths in commits(args.days):
        code = sorted(path for path in paths if path in lines)
        for path in code:
            subjects[path].append(subject)
        if len(paths) <= WIDEST_COMMIT:
            shared.update(pair for pair in itertools.combinations(code, 2)
                          if os.path.dirname(pair[0]) != os.path.dirname(pair[1]))

    hotspots = sorted((path for path in lines if path in scope and subjects[path]),
                      key=lambda path: len(subjects[path]) * lines[path], reverse=True)
    print(f"Hotspots of the last {args.days} days, by commits x lines")
    for path in hotspots[:SHOWN]:
        count = len(subjects[path])
        print(f"  {count * lines[path]}  {path}  ({count} commits x {lines[path]} lines)")
        for subject in subjects[path][:SUBJECTS]:
            print(f"    {subject}")

    pairs = [(pair, count) for pair, count in shared.most_common()
             if count >= FEWEST_SHARED and scope.intersection(pair)]
    print(f"\nPairs that changed together in {FEWEST_SHARED} or more commits")
    for (a, b), count in pairs:
        print(f"  {count}  {a} + {b}")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
