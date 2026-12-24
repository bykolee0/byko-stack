"""Print the next decision for a time-bounded study. No scheduling or state writes."""
import argparse
import json
from datetime import datetime, timedelta, timezone


def schedule(start, minutes, now, reserve=None):
    budget = timedelta(minutes=minutes)
    review = budget / 6 if reserve is None else timedelta(minutes=reserve)
    if not timedelta(0) < review < budget:
        raise ValueError("검증 시간은 0보다 크고 전체 시간보다 짧아야 합니다.")

    deadline = start + budget
    verify_at = deadline - review
    # Leave room for a short experiment after the second comparison.
    step = min(budget / 3, (budget - review) * 0.4)
    first, second = start + step, start + 2 * step
    checkpoints = [
        (first, "explore"),
        (second, "challenge"),
        (verify_at, "compare"),
        (deadline, "verify"),
    ]
    next_at, phase = next(((end, name) for end, name in checkpoints if now < end),
                          (deadline, "expired"))
    recheck = f"{minutes} --start {start.isoformat()}"
    if reserve is not None:
        recheck += f" --reserve {reserve}"
    return {
        "start": start.isoformat(),
        "first": first.isoformat(),
        "second": second.isoformat(),
        "verify": verify_at.isoformat(),
        "deadline": deadline.isoformat(),
        "recheck": recheck,
        "phase": phase,
        "seconds_to_next": max(0, int((next_at - now).total_seconds())),
        "remaining_seconds": max(0, int((deadline - now).total_seconds())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("minutes", type=int, help="전체 시간(분)")
    parser.add_argument("--start", type=datetime.fromisoformat, help="최초 실행에서 기록한 시차 포함 시작 시각")
    parser.add_argument("--reserve", type=int, help="최종 검증에 남길 분량(분), 기본은 전체의 1/6")
    args = parser.parse_args()
    now = datetime.now(timezone.utc).replace(microsecond=0)
    if args.start is not None and args.start.tzinfo is None:
        parser.error("--start에는 UTC 또는 시차가 필요합니다.")
    try:
        result = schedule(args.start or now, args.minutes, now, args.reserve)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
