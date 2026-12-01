"""Import-a-deck-list dialog."""
from __future__ import annotations

import html

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QPlainTextEdit, QVBoxLayout

from .i18n import tr
from . import deckcode

EXAMPLE = "1x ST01-U02\n1x ST01-T02\n2x EX01-T05"


class PasteDeckDialog(QDialog):
    """Empty text box (every time it opens) with a live summary of what it found.

    "Select these cards" replaces the current selection with the deck.
    """

    def __init__(self, parent, known: set[str]):
        super().__init__(parent)
        self.setWindowTitle(tr("Import deck list"))
        self.resize(460, 420)
        self.known = known
        self.result_cards: dict[str, int] = {}
        v = QVBoxLayout(self)
        intro = QLabel(tr("Paste a deck list – one card per line, like <code>1x ST01-U02</code>. "
                       "Card names, extra text and missing quantities are fine."))
        intro.setWordWrap(True)
        v.addWidget(intro)
        self.text = QPlainTextEdit()
        self.text.setPlaceholderText(EXAMPLE)
        v.addWidget(self.text, 1)
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        self.summary.setTextFormat(Qt.RichText)
        v.addWidget(self.summary)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.ok = self.buttons.button(QDialogButtonBox.Ok)
        self.ok.setText(tr("Select these cards"))
        self.ok.setToolTip(tr("Replaces the cards selected now on every tab"))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        v.addWidget(self.buttons)
        self.text.textChanged.connect(self._update)
        self._update()
        self.text.setFocus()  # ready for Ctrl+V

    def _update(self):
        res = deckcode.parse(self.text.toPlainText(), self.known)
        self.result_cards = res.cards
        e = html.escape
        if not res.cards and not res.unknown:
            msg = tr("No card codes found yet.") if self.text.toPlainText().strip() else ""
        else:
            n = len(res.cards)
            msg = (tr("<b>{total} card{s}</b> ({n} different) will be selected.", total=res.total,
                      s="s" * (res.total != 1), n=n) if res.cards else tr("No known cards found."))
            if res.unknown:
                msg += ("<br><span style='color:#e8a33d'>"
                        + tr("Not in your card list: {codes}", codes=e(", ".join(res.unknown))) + "</span> "
                        + tr("– try Cards → Update cards first."))
        if res.truncated:
            msg += tr("<br>Only the first part of a very long text was read.")
        self.summary.setText(msg)
        self.ok.setEnabled(bool(res.cards))
