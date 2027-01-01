# How Kanzonas apps update (the shared standard)

Version 2.1 (1 Jan 2027). This repository owns it, as it owns the logos and the help template
(the owner, 10 Dec 2026). It covers KanzonasPDF, KanzonasCAD and KanzonasSVG, and any later
Kanzonas app. The apps did all of this before it was written down, except "When it checks" and
"When a check can't reach GitHub", which are new.

Change this file and `update_schedule.py` only here, with the owner's approval. An app's session
checks a change to its update behavior with the site session before it merges, as for its help.

## When it checks

The owner's rule: an app asks GitHub for updates **only the first time it is opened each day,
and at 8 AM if it is open then.** Never at any other time.

- "Each day" and "8 AM" are the computer's own calendar and clock: its time zone and daylight
  saving rules.
- **First start of the day**, at any hour: it checks a few seconds after the window is up.
  Opening it again that day doesn't check.
- **Open at 8:00**: it checks at 8:00. So a copy first opened at 7:30 checks at 7:30 and at
  8:00; one first opened at 9:00 checks at 9:00 only.
- **Left open for days**: it checks at 8:00 each morning, and at no other time.
- **Asleep at 8:00** (a laptop shut overnight, the app left open): the 8 AM check happens when
  the computer wakes, within an hour of waking at most.
- **No retries.** A check that fails is not repeated by itself; see the next section.
- **Help > Check for updates** asks right away, at any time.

How an app does it: the shared `update_schedule.py`, copied in unchanged (see README.md).

- At start-up: `start_check_due(now, saved_day)` says whether this is the first start today;
  either way, the app then saves `today_key(now)` in its own settings.
- While open: one single-shot timer, aimed at `next_eight(now)` but waiting at most an hour
  (`wait_ms`). When it fires, `eight_due(now, target)` says whether 8:00 has come; then the
  app aims it again. The timer only looks at the clock: nothing goes over the network unless
  one of the two rules says so. It is capped at an hour because on some computers a timer
  doesn't count time asleep, and a change of time zone or daylight saving moves 8:00.

## When a check can't reach GitHub

The user is always told; a check never fails silently (the owner, 10 Dec 2026).

- Offline, blocked, a timeout, or an answer that isn't a list of releases: the app says so in
  a notice the user sees without looking for it, for example "Couldn't check for updates:
  no connection to GitHub." with a **Try again** button.
- The notice doesn't block work: no box to close before going on (a bar at the top of the
  window, or a status bar message that stays until it's dismissed or the next check succeeds).
- It says what went wrong in plain words (no connection, GitHub didn't answer, GitHub sent
  something unexpected, GitHub's limit for this network reached), never a bare error code.
- **Try again** and **Help > Check for updates** ask again at once. Nothing else retries.
- A failure that happened while the app was busy elsewhere (a dialog open) is still shown
  once it closes.
- With the automatic check turned off, there is no automatic check and so no notice.

## What it asks, and what it never does

- It asks only GitHub's public releases list for its own repository
  (`api.github.com/repos/keithlyding/<App>/releases`), with the header
  `User-Agent: <App>/<version>`. Nothing else is sent: no identifier, no usage data. GitHub sees
  the computer's address and the app's version, as for anyone opening the releases page. No
  telemetry, ever (the owner's promise).
- Each app checks only itself.
- The automatic check only tells. Nothing is downloaded or installed until the user clicks
  **Update now**.
- When it can't reach GitHub, it says so (above).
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
| Linux .deb package (KanzonasPDF) | Downloads the release's .deb into a new private folder, checks it, closes the app (saving first) and has apt-get install it, the computer asking for the password; then starts the app again. Without pkexec or apt-get there's no Update now: the box only tells, and its Download button opens the release page |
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

- 1.0 (10 Dec 2026): written down from the three apps' updates.py, with a first 8 AM rule
  (8 AM or the first start after it, with retries).
- 2.0 (10 Dec 2026, the owner: "That's too much"): checks only at the first start of the day
  and at 8 AM; no retries; a check that can't reach GitHub always tells the user. Replaces
  "24 hours after the last check" (looked at hourly in KanzonasPDF and KanzonasSVG, every
  6 hours in KanzonasCAD), under which a failed automatic check said nothing.
- 2.1 (1 Jan 2027, approved by the owner): Update now for KanzonasPDF's .deb package.
