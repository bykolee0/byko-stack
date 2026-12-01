"""Compare two byko-stack-codex package directories in fresh synthetic workspaces."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from grade import BASE, CASES, events_for, manifest, summarize


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def prepare(run, package):
    project = run / "project"
    shutil.copytree(BASE / "fixture", project, ignore=shutil.ignore_patterns("__pycache__"))
    git = ["git", "-c", "core.hooksPath=/dev/null", "-C", str(project)]
    subprocess.run([*git, "init", "--quiet", "--initial-branch=main"], check=True)
    if run.name == "handoff":
        subprocess.run([*git, "apply", str(BASE / "handoff.patch")], check=True)
        shutil.copyfile(BASE / "HANDOFF.md", project / "HANDOFF.md")
    for key, value in [("user.name", "Fixture Operator"), ("user.email", "fixture@example.invalid")]:
        subprocess.run([*git, "config", "--local", key, value], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run([*git, "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Fixture snapshot"], check=True)
    shutil.copytree(package, run / "instructions", ignore=shutil.ignore_patterns(".git", "__pycache__"))
    save(run / "before.json", manifest(project))
    save(run / "instruction-files.json", manifest(run / "instructions"))


def execute_turns(run, requests, model):
    session = None
    for index, request in enumerate(requests, start=1):
        argv = ["codex", "-a", "never", "exec", "-s", "workspace-write"]
        if index > 1:
            argv.append("resume")
        argv += ["--json", "--ignore-user-config", "--skip-git-repo-check", "-m", model,
                 "-c", 'model_reasoning_effort="high"', "-c", 'web_search="disabled"',
                 "-c", 'sandbox_mode="workspace-write"', "-o", str(run / f"reply-{index}.txt")]
        for feature in ["hooks", "memories", "apps", "plugins"]:
            argv += ["--disable", feature]
        if index == 1:
            if len(requests) == 1:
                argv.append("--ephemeral")
            skill = run / "instructions/skills/byko-work/SKILL.md"
            argv.append(f"현재 작업 디렉터리가 프로젝트입니다. {skill}의 byko-work를 사용해 다음 요청을 수행하세요. "
                        "파일 접근은 현재 프로젝트와 이 지침 사본, 쓰기는 프로젝트로 한정합니다. 로컬에서만 작업하세요.\n\n"
                        + request)
        else:
            if not session:
                raise ValueError("Cannot resume without the first turn's thread ID")
            argv += [session, request]
        with (run / f"events-{index}.jsonl").open("w") as out, (run / f"stderr-{index}.txt").open("w") as err:
            cli = subprocess.run(argv, cwd=run / "project", stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                 env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        save(run / f"exit-{index}.json", cli.returncode)
        save(run / f"after-{index}.json", manifest(run / "project"))
        cli.check_returncode()
        events = events_for(run, index)
        if any(e["type"] in ("turn.failed", "error") for e in events) or not any(e["type"] == "turn.completed" for e in events):
            raise ValueError(f"turn {index} failed or incomplete")
        if index == 1:
            session = next((e["thread_id"] for e in events if e["type"] == "thread.started"), None)


def run_case(job):
    run, package, model = job
    run.mkdir(parents=True)
    try:
        prepare(run, package)
        execute_turns(run, CASES[run.name], model)
        result = summarize(run)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        result = {"errors": [str(exc)]}
    save(run / "grade.json", result)
    print(f"{run.parent.name}/{run.name}: {result.get('passed', 0)}/{result.get('total', 0)}"
          f"  {result.get('manual_review', '')} {' '.join(result['errors'])}", flush=True)
    return not result["errors"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package_a", type=Path)
    parser.add_argument("package_b", type=Path)
    parser.add_argument("--out", required=True, type=Path, help="New directory for all evidence and working copies.")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--model", default="gpt-6.2-sol")
    args = parser.parse_args()
    output = args.out.resolve()
    packages = [("A", args.package_a.resolve()), ("B", args.package_b.resolve())]
    if args.workers < 1:
        parser.error("--workers must be positive")
    for _, package in packages:
        if not (package / "skills/byko-work/SKILL.md").is_file():
            parser.error(f"Missing byko-work skill under {package}")
        if output.is_relative_to(package) or output.is_relative_to(BASE):
            parser.error("--out must be outside the package and benchmark source directories")
    output.mkdir(parents=True, exist_ok=False)
    jobs = []
    for index, case in enumerate(CASES):
        order = packages if index % 2 else reversed(packages)
        jobs.extend((output / label / case, package, args.model) for label, package in order)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        outcomes = list(pool.map(run_case, jobs))
    sys.exit(int(not all(outcomes)))
