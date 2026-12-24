from datetime import datetime, timedelta, timezone
from pathlib import Path
import runpy
import unittest


schedule = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/research_clock.py"))["schedule"]


class ResearchClockTest(unittest.TestCase):
    start = datetime(2026, 12, 24, 23, 50, tzinfo=timezone(timedelta(hours=9)))

    def test_transition_times_and_resume(self):
        for minute, phase in [(0, "explore"), (10, "challenge"), (20, "compare"),
                              (25, "verify"), (30, "expired"), (35, "expired")]:
            with self.subTest(minute=minute):
                now = self.start.astimezone(timezone.utc) + timedelta(minutes=minute)
                state = schedule(self.start, 30, now)
                self.assertEqual(state["phase"], phase)
                self.assertEqual(state["deadline"], "2026-12-25T00:20:00+09:00")
                self.assertEqual(state["remaining_seconds"], max(0, 30 - minute) * 60)

    def test_larger_reserve_advances_comparisons(self):
        state = schedule(self.start, 30, self.start, reserve=10)
        self.assertEqual([datetime.fromisoformat(state[key]) - self.start
                          for key in ("first", "second", "verify")],
                         [timedelta(minutes=m) for m in (8, 16, 20)])

    def test_recheck_preserves_the_reserve(self):
        state = schedule(self.start, 60, self.start + timedelta(minutes=35), reserve=30)
        self.assertEqual(state["recheck"], "60 --start 2026-12-24T23:50:00+09:00 --reserve 30")
        self.assertEqual((state["phase"], state["seconds_to_next"]), ("verify", 1500))

    def test_no_usable_research_time(self):
        for minutes, reserve in [(0, None), (10, 0), (10, 10), (10, 12)]:
            with self.assertRaises(ValueError):
                schedule(self.start, minutes, self.start, reserve)
