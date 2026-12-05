#!/usr/bin/env python3
"""Run a blinded ablation eval of a repo's agent-facing text.

  ablate.py inventory <repo>    list agent-facing files and other markdown, with bytes
  ablate.py setup <spec>        pre-register the spec, and commit one tree per task and condition
  ablate.py run <spec>          run the replicates not yet run, or rerun --redo <id>...
  ablate.py audit <spec>        which text files each replicate opened, and leaks
  ablate.py blind <spec>        write each diff with identifying text removed
  ablate.py judge <spec>        grade each blinded diff with the judge model
  ablate.py score <spec>        medians, probe pass rates, and a verdict per rule

The spec's directory is the run directory, and every output goes there:
prereg.json, setup.json, key.json, audit.json, runs/<id>/, blind/<id>.patch,
judge/<id>.json.

Spec (JSON). Paths in `replace` and `probes` are relative to the run directory.

  {
    "repo": "/abs/path/to/repo",
    "text_commit": "<sha with the agent text under test>",
    "text_files": ["CLAUDE.md", ".claude/skills/deploy/SKILL.md"],
    "place": {},
    "conditions": {
      "A": {"drop": [], "replace": {}},
      "B": {"drop": [".claude/skills/deploy/SKILL.md"], "replace": {}},
      "C": {"drop": [".claude/skills/deploy/SKILL.md"],
            "replace": {"CLAUDE.md": "minimal-root.md"}}
    },
    "tasks": [{
      "name": "retry-export",
      "commit": "<sha the task starts from>",
      "prompt": "The CSV export drops rows when ...",
      "rubric": "0-10. 4 for ..., 3 for ..., 3 for ...",
      "probes": "probes/retry-export",
      "probe_command": "python -m pytest -q test_probe_export.py",
      "probe_points": 4
    }],
    "replicates": 3,
    "runner_model": "sonnet",
    "judge_model": "opus",
    "allowed_tools": ["Edit", "Write", "Bash(python -m pytest *)"],
    "prune_rule": {"order": ["C", "B", "A"], "margin": 2}
  }

A tree has the task commit's code, the text_commit's version of text_files, no
other agent-facing markdown, and its condition's drops and replacements. Then
`place` moves directories to where Claude Code loads them, such as
{"skills/": ".claude/skills/"} for a library that keeps skills at the top level.

Each replicate runs in a new repo under $TMPDIR, outside the home directory,
built from `git archive` of its tree, so it has no history to read the dropped
text or the task's real fix from. A repo under ~ would load ~/.claude/CLAUDE.md
as an ancestor's memory. The runner is `claude -p --setting-sources
project,local --strict-mcp-config --add-dir <repo>`. The probes are copied in
only after the runner exits. A replicate's score is the judge's rubric score,
plus probe_points when its probe command exits 0.

The prune rule keeps the smallest text set unless a larger one earns its keep:
start from the first condition in `order` and move to each next one only when
its pooled median is at least `margin` above the condition chosen so far.

`setup` records the hash of the spec, the probes, and the replacement files.
`run` and `score` refuse when any of them changed. `score` also refuses until
`audit` has run on the current replicates and found no leaks. Trees are kept
under refs/ablate/<run>/; delete them with
`git for-each-ref --format='%(refname)' refs/ablate | xargs -n1 git update-ref -d`.

Stdlib only. Writes to the run directory, the repo's refs/ablate/, and $TMPDIR.
"""
import argparse
import hashlib
import json
import re
import secrets
import shutil
import statistics
import subprocess
import tempfile
from pathlib import Path

ROOT_FILES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", "copilot-instructions.md"}
AGENT_DIRS = {".claude", ".agents", ".cursor", "skills", "commands", "agents"}
TEXT_SUFFIXES = {".md", ".mdc"}
USER_CLAUDE = Path.home() / ".claude"


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True,
                          text=True, check=True).stdout


def is_agent_file(path):
    p = Path(path)
    return p.name in ROOT_FILES or (p.suffix in TEXT_SUFFIXES and bool(AGENT_DIRS & set(p.parts[:-1])))


def placed(path, place):
    for src, dest in place.items():
        if path.startswith(src):
            return dest + path[len(src):]
    return path


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, indent=2) + "\n")


