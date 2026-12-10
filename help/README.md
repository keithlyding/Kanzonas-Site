# help/: the Kanzonas user manual template (single source of truth)

The user manual window every Kanzonas app shows (Help > User manual, F1), and the rules for
writing the manual itself, are kept here and copied into the apps. Never change the copy in an
app: change it here, then copy it out again (the owner's decision, Dec 2026, as for the logos in
`brand/`).

| File | What | Goes to |
|---|---|---|
| `kanzonas_manual.py` | The manual window: contents, search, Save as PDF (PySide6 only) | KanzonasPDF: `kanzonas/kanzonas_manual.py`; KanzonasCAD: `kanzonascad/kanzonas_manual.py`; KanzonasSVG: `kanzonassvg/kanzonas_manual.py` (when it moves to it) |
| `SPEC.md` | How the window behaves and how to write a manual for it | Read here; each app's AGENTS.md points to it |

## Copying it into an app

In the app's own session, on a branch (the site session never edits the app repositories):

1. Copy `help/kanzonas_manual.py` from a commit of this repository into the app's package,
   unchanged.
2. Record where it came from in `assets/HELP_SOURCE.txt`: the Kanzonas-Site commit, and the
   file's SHA-256 (`sha256sum`). A unit test in the app checks the file still matches that
   record, so an edit made in the app fails the build.
3. The app's `manual.py` keeps its own HTML (in each language) and opens the window:

   ```python
   from .kanzonas_manual import ManualWindow
   win = ManualWindow("KanzonasCAD", manual_html(), tr=tr, parent=None,
                      pdf_name="KanzonasCAD user manual", folder=last_folder)
   win.show_at(anchor)          # anchor: a chapter's or section's id, or None
   ```

   Its "user manual covers every command" check can use `kanzonas_manual.plain_text(html)`.
4. It's a user-facing change in the app: its manual, version, CHANGELOG and release notes, as
   its AGENTS.md says.

## Changing the template

Change `kanzonas_manual.py` or `SPEC.md` here, raise `TEMPLATE_VERSION` for a change in how the
window works, test it on the apps' real manuals (below), push, then ask each app's session to
copy the new version in (step 1 and 2 above).

Testing on the real manuals, from this repository with PySide6 installed:

```
QT_QPA_PLATFORM=offscreen python3 help/try_manual.py ../KanzonasPDF/kanzonas/manual.py MANUAL
QT_QPA_PLATFORM=offscreen python3 help/try_manual.py ../kanzonascad/kanzonascad/manual.py _HTML
```
