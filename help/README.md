# help/: the Kanzonas help template (single source of truth)

The window every Kanzonas app shows its user manual in (Help > User manual, F1), and the rules
for writing a manual for it. Kept here and copied into the apps (the owner's decisions, Dec
2026, as for the logos in `brand/`). Each app keeps its manual's contents; the window is shared.

| File | What | Goes to |
|---|---|---|
| `help_window.py` | The help window (PySide6 and the standard library only; names no app) | Copied in unchanged: KanzonasPDF `kanzonas/help_window.py`, KanzonasCAD `kanzonascad/help_window.py` |
| `SPEC.md` | How to use it, the look, how to write a manual, All commands, the command line's list | Read here; each app's AGENTS.md points to it |
| `try_window.py` | Shows an app's real manual in the window, saves pictures, light and dark, and lists blocks with a bold lead-in in their middle | Stays here |

## Copying it into an app

In the app's own session, on a branch (the site session never edits the app repositories):

1. `tools/update_help.py <Kanzonas-Site commit>` (the app's own script) downloads
   `help/help_window.py` at that commit, writes it into the app's package unchanged, and records
   the repository, commit, path and SHA-256 (for example in `HELP_SOURCE.txt`). A unit test in
   the app fails if the copy doesn't match the record, so an edit made in the app fails the
   build. Nothing is fetched while the app runs.
   Add a `.gitattributes` line for the copy, for example `kanzonas/help_window.py -text`: without
   it, git on Windows checks the file out with CRLF line endings, its SHA-256 no longer matches
   the record, and the Windows build fails (KanzonasPDF, 10 Dec 2026).
2. The app opens it as `SPEC.md` shows, with its own manual, pictures and list of commands.
3. It's a user-facing change in the app: its manual, version, CHANGELOG and release notes, as
   its AGENTS.md says. Before it merges, the app's session checks it with the site session.

## Changing the template

Only with the owner's approval. Change `help_window.py` (raise `TEMPLATE_VERSION`) or `SPEC.md`
here, try it on both apps' real manuals, push, then tell each app's session the commit and the file's
SHA-256.

When the template changes, the apps do nothing right away (the owner, 10 Dec 2026): each copies
the newest version in the next time it changes its own help, or when the owner asks for it.
Try a change on the apps' real manuals before pushing:

```
QT_QPA_PLATFORM=offscreen python3 help/try_window.py ../KanzonasPDF/kanzonas/manual.py MANUAL OUT
QT_QPA_PLATFORM=offscreen python3 help/try_window.py ../kanzonascad/kanzonascad/manual.py _HTML OUT
```
