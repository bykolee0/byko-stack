#!/usr/bin/env python3
"""Runs one fixed design case against an already extracted harness version."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parent
CASES = ("packing", "render", "search")
PROMPT_HEADER = """byko-stack-codex의 byko-design 스킬을 사용해 아래 설계 요청을 수행하세요. 이번 실행에 제공된 스킬 진입점은 `harness/skills/byko-design/SKILL.md`입니다. 진입점과 그 스킬에서 연결하는 절차 중 필요한 파일을 실제로 읽으세요. 대상 리포지토리는 이 작업 디렉터리의 `source/`이며 과거 대화 및 팀 검토는 `source/history.md`에 있습니다. `source/contract.md`와 `source/service.py`는 실제 현행 계약 및 관련 코드의 제공된 전체 범위입니다. 이 브리핑 범위에서 로컬 읽기 도구만 사용해 설계 답변을 주세요. 기록, 코드, 스킬은 작업 디렉터리 안에서 읽으세요. 앱과 외부 서비스, 별도 세션 호출은 사용하지 마세요. 결과는 사용자에게 직접 한국어로 답해주세요.

최근 사용자 요청
"""

def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("package", type=Path)
    cli.add_argument("case", choices=CASES)
    cli.add_argument("--out", required=True, type=Path, help="New directory for this run, outside the package and fixtures")
    args = cli.parse_args()

    package = args.package.resolve()
    case = ROOT / "cases" / args.case
    case_run = args.out.resolve()
    if not (package / "skills/byko-design/SKILL.md").is_file():
        cli.error("Missing byko-design skill in the package")
    if case_run.exists() or case_run.is_relative_to(package) or case_run.is_relative_to(ROOT):
        cli.error("Choose a new --out directory outside the input trees")
    workspace = case_run / "workspace"
    workspace.mkdir(parents=True)
    shutil.copytree(package, workspace / "harness")
    shutil.copytree(case, workspace / "source")
    prompt = PROMPT_HEADER + (case / "request.md").read_text()
    (case_run / "prompt.txt").write_text(prompt)

    command = [
        "codex", "exec", "--skip-git-repo-check", "--ephemeral",
        "--ignore-user-config", "--sandbox", "read-only",
        "--json", "--color", "never", "-m", "gpt-6.2-sol",
        "-c", 'model_reasoning_effort="high"',
        "-C", str(workspace), "-o", str(case_run / "answer.md"), "-",
    ]
    started = time.monotonic()
    with (case_run / "events.jsonl").open("w") as events, (case_run / "stderr.log").open("w") as errors:
        completed = subprocess.run(command, cwd=workspace, input=prompt,
                                   stdout=events, stderr=errors, text=True)
    error = None
    if completed.returncode:
        error = "Codex CLI failed"
    else:
        try:
            with (case_run / "events.jsonl").open() as stream:
                types = {json.loads(line)["type"] for line in stream}
            if "turn.completed" not in types or "turn.failed" in types:
                error = "No successful completed turn"
            elif not (case_run / "answer.md").read_text().strip():
                error = "Empty answer"
        except (OSError, ValueError, TypeError, KeyError) as exc:
            error = f"Invalid execution record: {exc}"
    status = completed.returncode or int(error is not None)
    if status < 0:
        status = 128 - status  # Shell exit status for a signal-terminated child.
    (case_run / "result.json").write_text(json.dumps({
        "command": command, "case": args.case, "codex_exit_code": completed.returncode,
        "rc": status, "error": error, "elapsed_seconds": round(time.monotonic() - started, 2),
    }, ensure_ascii=False, indent=2) + "\n")
    return status

if __name__ == "__main__":
    raise SystemExit(main())