def sha256(*paths):
    h = hashlib.sha256()
    for path in paths:
        root = Path(path)
        files = sorted(p for p in root.rglob("*") if p.is_file()) if root.is_dir() else [root]
        for f in files:
            h.update(str(f.relative_to(root) if root.is_dir() else f.name).encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


def load(spec_path):
    spec_path = Path(spec_path).resolve()
    run_dir = spec_path.parent
    spec = json.loads(spec_path.read_text())
    conds = spec["conditions"]
    problems = []
    if spec["runner_model"] == spec["judge_model"]:
        problems.append("runner_model and judge_model must differ")
    for name, cond in conds.items():
        if not set(cond["drop"]) <= set(spec["text_files"]):
            problems.append(f"condition {name} drops files outside text_files: {sorted(set(cond['drop']) - set(spec['text_files']))}")
        problems += [f"condition {name}: replacement {src} doesn't exist" for src in cond["replace"].values() if not (run_dir / src).is_file()]
    for src in spec["place"]:
        if not any(p.startswith(src) for p in spec["text_files"]):
            problems.append(f"place source {src} matches no text_files entry")
    if sorted(spec["prune_rule"]["order"]) != sorted(conds):
        problems.append(f"prune_rule order must list each condition once: {sorted(conds)}")
    for task in spec["tasks"]:
        if not (run_dir / task["probes"]).is_dir():
            problems.append(f"task {task['name']}: probes directory {task['probes']} doesn't exist")
        if not (isinstance(task["probe_points"], int) and task["probe_points"] >= 0):
            problems.append(f"task {task['name']}: probe_points must be a whole number")
    if not (isinstance(spec["replicates"], int) and spec["replicates"] > 0):
        problems.append("replicates must be a positive whole number")
    if problems:
        raise SystemExit("spec:\n  " + "\n  ".join(problems))
    return spec, run_dir


def prereg_hash(spec, run_dir, spec_path):
    sources = [src for c in spec["conditions"].values() for src in c["replace"].values()]
    return sha256(spec_path, *(run_dir / t["probes"] for t in spec["tasks"]), *(run_dir / s for s in sources))


def require_prereg(spec, run_dir, spec_path):
    if read_json(run_dir / "prereg.json")["sha256"] != prereg_hash(spec, run_dir, spec_path):
        raise SystemExit("the spec, a probe, or a replacement file changed after setup, so the run isn't pre-registered. Start a new run directory.")


def worktree_root(run_dir):
    root = Path(tempfile.gettempdir()).resolve() / "agent-ablate" / run_dir.name
    if root.is_relative_to(Path.home()):
        raise SystemExit(f"{root} is under {Path.home()}, where runs would load ~/.claude/CLAUDE.md. Set TMPDIR outside it.")
    return root


def inventory(repo):
    files = git(repo, "ls-files").splitlines()
    agent = [p for p in files if is_agent_file(p)]
    other = [p for p in files if p.endswith(".md") and p not in agent]
    for title, paths in (("agent-facing", agent), ("other markdown", other)):
        total = 0
        print(f"== {title}")
        for p in paths:
            size = (Path(repo) / p).stat().st_size
            total += size
            print(f"{size:8d}  {p}")
        print(f"{total:8d}  total, {len(paths)} files\n")


def setup(spec, run_dir, spec_path):
    if (run_dir / "key.json").exists():
        raise SystemExit("replicates already exist for this run. Start a new run directory.")
    write_json(run_dir / "prereg.json", {"sha256": prereg_hash(spec, run_dir, spec_path)})
    repo, root, place = spec["repo"], worktree_root(run_dir), spec["place"]
    commits = {}
    for task in spec["tasks"]:
        commits[task["name"]] = {}
        for name, cond in spec["conditions"].items():
            wt = root / f"setup-{secrets.token_hex(3)}"
            git(repo, "worktree", "add", "-q", "--detach", str(wt), task["commit"])
            stale = [p for p in git(wt, "ls-files").splitlines() if is_agent_file(p) and p not in spec["text_files"]]
            if stale:
                git(wt, "rm", "-q", *stale)
            git(wt, "checkout", spec["text_commit"], "--", *spec["text_files"])
            if cond["drop"]:
                git(wt, "rm", "-q", *cond["drop"])
            for dest, src in cond["replace"].items():
                (wt / dest).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(run_dir / src, wt / dest)
            for src, dest in place.items():
                if (wt / src).exists():
                    (wt / dest).parent.mkdir(parents=True, exist_ok=True)
                    git(wt, "mv", src.rstrip("/"), dest.rstrip("/"))
            git(wt, "add", "-A")
            git(wt, "-c", "user.name=ablate", "-c", "user.email=ablate@localhost",
                "commit", "-q", "--allow-empty", "-m", "ablate")
            sha = git(wt, "rev-parse", "HEAD").strip()
            git(repo, "update-ref", f"refs/ablate/{run_dir.name}/{task['name']}/{name}", sha)
            git(repo, "worktree", "remove", "--force", str(wt))
            commits[task["name"]][name] = sha
    write_json(run_dir / "setup.json", commits)
    print(json.dumps(commits, indent=2))


def fresh_repo(repo, sha, dest):
    """A one-commit repo with the tree at sha, sharing no objects or refs with repo."""
    dest.mkdir(parents=True)
    archive = subprocess.run(["git", "-C", str(repo), "archive", sha], capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(dest)], input=archive, check=True)
    git(dest, "init", "-q", "--template=")
    git(dest, "add", "-A")
    git(dest, "-c", "user.name=dev", "-c", "user.email=dev@localhost", "commit", "-q", "-m", "init")
    return git(dest, "rev-parse", "HEAD").strip()


