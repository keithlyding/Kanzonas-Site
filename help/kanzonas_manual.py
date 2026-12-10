"""The Kanzonas user manual window, shared by every Kanzonas app (Help > User manual, F1).

Single source of truth: the Kanzonas-Site repository's help/ folder (the owner's decision,
Dec 2026). Apps copy this file in unchanged and record where it came from (help/README.md);
changes are made there and copied out again, never edited in an app.

The app supplies its own manual as HTML (see help/SPEC.md for how to write it) and calls:

    from .kanzonas_manual import ManualWindow
    win = ManualWindow("KanzonasCAD", html, tr=tr, parent=None, pdf_name="KanzonasCAD user manual")
    win.show_at("wires")          # or win.show_at() for the top

What the window does (help/SPEC.md has the details):
- a search box over everything: typing narrows the contents to the chapters and sections that
  mention it, with how often, lights every match in the text, and Next / Previous (Enter /
  Shift+Enter) go through them, with "3 of 12" beside them;
- the contents on the left: chapters (<h2>) with their sections (<h3>) under them; a click
  scrolls the text there;
- Save as PDF... (the whole manual, Letter, to read or print away from the program) and Close;
- Ctrl+F (Cmd+F on a Mac) goes to the search box; links to web pages open in the browser.

Needs only PySide6. Every visible word goes through tr(), so an app with translations passes
its own; the default leaves the English as it is.
"""

import html as _html
import re

from PySide6.QtCore import QMarginsF, Qt, QTimer
from PySide6.QtGui import (QColor, QKeySequence, QPageLayout, QPageSize, QPdfWriter, QShortcut,
                           QTextCharFormat, QTextCursor, QTextDocument)
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel,
                               QLineEdit, QMessageBox, QPushButton, QSplitter, QTextBrowser,
                               QTextEdit, QTreeWidget, QTreeWidgetItem, QVBoxLayout)

TEMPLATE_VERSION = "1.0"

_HEAD = re.compile(r"<h([23])((?:\s[^>]*)?)>(.*?)</h\1>", re.S | re.I)
_ID = re.compile(r'\bid\s*=\s*"([^"]+)"', re.I)


def prepare(html):
    """(html, chapters): the manual with an anchor before every <h2> and <h3> (its own id, or
    ch-1, ch-2... when it has none), and [(level, title, anchor, plain text under it)] in order,
    the text running to the next heading (for the contents and the search)."""
    out, heads, last, n = [], [], 0, 0
    for m in _HEAD.finditer(html):
        n += 1
        found = _ID.search(m.group(2) or "")
        anchor = found.group(1) if found else "ch-%d" % n
        out.append(html[last:m.start()])
        out.append('<a name="%s"></a>' % anchor)
        heads.append((int(m.group(1)), m.group(3), anchor, len("".join(out))))
        last = m.start()
    out.append(html[last:])
    text = "".join(out)
    chapters = []
    for i, (level, title, anchor, start) in enumerate(heads):
        end = heads[i + 1][3] if i + 1 < len(heads) else len(text)
        body = _html.unescape(re.sub(r"<[^>]+>", " ", text[start:end]))
        plain_title = _html.unescape(re.sub(r"<[^>]+>", "", title)).strip()
        chapters.append((level, plain_title, anchor, re.sub(r"\s+", " ", body)))
    return text, chapters


def plain_text(html):
    """The manual as plain text (for checks such as "the manual covers every command")."""
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", html)))


def save_pdf(html, path, title):
    """The whole manual as a PDF at path (Letter, 15 mm margins). Raises OSError when the file
    can't be written."""
    with open(path, "ab"):
        pass                                     # (fails now, with its reason, if it can't)
    pdf = QPdfWriter(path)
    pdf.setPageSize(QPageSize(QPageSize.Letter))
    pdf.setPageMargins(QMarginsF(15, 15, 15, 15), QPageLayout.Millimeter)
    pdf.setTitle(title)
    doc = QTextDocument()
    doc.setHtml(html)
    doc.print_(pdf)
    del pdf                                      # (finishes the file)
    return path


