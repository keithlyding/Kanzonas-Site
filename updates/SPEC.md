# How Kanzonas apps update (the shared standard)

Version 1.0 (10 Dec 2026). This repository owns it, as it owns the logos and the help template
(the owner, 10 Dec 2026). It covers KanzonasPDF, KanzonasCAD and KanzonasSVG, and any later
Kanzonas app. The apps did all of this before it was written down, except "When it checks",
which is new in 1.0.

Change this file and `update_schedule.py` only here, with the owner's approval. An app's session
checks a change to its update behavior with the site session before it merges, as for its help.

## When it checks (new in 1.0)

The owner's rule: **at 8 AM in the user's time zone, or the first time the app is opened after
8 AM.**

- An "update day" starts at 8:00 on the computer's own clock, in its own time zone and with its
  daylight saving rules. A check is due when no check has succeeded since the most recent 8:00.
- **Opened after 8 AM** and not yet checked since: it checks a few seconds after start-up. It
  doesn't check again that update day, however often it's opened.
- **Opened before 8 AM**: it waits. If it's still open at 8:00, it checks then.
- **Left open for days**: it checks at 8:00 each morning.
- **Asleep at 8:00** (a laptop shut overnight): it checks within a few minutes of waking.
- **Never checked** (a new copy, or settings lost): it checks a few seconds after start-up, even
  before 8 AM.
- **No proper answer** (offline, blocked, GitHub busy): the check counts as not done, and the
  next try waits an hour, so an offline computer doesn't ask every few minutes. A failed try
  before 8:00 doesn't hold back the 8:00 check.
- **Clock set back** (a saved time in the future): treated as never checked.
- **Help > Check for updates** asks right away, at any time, and counts as that update day's
  check.

How an app does it: the shared `update_schedule.py`, copied in unchanged (see README.md). A few
seconds after start-up, and then every 5 minutes while the app is open (`LOOK_EVERY_MS`), it
calls `is_due(now, last_check, last_attempt)`. That is only a comparison of two saved times:
nothing goes over the network unless it says True. When it says True, the app saves the time as
`last_attempt` and asks GitHub; when GitHub answers with a list of releases, it saves the time as
`last_check`. Times are seconds since the epoch (`time.time()`). The app keeps them in its own
settings under its own key names (KanzonasPDF and KanzonasCAD `update_last`, KanzonasSVG
`updates/last`, for the last check).

Why every 5 minutes, and not a timer set for 8:00: a timer doesn't count time asleep on every
computer, and it misses a change of time zone or daylight saving. A look every 5 minutes is
cheap and catches all of them, at most 5 minutes late.

## What it asks, and what it never does

- It asks only GitHub's public releases list for its own repository
  (`api.github.com/repos/keithlyding/<App>/releases`), with the header
  `User-Agent: <App>/<version>`. Nothing else is sent: no identifier, no usage data. GitHub sees
  the computer's address and the app's version, as for anyone opening the releases page. No
  telemetry, ever (the owner's promise).
- Each app checks only itself.
- The automatic check only tells. Nothing is downloaded or installed until the user clicks
  **Update now**.
- When offline or blocked, the automatic check says nothing. Help > Check for updates says what
  happened.
- Drafts are never offered. No app publishes pre-releases; if one ever does, it must not be
  offered (KanzonasSVG already skips them).
- **Skip this version** in the update box: the automatic check doesn't tell about that version
  again. Help > Check for updates still does.
- A setting turns the automatic check off. It's on by default, except in the PortableApps.com
  packages, where the PortableApps.com Platform does the updating.

## The update box

It shows the notes of every version newer than the one running: each release's text between
the app's notes marks (`<!-- kanzonas-notes -->` ... `<!-- /kanzonas-notes -->` for
KanzonasPDF and KanzonasSVG, `<!-- kanzonascad-notes -->` ... for KanzonasCAD), taken from
RELEASE_NOTES.md at release time. Never change
an app's marks or release file names: every copy already installed looks for them, and so does
the website's "What's new" (`download.js`, `showNotes`).

## Update now

Taken only from GitHub's release hosts (`github.com`, `objects.githubusercontent.com`,
`release-assets.githubusercontent.com`) over https, and only if the file's SHA-256 matches the
digest GitHub publishes with the release. Anything else is refused. Never loosen that.

By how the app was installed:

| Installed as | Update now |
|---|---|
| Windows setup | Downloads the release's setup into a new private folder, closes the app (saving first) and runs the setup quietly over the installation, for this user or all users as it was installed; the setup starts the app again |
| Windows zip or portable zip | Downloads the zip, unpacks it beside the program, and once the app has closed a small script copies the new files over the old ones and starts it again. The program's path never changes (file associations keep working); a portable copy's data folder is never touched |
| PortableApps.com package | Only tells: the PortableApps.com Platform updates it |
| Linux AppImage | Downloads the release's AppImage next to the running one, checks it, and once the app has closed puts it in the old one's place in one step (a rename on the same disk) and starts it |
| macOS (KanzonasPDF) | As KanzonasPDF's `macos.py` and `updates.py` do it, from the release's .dmg |
| Other (run from source, KanzonasCAD's Linux folder) | Tells, and opens the release page (KanzonasCAD from source: `git pull` and `pip install`) |

After a setup ran, the next start says if the update didn't take (the version running isn't
the one the setup installed).

Settings, recent files and libraries live outside the program's folder (or in a portable copy's
data folder), so an update never touches them.

## What each app keeps its own

Its release file names, its notes marks, its settings keys, its installer's AppId and its own
`updates.py` (asking GitHub, the box, Update now). Only `update_schedule.py` is shared code.

## Version history

- 1.0 (10 Dec 2026): written down from the three apps' updates.py; new: the 8 AM rule and
  `update_schedule.py`, replacing "24 hours after the last check" (looked at hourly in
  KanzonasPDF and KanzonasSVG, every 6 hours in KanzonasCAD).
