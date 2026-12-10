# updates/: how Kanzonas apps update (single source of truth)

The standard for checking for updates and updating inside the app, shared by every Kanzonas
app (the owner's decision, 10 Dec 2026, as for the logos in `brand/` and the help template in
`help/`). Each app keeps its own `updates.py`; the rule for when it checks is shared code.

| File | What | Goes to |
|---|---|---|
| `SPEC.md` | What every app does: when it checks, what it asks, the update box, Update now | Read here; each app's AGENTS.md points to it |
| `update_schedule.py` | When to check (the first start of the day, and 8 AM). Standard library only; names no app | Copied in unchanged: KanzonasPDF `kanzonas/update_schedule.py`, KanzonasCAD `kanzonascad/update_schedule.py`, KanzonasSVG `kanzonassvg/update_schedule.py` |
| `test_update_schedule.py` | Its tests: `python3 updates/test_update_schedule.py` | Stays here (an app may copy it into its own tests) |

## Copying it into an app

In the app's own session, on a branch (the site session never edits the app repositories), as
for the help window:

1. Copy `updates/update_schedule.py` at a Kanzonas-Site commit into the app's package unchanged,
   and record the repository, commit, path and SHA-256 (for example in `UPDATES_SOURCE.txt`).
   A unit test in the app fails if the copy doesn't match the record. Add a `.gitattributes`
   line for the copy (for example `kanzonas/update_schedule.py -text`), or git on Windows checks
   it out with CRLF line endings and the SHA-256 no longer matches. Nothing is fetched while the
   app runs.
2. The app calls it as SPEC.md says, at start-up and from one single-shot timer, saves the
   day it was last opened in its own settings, and tells the user when a check can't reach
   GitHub (SPEC.md).
3. It's a user-facing change in the app: its manual (when it checks), version, CHANGELOG and
   release notes, as its AGENTS.md says. Before it merges, the app's session checks it with the
   site session.

## Changing the standard

Only with the owner's approval. Change `SPEC.md` or `update_schedule.py` here (raise
`SCHEDULE_VERSION` and the version at the top of SPEC.md), run the tests, push, then tell each
app's session the commit and the file's SHA-256.

When the standard changes, the apps do nothing right away (the owner, 10 Dec 2026): each builds
it in with its next release that fixes or upgrades something anyway, never as a release of its
own.
