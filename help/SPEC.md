# Kanzonas help template

Every Kanzonas app (KanzonasPDF, KanzonasCAD, and KanzonasSVG when it moves to it) shows its user
manual in the same window: `help/help_window.py` in this repository, the single source of truth
(the owner's decisions, 10 Dec 2026, as for the logos in `brand/`). It is template A (blue
numbered headings, tips in a pale box) with D's colored "Tip:" label, and the owner's wider
spacing. Each app copies the file in **unchanged** and passes in what is its own: the manual's
HTML, the window's title, extra chapters (its generated list of commands), its pictures, icons,
dark mode, settings and translator. **The contents are the app's; the look and the window are
this file's.**

A change to the window is made here first, with the owner's approval through the site session,
then each app's session copies the new version in (README.md in this folder). The apps don't
copy a new version in right away: each does it the next time it changes its own help, or when
the owner asks (the owner, 10 Dec 2026).

**Every change to an app's help is checked with the site session first** (the owner, 10 Dec
2026): before a change to an app's manual, its All commands chapter or its command line's list of
commands merges, its session sends the site session what changes (and a picture when it shows),
and the site session checks it against this file and answers, asking the owner where the
template itself would change.

Template version: `TEMPLATE_VERSION` in `help_window.py` (3.0: the shared window, from
KanzonasPDF's, with 150% line height and 12 px after a paragraph; 3.0.1: the contents mark the
chapter opened, not a topic far down in it; 3.0.2: a shortcut and the where line under it sit
together, 2 px apart; 3.0.3: words in quotes are searched as whole words; 3.0.4: A+ and A- change the text size, not only the margins (the owner, 12 Dec 2026: they only changed the margins), and the default is 12 pt, not 11; 3.0.5: search as you type starts at the second letter, Enter searches for one, the list shows the first 200 places and how many more, and the window can be maximized (the owner, 14 Dec 2026: search was slow, each letter waiting; "the help file should be able to be maximized to fill the whole screen"); 3.0.6: F1 finds a tool named in Chinese, Japanese or Korean inside a topic's title, as these languages put no spaces between words (KanzonasPDF's Chinese manual, 17 Dec 2026; the owner approved)). Rule changes in this file with no change to the window: 11 Dec 2026, the command
line's list: Enter runs the highlighted row (the owner's approval, given to the KanzonasCAD session); 12 Dec 2026, one thought per paragraph (rule 7 under Writing the manual).

## Using it in an app

```python
from . import help_window
help_window.set_translator(tr)                  # once; English until set
dlg = help_window.ManualDialog(
    manual_html, parent,
    title="KanzonasCAD user manual",
    extra=[("commands", tr("All commands"), commands_html)],   # chapters added at the end
    pictures=lambda name, dark: image_or_None,  # for <img src="kz:name">: the app's own names
    icons=lambda name: qicon,                   # "back", "forward", "contents" (else Qt's)
    dark=lambda: is_dark,                       # else read from the palette
    settings=qsettings, settings_key="manual_size")             # where the text size is kept
dlg.show_topic("Wire numbers")                  # F1: exact name, then starts-with, then a word
                                                # (a Chinese, Japanese or Korean name: anywhere in a title)
```

It needs only Python's standard library and PySide6. It names no app.

## The window

- **Window:** a window of its own with minimize, maximize and close buttons (maximized, it
  fills the screen); it opens at 1080 x 760.
- **Top:** Back, Forward, Contents, the search box (it stretches), "n of total", A-, A+.
- **Left:** the contents: "Contents" (the home page: the title, the introduction and the numbered
  chapter list), then "N. Chapter" with its "N.k Topic" items. While searching, the list of
  places found (chapter, topic and the words around it) takes its place: the first 200, then a
  line "N more: Enter goes through them all".
- **Right:** one chapter at a time, in a centered column 760 px wide at 12 pt (scaled with the
  text size), a "Contents > N. Chapter" line above its title, links to the chapters before and
  after it at the end.
- **Bottom:** Previous chapter, Next chapter, Close. No button takes Enter.
- **Keys:** Ctrl+F the search box; Enter or F3 the next place found, Shift+Enter or Shift+F3 the
  one before; Alt+Left / Alt+Right back and forward through the places visited; Ctrl+plus,
  Ctrl+=, Ctrl+minus and Ctrl+wheel the text size: 9, 10, 11, 12 (the default), 13, 14, 16, 18
  and 20 pt, remembered.
