# Kanzonas help template

Every Kanzonas app (KanzonasPDF, KanzonasCAD, and KanzonasSVG when it moves to it) shows its user
manual the same way. This folder is the single source of truth for how it looks and how a manual
is written for it (the owner's decision, 10 Dec 2026, as for the logos in `brand/`). **Each app
owns its manual's contents and its own window code**; what it takes from here is:

- `template.json`: the colors (light and dark), sizes and style sheet, copied in unchanged and
  read by the app at run time (never fetched from the internet: the apps don't go online for
  this);
- this file: the conventions below, which the app's window follows.

A change to either is made here first (the owner approves it through the site session), then
each app's session copies the new version in (README.md in this folder).

**Every change to an app's help is checked with the site session first** (the owner, 10 Dec
2026): before a change to an app's manual, help window, All commands chapter or command list
merges, its session sends the site session what changes (and a picture when it shows), and the
site session checks it against this template and answers, asking the owner where the template
itself would change. The contents stay the app's; this check is that they follow the template.

Template version: `version` in `template.json` (2.0: the template KanzonasPDF's new help window
introduced, with the owner's wider spacing; 2.1: the command line's list of commands, and
every help change checked with the site session first).

## The look

- **Headings in the accent color** (blue in light mode, light blue in dark), numbered when
  shown: chapter 7, its topics 7.1, 7.2...
- **Spacing** (the owner, 10 Dec 2026: the old lines were "spaced way too tightly"): line height
  150%, 12 px after a paragraph, 6 px between list items. Don't tighten it in an app.
- **Text size:** 11 pt by default; A- and A+ step through 9, 10, 11, 12, 13, 14, 16, 18, 20 pt,
  and every size in the style sheet follows it. The size is remembered.
- **Text column:** at most 760 px wide at 11 pt (scaled with the text size), centered in a wider
  window.
- **Light and dark** follow the app's theme; the window redraws when it changes. Save as PDF or
  printing (where an app has it) always uses the light colors.
- **Tips:** a pale box (`tipbg`) with a bold "Tip:" in the `tip` color.
- **Shortcuts:** each key in a gray chip (`key`), "Shortcut: Ctrl+Shift+H, F3" shown as two
  chips.
- **Where a command is** ("View menu", "Markup tab, Draw"): gray, right under the topic name.
- **Search:** every place found is marked `found`, the current one `here`.

## The window (Help > User manual, F1)

- A window of its own, "<App> user manual", that can stay open beside the work. Asked for
  again, the same window comes to the front.
- **One chapter at a time.** Above it a breadcrumb ("Contents > 7. Wires", gray, smaller); at
  its end links to the chapter before and after. The first page, Contents, is the title, the
  short introduction and the numbered list of chapters.
- **Left:** the contents: the chapters, numbered, each with its topics. A click shows it.
- **Top:** Back and Forward (Alt+Left, Alt+Right) through the places visited; Contents; the
  search box; A- and A+ (Ctrl+minus, Ctrl+plus, Ctrl+wheel).
- **Search** as you type, a word or several, in every chapter, ignoring case and accents. The
  left side then lists every place found (its chapter and topic, and the words around it);
  Enter goes to the next one, Shift+Enter (and F3 / Shift+F3) to the one before; "{n} found"
  or "Not found". Ctrl+F goes to the search box.
- **Bottom:** Previous chapter, Next chapter, Close.
- **Opening at a place:** a "?" button or link opens the manual at a chapter's or topic's id.
- Every word the window shows goes through the app's translation (`tr()`).

## Writing the manual (the app's HTML)

One HTML string per language in the app's own code (never a data file). The window reads its
structure from the headings:

| Write | Shown as |
|---|---|
| `<h1>App user manual</h1>` then a short paragraph | the Contents page's title and introduction |
| `<h2 id="wires">Wires</h2>` | a chapter, numbered |
| `<h3 id="wire-numbers">Wire numbers</h3>` | a topic, numbered 7.1..., listed under its chapter |
| `<p class="where">Schematic tab, Draw</p>` | where it is, gray, right under the topic name |
| `<p class="shortcut">Ctrl+W</p>` | "Shortcut:" and its keys as chips |
| `<p class="tip">...</p>` | a tip box with "Tip:" |
| `<ol><li>...</li></ol>` | steps, numbered |
| `<img src="kz:NAME">` then `<p class="cap">...</p>` | a picture the app draws when it's shown, with a gray caption |

