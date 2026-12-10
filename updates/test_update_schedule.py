"""Tests for update_schedule.py: python3 updates/test_update_schedule.py"""

import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import update_schedule as us  # noqa: E402

try:
    from zoneinfo import ZoneInfo
    NY = ZoneInfo("America/New_York")
    TOKYO = ZoneInfo("Asia/Tokyo")
    HAVE_TZDATA = True
except Exception:  # Windows Python has no time zone database without the tzdata package
    NY = timezone(timedelta(hours=-5))      # US Eastern in winter: right for the December tests
    TOKYO = timezone(timedelta(hours=9))
    HAVE_TZDATA = False


def at(text, tz=NY):
    """Seconds since the epoch for a local wall-clock time such as '2026-12-10 07:59:30'."""
    fmt = "%Y-%m-%d %H:%M:%S" if text.count(":") == 2 else "%Y-%m-%d %H:%M"
    return datetime.strptime(text, fmt).replace(tzinfo=tz).timestamp()


class App:
    """An app following the rule as README.md says, on a simulated clock: records its checks."""

    def __init__(self, saved_day=None, tz=NY):
        self.saved_day, self.tz, self.checks, self.target = saved_day, tz, [], None

    def check(self, now):
        self.checks.append(datetime.fromtimestamp(now, self.tz).strftime("%Y-%m-%d %H:%M"))

    def start(self, when):
        now = at(when, self.tz)
        if us.start_check_due(now, self.saved_day, self.tz):
            self.check(now)
        self.saved_day = us.today_key(now, self.tz)
        self.target = us.next_eight(now, self.tz)
        return now

    def run_until(self, now, end, asleep=None):
        """The timer firing until end; asleep=(from, to) skips that span (the computer asleep)."""
        while True:
            fire = now + us.wait_ms(now, self.target) / 1000
            if asleep and asleep[0] <= fire < asleep[1]:
                fire = asleep[1]
            if fire > end:
                return
            now = fire
            if us.eight_due(now, self.target):
                self.check(now)
            self.target = us.next_eight(now, self.tz)


class Rule(unittest.TestCase):
    def test_first_start_of_the_day_checks_once(self):
        app = App("2026-12-09")
        app.start("2026-12-10 10:00")
        app.start("2026-12-10 13:00")
        app.start("2026-12-10 23:59")
        self.assertEqual(app.checks, ["2026-12-10 10:00"])

    def test_first_start_before_eight_then_eight(self):
        app = App("2026-12-09")
        now = app.start("2026-12-10 07:30")
        app.run_until(now, at("2026-12-10 20:00"))
        self.assertEqual(app.checks, ["2026-12-10 07:30", "2026-12-10 08:00"])

    def test_open_for_three_days(self):
        app = App("2026-12-09")
        now = app.start("2026-12-10 09:00")
        app.run_until(now, at("2026-12-13 09:00"))
        self.assertEqual(app.checks, ["2026-12-10 09:00", "2026-12-11 08:00",
                                      "2026-12-12 08:00", "2026-12-13 08:00"])

    def test_nothing_else_between(self):
        app = App("2026-12-09")
        now = app.start("2026-12-10 08:30")
        app.run_until(now, at("2026-12-11 07:59"))
        self.assertEqual(app.checks, ["2026-12-10 08:30"])

    def test_never_opened(self):
        app = App(None)
        app.start("2026-12-10 06:00")
        self.assertEqual(app.checks, ["2026-12-10 06:00"])
        self.assertTrue(us.start_check_due(at("2026-12-10 06:00"), "not a day", NY))

    def test_clock_set_back(self):
        self.assertTrue(us.start_check_due(at("2026-12-10 09:00"), "2026-12-11", NY))

    def test_asleep_at_eight_checks_on_waking(self):
        app = App("2026-12-09")
        now = app.start("2026-12-10 09:00")
        app.run_until(now, at("2026-12-11 12:00"),
                      asleep=(at("2026-12-10 23:00"), at("2026-12-11 09:40")))
        self.assertEqual(app.checks, ["2026-12-10 09:00", "2026-12-11 09:40"])

    @unittest.skipUnless(HAVE_TZDATA, "needs the time zone database (pip install tzdata on Windows)")
    def test_daylight_saving_mornings_at_eight_local(self):
        for day in ("2026-03-07", "2026-10-31"):            # US clocks change the next night
            app = App("2000-01-01")
            now = app.start(day + " 12:00")
            app.run_until(now, now + 26 * 3600)
            self.assertEqual(app.checks[1][-5:], "08:00")

    def test_other_time_zone(self):
        self.assertEqual(us.next_eight(at("2026-12-10 07:00", TOKYO), TOKYO),
                         at("2026-12-10 08:00", TOKYO))
        self.assertEqual(us.today_key(at("2026-12-10 00:30", TOKYO), TOKYO), "2026-12-10")

    def test_computer_time_zone_by_default(self):
        now = datetime(2026, 12, 10, 12, 0).timestamp()      # noon, the computer's own zone
        self.assertEqual(datetime.fromtimestamp(us.next_eight(now)).hour, 8)
        self.assertEqual(us.today_key(now), "2026-12-10")

    def test_timer_wait(self):
        now = at("2026-12-10 07:59:30")
        self.assertEqual(us.wait_ms(now, at("2026-12-10 08:00")), 30000)
        self.assertEqual(us.wait_ms(now, at("2026-12-11 08:00")), us.MAX_WAIT_MS)
        self.assertEqual(us.wait_ms(now, now - 5), 1000)
        self.assertFalse(us.eight_due(now, at("2026-12-10 08:00")))
        self.assertTrue(us.eight_due(at("2026-12-10 08:00"), at("2026-12-10 08:00")))
        self.assertFalse(us.eight_due(now, None))


if __name__ == "__main__":
    unittest.main()
