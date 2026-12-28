#!/usr/bin/env python3
"""Takes a loop's lock for this session, or says which session holds it.

Usage: lock.py <lock file> <max age in minutes>
       lock.py --release <lock file>

The lock file is one line, `<session id> <UTC time>`, and the session id comes
from CLAUDE_CODE_SESSION_ID. When the line names another session younger than
the max age, it prints `held by <session> since <time>` and exits 1. Otherwise
it writes this session's line with the current time and exits 0. When that line
replaced another session's, it prints `took over from <session>` first. Every
wake runs it first, so the time in the file is the time of the last wake.

--release deletes the lock when this session holds it, for a loop whose every
wake is a new session. When another session holds it, it prints
`held by <session> since <time>`, leaves the file, and exits 1.
Stdlib only.
"""
import datetime
import os
import sys
from pathlib import Path


USAGE = "usage: lock.py <lock file> <max age in minutes> | lock.py --release <lock file>"


def release(path):
    if not path.exists():
        return 0
    holder, since = path.read_text().split()
    if holder != os.environ["CLAUDE_CODE_SESSION_ID"]:
        print(f"held by {holder} since {since}")
        return 1
    path.unlink()
    return 0


def main(argv):
    if len(argv) != 2:
        sys.exit(USAGE)
    if argv[0] == "--release":
        return release(Path(argv[1]))
    path = Path(argv[0])
    max_age = datetime.timedelta(minutes=int(argv[1]))
    session = os.environ["CLAUDE_CODE_SESSION_ID"]
    now = datetime.datetime.now(datetime.timezone.utc)
    if path.exists():
        holder, since = path.read_text().split()
        if holder != session:
            if now - datetime.datetime.strptime(since, "%Y-%m-%dT%H:%M:%S%z") < max_age:
                print(f"held by {holder} since {since}")
                return 1
            print(f"took over from {holder}")
    path.write_text(f"{session} {now:%Y-%m-%dT%H:%M:%SZ}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