Rules:

1. **Ids** on every chapter and topic: lowercase words joined by hyphens. They never change once
   released ("?" buttons and links use them), and every translation uses the same ids in the
   same order. Nothing deeper than `<h3>`: use `<b>` lead-ins inside a topic.
2. **Order:** the window and getting started first; the work, in the order people do it; then
   files, printing and settings; Updates and privacy; Keyboard shortcuts; and All commands last.
3. **Name commands exactly as the menus and ribbon show them**, in bold, with the path:
   `<b>File &gt; Save as...</b>`. Each app's self-test checks that every menu command is in its
   manual.
4. **Plain words**, short sentences, American spelling. Say what a thing does and how to use it;
   no marketing or filler ("seamless", "robust"). Escape `&`, `<`, `>`.
5. **Platform differences** in the text where they matter ("On a Mac, Cmd instead of Ctrl").
6. **No scripts or style sheets** in the manual: the look comes from `template.json` only.

### Pictures

Drawn by the app when shown (`kz:` names the app defines: a ribbon group, an icon, a sample page,
a sample rung...), in the colors of the theme shown, never stored screenshots that go stale.
Any shape fits: a page, an icon, or a wide, short strip (KanzonasCAD's rungs, about 760 x 130 px
at 11 pt). A picture is never wider than the text column; a caption, when it has one, is
`<p class="cap">` right after it.

### Keyboard shortcuts and All commands

- **Keyboard shortcuts** (`<h2 id="shortcuts">`): a two-column table, Keys | Command.
- **All commands** (`<h2 id="commands">`), the last chapter, made by the app from its own
  commands when the window opens, so it is never out of date: a table per group (each menu, or
  the CAD command line), columns **Command | Menu or short names | Shortcut | What it does**
  (a column no command in that table uses is left out: KanzonasCAD's command line has
  Command | Short names | What it does). What it does is the command's own tooltip, or a
  description the app keeps for commands whose tooltip only repeats the name; a test in the app
  fails if a command has neither.

## The command line's list of commands

Where an app has a command line (KanzonasPDF's CAD mode, KanzonasCAD) or a command palette, the
list of commands it suggests while you type works the same way (the owner, 10 Dec 2026), as
KanzonasPDF's CAD command line does:

- **Shows from 2 letters typed** (letters and digits counted), right above the line, at most 10
  rows at once (more: it scrolls), at least as wide as the line (360 to 560 px).
- **Matches the start of a name or of any word in it**, ignoring case and accents: "rot" finds
  Rotate and Rotate page left, never letters scattered through a name. A short name (M, CO, RO)
  finds its command. Each letter typed narrows the list.
- **Order:** the app's own drawing commands first; then the others, those whose name starts with
  what was typed before those where a later word does, then the ones used most recently.
- **Each row:** the command's name, then its short name (CAD commands) or its menu path in
  parentheses, then its shortcut.
- **Picking:** Up and Down move through the list, Enter runs the one picked; a click runs it.
  Escape closes the list. The list never takes the focus from the line.
- **Enter without picking** runs only a sure match: a whole name, a short name, or the start of
  exactly one command's name with at least 3 letters typed. Otherwise nothing runs, the text
  stays selected, and the status bar says why ("Unknown command: ...", or "... could be several
  commands: type more of the name, or pick one in the list with Up and Down and press Enter.").
  Enter on an empty line repeats the last command.

## Strings to translate

`<App> user manual`, `Contents`, `Search the manual: Enter for the next place, Shift+Enter for
the one before`, `Search the manual`, `{n} found`, `Not found`, `Back (Alt+Left)`,
`Forward (Alt+Right)`, `Smaller text (Ctrl+minus)`, `Larger text (Ctrl+plus)`,
`Places found`, `Previous chapter`, `Next chapter`, `Close`, `Shortcut:`, `Tip:`,
`All commands`.
