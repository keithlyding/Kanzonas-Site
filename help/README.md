# help/: the Kanzonas help template (single source of truth)

How every Kanzonas app's user manual (Help > User manual, F1) looks and is written. Kept here and
copied into the apps (the owner's decision, Dec 2026, as for the logos in `brand/`). Each app
keeps its manual's contents and its window code; this folder has the look and the rules.

| File | What | Goes to |
|---|---|---|
| `template.json` | Colors (light, dark), text sizes, the style sheet | Copied into each app unchanged (KanzonasPDF: `kanzonas/help_template.json`; KanzonasCAD: `kanzonascad/help_template.json`) |
| `SPEC.md` | The look, the window, how to write a manual for it | Read here; each app's AGENTS.md points to it |
| `check_template.py` | Checks `template.json`; its `style_sheet()` shows how an app fills the style sheet | Stays here (the apps may use the same few lines) |

## Copying it into an app

In the app's own session, on a branch (the site session never edits the app repositories):

1. Copy `help/template.json` from a commit of this repository into the app's package,
   unchanged, with a script like the logos' (`tools/update_help_template.py <site commit>`).
2. Record where it came from (for example `assets/HELP_SOURCE.txt`): the Kanzonas-Site commit and
   the file's SHA-256. A unit test in the app checks the file still matches that record, so an
   edit made in the app fails the build.
3. The app's help window reads its colors, sizes and style sheet from that file (the style sheet
   uses `${name}` placeholders, filled with Python's `string.Template`, as `style_sheet()` in
   `check_template.py` does) and follows `SPEC.md`.
4. It's a user-facing change in the app: its manual, version, CHANGELOG and release notes, as
   its AGENTS.md says.

## Changing the template

Change `template.json` or `SPEC.md` here (the owner approves the change), raise `version` in
`template.json`, run `python3 help/check_template.py`, push, then ask each app's session to copy
the new version in.