class ManualWindow(QDialog):
    """The manual's window. app: the app's name ("KanzonasPDF"); html: its manual; tr: the
    app's translation function; parent: None for a window of its own that can stay open beside
    the work (the usual), or a window to wait with (from a window that waits for an answer);
    pdf_name: the file name Save as PDF... offers (without .pdf); folder: where it offers it."""

    def __init__(self, app, html, tr=None, parent=None, pdf_name=None, folder=""):
        super().__init__(parent)
        self.tr_ = tr or (lambda s: s)
        t = self.tr_
        self.app = app
        self.title = t("%s user manual") % app
        self.pdf_name = pdf_name or self.title
        self.folder = folder
        self.setWindowTitle(self.title)
        self.resize(1000, 720)
        self.html, self.chapters = prepare(html)

        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(t("Search the manual (Enter: next, Shift+Enter: previous)"))
        self.search.setClearButtonEnabled(True)
        self.search.setAccessibleName(t("Search the manual"))
        self.prev_button = QPushButton(t("Previous"))
        self.next_button = QPushButton(t("Next"))
        self.count = QLabel("")
        self.count.setMinimumWidth(90)
        top.addWidget(self.search, 1)
        top.addWidget(self.prev_button)
        top.addWidget(self.next_button)
        top.addWidget(self.count)
        lay.addLayout(top)

        split = QSplitter()
        self.contents = QTreeWidget()
        self.contents.setHeaderHidden(True)
        self.contents.setAccessibleName(t("Contents"))
        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setHtml(self.html)
        self._items = []
        parent_item = None
        for level, title, anchor, body in self.chapters:
            item = QTreeWidgetItem([title])
            item.setData(0, Qt.UserRole, anchor)
            if level == 2 or parent_item is None:
                self.contents.addTopLevelItem(item)
                parent_item = item
            else:
                parent_item.addChild(item)
            self._items.append((item, title, (title + " " + body).lower()))
        self.contents.expandAll()
        self.contents.itemClicked.connect(
            lambda item, _c: self.browser.scrollToAnchor(item.data(0, Qt.UserRole)))
        split.addWidget(self.contents)
        split.addWidget(self.browser)
        split.setStretchFactor(1, 1)
        split.setSizes([260, 740])
        lay.addWidget(split, 1)

        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.button(QDialogButtonBox.Close).setText(t("Close"))
        buttons.rejected.connect(self.close)
        self.pdf_button = buttons.addButton(t("Save as PDF..."), QDialogButtonBox.ActionRole)
        self.pdf_button.clicked.connect(self.save_as_pdf)
        lay.addWidget(buttons)

        self._hits, self._at = [], -1
        self.search.textChanged.connect(lambda _t: self.find_all())
        self.search.returnPressed.connect(self._enter)
        self.next_button.clicked.connect(lambda: self.go(1))
        self.prev_button.clicked.connect(lambda: self.go(-1))
        QShortcut(QKeySequence.Find, self, activated=self.search.setFocus)
        self.search.setFocus()

    # ---- opening ----
    def show_at(self, anchor=None):
        """Show the window (in front), at a chapter or section's anchor, or where it was."""
        self.show()
        self.raise_()
        self.activateWindow()
        if anchor:
            # (once it is laid out: before that there is nowhere to scroll)
            QTimer.singleShot(0, self.browser, lambda: self.browser.scrollToAnchor(anchor))

    # ---- searching ----
    def find_all(self):
        words = self.search.text().strip()
        low = words.lower()
        for item, title, body in self._items:
            n = body.count(low) if low else 0
            item.setText(0, "%s  (%d)" % (title, n) if low and n else title)
            item.setHidden(bool(low) and n == 0)
        for item, _t, _b in self._items:        # a chapter stays when one of its sections matches
            if low and any(not item.child(k).isHidden() for k in range(item.childCount())):
                item.setHidden(False)
        hits = []
        if low:
            doc = self.browser.document()
            cur = doc.find(words, 0)
            while not cur.isNull():
                hits.append(QTextCursor(cur))
                cur = doc.find(words, cur)
        lit = QTextCharFormat()
        lit.setBackground(QColor(255, 220, 60))
        lit.setForeground(QColor(0, 0, 0))
        marks = []
        for c in hits:
            sel = QTextEdit.ExtraSelection()
            sel.cursor, sel.format = c, lit
            marks.append(sel)
        self.browser.setExtraSelections(marks)
        self._hits, self._at = hits, -1
        if not low:
            self.count.setText("")
        elif not hits:
            self.count.setText(self.tr_("Not found"))
        else:
            self.go(1)

    def go(self, step):
        if not self._hits:
            return False
        self._at = (self._at + step) % len(self._hits)
        self.browser.setTextCursor(self._hits[self._at])
        self.browser.ensureCursorVisible()
        self.count.setText(self.tr_("%d of %d") % (self._at + 1, len(self._hits)))
        return True

    def _enter(self):
        from PySide6.QtWidgets import QApplication
        self.go(-1 if QApplication.keyboardModifiers() & Qt.ShiftModifier else 1)

    # ---- Save as PDF ----
    def save_as_pdf(self, path=None):
        """Save as PDF...: the whole manual. Returns the path saved, or None."""
        import os
        t = self.tr_
        if path is None:
            path, _f = QFileDialog.getSaveFileName(
                self, t("Save the user manual as PDF"),
                os.path.join(self.folder or "", self.pdf_name + ".pdf"), "PDF (*.pdf)")
            if not path:
                return None
        try:
            return save_pdf(self.html, path, self.title)
        except OSError as err:
            QMessageBox.warning(self, t("Save as PDF"),
                                t("Couldn't write %s (open in another program?):\n%s")
                                % (path, err.strerror or err))
            return None