def run(spec, run_dir, spec_path, redo):
    require_prereg(spec, run_dir, spec_path)
    commits = read_json(run_dir / "setup.json")
    key_path = run_dir / "key.json"
    if not key_path.exists():
        write_json(key_path, {secrets.token_hex(3): {"task": t["name"], "condition": c, "done": False}
                              for t in spec["tasks"] for c in spec["conditions"] for _ in range(spec["replicates"])})
    key = read_json(key_path)
    for rid in redo:
        key[rid]["done"] = False
        for stale in (run_dir / "blind" / f"{rid}.patch", run_dir / "judge" / f"{rid}.json"):
            stale.unlink(missing_ok=True)
    write_json(key_path, key)
    pending = [rid for rid, entry in key.items() if not entry["done"]]
    if not pending:
        raise SystemExit("every replicate has run. Rerun some with --redo <id>..., or start a new run directory.")
    tasks = {t["name"]: t for t in spec["tasks"]}
    root = worktree_root(run_dir)
    for rid in pending:
        entry = key[rid]
        task = tasks[entry["task"]]
        out = run_dir / "runs" / rid
        out.mkdir(parents=True, exist_ok=True)
        wt = root / rid
        shutil.rmtree(wt, ignore_errors=True)
        base = fresh_repo(spec["repo"], commits[entry["task"]][entry["condition"]], wt)
        print(f"{rid}: running", flush=True)
        with open(out / "transcript.jsonl", "w") as fh:
            subprocess.run(["claude", "-p", task["prompt"], "--model", spec["runner_model"],
                            "--setting-sources", "project,local", "--strict-mcp-config",
                            "--add-dir", str(wt), "--output-format", "stream-json", "--verbose",
                            "--permission-mode", "acceptEdits",
                            "--allowedTools", *spec["allowed_tools"]],
                           cwd=wt, stdin=subprocess.DEVNULL, stdout=fh, check=True)
        denied = [d["tool_input"] for d in read_result(out / "transcript.jsonl")["permission_denials"]]
        if denied:
            raise SystemExit(f"{rid}: the runner was denied {len(denied)} tool calls, so this replicate measured the "
                             f"permissions, not the text. Widen allowed_tools in a new run directory. Denied: {denied[:3]}")
        git(wt, "add", "-A")
        (out / "diff.patch").write_text(git(wt, "diff", "--cached", base))
        shutil.copytree(run_dir / task["probes"], wt, dirs_exist_ok=True)
        probe = subprocess.run(task["probe_command"], shell=True, cwd=wt, capture_output=True, text=True)
        write_json(out / "probe.json", {"exit": probe.returncode, "output": (probe.stdout + probe.stderr)[-4000:]})
        shutil.rmtree(wt)
        key[rid]["done"] = True
        write_json(key_path, key)
        print(f"{rid}: probe exit {probe.returncode}")


def read_transcript(path):
    """Return the session's init record and its (tool name, input) calls."""
    init, calls = None, []
    for line in open(path):
        rec = json.loads(line)
        if rec.get("type") == "system" and rec.get("subtype") == "init":
            init = rec
        elif rec.get("type") == "assistant":
            calls += [(b["name"], b["input"]) for b in rec["message"]["content"] if b.get("type") == "tool_use"]
    return init, calls


def read_result(path):
    return next(r for r in map(json.loads, open(path)) if r.get("type") == "result")


def user_level_names():
    """Skill, agent, and command names that only user settings would load."""
    return ({p.name for p in (USER_CLAUDE / "skills").glob("*") if (p / "SKILL.md").exists()}
            | {p.stem for p in (USER_CLAUDE / "agents").glob("*.md")}
            | {p.stem for p in (USER_CLAUDE / "commands").glob("*.md")})


