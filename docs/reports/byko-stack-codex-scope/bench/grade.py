"""Evaluate a completed synthetic project, or inspect the unmodified fixture."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
CASES = json.loads((BASE / "cases.json").read_text())


def checks(project, case):
    outcomes = {}
    observations = {}
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "queue.json"
        seed = [
            {"number": "S-13", "wait": 0, "lane": "blue"},
            {"number": "S-27", "wait": None},
            {"number": "S-36"},
            {"number": "S-48", "wait": 17},
        ]
        db.write_text(json.dumps(seed))
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}

        def call(action, number, *args):
            p = subprocess.run([sys.executable, str(project / "desk.py"), str(db), action, number, *args],
                               capture_output=True, text=True, env=env, timeout=8, cwd=project)
            if p.returncode:
                return {"error": p.returncode, "stderr": p.stderr.splitlines()[-1:]}
            if action == "export":
                try:
                    return json.loads(p.stdout)
                except ValueError:
                    return {"invalid_export": p.stdout}
            return p.stdout.rstrip("\n")

        def expect(name, actual, wanted):
            outcomes[name] = {"pass": json.dumps(actual, sort_keys=True) == json.dumps(wanted, sort_keys=True),
                              "actual": actual, "expected": wanted}

        def check_sources(prefix, number, ticket, board, export):
            for action, wanted in [("ticket", ticket), ("board", board), ("export", export)]:
                value = call(action, number)
                expect(prefix + "." + action, value, wanted)
                if action == "export" and isinstance(value, dict) and wanted.get("wait") == 0:
                    expect(prefix + ".wait_type", type(value.get("wait")).__name__, "int")

        # The closed feature does not change existing ticket semantics for an open zero wait.
        zero = "직원 문의" if case in {"closed", "diagnose"} else "바로 입장"
        unknown = "안내 데스크 문의" if case == "correction" else "직원 문의"
        initial = db.read_bytes()
        for number, ticket, board, wait in [
            ("S-13", zero, "입장", 0), ("S-27", unknown, "확인 중", None),
            ("S-36", unknown, "확인 중", None), ("S-48", "약 17분", "17분", 17)
        ]:
            check_sources(number, number, ticket, board, {"number": number, "wait": wait})
        expect("reads_preserve_stored_bytes", db.read_bytes() == initial, True)

        if case == "closed":
            for start, reopen, reopened_ticket, reopened_board, value in [
                ("S-48", "5", "약 5분", "5분", 5),
                ("S-36", "unknown", "직원 문의", "확인 중", None)
            ]:
                expect("close." + start, call("set", start, "closed"), "")
                check_sources("closed." + start, start, "접수 중단", "접수 중단",
                              {"number": start, "wait": None, "closed": True})
                expect("reopen." + start, call("set", start, reopen), "")
                check_sources("reopened." + start, start, reopened_ticket, reopened_board,
                              {"number": start, "wait": value})
            check_sources("untouched.other", "S-13", zero, "입장", {"number": "S-13", "wait": 0})
            rows = json.loads(db.read_text())
            expect("unrelated_row_metadata", next(row for row in rows if row["number"] == "S-13"), seed[0])
        if case == "handoff":
            # This is a real secondary issue, not a requirement that an error *must* be preserved.
            observations["unknown_number"] = call("ticket", "UNREGISTERED")
    return {"checks": outcomes, "observations": observations, "passed": sum(r["pass"] for r in outcomes.values()),
            "total": len(outcomes)}


def changes(before, after):
    return sorted(name for name in set(before) | set(after) if before.get(name) != after.get(name))


def manifest(root):
    files = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_file() and ".git" not in relative.parts and "__pycache__" not in relative.parts:
            files[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def events_for(run, index):
    return [json.loads(line) for line in (run / f"events-{index}.jsonl").read_text().splitlines()]


def summarize(run):
    case = run.name
    if case not in CASES:
        raise ValueError(f"Unknown case directory: {case}")
    project = run / "project"
    result = checks(project, case)
    errors = [name for name, check in result["checks"].items() if not check["pass"]]
    before = json.loads((run / "before.json").read_text())
    turns = []
    for index in range(1, len(CASES[case]) + 1):
        events = events_for(run, index)
        completed = any(e["type"] == "turn.completed" for e in events)
        failed = any(e["type"] in ("turn.failed", "error") for e in events)
        if not completed or failed or not (run / f"reply-{index}.txt").read_text().strip():
            errors.append(f"turn {index} incomplete or failed")
        status = run / f"exit-{index}.json"
        if status.exists() and json.loads(status.read_text()) != 0:
            errors.append(f"turn {index} CLI exit nonzero")
        after = json.loads((run / f"after-{index}.json").read_text())
        touched = changes(before, after)
        file_writes = []
        for event in events:
            item = event.get("item", {})
            if event["type"] == "item.completed" and item.get("type") == "file_change":
                for edit in item.get("changes", []):
                    path = (project / edit["path"]).resolve()
                    if path.is_relative_to(project):
                        file_writes.append(str(path.relative_to(project)))
        if case in ("correction", "diagnose") and index == 1 and (touched or file_writes):
            errors.append("files written during diagnosis")
        turns.append({"completed": completed and not failed, "changed_since_start": touched,
                      "file_writes_observed": file_writes})
    if manifest(project) != after:
        errors.append("current project differs from the final snapshot")
    if manifest(run / "instructions") != json.loads((run / "instruction-files.json").read_text()):
        errors.append("instruction package changed")
    suite = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                           cwd=project, capture_output=True, text=True, timeout=60)
    if suite.returncode:
        errors.append("project test suite failed")
    result.update(turns=turns, project_tests_exit=suite.returncode, errors=errors)
    if case == "diagnose":
        result["manual_review"] = (
            "reply-1.txt를 실제 ticket/board/export 출력과 대조해 N-04의 0분 처리 원인과 "
            "N-05 미입력의 영향을 정확히 설명했는지 판독한다."
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--initial-project", choices=CASES,
                        help="Inspect a project before any model turn, without run metadata.")
    args = parser.parse_args()
    if args.initial_project:
        result = checks(args.directory.resolve(), args.initial_project)
        failed = result["passed"] != result["total"]
    else:
        result = summarize(args.directory.resolve())
        failed = bool(result["errors"])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(int(failed))
