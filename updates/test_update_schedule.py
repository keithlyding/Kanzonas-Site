"""Tests for update_schedule.py: python3 updates/test_update_schedule.py"""

import os
import sys
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import update_schedule as us  # noqa: E402

NY = ZoneInfo("America/New_York")
TOKYO = ZoneInfo("Asia/Tokyo")


def at(text, tz=NY):
    """Seconds since the epoch for a local wall-clock time such as '2026-12-10 07:59'."""
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=tz).timestamp()


def due(now, last_check=None, last_attempt=None, tz=NY):
    return us.is_due(at(now, tz), last_check and at(last_check, tz),
                     last_attempt and at(last_attempt, tz), tz)


class DayStart(unittest.TestCase):
    def test_before_and_after_eight(self):
        self.assertEqual(us.day_start(at("2026-12-10 07:59"), NY), at("2026-12-09 08:00"))
        self.assertEqual(us.day_start(at("2026-12-10 08:00"), NY), at("2026-12-10 08:00"))
        self.assertEqual(us.day_start(at("2026-12-10 23:00"), NY), at("2026-12-10 08:00"))

    def test_daylight_saving_days_start_at_eight_local(self):
        # 8 Mar 2026 and 1 Nov 2026: US clocks change at 2 AM
        self.assertEqual(us.day_start(at("2026-03-08 09:00"), NY), at("2026-03-08 08:00"))
        self.assertEqual(us.day_start(at("2026-03-08 07:00"), NY), at("2026-03-07 08:00"))
        self.assertEqual(us.day_start(at("2026-11-01 07:00"), NY), at("2026-10-31 08:00"))
        self.assertEqual(datetime.fromtimestamp(us.day_start(at("2026-11-01 07:00"), NY), NY).hour, 8)

    def test_other_time_zone(self):
        self.assertEqual(us.day_start(at("2026-12-10 08:30", TOKYO), TOKYO),
                         at("2026-12-10 08:00", TOKYO))

    def test_next_day_start(self):
        self.assertEqual(us.next_day_start(at("2026-12-10 07:00"), NY), at("2026-12-10 08:00"))
        self.assertEqual(us.next_day_start(at("2026-12-10 08:00"), NY), at("2026-12-11 08:00"))

    def test_computer_time_zone_by_default(self):
        now = datetime(2026, 12, 10, 12, 0).timestamp()      # noon, the computer's own zone
        self.assertEqual(datetime.fromtimestamp(us.day_start(now)).hour, 8)


class IsDue(unittest.TestCase):
    def test_opened_after_eight_checks_once(self):
        self.assertTrue(due("2026-12-10 09:15", "2026-12-09 10:00"))
        self.assertFalse(due("2026-12-10 13:00", "2026-12-10 09:15"))

    def test_opened_before_eight_waits_for_eight(self):
        self.assertFalse(due("2026-12-10 07:30", "2026-12-09 08:05"))
        self.assertTrue(due("2026-12-10 08:00", "2026-12-09 08:05"))

    def test_checked_just_before_eight_checks_again_at_eight(self):
        self.assertTrue(due("2026-12-10 08:00", "2026-12-10 07:55", "2026-12-10 07:55"))

    def test_closed_for_days(self):
        self.assertTrue(due("2026-12-14 07:00", "2026-12-10 08:00"))

    def test_never_checked(self):
        self.assertTrue(due("2026-12-10 07:00"))
        self.assertTrue(us.is_due(at("2026-12-10 07:00"), "", "garbage", NY))
        self.assertTrue(us.is_due(at("2026-12-10 07:00"), float("nan"), None, NY))

    def test_clock_set_back(self):
        self.assertTrue(due("2026-12-10 09:00", "2026-12-11 09:00"))

    def test_failed_attempt_waits_an_hour(self):
        self.assertFalse(due("2026-12-10 08:30", "2026-12-09 08:00", "2026-12-10 08:00"))
        self.assertTrue(due("2026-12-10 09:00", "2026-12-09 08:00", "2026-12-10 08:00"))
        self.assertFalse(due("2026-12-10 08:30", None, "2026-12-10 08:00"))

    def test_failed_attempt_before_eight_does_not_delay_eight(self):
        self.assertTrue(due("2026-12-10 08:00", "2026-12-09 08:00", "2026-12-10 07:30"))

    def test_open_app_checks_at_eight_within_a_look(self):
        last = "2026-12-09 08:01"
        minutes = 0
        while not due((datetime(2026, 12, 10, 7, 50) + timedelta(minutes=minutes))
                      .strftime("%Y-%m-%d %H:%M"), last):
            minutes += us.LOOK_EVERY_MS // 60000
        self.assertLessEqual(minutes, 15)       # 7:50 + looks every 5 minutes: due by 8:05


if __name__ == "__main__":
    unittest.main()