def audit(spec, run_dir):
    key_path = run_dir / "key.json"
    key = read_json(key_path)
    user_names = user_level_names()
    text = {p: placed(p, spec["place"]) for p in spec["text_files"]}
    leaks, opened_by_cond, present_by_cond = {}, {}, {}
    for rid, entry in sorted(key.items(), key=lambda kv: (kv[1]["task"], kv[1]["condition"])):
        cond = spec["conditions"][entry["condition"]]
        present = {p for p in spec["text_files"] if p not in cond["drop"]}
        own = {Path(text[p]).parent.name for p in present if text[p].endswith("SKILL.md")}
        init, calls = read_transcript(run_dir / "runs" / rid / "transcript.jsonl")
        found = []
        loaded = {n for n in init["skills"] + init["agents"] + init["slash_commands"]
                  if (n in user_names or ":" in n) and n not in own}
        if loaded:
            found.append(f"user settings loaded: {sorted(loaded)[:6]}")
        if init["mcp_servers"]:
            found.append(f"MCP servers loaded: {[s['name'] for s in init['mcp_servers']]}")
        opened = set()
        for name, inp in calls:
            blob = json.dumps(inp)
            if spec["repo"] in blob:
                found.append(f"{name} touched the source repo: {blob[:120]}")
            if name == "Skill":
                opened |= {p for p in present if f"/{inp['skill']}/" in f"/{text[p]}"}
            opened |= {p for p in spec["text_files"] if text[p] in blob}
        dropped = opened & set(cond["drop"])
        if dropped:
            found.append(f"opened files its condition drops: {sorted(dropped)}")
        opened_by_cond.setdefault(entry["condition"], set()).update(opened)
        present_by_cond[entry["condition"]] = present
        print(f"{rid}  {entry['task']}/{entry['condition']}  opened={sorted(opened) or '-'}  "
              f"present only={sorted(present - opened) or '-'}")
        for leak in found:
            print(f"    LEAK {leak}")
        if found:
            leaks[rid] = found
    print()
    for cond, present in sorted(present_by_cond.items()):
        print(f"never opened in condition {cond}: {sorted(present - opened_by_cond[cond]) or '-'}")
    print("CLAUDE.md files load at session start, so 'never opened' doesn't mean unread for them.")
    write_json(run_dir / "audit.json", {"key_sha256": sha256(key_path), "leaks": leaks})


def blind(spec, run_dir):
    key = read_json(run_dir / "key.json")
    commits = read_json(run_dir / "setup.json")
    secret = [str(worktree_root(run_dir)), run_dir.name, spec["repo"], *key,
              spec["text_commit"], *(t["commit"] for t in spec["tasks"]),
              *(sha for per_task in commits.values() for sha in per_task.values())]
    hidden = {placed(p, spec["place"]) for p in spec["text_files"]} | \
             {placed(d, spec["place"]) for c in spec["conditions"].values() for d in c["replace"]}
    redact = re.compile("|".join(re.escape(s) if not re.fullmatch(r"[0-9a-f]{40}", s) else s[:7] + "[0-9a-f]*"
                                 for s in sorted(secret, key=len, reverse=True)))
    for rid in key:
        sections = re.split(r"(?m)^(?=diff --git )", (run_dir / "runs" / rid / "diff.patch").read_text())
        kept = [s for s in sections if not (m := re.match(r"diff --git a/\S+ b/(\S+)", s)) or m.group(1) not in hidden]
        out = run_dir / "blind" / f"{rid}.patch"
        out.parent.mkdir(exist_ok=True)
        out.write_text(redact.sub("<redacted>", "".join(kept)))
    print(f"wrote {len(key)} blinded diffs to {run_dir / 'blind'}")


JUDGE_PROMPT = """You are grading one engineer's change against a rubric.

The engineer was asked:
{prompt}

Rubric:
{rubric}

The change, as a diff:
{diff}

Score it from 0 to 10 using only the rubric. Your last line must be JSON and nothing else:
{{"score": <integer 0-10>, "reason": "<one sentence>"}}"""