- **Search** covers every chapter as you type, from the second letter (one letter is found
  almost everywhere: Enter searches for it), ignoring capitals and accents: the whole phrase
  first, otherwise paragraphs holding all the words. A word or phrase typed in quotes ("arc",
  "fit page"; also “”, „ and «») is found as whole words only: "arc" finds Arc but not
  search or arcs (the owner, 11 Dec 2026); words outside quotes are found inside others, as
  before. Every place found in the chapter shown is marked, the current one in the stronger
  color. A word not found keeps your place and says "Not found".
- **Light and dark** follow the app.

## The look

- **Colors (light / dark):** headings #1f5fa8 / #7fb2ff; tip box #fff6d6 / #3a3520; "Tip:"
  #9a6b00 / #e0b84a; key chip #e6e9ee / #3a3f47; gray (where, captions, breadcrumb) #707070 /
  #9a9a9a; search: places found #fff17a / #6b5a00, the current one #ffb347 / #a86400.
- **Sizes:** h1 2x the text size, h2 1.8x, h3 1.3x (2x the size in px above it); captions and
  breadcrumb 1 pt smaller.
- **Spacing** (the owner, 10 Dec 2026: the old lines were "spaced way too tightly"): line height
  150%, 12 px after a paragraph and after a tip box, 6 px between list items. A shortcut and the
  where line right under it are one block, 2 px apart (the owner, 10 Dec 2026).

## Writing the manual (the app's HTML)

One HTML string per language in the app's own code (never a data file).

| Write | Shown as |
|---|---|
| `<h1>App user manual</h1>` then a short paragraph | the Contents page's title and introduction |
| `<h2 id="wires">Wires</h2>` | a chapter, numbered when shown |
| `<h3 id="wire-numbers">Wire numbers</h3>` | a topic, numbered 7.1... and listed under its chapter |
| `<p class="shortcut">Ctrl+W, F3</p>` | "Shortcut:" and each key in a gray chip (keys separated by ", ", " or ", " / ") |
| `<p class="where">Home tab, Draw; Tools &gt; Markup</p>` | where it is, gray, right under the topic name |
| `<ol><li>...</li></ol>` | steps, numbered |
| `<p class="tip">...</p>` | a tip box, full width, with "Tip:" |
| `<p align="center"><img src="kz:NAME"><br><span class="cap">caption</span></p>` | a picture the app draws when it's shown, with a gray caption |
| `<a href="#topic-id">` | a link to any topic in any chapter (http links open the browser) |

Rules:

1. **Every chapter and topic has an id** (`<h2 id>`, `<h3 id>`): the window lists only those.
   Lowercase words joined by hyphens; they never change once released ("?" buttons and links
   use them); every translation uses the same ids in the same order. Numbers are never written
   in the HTML. Nothing deeper than `<h3>`: use `<b>` lead-ins inside a topic.
2. **Under a topic's name**, all optional and in this order: shortcut, where; then a few
   numbered steps; then the details; tips where they help.
   A shortcut line holds keys only, separated by ", ", " or " or " / ": each piece becomes one
   key chip, so a word or a ";" in it ends up inside a chip. Another command's keys (Save As,
   Redo) go in the text, or in a Keys | Command table when a topic has several.
3. **Order:** the window and getting started first; the work, in the order people do it; then
   files, printing and settings; Updates and privacy; Keyboard shortcuts
   (`<h2 id="shortcuts">`, a two-column table, Keys | Command); and All commands last.
4. **Name commands exactly as the menus and ribbon show them**, in bold, with the path:
   `<b>File &gt; Save as...</b>`. Each app's self-test checks that every menu command is in its
   manual.
5. **Plain words**, short sentences, American spelling. Say what a thing does and how to use it;
   no marketing or filler ("seamless", "robust"). Escape `&`, `<`, `>`.
