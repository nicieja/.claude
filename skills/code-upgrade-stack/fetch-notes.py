#!/usr/bin/env python3
"""Fetches what a newer Rails or Ruby changes, from the sources of those exact versions.

Usage: fetch-notes.py rails <from> <to> <dir>
       fetch-notes.py ruby <from> <to> <dir>

A version is a release such as 8.1.4.1, or a minor version such as 8.1, which
means its newest patch. Prereleases don't count. Rails moves one minor version
at a time, so <to> must be in the next one after <from>.

It writes these to <dir>, and prints the facts that a plan starts with:
- For Rails, the upgrade guide's section, every component's changelog, each
  default that load_defaults changes with what it does, and the diff between a
  new app of each version. It prints the minimum Ruby and the new defaults. The
  guides list defaults in one form since 7.0, so an older <to> uses 7.0's list.
- For Ruby, the release notes of each minor version after <from>, up to <to>. It
  prints the libraries that need a line in the Gemfile from now on.

A source that doesn't load stops it, because a plan without that source misses
what only it says. Stdlib only.
"""
import argparse
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAILS = "https://raw.githubusercontent.com/rails/rails/v{}/{}"
RUBY = "https://raw.githubusercontent.com/ruby/ruby/{}/{}"
RAILS_RELEASES = "https://rubygems.org/api/v1/versions/rails.json"
RUBY_RELEASES = "https://cache.ruby-lang.org/pub/ruby/index.txt"
NEW_APP_DIFF = "https://github.com/railsdiff/rails-new-output/compare/v{}...v{}.diff"
COMPONENTS = ("actioncable", "actionmailbox", "actionmailer", "actionpack", "actiontext",
              "actionview", "activejob", "activemodel", "activerecord", "activestorage",
              "activesupport", "railties")
# Seconds without data.
STALLED = 10


def get(url):
    try:
        with urllib.request.urlopen(url, timeout=STALLED) as reply:
            return reply.read().decode()
    except OSError as error:
        sys.exit(f"{url} didn't load: {error}. Fix: run this again. When it still fails, open the "
                 "address and find where the source moved. Don't plan the upgrade without it.")


def parts(version):
    return tuple(int(part) for part in version.split("."))


def minor(version):
    return ".".join(version.split(".")[:2])


def release(asked, releases):
    """The release asked for, or the newest patch when only a minor version is given."""
    matches = [asked] if asked in releases else [v for v in releases if minor(v) == asked]
    if not matches:
        sys.exit(f"{asked} isn't a release. Fix: pick a version up to {max(releases, key=parts)}.")
    return max(matches, key=parts)


def minors_after(old, new, releases):
    """Each minor version after the old release's, up to the new one's."""
    every = sorted({parts(minor(v)) for v in releases})
    return [".".join(map(str, m)) for m in every if parts(minor(old)) < m <= parts(minor(new))]


def section(text, heading, following):
    """The part of the text from the line with the heading to the next line that starts the same way."""
    start = text.find(f"\n{heading}\n")
    if start < 0:
        sys.exit(f"The source has no section '{heading}'. Fix: read it by hand, and update {__file__}.")
    return text[start + 1:].partition(f"\n{following}")[0].strip() + "\n"


def rails(old, new, out):
    releases = [v["number"] for v in json.loads(get(RAILS_RELEASES)) if not v["prerelease"]]
    old, new = release(old, releases), release(new, releases)
    steps = minors_after(old, new, releases)
    if len(steps) != 1:
        ahead = minors_after(old, max(releases, key=parts), releases)
        sys.exit(f"Rails {new} isn't in the next minor version after {old}. Fix: "
                 + (f"upgrade to {ahead[0]} first." if ahead else f"{old} is already in the newest one."))

    sources = {
        "guide": RAILS.format(new, "guides/source/upgrading_ruby_on_rails.md"),
        "configuring": RAILS.format(new if parts(new) >= (7,) else release("7.0", releases),
                                    "guides/source/configuring.md"),
        "gemspec": RAILS.format(new, "rails.gemspec"),
        "diff": NEW_APP_DIFF.format(old, new),
        **{name: RAILS.format(new, f"{name}/CHANGELOG.md") for name in COMPONENTS},
    }
    with ThreadPoolExecutor() as pool:
        text = dict(zip(sources, pool.map(get, sources.values())))

    guide = section(text["guide"], f"Upgrading from Rails {minor(old)} to Rails {minor(new)}",
                    "Upgrading from Rails ")
    defaults = section(text["configuring"], f"#### Default Values for Target Version {minor(new)}",
                       "#### Default Values for Target Version ")
    settings = re.findall(r"^- \[`(.+?)`\]", defaults, re.M)
    explained = "\n".join(section(text["configuring"], f"#### `{name}`", "###") for name in settings)
    changelog = "\n".join(f"# {name}\n\n{text[name].partition('Please check [')[0]}" for name in COMPONENTS)
    (out / "upgrade-guide.md").write_text(guide)
    (out / "defaults.md").write_text(f"{defaults}\n{explained}")
    (out / "changelog.md").write_text(changelog)
    (out / "new-app.diff").write_text(text["diff"])

    floor = re.search(r'required_ruby_version\s*=\s*"(.+)"', text["gemspec"]).group(1)
    print(f"Rails {old} to {new}. It needs Ruby {floor}.\n\n{defaults}")


def ruby_tag(version):
    """Ruby's tags look like v3_4_0 before 4.0, and like v4.0.0 since."""
    return "v" + (version if parts(version) >= (4,) else version.replace(".", "_"))


def bundled_gems(text):
    return {line.split()[0] for line in text.splitlines() if line and not line.startswith("#")}


def ruby(old, new, out):
    releases = re.findall(r"^ruby-(\d+\.\d+\.\d+)\t", get(RUBY_RELEASES), re.M)
    old, new = release(old, releases), release(new, releases)
    steps = minors_after(old, new, releases)
    if not steps:
        sys.exit(f"Ruby {new} isn't in a newer minor version than {old}. Fix: pick a newer <to>.")

    for step in steps:
        (out / f"news-{step}.md").write_text(get(RUBY.format(ruby_tag(f"{step}.0"), "NEWS.md")))
    before, after = (bundled_gems(get(RUBY.format(ruby_tag(v), "gems/bundled_gems"))) for v in (old, new))

    print(f"Ruby {old} to {new}, through {', '.join(steps)}.\n")
    print("Libraries that need a line in the Gemfile now, when the app's own code requires them: "
          + (", ".join(sorted(after - before)) or "none") + ".")
    print("Libraries that Ruby no longer ships: " + (", ".join(sorted(before - after)) or "none") + ".")


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("rails", "ruby"))
    parser.add_argument("old", metavar="from")
    parser.add_argument("new", metavar="to")
    parser.add_argument("dir", type=Path)
    args = parser.parse_args(argv)
    args.dir.mkdir(parents=True, exist_ok=True)
    {"rails": rails, "ruby": ruby}[args.what](args.old, args.new, args.dir)
    print("\nWrote " + ", ".join(str(path) for path in sorted(args.dir.iterdir())))


if __name__ == "__main__":
    main(sys.argv[1:])
