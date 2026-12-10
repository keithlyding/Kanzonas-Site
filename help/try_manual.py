"""Try the manual template on an app's real manual, without the app.

    QT_QPA_PLATFORM=offscreen python3 help/try_manual.py PATH/TO/manual.py VARIABLE [OUT_DIR]

Reads the manual's HTML from that module's VARIABLE (a string literal: MANUAL in KanzonasPDF,
_HTML in KanzonasCAD), opens it in the template, searches it, saves it as PDF and a picture of
the window in OUT_DIR (default: the current folder), and prints what it found. Without
QT_QPA_PLATFORM=offscreen and with a display, the window stays open to try by hand.
"""
import ast
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication  # noqa: E402

import kanzonas_manual  # noqa: E402


def manual_html(path, name):
    for node in ast.parse(open(path, encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return node.value.value
    raise SystemExit("%s has no string %s" % (path, name))


def main():
    path, name = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else "."
    html = manual_html(path, name).replace("{version}", "test").replace("{trace}", "Trace")
    app = QApplication([])
    app_name = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(path))))
    win = kanzonas_manual.ManualWindow(app_name, html)
    chapters = [c for c in win.chapters if c[0] == 2]
    sections = [c for c in win.chapters if c[0] == 3]
    no_id = [c[1] for c in win.chapters if c[2].startswith("ch-")]
    print("%d chapters, %d sections; %d headings without an id%s" % (
        len(chapters), len(sections), len(no_id), (": " + ", ".join(no_id[:8])) if no_id else ""))
    win.search.setText("the")
    print("search 'the':", win.count.text())
    pdf = win.save_as_pdf(os.path.join(out, "manual-test.pdf"))
    print("Save as PDF:", pdf, os.path.getsize(pdf), "bytes")
    win.show_at(win.chapters[0][2])
    app.processEvents()
    win.grab().save(os.path.join(out, "manual-test.png"))
    if os.environ.get("QT_QPA_PLATFORM") != "offscreen":
        app.exec()


if __name__ == "__main__":
    main()