6. **Platform differences** in the text where they matter ("On a Mac, Cmd instead of Ctrl").
7. **One thought per paragraph** (the owner, 12 Dec 2026: "It needs to have some separation
   between, like, paragraphs and stuff"; "I don't want paragraphs to be limited by word count.
   But they do need to be limited by thought."): each paragraph, list item or table cell says
   one thing: what a command does, one option, one case. The next point starts a new paragraph
   or list item, and a `<b>` lead-in that names a new point starts one, never the middle of
   one. A command with many options is a short paragraph, then a list with one option per
   item, or several topics. No word limit.
   **Skimmable** (the owner, 12 Dec 2026: "It needs to be skimmable to find the thing I'm
   looking for"): someone scanning down the page finds their point from the starts of the
   paragraphs alone. Each paragraph or list item about one option or case starts with its name
   in bold (the setting, the key, the case: "<b>Turning a line:</b>", "<b>Joined lines:</b>");
   the details follow it, and what's rare or historical ("Up to 0.24...") comes last or goes. `try_window.py` lists the blocks with a lead-in in
   their middle, as a start; the help check reads for the rest.
8. **Plain HTML otherwise**: Qt's text view shows HTML 4 and part of CSS 2 (no rounded corners
   or shadows; backgrounds only on tables and cells, which is why the tip box is a table). No
   scripts or style sheets in the manual: the look is this file's.

### Pictures

Drawn by the app when shown (the `kz:` names are the app's own: a ribbon group, an icon, a
sample page, a sample rung...), in the colors of the theme shown, never stored screenshots that
go stale. Any shape fits: a page, an icon, or a wide, short strip (KanzonasCAD's rungs, about
760 x 130 px at 12 pt). A picture is never wider than the text column.

### All commands

The last chapter, passed in with `extra`, made by the app from its own menus and commands when
the window opens, so it never falls behind them: one `<h3>` per menu (or per group, such as the
CAD command line), each a table (width 100%, border 1, cell padding 4) with the columns
**Command** (bold, its submenu in `<small>` under it), **Shortcut** and **What it does**; a CAD
command line's table has **Command | Short names | What it does**. What it does is the
command's own tooltip, or a description the app keeps for commands whose tooltip only repeats
the name; a test in the app fails if a command has neither.

## The command line's list of commands

Where an app has a command line (KanzonasPDF's CAD mode, KanzonasCAD), the list of commands it
suggests while you type works the same way (the owner, 10 Dec 2026: part of the template;
changing a rule here needs the owner's approval), as follows:

- **Shows from 2 letters typed** (letters and digits counted), right above the line, at most 10
  rows at once (more: it scrolls). It is as wide as the line, but at least 360 and at most
  560 px. It never takes the focus from the line.
- **Matches the start of a name or of any word in it**, ignoring case and accents: "rot" finds
  Rotate and Rotate page left, never letters scattered through a name. A CAD command's short
  name (M, CO, RO) finds it. Each letter typed narrows the list. Commands that can't be used now
  (grayed out in the menus) are left out.
- **Order:** a command whose short name or whole name was typed exactly comes first (see
  Picking). Then the CAD commands (Move, Copy, Rotate..., in their own order). Then the other
  commands: those whose name starts with what was typed before those where a later word does;
  within each, the most recently used first, then A to Z. Where two commands share a name (in
  KanzonasPDF, the Markup tab's Rectangle and the Drawing tab's), the everyday one is listed and
  the other is found by its fuller name ("drawing rect").
- **Each row:** a CAD command shows "Name   SHORT   (CAD)"; any other command
  "Name   (Menu path)   shortcut".
- **Picking:** Enter runs the highlighted row, the first row included, with no need for Up or
  Down (the owner, 11 Dec 2026: "whichever option in the drop down that is highlighted needs to
  be able to press enter to select it"); Up and Down move the highlight, and a click runs a
  row. A command whose short name or whole name was typed exactly is the first row (AR: Array
  before Arc; EX: Extend). Space runs a row only after Up or Down, since a name can contain a
  space.
- **With no list showing** (a name typed or pasted in one go), **Enter runs only a sure
  match:** a CAD command's short name or name; a command's whole name ("..." ignored); or the
  start of one command's name, or of a word in it, with at least 3 letters typed. Otherwise nothing runs, the text stays selected, and the app says why (on the
  status bar, or in its command-line history where it keeps one, as KanzonasCAD does):
  "Unknown command: ...", or "... could be several commands: type more of the name, or pick one
  in the list with Up and Down and press Enter.", or, for a command that matches but can't be
  used now, "... can't be used now (open a document first?)."
- **Safety:** commands that close a window or take something out of the document run only when
  typed in full (in KanzonasPDF: Exit, Close tab, Delete pages, Remove crop, Remove security,
  Clear all digital signatures, Delete comments, Remove background, Remove watermarks, Delete
  selected annotation). EX is Extend, never Exit.
- **Escape** clears what was typed, which closes the list; with nothing typed, it cancels the
  running command, or else what's started or selected.
- **Enter on an empty line** repeats the last command.

A command palette (KanzonasPDF's Ctrl+Shift+P) is a search box, not a command line, and keeps its
own rules (the owner, 10 Dec 2026): letters in order anywhere in a name, recent commands shown
with nothing typed, Enter runs the top row.

## Strings to translate

The window's own words, for each app's translations: "Back (Alt+Left)", "Close", "Contents",
"Forward (Alt+Right)", "Larger text (Ctrl+plus)", "Next chapter", "Not found", "Places found",
"Previous chapter", "Search the manual", "Search the manual: Enter for the next place,
Shift+Enter for the one before", "Shortcut:", "{n} more: Enter goes through them all", "Smaller text (Ctrl+minus)", "Tip:", "{n} found",
"{n} of {total}".
