"""When a Kanzonas app checks for updates by itself (the shared rule; see updates/SPEC.md).

The owner's rule (10 Dec 2026): at 8 AM in the user's time zone, or the first time the app is
opened after 8 AM. In other words, an app checks once per "update day", and an update day starts
at 8:00 local time: if no check has succeeded since the most recent 8:00, a check is due.

Copied unchanged into each app (the record of the copy is in the app; see updates/README.md).
Standard library only, no Qt and no app's name, so every app can use it and it can be tested
without a window. It decides only whether a check is due; asking GitHub, the update box and
Update now stay in each app's own updates.py.

How an app uses it:
  - a few seconds after start-up, and then every LOOK_EVERY_MS while it stays open, call
    is_due(now, last_check, last_attempt); if it says True, record now as last_attempt and ask
    GitHub;
  - when GitHub answers properly (a list of releases), record now as last_check;
  - Help > Check for updates asks GitHub right away, whatever this says, and records
    last_check too.
Times are seconds since the epoch (time.time()), as the apps already store them.
"""

import math
import time
from datetime import datetime, timedelta

SCHEDULE_VERSION = "1.0"

CHECK_HOUR = 8                    # 8 AM, the computer's local time
LOOK_EVERY_MS = 5 * 60 * 1000     # how often an open app looks whether a check is due
RETRY_AFTER = 3600                # after a check that got no proper answer, wait this long
CLOCK_SLACK = 60                  # a saved time this far in the future means the clock moved back


def _number(value):
    """A saved time as a float, or None when it is missing or unreadable."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None             # nothing saved yet, or a damaged setting: as if never checked
    return value if math.isfinite(value) and value > 0 else None


def day_start(now=None, tz=None):
    """The most recent CHECK_HOUR:00 at or before now, in seconds since the epoch.

    Without tz, the computer's own time zone and daylight saving rules are used. tz (a tzinfo,
    for example zoneinfo.ZoneInfo) is for tests. The arithmetic is done on the wall clock, so a
    day with a daylight saving change still starts at 8:00 local time.
    """
    if now is None:
        now = time.time()
    local = datetime.fromtimestamp(now, tz)
    start = local.replace(hour=CHECK_HOUR, minute=0, second=0, microsecond=0)
    if start > local:
        start -= timedelta(days=1)
    return start.timestamp()


def next_day_start(now=None, tz=None):
    """The next CHECK_HOUR:00 after now, in seconds since the epoch (for showing when)."""
    if now is None:
        now = time.time()
    local = datetime.fromtimestamp(now, tz)
    start = local.replace(hour=CHECK_HOUR, minute=0, second=0, microsecond=0)
    if start <= local:
        start += timedelta(days=1)
    return start.timestamp()


def is_due(now=None, last_check=None, last_attempt=None, tz=None):
    """Whether the app should ask GitHub now.

    last_check: when GitHub last answered properly (None if never).
    last_attempt: when the app last asked by itself, answered or not (None if never).

    Due when no check has succeeded since the most recent 8:00 local time; a copy that has
    never checked is due at once. A saved time in the future (the clock was set back) counts
    as no check. After an attempt that got no proper answer (offline, blocked, GitHub busy),
    the next one waits RETRY_AFTER, so an offline computer doesn't ask every few minutes.
    """
    if now is None:
        now = time.time()
    last_check = _number(last_check)
    last_attempt = _number(last_attempt)
    if last_check is not None and last_check > now + CLOCK_SLACK:
        last_check = None
    if last_attempt is not None and last_attempt > now + CLOCK_SLACK:
        last_attempt = None
    start = day_start(now, tz)
    if last_check is not None and last_check >= start:
        return False
    # an attempt in this update day that got no proper answer: wait before the next one
    failed = last_attempt is not None and (last_check is None or last_attempt > last_check)
    if failed and last_attempt >= start and now - last_attempt < RETRY_AFTER:
        return False
    return True