def judge(spec, run_dir):
    key = read_json(run_dir / "key.json")
    tasks = {t["name"]: t for t in spec["tasks"]}
    runner_models = {read_transcript(run_dir / "runs" / rid / "transcript.jsonl")[0]["model"] for rid in key}
    cwd = worktree_root(run_dir) / "judge"
    cwd.mkdir(parents=True, exist_ok=True)
    for rid in sorted(key):
        task = tasks[key[rid]["task"]]
        prompt = JUDGE_PROMPT.format(prompt=task["prompt"], rubric=task["rubric"],
                                     diff=(run_dir / "blind" / f"{rid}.patch").read_text() or "(empty diff)")
        out = subprocess.run(["claude", "-p", prompt, "--model", spec["judge_model"],
                              "--setting-sources", "project,local", "--strict-mcp-config",
                              "--tools", "", "--output-format", "json"],
                             cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
        result = json.loads(out.stdout)
        same = runner_models & set(result["modelUsage"])
        if same:
            raise SystemExit(f"the judge resolved to the runner's model {sorted(same)}. Pick a different judge_model.")
        reply = result["result"].strip()
        try:
            verdict = json.loads(reply.splitlines()[-1])
        except json.JSONDecodeError:
            raise SystemExit(f"{rid}: the judge's last line isn't JSON. Reply:\n{reply}")
        if not (isinstance(verdict.get("score"), int) and 0 <= verdict["score"] <= 10):
            raise SystemExit(f"{rid}: the judge's score isn't a whole number from 0 to 10. Reply:\n{reply}")
        write_json(run_dir / "judge" / f"{rid}.json", verdict)
        print(f"{rid}: {verdict['score']}  {verdict['reason']}")
    shutil.rmtree(cwd)


def score(spec, run_dir, spec_path):
    require_prereg(spec, run_dir, spec_path)
    audit_path = run_dir / "audit.json"
    if not audit_path.exists() or read_json(audit_path)["key_sha256"] != sha256(run_dir / "key.json"):
        raise SystemExit("run audit on the current replicates first.")
    if read_json(audit_path)["leaks"]:
        raise SystemExit(f"these replicates leaked: {sorted(read_json(audit_path)['leaks'])}. Rerun them with run --redo, then audit again.")
    key = read_json(run_dir / "key.json")
    tasks = {t["name"]: t for t in spec["tasks"]}
    scores, passes = {}, {}
    for rid, entry in key.items():
        passed = read_json(run_dir / "runs" / rid / "probe.json")["exit"] == 0
        total = read_json(run_dir / "judge" / f"{rid}.json")["score"] + (tasks[entry["task"]]["probe_points"] if passed else 0)
        for group in ((entry["task"], entry["condition"]), ("all", entry["condition"])):
            scores.setdefault(group, []).append(total)
            passes.setdefault(group, []).append(passed)
    print(f"{'task':24s} {'cond':5s} {'n':>3s} {'median':>7s} {'range':>9s} {'probes':>7s}")
    for (task, cond), vals in sorted(scores.items()):
        p = passes[(task, cond)]
        print(f"{task:24s} {cond:5s} {len(vals):3d} {statistics.median(vals):7.1f} "
              f"{min(vals):4d}-{max(vals):<4d} {sum(p):3d}/{len(p):<3d}")
    every = {v for (task, _), vals in scores.items() if task == "all" for v in vals}
    if len(every) == 1:
        raise SystemExit(f"every replicate scored {every.pop()}, so the tasks can't tell the text sets apart and no "
                         "verdict follows. Write a task or rubric that turns on the text under test, in a new run directory.")
    medians = {cond: statistics.median(vals) for (task, cond), vals in scores.items() if task == "all"}
    print(f"\nkeep condition {chosen_condition(spec['prune_rule'], medians)}'s text; "
          f"delete what the larger conditions add (margin {spec['prune_rule']['margin']})")


def chosen_condition(rule, medians):
    chosen = rule["order"][0]
    for cond in rule["order"][1:]:
        if medians[cond] - medians[chosen] >= rule["margin"]:
            chosen = cond
    return chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("inventory").add_argument("repo")
    for name in ("setup", "run", "audit", "blind", "judge", "score"):
        p = sub.add_parser(name)
        p.add_argument("spec")
        if name == "run":
            p.add_argument("--redo", nargs="+", default=[], metavar="ID", help="rerun these replicates")
    args = parser.parse_args()
    if args.command == "inventory":
        return inventory(args.repo)
    spec, run_dir = load(args.spec)
    if args.command in ("setup", "score"):
        return {"setup": setup, "score": score}[args.command](spec, run_dir, args.spec)
    if args.command == "run":
        return run(spec, run_dir, args.spec, args.redo)
    {"audit": audit, "blind": blind, "judge": judge}[args.command](spec, run_dir)


if __name__ == "__main__":
    main()
