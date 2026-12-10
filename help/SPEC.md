# Kanzonas user manual: the shared template

Every Kanzonas app (KanzonasPDF, KanzonasCAD, and KanzonasSVG when it moves to it) shows its
user manual the same way, from the same code: `help/kanzonas_manual.py` in this repository, the
single source of truth (the owner's decision, Dec 2026). Each app writes its own manual text;
the window and the rules for the text are kept here. To change either, change it here and copy
it into the apps (README.md in this folder).

Template version: see `TEMPLATE_VERSION` in `kanzonas_manual.py`.

## The window (Help > User manual, F1)

- **Title:** "<App> user manual". About 1000 x 720 the first time.
- **A window of its own** (no parent), so it can stay open beside the work, go behind it or onto
  another screen. Asked for again, the same window comes to the front (the app keeps it). From a
  window that waits for an answer (a "?" button in a dialog), the app opens one with that dialog
  as its parent and waits with it.
- **Top:** a search box ("Search the manual (Enter: next, Shift+Enter: previous)"), Previous,
  Next, and the match count ("3 of 12", or "Not found").
  - Typing narrows the contents to the chapters and sections that mention it, each with how
    often ("Wires (12)"); a chapter stays when one of its sections matches.
  - Every match is lit (yellow) in the text; Enter / Next goes to the next, Shift+Enter /
    Previous to the one before, round and round.
  - Ctrl+F (Cmd+F on a Mac) goes to the search box. It has the focus when the window opens.
- **Left:** the contents, about 260 px: chapters (`<h2>`) with their sections (`<h3>`) under them,
  all open. A click scrolls the text to it.
- **Right:** the manual. Links to web pages open in the browser.
- **Bottom:** **Save as PDF...** (the whole manual, Letter, 15 mm margins, titled "<App> user
  manual"; a file that can't be written says why) and **Close**.
- **Opening at a place:** `show_at("anchor")`: the "?" buttons in dialogs open the manual at
  their chapter or section.
- **Languages:** every word the window shows goes through the app's `tr()`. The strings to
  translate are listed at the end of this file.

## Writing the manual (the app's HTML)

One HTML string per language, in the app's own `manual.py` (packaged with the app, never a data
file). The template reads its structure from the headings, so:

1. **Start** with `<h1><App> user manual</h1>` and one short paragraph: what the app is, and
   "Use the contents on the left, or search above."
2. **Chapters** are `<h2 id="...">`, **sections** inside them `<h3 id="...">`. Nothing deeper:
   use `<b>` lead-ins inside a section instead.
   - Give every chapter and section an `id`: lowercase words joined by hyphens (`id="wires"`,
     `id="wire-numbers"`). Ids never change once released: "?" buttons and links use them. A
     heading without an id still works (it gets `ch-1`, `ch-2`...), but can't be linked to.
   - Every translation uses the same ids, in the same order.
3. **Order:** the window and getting started first; the work, in the order people do it; then
   files, printing and settings; **Updates and privacy**; and **Keyboard shortcuts** last,
   `<h2 id="shortcuts">`, as a two-column table: `<tr><th>Keys</th><th>Command</th></tr>`.
4. **Name commands exactly as the menus and ribbon show them**, in bold, with the path:
   `<b>File &gt; Save as...</b>`, "(Schematic tab, Draw)". Each app's self-test checks that every
   menu command is in its manual.
5. **Plain words**, short sentences, American spelling. Say what a thing does and how to use
   it; no marketing, no filler ("seamless", "robust"). Escape `&`, `<`, `>` as `&amp;`,
   `&lt;`, `&gt;`.
6. **Platform differences** in the text where they matter ("On a Mac, Cmd instead of Ctrl"),
   or changed before the HTML reaches the template (KanzonasPDF turns its shortcut table into
   the Mac's keys).
7. **No pictures, no scripts, no style sheets**: Qt's text view shows plain HTML, and the
   manual must look the same in the app and in Save as PDF.

## Strings to translate

`%s user manual`, `Search the manual (Enter: next, Shift+Enter: previous)`, `Search the
manual`, `Previous`, `Next`, `Contents`, `Not found`, `%d of %d`, `Close`, `Save as PDF...`,
`Save the user manual as PDF`, `Save as PDF`, `Couldn't write %s (open in another
program?):\n%s`.
