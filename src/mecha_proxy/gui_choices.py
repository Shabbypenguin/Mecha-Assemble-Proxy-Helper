"""The "What do you want to download?" window: first launch and every Cards → Update cards."""
from __future__ import annotations

from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QGroupBox, QHBoxLayout, QLabel,
                               QRadioButton, QVBoxLayout)

from .i18n import N_, tr
from . import config, i18n

# what can be downloaded, in the order shown; card types first
KINDS = ["unit", "tactics", "other", "scenarios", "maps"]
KIND_LABELS = {"unit": N_("Unit cards"), "tactics": N_("Tactics cards"), "other": N_("Tokens"),
               "scenarios": N_("Scenarios"), "maps": N_("Maps")}


def chosen_types(prefs: dict) -> list[str]:
    """The kinds the user wants (everything until they choose otherwise)."""
    got = prefs.get("download_types")
    if not isinstance(got, list):
        return list(KINDS)
    return [k for k in KINDS if k in got]


class DownloadChoicesDialog(QDialog):
    """Paper size + what to download. hints: {kind: "15 cards" / "about 42 MB"} shown next to each box."""

    def __init__(self, parent, prefs: dict, hints: dict[str, str] | None = None,
                 map_sizes: dict[str, str] | None = None, first_run: bool = False):
        super().__init__(parent)
        self.setWindowTitle(tr("What do you want to download?"))
        self.map_sizes = map_sizes or {}
        v = QVBoxLayout(self)
        intro = QLabel((tr("Welcome! ") if first_run else "")
                       + tr("Pick the card language, your paper size and what to download from Bandai's site. "
                         "Anything you leave out gets no tab; you can change this every time you update."))
        intro.setWordWrap(True)
        v.addWidget(intro)

        lang_box = QGroupBox(tr("Card language"))
        lv = QVBoxLayout(lang_box)
        self.lang_combo = QComboBox()
        for key, lang in config.LANGUAGES.items():
            self.lang_combo.addItem(lang.label, key)
        current = config.language(prefs.get("language")).key
        self.lang_combo.setCurrentIndex(max(0, self.lang_combo.findData(current)))
        lv.addWidget(self.lang_combo)
        self.lang_note = QLabel("")
        self.lang_note.setWordWrap(True)
        self.lang_note.setObjectName("muted")
        lv.addWidget(self.lang_note)
        v.addWidget(lang_box)
        # the paper the user picked themselves (a forced A4 for one language doesn't overwrite it)
        user = prefs.get("paper_user", prefs.get("paper"))
        self._user_paper = user if user in config.PAPER_SIZES else config.DEFAULT_PAPER

        paper_box = QGroupBox(tr("Paper"))
        ph = QHBoxLayout(paper_box)
        self.paper_group = QButtonGroup(self)
        self.paper_radios = {}
        for key, (label, _) in config.PAPER_SIZES.items():
            r = QRadioButton(tr(label))
            self.paper_group.addButton(r)
            self.paper_radios[key] = r
            ph.addWidget(r)
            r.toggled.connect(self._update)
            r.clicked.connect(self._remember_paper)
        ph.addStretch()
        self.paper_radios[self._user_paper].setChecked(True)
        v.addWidget(paper_box)

        what = QGroupBox(tr("Download"))
        wv = QVBoxLayout(what)
        self.boxes: dict[str, QCheckBox] = {}
        chosen = chosen_types(prefs)
        hints = hints or {}
        for kind in KINDS:
            cb = QCheckBox(tr(KIND_LABELS[kind]))
            cb.setChecked(kind in chosen)
            cb.toggled.connect(self._update)
            self.boxes[kind] = cb
            wv.addWidget(cb)
        self.hints = hints
        v.addWidget(what)
        note = QLabel(tr("Card lists and details are always kept up to date (they're tiny and the filters need "
                      "them); this decides which images, PDFs and tabs you get. Unticking hides a tab but keeps "
                      "what's already downloaded."))
        note.setWordWrap(True)
        note.setObjectName("muted")
        v.addWidget(note)
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        ok = self.buttons.button(QDialogButtonBox.Ok)
        ok.setText(tr("Download"))
        ok.setObjectName("accent")  # the app's red main-action button
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        v.addWidget(self.buttons)
        self.lang_combo.currentIndexChanged.connect(self._language_changed)
        self._language_changed()
        self.resize(460, self.sizeHint().height())

    @property
    def paper(self) -> str:
        return next(k for k, r in self.paper_radios.items() if r.isChecked())

    @property
    def language(self) -> str:
        return self.lang_combo.currentData()

    def _remember_paper(self, *_):
        self._user_paper = self.paper

    def _language_changed(self, *_):
        """A language with one paper size forces it; switching back restores the user's pick."""
        lang = config.language(self.language)
        forced = lang.papers[0] if len(lang.papers) == 1 else None
        for key, r in self.paper_radios.items():
            r.setEnabled(forced is None and key in lang.papers)
        self.paper_radios[forced or (self._user_paper if self._user_paper in lang.papers else lang.papers[0])
                          ].setChecked(True)
        notes = []
        if forced:
            notes.append(tr("Bandai's {site} site only has {paper} files.", site=lang.label,
                             paper=tr(config.paper_label(forced))))
        if i18n.app_language(lang.key) != i18n.current():
            notes.append(i18n.tr_in(lang.key, "The app's menus and buttons switch to {lang} too, after a restart "
                                              "(experimental translation).", lang=lang.label))
        if not lang.english:
            notes.append(tr("The Tactics \"Usable by\" and \"Who can use it\" filters are off for this language "
                         "for now. Each language is downloaded and kept separately."))
        self.lang_note.setText(" ".join(notes))
        self.lang_note.setVisible(bool(notes))
        self._update()

    @property
    def types(self) -> list[str]:
        return [k for k in KINDS if self.boxes[k].isChecked()]

    def _update(self, *_):
        if not hasattr(self, "boxes") or len(self.boxes) < len(KINDS):
            return
        for kind, cb in self.boxes.items():
            hint = self.map_sizes.get(self.paper) if kind == "maps" else self.hints.get(kind)
            cb.setText(tr(KIND_LABELS[kind]) + (f"  ({hint})" if hint else ""))
        self.buttons.button(QDialogButtonBox.Ok).setEnabled(bool(self.types))
