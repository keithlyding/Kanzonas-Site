"""Try the help window on an app's real manual, without the app.

    QT_QPA_PLATFORM=offscreen python3 help/try_window.py PATH/TO/manual.py VARIABLE [OUT_DIR]

Reads the manual's HTML from that module's VARIABLE (a string literal: MANUAL in KanzonasPDF,
_HTML in KanzonasCAD), opens it in help_window.py, searches it, and saves pictures of the
contents page and of the second chapter, light and dark, in OUT_DIR (default: the current
folder). Headings without an id get one here (the window lists only <h2 id> and <h3 id>), and
it says how many: an app's manual must give them their own. It also lists each paragraph, list
item or table cell with a bold lead-in in its middle (". <b>Another point:</b>"): a second
thought that should start its own (SPEC.md, Writing the manual, rule 7).
"""
import ast
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtGui import QColor, QPalette  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

import help_window  # noqa: E402


def manual_html(path, name):
    for node in ast.parse(open(path, encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name
                                                for t in node.targets):
            return node.value.value
    raise SystemExit("%s has no string %s" % (path, name))


LEAD_IN = re.compile(r"[.;)]\s+<b>([^<]{2,60}?)(?::\s*</b>|</b>\s*:)")


def mid_lead_ins(html):
    """(lead-ins, the block's start) for each <p>, <li> or <td> with a <b>...:</b> lead-in
    after a sentence of its own: a new point in the middle of a block."""
    found = []
    for _tag, body in re.findall(r"<(p|li|td)\b[^>]*>(.*?)</\1>", html, re.S):
        leads = LEAD_IN.findall(body)
        if leads:
            start = " ".join(re.sub(r"<[^>]+>", " ", body).split()[:10])
            found.append((leads, start))
    return found


def dark_palette():
    """A dark palette like the apps' dark theme, so the dark pictures look as they will."""
    p = QPalette()
    for role, color in ((QPalette.Window, "#2b2b2b"), (QPalette.Base, "#1e1e1e"),
                        (QPalette.AlternateBase, "#262626"), (QPalette.Text, "#e6e6e6"),
                        (QPalette.WindowText, "#e6e6e6"), (QPalette.Button, "#353535"),
                        (QPalette.ButtonText, "#e6e6e6"), (QPalette.Highlight, "#2f65ca"),
                        (QPalette.HighlightedText, "#ffffff"), (QPalette.Link, "#7fb2ff")):
        p.setColor(role, QColor(color))
    return p


def main():
    path, name = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else "."
    html = manual_html(path, name).replace("{version}", "test").replace("{trace}", "Trace")
    added = [0]

    def give_id(m):
        added[0] += 1
        return "<%s id=\"t-%d\">" % (m.group(1), added[0])
    html = re.sub(r"<(h[23])>", give_id, html)
    app = QApplication([])
    app.setStyle("Fusion")
    light = app.palette()
    for dark in (False, True):
        app.setPalette(dark_palette() if dark else light)
        dlg = help_window.ManualDialog(html, title="User manual", dark=lambda d=dark: d)
        dlg.resize(1080, 760)
        if not dark:
            topics = sum(len(c.topics) for c in dlg.chapters)
            sys.stdout.write("%d chapters, %d topics; %d headings had no id\n"
                             % (len(dlg.chapters), topics, added[0]))
        tag = "dark" if dark else "light"
        dlg.show()
        dlg.go(help_window.HOME)
        app.processEvents()
        dlg.grab().save(os.path.join(out, "help-%s-contents.png" % tag))
        dlg.go(1 if len(dlg.chapters) > 1 else 0)
        app.processEvents()
        dlg.grab().save(os.path.join(out, "help-%s-chapter.png" % tag))
        dlg.close()
    mixed = mid_lead_ins(html)
    for leads, start in mixed:
        sys.stdout.write("%s...: %s\n" % (start, "; ".join(" ".join(x.split()) for x in leads)))
    sys.stdout.write("%d blocks with a lead-in in the middle\n" % len(mixed))


if __name__ == "__main__":
    main()
