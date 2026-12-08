"""Desktop GUI (PySide6). Same engine as the CLI, via mecha_proxy.service.

Launch with `mecha-proxy-gui` or `mecha-proxy gui`.
"""
from __future__ import annotations

import html
import json
import os
import subprocess
import sys
from collections import Counter, deque
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QEvent, QRectF, QSize, Qt, QThread, QTimer, Signal
from PySide6.QtGui import (QAction, QColor, QCursor, QIcon, QImageReader, QKeySequence, QPainter, QPalette,
                           QPixmap)
from PySide6.QtWidgets import (QApplication, QButtonGroup, QCheckBox, QDialog, QFileDialog, QFrame, QGridLayout,
                               QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox,
                               QProgressBar, QPushButton, QScrollArea, QSpinBox, QStackedWidget,
                               QTabWidget, QToolButton, QVBoxLayout, QWidget)

from .i18n import tr
from . import __version__, config, deckcode, enhance, filters, i18n, scenarios, scraper, service
from .cache import atomic_write
from .gui_ai import AiMixin
from .gui_deck import PasteDeckDialog
from .gui_choices import DownloadChoicesDialog, chosen_types
from .gui_maps import MapsMixin
from .gui_rules import RulesMixin
from .gui_scen import ScenarioMixin
from .print_dialog import PrintDialog, settings_from_prefs
from .widgets import ChipBox, HoverPreview, RangeBox

APP_TITLE = "Mecha-Assemble-Proxy-Helper"
TRANSLATION_ISSUE_URL = (f"{config.REPO_URL}/issues/new?labels=translation"
                         "&title=Translation%20fix%3A%20")
ACCENT = "#c62832"
TILE_IMG_W = {"unit": 200, "tactics": 150, "other": 200}
TILE_PAD = 20      # tile margins + border around the image
GRID_SPACING = 10
HOVER_DELAY_MS = 400
HOVER_SCALE = 2.8   # hover preview: at most this many times the thumbnail width (≈ real printed size)
CHIP_COLORS = {"set": "#4a5a7a", "signature": "#7a4a6e", "trait": "#3f6e5a", "kind": "#7a6340",
               "usable": "#2f6378", "who": "#7a4a6e"}
DEFAULT_PREFS = {"mode": "duplex", "flip": "long", "bleed": 0.0, "gap": 0.0, "off_x": 0.0, "off_y": 0.0,
                 "crop": True, "reverse": False, "custom_back": None, "use_custom_back": False,
                 "auto_check": True, "last_check": 0.0,
                 # AI enhancement (all off until the user enables it from the Enhance menu)
                 "ai_enabled": False, "ai_preset": enhance.DEFAULT_PRESET, "ai_types": list(enhance.DEFAULT_TYPES),
                 "ai_auto": True, "ai_space_saving": False, "show_enhanced": False,
                 "small_pdf": False,
                 "changes_ack": "",
                 "skip_app_version": "",
                 "scen_goal_cards": True,
                 "paper": "letter",
                 "rules_layout": "pages", "rules_mode": "duplex",
                 "rules_reverse": False, "rules_guide": True,
                 # what to download (Cards → Update cards asks every time; tabs follow it)
                 "download_types": ["unit", "tactics", "other", "scenarios", "maps"],
                 "language": "en"}  # app update the user already opened (don't nag again)  # newest Bandai card change the user has already looked at
CHECK_INTERVAL_S = 24 * 3600   # look for new cards on the site at most once a day
BANNER_BG, BANNER_FG = "#2C52B3", "#FFFFFF"

STYLE = f"""
QPushButton {{ padding: 7px 12px; border-radius: 6px; background: #3a3b3f; border: 1px solid #4a4b50; }}
QPushButton:hover {{ background: #45464b; }}
QPushButton:disabled {{ color: #7a7b80; }}
QPushButton#accent {{ background: {ACCENT}; border: none; font-weight: bold; color: white; }}
QPushButton#accent:hover {{ background: #d93a44; }}
QPushButton#accent:disabled {{ background: #5a2a2e; color: #b0a0a0; }}
QPushButton:checked {{ background: #4a2226; border: 1px solid #e04a52; }}
QLabel#updated {{ background: rgba(20, 20, 24, 190); color: #7fd1ff; border-radius: 9px; font-weight: bold;
                 padding: 1px 6px; }}
QLabel#badge {{ background: rgba(20, 20, 24, 190); color: #ffd36b; border-radius: 9px; font-weight: bold;
               padding: 1px 6px; }}
QPushButton#reset {{ background: #2f3a4f; border: 1px solid #5a7bb5; color: #dbe6ff; font-weight: bold; }}
QPushButton#reset:hover {{ background: #3a4964; }}
QGroupBox {{ border: 1px solid #3c3d42; border-radius: 8px; margin-top: 14px; padding: 10px 8px 8px 8px;
            font-weight: bold; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; }}
QFrame#tile {{ background: #2b2c30; border-radius: 8px; border: 2px solid transparent; }}
QFrame#tile[selected="true"] {{ border: 2px solid #e04a52; }}
QFrame#panel {{ background: #26272b; border-radius: 8px; }}
QTabWidget::pane {{ border: 1px solid #3c3d42; border-radius: 8px; }}
QLabel#muted {{ color: #9aa0a6; }}
QLabel#title {{ font-weight: bold; font-size: 14px; }}
QLabel#empty {{ color: #9aa0a6; font-size: 15px; }}
QPushButton#banner {{ background: {BANNER_BG}; color: {BANNER_FG}; border: none; border-radius: 0;
                     padding: 9px; font-weight: bold; text-align: center; }}
QPushButton#banner:hover {{ background: #3a63c9; }}
QToolTip {{ background: #303134; color: #e8eaed; border: 1px solid #4a4b50; padding: 6px; }}
"""


def apply_theme(app: QApplication) -> None:
    app.setStyle("Fusion")
    pal = QPalette()
    for role, c in [(QPalette.Window, "#202124"), (QPalette.WindowText, "#e8eaed"),
                    (QPalette.Base, "#2b2c30"), (QPalette.AlternateBase, "#303134"),
                    (QPalette.Text, "#e8eaed"), (QPalette.Button, "#303134"),
                    (QPalette.ButtonText, "#e8eaed"), (QPalette.Highlight, ACCENT),
                    (QPalette.HighlightedText, "#ffffff"), (QPalette.ToolTipBase, "#303134"),
                    (QPalette.ToolTipText, "#e8eaed"), (QPalette.PlaceholderText, "#80868b")]:
        pal.setColor(role, QColor(c))
    pal.setColor(QPalette.Disabled, QPalette.Text, QColor("#6b6c70"))
    pal.setColor(QPalette.Disabled, QPalette.ButtonText, QColor("#6b6c70"))
    app.setPalette(pal)
    app.setStyleSheet(STYLE)


def app_icon() -> QIcon:
    """The window/taskbar icon: bundled next to the code in builds, packaging/ in a checkout."""
    base = Path(getattr(sys, "_MEIPASS", ""))
    for cand in (base / "icon.ico", Path(__file__).resolve().parents[2] / "packaging" / "icon.ico"):
        if cand.is_file():
            return QIcon(str(cand))
    return QIcon()


def open_url(url: str) -> None:
    """Open a web page in the default browser (Qt's way: Python's webbrowser module doesn't work
    reliably from the packaged Windows app)."""
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QDesktopServices
    QDesktopServices.openUrl(QUrl(url))


def open_in_file_manager(path: Path) -> None:
    if sys.platform.startswith("win"):
        os.startfile(path)  # noqa: S606 - our own folder
    else:
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(path)], check=False)


def details_html(card: scraper.Card) -> str:
    """Readable text summary of a card for tooltips."""
    d = card.details or {}
    e = html.escape
    out = [f"<b>{e(card.label)}  {e(card.name)}</b>"]
    if d.get("model_no"):
        out[0] += f"  <span style='color:#9aa0a6'>{e(d['model_no'])}</span>"
    stats = "  ".join(f"<b>{k.upper()}</b> {d[k]}" for k in ("hp", "vp", "tl") if k in d)
    if stats:
        out.append(stats)
    if d.get("signature"):
        out.append(tr("Signature: ") + e(d["signature"]))
    if d.get("traits"):
        out.append(tr("Traits: ") + e(", ".join(d["traits"])))
    if d.get("effect_type"):
        out.append(tr("Effect type: ") + e(d["effect_type"].capitalize()))
    if d.get("effect_name"):
        out.append(f"<b>{e(d['effect_name'])}</b>")
    if d.get("effect"):
        out.append(e(d["effect"]))
    for w in d.get("weapons", []):
        line = f"<b>⚔ {e(w['name'])}</b>"
        if w.get("effect"):
            line += f" – {e(w['effect'])}"
        if w.get("critical"):
            line += "<br>&nbsp;&nbsp;" + tr("Critical: ") + e(w["critical"])
        out.append(line)
    for a in d.get("abilities", []):
        kinds = "/".join(k.capitalize() for k in a.get("kinds", []))
        out.append(f"<b>{e(a['name'])}</b>" + (f" [{e(kinds)}]" if kinds else "")
                   + (f" – {e(a['effect'])}" if a.get("effect") else ""))
    if not d:
        out.append(tr("<i>No details yet – run Update cards.</i>"))
    return "<div style='max-width:420px'>" + "<br>".join(out) + "</div>"


# ---- background work ------------------------------------------------------------
class Task(QThread):
    """Run fn(task) off the UI thread. fn may call task.step(...) / task.log(...)."""

    stepped = Signal(str, str, int, int)
    logged = Signal(str)
    finished_ok = Signal(object)
    failed = Signal(str)

    def __init__(self, fn, parent=None):
        super().__init__(parent)
        self._fn = fn
        self._stop = False
        self.traceback = ""

    def step(self, label, status, done, total):
        self.stepped.emit(label, status, done, total)

    def log(self, msg):
        self.logged.emit(str(msg))

    def cancel(self):
        self._stop = True

    @property
    def cancelled(self) -> bool:
        return self._stop

    def run(self):
        try:
            self.finished_ok.emit(self._fn(self))
        except Exception as exc:  # noqa: BLE001 - surfaced to the user in a dialog
            import traceback
            self.traceback = traceback.format_exc()   # for Help → Copy debug info
            self.failed.emit(str(exc) or exc.__class__.__name__)


# ---- card tiles -----------------------------------------------------------------
class ClickLabel(QLabel):
    clicked = Signal()

    def mousePressEvent(self, e):  # noqa: N802 - Qt API
        if e.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(e)


class CardTile(QFrame):
    changed = Signal()
    compare_requested = Signal(object)

    def __init__(self, card: scraper.Card, img_w: int, parent=None):
        super().__init__(parent)
        self.card = card
        self.image_path: Path | None = None   # what the hover preview shows
        self.has_enhanced = False
        self.haystack = scraper.search_text(card)
        self.setObjectName("tile")
        self.setProperty("selected", False)
        self.setFixedWidth(img_w + TILE_PAD)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(4)
        self.img = ClickLabel()
        self.img.setAlignment(Qt.AlignCenter)
        self.img.setCursor(Qt.PointingHandCursor)
        self.img_w = img_w
        self.img.setFixedWidth(img_w)
        self.img.installEventFilter(self)
        self.img.setContextMenuPolicy(Qt.CustomContextMenu)
        self.img.customContextMenuRequested.connect(self._context_menu)
        lay.addWidget(self.img, alignment=Qt.AlignHCenter)
        self.badge = QLabel("✦", self.img)
        self.badge.setObjectName("badge")
        self.badge.setToolTip(tr("Has an AI-enhanced copy – right-click to compare"))
        self.badge.adjustSize()
        self.badge.move(img_w - self.badge.width() - 4, 4)
        self.badge.hide()
        self.updated = QLabel(tr("↻ Updated"), self.img)  # Bandai changed this card (errata)
        self.updated.setObjectName("updated")
        self.updated.adjustSize()
        self.updated.move(4, 4)
        self.updated.hide()
        name = QLabel(name_text := card.name)
        name.setObjectName("muted")
        name.setFixedWidth(img_w)
        name.setText(name.fontMetrics().elidedText(name_text, Qt.ElideRight, img_w))
        name.setToolTip(details_html(card))
        lay.addWidget(name)
        row = QHBoxLayout()
        self.check = QCheckBox(card.label)
        self.check.setToolTip(details_html(card))
        self.qty = QSpinBox()
        self.qty.setRange(1, 99)
        self.qty.setToolTip(tr("Copies to print"))
        row.addWidget(self.check)
        row.addStretch()
        row.addWidget(self.qty)
        lay.addLayout(row)
        self.img.clicked.connect(self.check.toggle)
        self.check.toggled.connect(self._on_toggle)
        self.qty.valueChanged.connect(self._on_qty)
        self._hover = QTimer(self)
        self._hover.setSingleShot(True)
        self._hover.setInterval(HOVER_DELAY_MS)
        self._hover.timeout.connect(self._show_preview)
        self.set_image(None)

    # hover-to-enlarge
    def eventFilter(self, obj, ev):  # noqa: N802 - Qt API
        if obj is self.img:
            if ev.type() == QEvent.Enter and self.image_path:
                self._hover.start()
            elif ev.type() in (QEvent.Leave, QEvent.MouseButtonPress, QEvent.Hide):
                self._hover.stop()
                HoverPreview.get().hide()
            elif ev.type() == QEvent.MouseMove and HoverPreview.get().isVisible() and self.image_path:
                HoverPreview.get().show_for(self.image_path, QCursor.pos(), round(self.img_w * HOVER_SCALE))
        return False

    def _show_preview(self):
        if self.image_path and self.img.underMouse():
            HoverPreview.get().show_for(self.image_path, QCursor.pos(), round(self.img_w * HOVER_SCALE))

    def _context_menu(self, pos):
        m = QMenu(self)
        a = m.addAction(tr("Compare original / enhanced…"), lambda: self.compare_requested.emit(self.card))
        a.setEnabled(self.has_enhanced)
        if not self.has_enhanced:
            a.setToolTip(tr("No AI-enhanced copy yet"))
        m.exec(self.img.mapToGlobal(pos))

    def set_image(self, path: Path | None, preview: Path | None = None, enhanced: bool = False):
        """path: thumbnail source; preview: full image for hover (defaults to path)."""
        self.has_enhanced = enhanced and path is not None
        self.badge.setVisible(self.has_enhanced)
        self.badge.raise_()
        self.image_path = None
        if path:
            reader = QImageReader(str(path))
            size = reader.size()
            if size.isValid() and size.width() > 0:
                reader.setScaledSize(QSize(self.img_w, round(size.height() * self.img_w / size.width())))
            img = reader.read()
            if not img.isNull():
                self.image_path = Path(preview or path)
                self.img.setStyleSheet("")
                self.img.setPixmap(QPixmap.fromImage(img))
                self.img.setFixedHeight(img.height())
                self.img.setMouseTracking(True)
                self.img.setToolTip("")
                return
        w, h = config.CARD_TYPES[self.card.type].size_mm
        self.img.setFixedHeight(round(self.img_w * h / w))
        self.img.setText(tr("not downloaded\nyet"))
        self.img.setToolTip(tr("Downloads when you print it, or click Update cards"))
        self.img.setStyleSheet("color:#80868b; border:1px dashed #4a4b50; border-radius:6px;")

    def _on_toggle(self, on: bool):
        self.setProperty("selected", on)
        self.style().unpolish(self)
        self.style().polish(self)
        self.changed.emit()

    def _on_qty(self, _):
        if not self.check.isChecked():
            self.check.setChecked(True)  # editing a quantity implies you want the card
        else:
            self.changed.emit()

    def set_selected(self, on: bool):
        self.check.setChecked(on)

    def set_changed(self, change: dict | None):
        """Show the "Updated" marker for a card Bandai changed ({"date", "fields"}), or hide it."""
        self.updated.setVisible(bool(change))
        if change:
            fields = ", ".join(tr(scraper.FIELD_LABELS.get(f, f)) for f in change.get("fields", []))
            self.updated.setToolTip(tr("Updated by Bandai on {date}: {fields}.\nThe card details shown are the "
                                       "new ones.", date=change.get("date", "")[:10], fields=fields))
            self.updated.raise_()

    @property
    def selected(self) -> bool:
        return self.check.isChecked()


class CardGrid(QScrollArea):
    """Thumbnail grid that reflows to the window width."""

    selection_changed = Signal()
    compare_requested = Signal(object)

    def __init__(self, card_type: str, parent=None):
        super().__init__(parent)
        self.card_type = card_type
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self._host = QWidget()
        self._grid = QGridLayout(self._host)
        self._grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self._grid.setSpacing(GRID_SPACING)
        self.setWidget(self._host)
        self.tiles: list[CardTile] = []
        self._shown: list[CardTile] = []
        self._cols = 0
        self._predicate = lambda tile: True

    def set_cards(self, cards: list[scraper.Card], keep: dict[str, int] | None = None):
        keep = keep or {}
        for t in self.tiles:
            t.setParent(None)
            t.deleteLater()
        self.tiles = []
        for c in cards:
            tile = CardTile(c, TILE_IMG_W[self.card_type])
            tile.setParent(self._host)  # a parentless widget made visible pops up as its own window
            tile.hide()
            if c.code in keep:
                tile.qty.blockSignals(True)
                tile.qty.setValue(keep[c.code])
                tile.qty.blockSignals(False)
                tile.set_selected(True)
            tile.changed.connect(self.selection_changed)
            tile.compare_requested.connect(self.compare_requested)
            self.tiles.append(tile)
        self.refilter()

    def set_images(self, images: dict[str, Path | None], enhanced: dict[str, Path] | None = None,
                   thumbs: dict[str, Path | None] | None = None, show_enhanced: bool = False):
        enhanced, thumbs = enhanced or {}, thumbs or {}
        for t in self.tiles:
            code = t.card.code
            orig, enh = images.get(code), enhanced.get(code)
            if show_enhanced and enh and orig:
                t.set_image(thumbs.get(code) or enh, preview=enh, enhanced=True)
            else:
                t.set_image(orig, enhanced=bool(enh))

    def set_predicate(self, fn):
        self._predicate = fn
        self.refilter()

    def refilter(self):
        self._shown = [t for t in self.tiles if self._predicate(t)]
        self._cols = 0
        self._relayout()

    def visible_tiles(self) -> list[CardTile]:
        return list(self._shown)

    def _relayout(self):
        tile_w = TILE_IMG_W[self.card_type] + TILE_PAD + GRID_SPACING
        cols = max(1, (self.viewport().width() - GRID_SPACING) // tile_w)
        if cols == self._cols:
            return
        self._cols = cols
        while self._grid.count():
            self._grid.takeAt(0)
        shown = set(map(id, self._shown))
        for i, t in enumerate(self._shown):
            self._grid.addWidget(t, i // cols, i % cols)
        for t in self.tiles:
            t.setVisible(id(t) in shown)

    def resizeEvent(self, e):  # noqa: N802 - Qt API
        super().resizeEvent(e)
        self._relayout()

    def selection(self) -> dict[str, int]:
        return {t.card.code: t.qty.value() for t in self.tiles if t.selected}


# ---- filters --------------------------------------------------------------------
class FilterPanel(QFrame):
    """Left-hand filters for one card type."""

    changed = Signal()
    reset_requested = Signal()

    def __init__(self, card_type: str, parent=None):
        super().__init__(parent)
        self.card_type = card_type
        self.setObjectName("panel")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        host = QWidget()
        scroll.setWidget(host)
        outer.addWidget(scroll)
        lay = QVBoxLayout(host)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(12)
        head = QHBoxLayout()
        t = QLabel(tr("Filters"))
        t.setObjectName("title")
        head.addWidget(t)
        head.addStretch()
        self.count = QLabel()
        self.count.setObjectName("muted")
        head.addWidget(self.count)
        lay.addLayout(head)
        self.reset_btn = QPushButton(tr("↺  Reset filters"))
        self.reset_btn.setObjectName("reset")
        self.reset_btn.setToolTip(tr("Clear every filter and the search box"))
        self.reset_btn.clicked.connect(self.reset)
        lay.addWidget(self.reset_btn)

        kind_label = tr("Effect type") if card_type == "tactics" else tr("Ability type")
        if card_type == "tactics":
            # deck rules instead of raw tags: a tactics card has at most one signature or trait
            specs = [("usable", tr("Usable by"), tr("any of these units")), ("who", tr("Who can use it"), tr("any of")),
                     ("set", tr("Set"), tr("any of")), ("kind", kind_label, tr("must have all"))]
        else:  # no signature box: each unit's signature is unique, so search covers it
            specs = [("set", tr("Set"), tr("any of")), ("trait", tr("Traits"), tr("must have all")),
                     ("kind", kind_label, tr("must have all"))]
        self._units: dict[str, scraper.Card] = {}
        self.boxes: dict[str, ChipBox] = {}
        for key, title, hint in specs:
            box = ChipBox(title, hint, CHIP_COLORS[key])
            box.changed.connect(self.changed)
            if key == "usable":
                box.setToolTip(tr("Pick units (e.g. the ones in your deck) to see every tactics card at least one "
                               "of them can use: cards for any unit, each unit's signature card, and cards for "
                               "traits it has. The number is how many tactics that unit can use."))
            elif key == "who":
                box.pinned = (filters.WHO_ANY, filters.WHO_SIGNATURE)
                box.setToolTip(tr("Deck rules for tactics cards:\n• {any} – no restriction\n• {sig} – needs the one "
                                  "unit with the same signature tag\n• {trait} – needs a unit with that trait in your "
                                  "deck (e.g. a Londo Bell unit for Londo Bell cards)", any=filters.WHO_ANY,
                                  sig=filters.WHO_SIGNATURE, trait=filters.WHO_TRAIT.format("<trait>")))
            self.boxes[key] = box
            lay.addWidget(box)

        self.ranges: dict[str, RangeBox] = {}
        for stat in config.CARD_TYPES[card_type].stats:
            rb = RangeBox(tr(filters.STAT_LABELS[stat]))
            rb.changed.connect(self.changed)
            self.ranges[stat] = rb
            lay.addWidget(rb)

        self.selected_only = QCheckBox(tr("Show currently selected only"))
        self.selected_only.toggled.connect(self.changed)
        lay.addWidget(self.selected_only)
        lay.addStretch()

    DECK_RULES = ("usable", "who")

    def set_deck_rules(self, enabled: bool):
        """Tactics "Usable by" / "Who can use it": English card data only for now."""
        self.deck_rules = enabled
        for key in self.DECK_RULES:
            if key in self.boxes:
                if not enabled:
                    self.boxes[key].clear()
                self.boxes[key].setVisible(enabled and bool(getattr(self.boxes[key], "_options", True)))

    def set_units(self, units: list[scraper.Card]):
        """Tactics tab: the unit cards offered in "Usable by" (call before set_cards)."""
        self._units = filters.unit_labels(units)

    def set_cards(self, cards: list[scraper.Card]):
        for key, box in self.boxes.items():
            on = getattr(self, "deck_rules", True) or key not in self.DECK_RULES
            if key == "usable":
                opts = Counter({label: sum(filters.usable_by(c, u) for c in cards)
                                for label, u in self._units.items()})
                box.set_options(opts)
                box.setVisible(bool(opts) and on)
                continue
            opts = filters.options(cards, key)
            box.set_options(opts)
            box.setVisible(bool(opts) and on)
        for stat, rb in self.ranges.items():
            rb.set_bounds(filters.stat_bounds(cards, stat))

    def state(self, text: str) -> filters.FilterState:
        return filters.FilterState(
            chosen={k: b.values() for k, b in self.boxes.items() if b.values() and k != "usable"
                    and (getattr(self, "deck_rules", True) or k not in self.DECK_RULES)},
            usable_by=[self._units[v] for v in (self.boxes["usable"].values()
                                                if "usable" in self.boxes and getattr(self, "deck_rules", True) else ())
                       if v in self._units],
            ranges={s: v for s, rb in self.ranges.items() if not rb.isHidden() and (v := rb.value())},
            text=text)

    def reset(self):
        widgets = [*self.boxes.values(), *self.ranges.values(), self.selected_only]
        for w in widgets:
            w.blockSignals(True)
        for b in self.boxes.values():
            b.clear()
        for rb in self.ranges.values():
            rb.reset()
        self.selected_only.setChecked(False)
        for w in widgets:
            w.blockSignals(False)
        self.reset_requested.emit()  # lets the tab clear its search box too
        self.changed.emit()


class CardTab(QWidget):
    selection_changed = Signal()
    show_enhanced_toggled = Signal(bool)

    def __init__(self, card_type: str, parent=None):
        super().__init__(parent)
        self.card_type = card_type
        self.changes: dict[str, dict] = {}  # code -> Bandai change info, for the ↻ Updated markers
        self.cards: list[scraper.Card] = []
        self.filters = FilterPanel(card_type)  # placed in the main window's left column
        lay = QVBoxLayout(self)
        bar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Search anything: name, code, trait, weapon, ability text…"))
        self.search.setClearButtonEnabled(True)
        bar.addWidget(self.search, 1)
        self.btn_sel = QPushButton(tr("Select shown"))
        self.btn_unsel = QPushButton(tr("Unselect shown"))
        self.btn_clear = QPushButton(tr("Clear all"))
        for b in (self.btn_sel, self.btn_unsel, self.btn_clear):
            bar.addWidget(b)
        self.btn_enh = QPushButton(tr("✦ Show enhanced"))
        self.btn_enh.setCheckable(True)
        self.btn_enh.toggled.connect(self.show_enhanced_toggled)
        bar.addWidget(self.btn_enh)
        lay.addLayout(bar)
        self.stack = QStackedWidget()
        self.empty = QLabel(tr("No card list yet.\nClick “Update cards” to download it."))
        self.empty.setObjectName("empty")
        self.empty.setAlignment(Qt.AlignCenter)
        self.no_match = QLabel(tr("No cards match these filters."))
        self.no_match.setObjectName("empty")
        self.no_match.setAlignment(Qt.AlignCenter)
        self.grid = CardGrid(card_type)
        for w in (self.empty, self.grid, self.no_match):
            self.stack.addWidget(w)
        lay.addWidget(self.stack, 1)

        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(150)
        self._debounce.timeout.connect(self.apply_filter)
        self.search.textChanged.connect(self._debounce.start)
        self.filters.changed.connect(self.apply_filter)
        self.filters.reset_requested.connect(self._clear_search)
        self.btn_sel.clicked.connect(lambda: self._bulk(True))
        self.btn_unsel.clicked.connect(lambda: self._bulk(False))
        self.btn_clear.clicked.connect(self._clear)
        self.grid.selection_changed.connect(self._on_selection)

    def set_cards(self, cards: list[scraper.Card]):
        keep = self.grid.selection()
        self.cards = cards
        self.grid.set_cards(cards, keep)
        self.filters.set_cards(cards)
        self.apply_filter()

    def apply_filter(self):
        state = self.filters.state(self.search.text())
        sel_only = self.filters.selected_only.isChecked()

        def pred(tile: CardTile) -> bool:
            if sel_only and not tile.selected:
                return False
            return filters.matches(tile.card, state, tile.haystack)

        self.grid.set_predicate(pred)
        shown = len(self.grid.visible_tiles())
        self.filters.count.setText(tr("Showing {shown} of {total}", shown=shown, total=len(self.cards)))
        if not self.cards:
            self.stack.setCurrentWidget(self.empty)
        else:
            self.stack.setCurrentWidget(self.grid if shown else self.no_match)

    def _clear_search(self):
        self.search.blockSignals(True)
        self.search.clear()
        self.search.blockSignals(False)

    def _on_selection(self):
        if self.filters.selected_only.isChecked():
            self.apply_filter()
        self.selection_changed.emit()

    def _bulk(self, on: bool):
        for t in self.grid.visible_tiles():
            t.set_selected(on)

    def _clear(self):
        for t in self.grid.tiles:
            t.set_selected(False)


# ---- main window ----------------------------------------------------------------
class MainWindow(MapsMixin, RulesMixin, ScenarioMixin, AiMixin, QMainWindow):
    def __init__(self, home: str | None = None):
        super().__init__()
        self.resize(1320, 820)
        self.home = home
        # settings are shared by every card language; the cache is per language
        self.prefs_path = service.app_home(home) / ".cache" / "gui.json"
        self.prefs = self._load_prefs()
        self.cache = service.open_cache(home, log=lambda m: None, lang=self.prefs.get("language"))
        self.task: Task | None = None
        self.images: dict[str, Path | None] = {}
        self.store = service.open_store(self.cache)
        self.tools = enhance.Tools(self.cache.shared_meta_dir)
        self.setWindowTitle(f"{APP_TITLE} {__version__}"
                            + ("" if self.cache.language.english else f" – {self.cache.language.label}"))
        self.enhanced: dict[str, Path] = {}          # code -> enhanced master
        self.enh_thumbs: dict[str, Path | None] = {}
        self._after_task = None                      # run once the current task ends
        self._ai_task = False                        # current task changes enhanced images

        self.card_tabs = {t: CardTab(t) for t in config.CARD_TYPES}
        central = QWidget()
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        body_host = QWidget()
        body = QHBoxLayout(body_host)
        outer.addWidget(body_host, 1)
        self.banner = QPushButton()
        self.banner.setObjectName("banner")
        self.banner.setCursor(Qt.PointingHandCursor)
        self.banner.hide()
        self.banner.clicked.connect(self._banner_clicked)
        outer.addWidget(self.banner)
        self._new_on_site: list[str] = []
        self._app_update: tuple[str, str] | None = None  # (version, release page) if newer exists
        self._new_scenarios: list[str] = []
        self._new_maps: list[str] = []
        self._checker: Task | None = None
        body.addWidget(self._build_sidebar(), 0)
        self.tabs = QTabWidget()
        for t, tab in self.card_tabs.items():
            self.tabs.addTab(tab, tr(config.CARD_TYPES[t].label))
            tab.selection_changed.connect(self._update_summary)
            tab.show_enhanced_toggled.connect(self._set_show_enhanced)
            tab.grid.compare_requested.connect(self.compare_card)
        self._build_scenarios()
        self._build_maps()
        self.tabs.currentChanged.connect(self._tab_changed)
        body.addWidget(self.tabs, 1)
        self._build_menus()

        sb = self.statusBar()
        self.status = QLabel(tr("Ready"))
        self.progress = QProgressBar()
        self.progress.setFixedWidth(260)
        self.progress.hide()
        self.btn_cancel = QPushButton(tr("Cancel"))
        self.btn_cancel.hide()
        self.btn_cancel.clicked.connect(lambda: self.task and self.task.cancel())
        sb.addWidget(self.status, 1)
        sb.addPermanentWidget(self.progress)
        sb.addPermanentWidget(self.btn_cancel)

        self.reload_cards()
        QTimer.singleShot(0, self._first_run_prompt)

    # -- layout --
    def _build_sidebar(self) -> QWidget:
        side = QWidget()
        side.setFixedWidth(330)
        v = QVBoxLayout(side)
        v.setContentsMargins(4, 4, 8, 4)
        self.filter_stack = QStackedWidget()
        for tab in self.card_tabs.values():
            self.filter_stack.addWidget(tab.filters)
        v.addWidget(self.filter_stack, 1)

        self.card_controls = QWidget()  # hidden on the Scenarios tab, which has its own panel
        cv = QVBoxLayout(self.card_controls)
        cv.setContentsMargins(0, 0, 0, 0)
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        cv.addWidget(self.summary)
        lists = QHBoxLayout()  # deck lists: shared by every tab, like the selection summary
        self.btn_import = QPushButton(tr("Import list…"))
        self.btn_import.setToolTip(tr("Select the cards from a deck list someone shared  (Ctrl+Shift+V)"))
        self.btn_import.clicked.connect(self.paste_deck_code)
        self.btn_export = QPushButton(tr("Export list"))
        self.btn_export.setToolTip(tr("Copy the selected cards (all tabs) to the clipboard as a deck list "
                                   "to share  (Ctrl+Shift+C)"))
        self.btn_export.clicked.connect(self.copy_deck_code)
        lists.addWidget(self.btn_import)
        lists.addWidget(self.btn_export)
        cv.addLayout(lists)
        self.btn_print = QPushButton(tr("Start printing…"))
        self.btn_print.setObjectName("accent")
        self.btn_print.setToolTip(tr("Choose print settings with a preview, then save the PDF(s)  (Ctrl+P)"))
        self.btn_print.clicked.connect(self.start_printing)
        cv.addWidget(self.btn_print)
        v.addWidget(self.card_controls)
        return side

    def _build_menus(self):
        mb = self.menuBar()
        self.lang_switch = LanguageSwitch(self.cache.lang, self.choose_language)
        mb.setCornerWidget(self.lang_switch, Qt.TopRightCorner)
        file_menu = mb.addMenu(tr("&File"))
        self.act_print = file_menu.addAction(tr("Start &printing…"), self.start_printing)
        self.act_print.setShortcut(QKeySequence.Print)
        file_menu.addAction(tr("Open &output folder"), self._open_output)
        file_menu.addSeparator()
        act_quit = file_menu.addAction(tr("&Quit"), self.close)
        act_quit.setShortcut(QKeySequence.Quit)
        act_quit.setMenuRole(QAction.QuitRole)

        cards = mb.addMenu(tr("&Cards"))
        self.act_update = cards.addAction(tr("⟳  &Update cards"), self.run_update)
        self.act_update.setShortcut(QKeySequence.Refresh)
        self.act_update.setStatusTip(tr("Full update: card lists, every card's details (finds cards Bandai "
                                     "changed) and any new images"))
        self.act_cal = cards.addAction(tr("&Calibration sheet…"), lambda: self.run_calibration())
        self.act_cal.setStatusTip(tr("A 2-page front/back alignment test for the current tab's card size"))
        cards.addSeparator()
        act = cards.addAction(tr("&Import deck list…"), self.paste_deck_code)
        act.setShortcut(QKeySequence("Ctrl+Shift+V"))
        act.setStatusTip(tr("Select the cards from a deck list someone shared"))
        self.act_export = cards.addAction(tr("&Export deck list"), self.copy_deck_code)
        self.act_export.setShortcut(QKeySequence("Ctrl+Shift+C"))
        self.act_export.setStatusTip(tr("Copy the selected cards as text (e.g. \"1x ST01-U02\") to share"))
        cards.addSeparator()
        cards.addAction(tr("Check for &new cards now"), lambda: self.check_site(manual=True))
        self.act_auto = cards.addAction(tr("Check for new cards and app updates at &startup"))
        self.act_auto.setCheckable(True)
        self.act_auto.setChecked(bool(self.prefs.get("auto_check", True)))
        self.act_auto.setStatusTip(tr("Once a day, look at the card lists on the site for new cards"))
        self.act_auto.toggled.connect(self._toggle_auto)
        cards.addSeparator()
        cards.addAction(tr("Open cards &folder"), lambda: open_in_file_manager(self.cache.images_dir))

        self._build_ai_menu(mb)
        self._build_rules_menu(mb)

        help_menu = mb.addMenu(tr("&Help"))
        help_menu.addAction(tr("Check for app &updates"), lambda: self.check_site(manual=True))
        help_menu.addAction(tr("Open &project page"), lambda: open_url(config.REPO_URL))
        help_menu.addAction(tr("Copy &debug info"), self.copy_debug_info).setStatusTip(
            tr("Copy versions, settings and recent activity to paste into a bug report"))
        if i18n.current() != "en":
            help_menu.addAction(tr("Suggest a &translation fix…"), lambda: open_url(TRANSLATION_ISSUE_URL)) \
                .setStatusTip(tr("The menus are machine-assisted translations: tell us what reads wrong on GitHub"))
        help_menu.addSeparator()
        help_menu.addAction(tr("&About"), self._about)

    # -- "cards waiting" banner --
    def _toggle_auto(self, on: bool):
        self.prefs["auto_check"] = on
        self._save_prefs()

    def _changed_printed(self) -> list[str]:
        """Printed cards Bandai changed since they were printed, not yet looked at."""
        manifest = self.cache.load_manifest()
        ack = self.prefs.get("changes_ack", "")
        changes = (manifest or {}).get("changes", {})
        return [c for c in service.changed_since_printed(manifest, service.load_printed(self.cache))
                if changes[c].get("date", "") > ack]

    def _banner_clicked(self):
        if self._changed_printed():
            self.show_changed()
        elif self._pending_app_update():
            self.open_app_update()
        else:
            self.run_update()

    def _pending_app_update(self) -> tuple[str, str] | None:
        u = self._app_update
        return u if u and u[0] != self.prefs.get("skip_app_version") else None

    def open_app_update(self):
        """Open the release page; the banner then stops mentioning this version."""
        version, url = self._app_update
        open_url(url)
        self.prefs["skip_app_version"] = version
        self._save_prefs()
        self.status.setText(tr("Opened the download page for version {version}. Download the zip and unzip it "
                               "over this folder (your cards and settings are kept).", version=version))
        self.refresh_banner()

    def show_changed(self):
        """Banner click: select the printed cards Bandai changed, ready for reprinting."""
        printed_changed = set(self._changed_printed())
        manifest = self.cache.load_manifest() or {}
        self.prefs["changes_ack"] = max((ch.get("date", "") for ch in manifest.get("changes", {}).values()),
                                        default="")
        self._save_prefs()
        for tab in self.card_tabs.values():
            for t in tab.grid.tiles:
                if t.card.code in printed_changed:
                    t.set_selected(True)
        for i, (t, tab) in enumerate(self.card_tabs.items()):
            first = next((tile for tile in tab.grid.tiles if tile.card.code in printed_changed), None)
            if first is not None:
                self.tabs.setCurrentIndex(i)
                if not first.isVisible():  # hidden by a filter: show everything so it can be seen
                    tab.filters.reset()
                tab.grid.ensureWidgetVisible(first)
                break
        n = len(printed_changed)
        self.status.setText(tr("{n} updated card{s} you'd printed before are selected – Start printing to make "
                               "new copies", n=n, s="s" * (n != 1)))
        self.refresh_banner()

    def refresh_banner(self):
        changed = self._changed_printed()
        if changed:
            n = len(changed)
            labels = [c.upper() for c in changed[:3]]
            self.banner.setText(tr("Bandai updated {n} card{s} you've printed ({cards})  –  click to see {them}",
                                   n=n, s="s" * (n != 1), cards=", ".join(labels) + (", …" if n > 3 else ""),
                                   them="them" if n > 1 else "it"))
            self.banner.show()
            return
        update = self._pending_app_update()
        if update:
            self.banner.setText(tr("Version {new} of {app} is available (you have {old})  –  click to open the "
                                   "download page", new=update[0], app=APP_TITLE, old=__version__))
            self.banner.show()
            return
        wanted = chosen_types(self.prefs)
        missing = [c for t, tab in self.card_tabs.items() if t in wanted for c in tab.cards
                   if self.images.get(c.code) is None]
        parts = []
        if self._new_on_site:
            n = len(self._new_on_site)
            sample = ", ".join(self._new_on_site[:3]) + (", …" if n > 3 else "")
            parts.append(tr("{n} new card{s} on the site ({sample})", n=n, s="s" * (n != 1), sample=sample))
        if self._new_scenarios:
            n = len(self._new_scenarios)
            parts.append(tr("{n} new scenario{s} ({sample})", n=n, s="s" * (n != 1),
                            sample=", ".join(t.title() for t in self._new_scenarios[:2]) + (", …" if n > 2 else "")))
        if self._new_maps:
            n = len(self._new_maps)
            parts.append(tr("{n} new map{s} ({sample})", n=n, s="s" * (n != 1),
                            sample=", ".join(self._new_maps[:2]) + (", …" if n > 2 else "")))
        if missing:
            n = len(missing)
            parts.append(tr("{n} card{s} not downloaded yet", n=n, s="s" * (n != 1)))
        if parts and self.cache.load_manifest():
            self.banner.setText("  ·  ".join(parts) + tr("  –  click to update cards"))
            self.banner.show()
        else:
            self.banner.hide()

    def _all_cards(self) -> list[scraper.Card]:
        return [c for tab in self.card_tabs.values() for c in tab.cards]

    def _auto_check(self):
        import time
        if not self.prefs.get("auto_check", True) or not self.cache.load_manifest():
            return
        if time.time() - float(self.prefs.get("last_check", 0)) < CHECK_INTERVAL_S:
            return
        self.check_site()

    def check_site(self, manual: bool = False):
        """Look for new cards on the site in the background; the window stays usable."""
        import time
        if self._checker is not None or self.task is not None:
            return
        manifest = self.cache.load_manifest()
        home, lang = self.cache.home, self.cache.lang
        wanted = chosen_types(self.prefs)
        paper = self.prefs.get("paper", config.DEFAULT_PAPER)

        def work(task: Task):
            from . import maps
            from .cache import Cache
            cache = Cache(home, log=lambda m: None, lang=lang)  # own session
            app_update = service.latest_release()   # never raises
            new_scen, new_maps = [], []
            try:
                if "scenarios" in wanted:
                    new_scen = scenarios.new_on_site(cache)
            except Exception:  # noqa: BLE001 - optional
                pass
            try:
                if "maps" in wanted:
                    new_maps = maps.new_on_site(cache, paper)
            except Exception:  # noqa: BLE001 - optional
                pass
            try:
                new = service.new_on_site(cache, manifest, types=wanted)
            except Exception:  # noqa: BLE001 - still report an app update if the card site is down
                if app_update is None:
                    raise
                new = []
            return new, app_update, new_scen, new_maps

        def done(result):
            new, self._app_update, self._new_scenarios, self._new_maps = result
            self._new_on_site = new
            self.prefs["last_check"] = time.time()
            self._save_prefs()
            self.refresh_banner()
            if manual:
                msg = (tr("{n} new card{s} on the site", n=len(new), s="s" * (len(new) != 1)) if new
                       else tr("You have every card on the site"))
                if self._app_update:
                    msg += tr(" · version {v} of the app is available", v=self._app_update[0])
                self.status.setText(msg)

        def failed(msg):
            if manual:
                self.status.setText(tr("Couldn't check for new cards: {error}", error=msg))

        def ended():
            self._checker = None

        if manual:
            self.status.setText(tr("Checking the site for new cards…"))
        self._checker = Task(work, self)
        self._checker.finished_ok.connect(done)
        self._checker.failed.connect(failed)
        self._checker.finished.connect(ended)
        self._checker.start()

    def _open_output(self):
        out = self.cache.output_dir
        out.mkdir(parents=True, exist_ok=True)
        open_in_file_manager(out)

    def _about(self):
        QMessageBox.about(self, tr("About {app}", app=APP_TITLE),
                          f"<b>{APP_TITLE}</b> {__version__}<br><br>"
                          + tr("Lays out replacement cards for miniatures you own onto printable sheets.<br><br>"
                               "Unofficial fan tool, not affiliated with the publisher. Card images are "
                               "downloaded from the publisher's site to your computer for personal use; "
                               "please don't share or sell them.<br><br>License: GPL-3.0-or-later<br>")
                          + tr("Source and downloads: ") + f"<a href='{config.REPO_URL}'>{config.REPO}</a><br><br>"
                          + tr("<b>Optional AI enhancement uses</b> (downloaded only if you enable it):<br>")
                          + enhance.CREDITS_HTML)

    @property
    def current_type(self) -> str:
        """Card type of the current tab (the last card tab while Scenarios is showing)."""
        types = list(self.card_tabs)
        idx = self.tabs.currentIndex()
        if 0 <= idx < len(types):
            self._last_card_type = types[idx]
        return getattr(self, "_last_card_type", types[0])

    def _tab_changed(self, idx: int):
        self.filter_stack.setCurrentIndex(idx)
        self.card_controls.setVisible(idx not in (getattr(self, "scen_index", -1), getattr(self, "maps_index", -1)))
        HoverPreview.get().hide()
        self._update_summary()

    def _selection(self, card_type: str) -> list[tuple[scraper.Card, int]]:
        tab = self.card_tabs[card_type]
        sel = tab.grid.selection()
        return [(c, sel[c.code]) for c in tab.cards if c.code in sel]

    # -- deck codes --
    def copy_deck_code(self):
        sel = [(c.code, q) for t in self.card_tabs for c, q in self._selection(t)]
        if not sel:
            self.status.setText(tr("Nothing selected to export"))
            return
        text = deckcode.format_code(sel)
        QApplication.clipboard().setText(text)
        n = sum(q for _, q in sel)
        self.status.setText(tr("Deck list copied ({n} card{s})", n=n, s="s" * (n != 1)))
        lines = text.splitlines()
        shown = "\n".join(lines[:15]) + (tr("\n… and {n} more", n=len(lines) - 15) if len(lines) > 15 else "")
        box = QMessageBox(QMessageBox.Information, tr("Deck list copied"),
                          tr("<b>Copied {n} card{s} to the clipboard.</b><br><br>Paste it anywhere – Discord, a "
                             "message, a note – to share it. Others can load it with <b>Import list…</b>.",
                             n=n, s="s" * (n != 1)), QMessageBox.Ok, self)
        box.setInformativeText(f"<pre>{html.escape(shown)}</pre>")
        box.exec()

    def paste_deck_code(self):
        known = {c.code for c in self._all_cards()}
        dlg = PasteDeckDialog(self, known)
        if dlg.exec() != PasteDeckDialog.Accepted or not dlg.result_cards:
            return
        self.apply_deck(dlg.result_cards)

    def apply_deck(self, cards: dict[str, int]):
        """Replace the selection on every tab with {code: copies}."""
        wanted = chosen_types(self.prefs)
        hidden = sorted({tr(config.CARD_TYPES[t].label) for t, tab in self.card_tabs.items() if t not in wanted
                         for c in tab.cards if cards.get(c.code)})
        if hidden:
            QMessageBox.information(
                self, APP_TITLE, tr("This list includes {types}, which you've turned off. Those cards are selected "
                                    "but their tab is hidden: turn them on in Cards → Update cards to see and print "
                                    "them.", types=tr(" and ").join(hidden)))
        for tab in self.card_tabs.values():
            for t in tab.grid.tiles:
                q = cards.get(t.card.code)
                if q:
                    t.qty.blockSignals(True)
                    t.qty.setValue(q)
                    t.qty.blockSignals(False)
                t.set_selected(bool(q))
        n = sum(cards.values())
        self.status.setText(tr("Selected {n} card{s} from the deck list", n=n, s="s" * (n != 1)))
        self._update_summary()

    def settings(self, card_type: str | None = None) -> service.PrintSettings:
        s = settings_from_prefs(self.prefs, card_type or self.current_type)
        s.enhanced = bool(self.prefs.get("ai_enabled")) and bool(self.enhanced)
        return s

    def _update_summary(self, *_):
        t = self.current_type
        lines, total = [], 0
        for kind in self.card_tabs:
            sel = self._selection(kind)
            copies = sum(q for _, q in sel)
            if not copies:
                continue
            total += copies
            try:
                sheets = service.sheets_needed(self.settings(kind), copies)
                lines.append(tr("{type}: {copies} ({n} different) → {sheets} sheet{s}",
                                type=tr(config.CARD_TYPES[kind].label), copies=copies, n=len(sel), sheets=sheets,
                                s="s" * (sheets != 1)))
            except ValueError as exc:
                lines.append(f"{kind}: {exc}")
        self.summary.setText(tr("<b>Selected</b><br>") + "<br>".join(lines) if lines
                             else tr("Nothing selected yet"))
        self.btn_print.setEnabled(total > 0 and self.task is None)
        self.act_print.setEnabled(total > 0 and self.task is None)
        self.btn_export.setEnabled(total > 0 and self.task is None)
        self.act_export.setEnabled(total > 0 and self.task is None)
        self.btn_import.setEnabled(self.task is None)

    # -- prefs --
    def _load_prefs(self) -> dict:
        try:
            p = json.loads(self.prefs_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            p = {}
        return {**DEFAULT_PREFS, **{k: v for k, v in p.items() if k in DEFAULT_PREFS}}

    def _save_prefs(self):
        try:
            atomic_write(self.prefs_path, json.dumps(self.prefs, indent=1).encode())
        except OSError:
            pass  # preferences are a convenience; never block the user over them

    # -- data --
    def reload_cards(self):
        manifest = self.cache.load_manifest() or {}
        self.images = {}
        self.card_tabs["tactics"].filters.set_units(scraper.cards_from_manifest(manifest, "unit"))
        for i, (t, tab) in enumerate(self.card_tabs.items()):
            cards = scraper.cards_from_manifest(manifest, t)
            tab.set_cards(cards)
            self.images.update({c.code: service.local_image(self.cache, c) for c in cards})
            tab.apply_filter()
            self.tabs.setTabText(i, f"{tr(config.CARD_TYPES[t].label)} ({len(cards)})")
        self.apply_change_markers(manifest)
        self.cache.save_index()
        self.refresh_enhanced()
        self.reload_scenarios()
        self.reload_maps()
        self.apply_tab_visibility()
        self._update_summary()
        self.refresh_banner()

    # -- enhanced images in the grid --
    def refresh_enhanced(self):
        """Re-read which cards have enhanced copies and redraw the tiles."""
        self.enhanced, self.enh_thumbs = {}, {}
        for c in self._all_cards():
            path = self.store.path(c)
            if path:
                self.enhanced[c.code] = path
                self.enh_thumbs[c.code] = self.store.thumb(c)
        have = bool(self.enhanced)
        show = have and bool(self.prefs.get("show_enhanced"))
        for tab in self.card_tabs.values():
            tab.btn_enh.blockSignals(True)
            tab.btn_enh.setChecked(show)
            tab.btn_enh.blockSignals(False)
            tab.btn_enh.setEnabled(have)
            tab.btn_enh.setToolTip(tr("Show the AI-enhanced copies in the grid and hover preview") if have else
                                   tr("No AI-enhanced images yet (Enhance menu)"))
        self._apply_images()
        if hasattr(self, "act_ai"):
            self._ai_sync_menu()

    def _apply_images(self):
        show = bool(self.prefs.get("show_enhanced")) and bool(self.enhanced)
        for tab in self.card_tabs.values():
            tab.grid.set_images(self.images, self.enhanced, self.enh_thumbs, show)

    def _set_show_enhanced(self, on: bool):
        self.prefs["show_enhanced"] = on
        self._save_prefs()
        for tab in self.card_tabs.values():  # keep every tab's button in step
            tab.btn_enh.blockSignals(True)
            tab.btn_enh.setChecked(on)
            tab.btn_enh.blockSignals(False)
        HoverPreview.get().hide()
        self._apply_images()

    SMOKE_TEST = False  # set by --smoke-test: no prompts, no network

    def _first_run_prompt(self):
        if self.SMOKE_TEST:
            return
        if self.cache.load_manifest():
            return
        self.run_update(first_run=True)

    # -- tasks --
    def _start(self, fn, on_done, label: str, cancellable: bool = False):
        if self.task:
            return
        self.task = Task(fn, self)
        self.task.stepped.connect(self._on_step)
        self.task.logged.connect(self.status.setText)
        self.task.logged.connect(self._log_activity)
        self._log_activity(label)
        self.task.finished_ok.connect(on_done)
        self.task.failed.connect(self._on_failed)
        self.task.finished.connect(self._on_task_end)
        for b in (self.act_update, self.act_print, self.act_cal, self.btn_print, self.menu_ai, self.menu_rules,
                  self.btn_import, self.btn_export, self.act_export):
            b.setEnabled(False)
        self.tabs.setEnabled(False)
        self.filter_stack.setEnabled(False)
        self.status.setText(label)
        self.progress.setRange(0, 0)
        self.progress.show()
        self.btn_cancel.setVisible(cancellable)
        self.task.start()

    def _on_step(self, label, status, done, total):
        self.progress.setRange(0, total)
        self.progress.setValue(done)
        self.status.setText(f"[{done}/{total}] {label}  {status}")

    def _log_activity(self, msg: str):
        """Recent task messages, kept in memory for Help → Copy debug info."""
        if not hasattr(self, "_activity"):
            self._activity = deque(maxlen=200)
        self._activity.append(f"{datetime.now().strftime('%H:%M:%S')} {msg}")

    def _on_failed(self, msg):
        tb = getattr(self.task, "traceback", "") if self.task is not None else ""
        self._last_error = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {msg}\n{tb}".strip()
        self._log_activity(f"ERROR: {msg}")
        QMessageBox.critical(self, APP_TITLE, msg + tr("\n\nIf this keeps happening, Help → Copy debug info and "
                             "report it on GitHub."))

    def copy_debug_info(self):
        from . import debuginfo
        text = debuginfo.collect(self.cache, self.prefs, list(getattr(self, "_activity", [])),
                                 getattr(self, "_last_error", None))
        QApplication.clipboard().setText(text)
        self.status.setText(tr("Debug info copied to the clipboard"))
        box = QMessageBox(QMessageBox.Information, tr("Debug info copied"),
                          tr("<b>Copied to the clipboard.</b><br><br>To report a problem, open a new issue on "
                          "GitHub, describe what happened and paste this into the <i>Debug info</i> box. It "
                          "contains versions, settings and recent activity – your user name is replaced by "
                          "&lt;user&gt; and nothing is sent anywhere by the app."), QMessageBox.Ok, self)
        report = box.addButton(tr("Report a problem on GitHub"), QMessageBox.ActionRole)
        box.exec()
        if box.clickedButton() is report:
            open_url(debuginfo.ISSUE_URL)

    def _on_task_end(self):
        self.task = None
        self.progress.hide()
        self.btn_cancel.hide()
        self.tabs.setEnabled(True)
        self.filter_stack.setEnabled(True)
        self.act_update.setEnabled(True)
        self.act_cal.setEnabled(True)
        self.menu_ai.setEnabled(True)
        self.menu_rules.setEnabled(True)
        if self._ai_task:
            self._ai_task = False
            self.refresh_enhanced()
        self._update_summary()
        nxt, self._after_task = self._after_task, None
        if nxt:
            QTimer.singleShot(0, nxt)

    def _download_hints(self) -> tuple[dict[str, str], dict[str, str]]:
        """Text next to each box in the download window: card counts, scenario count, map sizes."""
        from . import maps
        manifest = self.cache.load_manifest() or {}
        hints = {}
        for t in config.CARD_TYPES:
            n = len(manifest.get("cards", {}).get(t, []))
            if n:
                hints[t] = tr("{n} cards", n=n)
        n = sum(s.available for s in scenarios.saved_list(self.cache))
        hints["scenarios"] = tr("{n} PDFs, a few MB each", n=n) if n else tr("a few MB each")
        listed = maps.saved_list(self.cache)
        map_sizes = {}
        for paper in config.PAPER_SIZES:
            mb = maps.total_mb(listed, paper)
            map_sizes[paper] = tr("about {mb} MB", mb=mb or 40)
        if not manifest:
            hints.setdefault("unit", tr("card images: about 5 MB for all cards"))
        return hints, map_sizes

    def ask_download_choices(self, first_run: bool = False) -> bool:
        """The download window. Saves the choices and updates the tabs; False if cancelled."""
        hints, map_sizes = self._download_hints()
        dlg = DownloadChoicesDialog(self, self.prefs, hints, map_sizes, first_run=first_run)
        if dlg.exec() != QDialog.Accepted:
            return False
        self.prefs["paper"] = dlg.paper
        self.prefs["paper_user"] = dlg._user_paper
        self.prefs["download_types"] = dlg.types
        changed_lang = dlg.language != self.cache.lang
        self.prefs["language"] = dlg.language
        self._save_prefs()
        if changed_lang:
            self.switch_language(dlg.language)
        new_app_lang = i18n.app_language(dlg.language)
        self._restart_for = new_app_lang if new_app_lang != i18n.current() else None
        if hasattr(self, "_scen_sync_paper"):
            self._scen_sync_paper()
        self.apply_tab_visibility()
        return True

    def switch_language(self, lang: str):
        """Point the app at another card language: its own downloads, shown right away."""
        self.cache = service.open_cache(self.home, log=lambda m: None, lang=lang)
        self.store = service.open_store(self.cache)
        self.images, self.enhanced, self.enh_thumbs = {}, {}, {}
        self._new_on_site, self._new_scenarios, self._new_maps = [], [], []
        self.reload_cards()
        if hasattr(self, "lang_switch"):
            self.lang_switch.set_language(lang)
        self.setWindowTitle(f"{APP_TITLE} {__version__}"
                            + ("" if self.cache.language.english else f" – {self.cache.language.label}"))

    def apply_tab_visibility(self):
        """Tabs only for what the user chose to download (files of unticked kinds are kept)."""
        wanted = chosen_types(self.prefs)
        index = {t: i for i, t in enumerate(self.card_tabs)}
        index["scenarios"] = getattr(self, "scen_index", -1)
        index["maps"] = getattr(self, "maps_index", -1)
        for kind, i in index.items():
            if i >= 0:
                self.tabs.setTabVisible(i, kind in wanted)
        english = self.cache.language.english
        tactics = self.card_tabs.get("tactics")
        if tactics is not None:  # deck-rule filters read card text: English only for now
            tactics.filters.set_deck_rules(english)
        if not self.tabs.isTabVisible(self.tabs.currentIndex()):
            first = next((i for i in range(self.tabs.count()) if self.tabs.isTabVisible(i)), None)
            if first is not None:
                self.tabs.setCurrentIndex(first)
        self._maps_sync_paper()

    def run_update(self, ask: bool = True, first_run: bool = False):
        if ask and not self.SMOKE_TEST and not self.ask_download_choices(first_run=first_run):
            return
        if self._checker is not None:  # let a background check finish first (it shares nothing, but
            self._checker.wait(15000)  # its result would be stale once the update runs)
        self.banner.hide()
        cache = self.cache
        types = chosen_types(self.prefs)
        paper = self.prefs.get("paper", config.DEFAULT_PAPER)

        def work(task: Task):
            task.log(tr("Downloading card lists and every card's details…"))
            cache.stats = dict.fromkeys(cache.stats, 0)
            _, missing, changed = service.full_update(cache, log=task.log, on_step=task.step,
                                                      should_stop=lambda: task.cancelled, types=types,
                                                      paper=paper)
            if "maps" in types and not task.cancelled:  # previews now, off the UI thread
                from . import maps
                task.log(tr("Making map previews…"))
                maps.make_missing_thumbs(cache, paper, should_stop=lambda: task.cancelled)
            return dict(cache.stats), missing, task.cancelled, changed

        def done(result):
            stats, missing, cancelled, changed = result
            if not cancelled:
                self._new_on_site = []  # the update just pulled the full lists
                self._new_scenarios = []
                self._new_maps = []
                self._after_task = self.auto_enhance_new
            self.reload_cards()
            msg = ((tr("Stopped. ") if cancelled else "")
                   + tr("{downloaded} downloaded, {cached} already had, {unchanged} unchanged",
                        downloaded=stats["downloaded"], cached=stats["cached"], unchanged=stats["not_modified"]))
            if missing:
                msg += tr(", {n} unavailable ({codes})", n=len(missing), codes=", ".join(missing))
            if changed:
                msg += tr(" · Bandai updated {n} card{s}", n=len(changed), s="s" * (len(changed) != 1))
            self.status.setText(msg)
            if getattr(self, "_restart_for", None):
                QTimer.singleShot(0, self.offer_restart)

        self._start(work, done, tr("Updating…"), cancellable=True)

    def choose_language(self, lang: str):
        """The flags in the top-right corner: cards and menus in another language (after a restart).

        Always reachable, so someone who switched to a language they can't read can switch back."""
        if lang == self.cache.lang and i18n.app_language(lang) == i18n.current():
            return
        label = config.language(lang).label
        q = [i18n.tr_in(lang, "Switch the cards and menus to {lang}? The app restarts.", lang=label)]
        if i18n.app_language(lang) != i18n.current():
            q.append(tr("Switch the cards and menus to {lang}? The app restarts.", lang=label))
        if QMessageBox.question(self, APP_TITLE, "\n\n".join(q)) != QMessageBox.Yes:
            self.lang_switch.set_language(self.cache.lang)
            return
        papers = config.language(lang).papers
        user = self.prefs.get("paper_user", self.prefs.get("paper"))
        self.prefs["paper"] = papers[0] if len(papers) == 1 else (user if user in papers else papers[0])
        self.prefs["language"] = lang
        self._save_prefs()
        restart_app()  # a language with no downloads yet opens the download window on start

    def offer_restart(self):
        """The card language changed the app language: menus switch on the next start."""
        lang = self._restart_for
        self._restart_for = None
        if not lang or lang == i18n.current():
            return
        label = config.language(lang).label
        texts = [i18n.tr_in(lang, "Restart now to show the menus and buttons in {lang}?", lang=label)]
        if lang != "en":
            texts.append(i18n.tr_in(lang, "The translation is new and may have mistakes – Help → Suggest a "
                                          "translation fix lets you report them."))
        msg = "\n\n".join(texts)
        if i18n.current() != lang:  # show it in the language you use now as well
            msg += "\n\n" + "\n\n".join([tr("Restart now to show the menus and buttons in {lang}?", lang=label)]
                                         + ([tr("The translation is new and may have mistakes – Help → Suggest a "
                                                "translation fix lets you report them.")] if lang != "en" else []))
        if QMessageBox.question(self, APP_TITLE, msg) == QMessageBox.Yes:
            self._save_prefs()
            restart_app()

    def _ask_output(self, title: str, default: Path, note: str = "") -> Path | None:
        default.parent.mkdir(parents=True, exist_ok=True)
        path, _ = QFileDialog.getSaveFileName(self, title + note, str(default), "PDF (*.pdf)")
        if not path:
            return None
        return Path(path) if path.lower().endswith(".pdf") else Path(path + ".pdf")

    def start_printing(self):
        selections = {t: sel for t in self.card_tabs if (sel := self._selection(t))}
        if not selections:
            return
        # enhanced copies print only while AI enhancement is switched on in the Enhance menu
        dlg = PrintDialog(self, selections, self.images, self.prefs,
                          enhanced=self.enhanced if self.prefs.get("ai_enabled") else None)
        dlg.calibration_requested.connect(lambda: self._calibration_from(dlg))
        accepted = dlg.exec()
        self.prefs.update(dlg.result_prefs())  # keep non-print prefs (startup check etc.)
        self._save_prefs()
        self._update_summary()
        self._scen_sync_paper()
        if accepted:
            self.run_build(selections)

    def _calibration_from(self, dlg: PrintDialog):
        self.prefs.update(dlg.result_prefs())
        self.run_calibration(parent=dlg)

    def run_build(self, selections: dict[str, list] | None = None):
        selections = selections or {t: sel for t in self.card_tabs if (sel := self._selection(t))}
        if not selections:
            return
        types = list(selections)
        default = service.default_output(self.cache.output_dir, types)
        note = (tr(" (one file per card type: _") + " / _".join(service.TYPE_LABEL.get(t, t) for t in types) + ")"
                if len(types) > 1 else "")
        base = self._ask_output(tr("Save cards PDF"), default, note)
        if not base:
            return
        outputs = service.output_paths(base, types)
        settings = {t: self.settings(t) for t in types}
        cache, store = self.cache, self.store

        def work(task: Task):
            cards = [c for sel in selections.values() for c, _ in sel]
            found, missing = service.fetch_images(cache, cards, offline=False, on_step=task.step)
            written = []
            for t in types:
                task.log(tr("Laying out {type}…", type=tr(config.CARD_TYPES[t].label).lower()))
                if any(c.code in found for c, _ in selections[t]):
                    written += service.make_pdf(cache, selections[t], found, settings[t], outputs[t],
                                                log=task.log, store=store)
            if not written:
                raise RuntimeError(tr("none of the selected cards have an image"))
            return written, missing

        def done(result):
            written, missing = result
            self.status.setText(tr("Wrote ") + ", ".join(p.name for p in written))
            self.reload_images()
            self.apply_change_markers()  # reprinted cards lose their "Updated" marker
            self._report_written(written, missing, settings[types[0]])

        self._start(work, done, tr("Building PDF…"))

    def apply_change_markers(self, manifest: dict | None = None):
        """"↻ Updated" on cards Bandai changed in the last 30 days that you haven't printed since."""
        manifest = manifest if manifest is not None else (self.cache.load_manifest() or {})
        active = service.active_changes(manifest, service.load_printed(self.cache))
        for tab in self.card_tabs.values():
            tab.changes = {c.code: active[c.code] for c in tab.cards if c.code in active}
            for tile in tab.grid.tiles:
                tile.set_changed(tab.changes.get(tile.card.code))

    def reload_images(self):
        for tab in self.card_tabs.values():
            self.images.update({c.code: service.local_image(self.cache, c) for c in tab.cards})
        self._apply_images()
        self.cache.save_index()
        self.refresh_banner()

    def run_calibration(self, parent=None):
        """One sheet for every card size: a unit card and two tactics-size cards, front and back."""
        s = self.settings()
        default = service.default_output(self.cache.output_dir, [], suffix="calibration")
        out = self._ask_output(tr("Save calibration sheet"), default)
        if not out:
            return
        self._start(lambda task: [service.make_calibration(s, out)],
                    lambda written: self._report_written(written, [], s, calibration=True, parent=parent),
                    tr("Building calibration sheet…"))

    def _report_written(self, written, missing, s, calibration=False, parent=None):
        lines = [tr("Saved:\n") + "\n".join(f"  {p}" for p in written)]
        if missing:
            lines.append(tr("Skipped (no image): ") + ", ".join(missing))
        if calibration:
            lines.append(tr("Print it the same way you'll print cards. Check the 100 mm bar with a ruler, then hold "
                         "the sheet up to a light: the outlines and numbers on both sides should line up."))
        elif s.mode == "split":
            lines.append(tr("Print the fronts file, put the stack back in flipped, then print the backs file.\n"
                         "Or print each on its own sheet and glue them back to back."))
        lines.append(tr("Print at 100% / Actual size (not “fit to page”)."))
        box = QMessageBox(parent or self)
        box.setWindowTitle(APP_TITLE)
        box.setText("\n\n".join(lines))
        open_btn = box.addButton(tr("Open folder"), QMessageBox.ActionRole)
        box.addButton(QMessageBox.Ok)
        box.exec()
        if box.clickedButton() is open_btn:
            open_in_file_manager(written[0].parent)

    def closeEvent(self, e):  # noqa: N802 - Qt API
        HoverPreview.get().hide()
        if self.task:
            self.task.cancel()
            self.task.wait(30000 if self._ai_task else 5000)  # an AI pass finishes its current card
        if self._checker:
            self._checker.wait(5000)
        thumber = getattr(self, "_map_thumber", None)
        if thumber is not None:
            thumber.cancel()
            thumber.wait(10000)
        self._save_prefs()
        super().closeEvent(e)


class LanguageSwitch(QWidget):
    """Two small flag buttons for the menu bar corner. Flags are drawn here: Windows has no flag emoji."""

    FLAGS = (("ja", "日本語"), ("en", "English"))

    def __init__(self, current: str, on_pick, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 6, 0)
        lay.setSpacing(2)
        self.setStyleSheet(f"QToolButton {{ border: 2px solid transparent; border-radius: 4px; padding: 1px; }}"
                           f"QToolButton:hover {{ border-color: #555a66; }}"
                           f"QToolButton:checked {{ border-color: {ACCENT}; }}")
        self.buttons: dict[str, QToolButton] = {}
        group = QButtonGroup(self)
        group.setExclusive(True)
        for key, name in self.FLAGS:
            b = QToolButton()
            b.setCheckable(True)
            b.setAutoRaise(True)
            b.setIcon(QIcon(flag_pixmap(key)))
            b.setIconSize(QSize(22, 15))
            b.setToolTip(name)
            b.setAccessibleName(name)
            b.clicked.connect(lambda _=False, k=key: on_pick(k))
            group.addButton(b)
            lay.addWidget(b)
            self.buttons[key] = b
        self.set_language(current)

    def set_language(self, key: str):
        for k, b in self.buttons.items():
            b.setChecked(k == key)


def flag_pixmap(key: str, w: int = 44, h: int = 30) -> QPixmap:
    """Japan or USA flag, drawn (2x for sharp icons)."""
    pm = QPixmap(w, h)
    pm.fill(QColor("white"))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    if key == "ja":
        p.setBrush(QColor("#bc002d"))
        d = h * 0.6
        p.drawEllipse(QRectF((w - d) / 2, (h - d) / 2, d, d))
    else:
        stripe = h / 13
        p.setBrush(QColor("#b22234"))
        for i in range(0, 13, 2):
            p.drawRect(QRectF(0, i * stripe, w, stripe))
        p.setBrush(QColor("#3c3b6e"))
        p.drawRect(QRectF(0, 0, w * 0.4, stripe * 7))
    p.setPen(QColor(0, 0, 0, 90))
    p.setBrush(Qt.NoBrush)
    p.drawRect(0, 0, w - 1, h - 1)
    p.end()
    return pm


def _saved_language(home: str | None) -> str:
    try:
        prefs = json.loads((service.app_home(home) / ".cache" / "gui.json").read_text(encoding="utf-8"))
        return prefs.get("language") or config.DEFAULT_LANGUAGE
    except (OSError, ValueError, AttributeError):
        return config.DEFAULT_LANGUAGE


def restart_app() -> None:
    """Start a fresh copy of the app (same --home) and quit this one."""
    from PySide6.QtCore import QProcess
    args = sys.argv[1:]
    if getattr(sys, "frozen", False):
        QProcess.startDetached(sys.executable, args)
    else:
        exe = Path(sys.executable)
        if sys.platform == "win32" and (exe.parent / "pythonw.exe").exists():
            exe = exe.parent / "pythonw.exe"  # no console window
        QProcess.startDetached(str(exe), ["-m", "mecha_proxy.gui", *args])
    QApplication.instance().quit()


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv if argv is None else argv
    home = None
    if "--home" in argv:
        i = argv.index("--home")
        home = argv[i + 1] if i + 1 < len(argv) else None
    if "--smoke-test" in argv:
        return _smoke_test(home)
    if sys.platform == "win32":  # own taskbar entry/icon instead of python.exe's when run from source
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Shabbypenguin.MechaAssembleProxyHelper")
        except Exception:  # noqa: BLE001 - cosmetic only
            pass
    i18n.set_language(_saved_language(home))  # menus follow the card language; fixed until restart
    app = QApplication.instance() or QApplication(argv)
    i18n.install_qt_translations(app)
    app.setApplicationName(APP_TITLE)
    app.setWindowIcon(app_icon())
    apply_theme(app)
    win = MainWindow(home)
    win.show()
    QTimer.singleShot(1500, win._auto_check)  # background check for new cards (at most daily)
    return app.exec()


def _smoke_test(home: str | None) -> int:
    """Packaged-build check (CI): open the main window headless, write smoke-test.txt, quit.

    Run as:  <app> --smoke-test --home <empty folder>   (with QT_QPA_PLATFORM=offscreen)
    A windowed .exe has no console, so the result goes to a file; exit code 0 = OK.
    """
    import platform
    import traceback
    out = Path(home or ".") / "smoke-test.txt"
    try:
        app = QApplication.instance() or QApplication([sys.argv[0]])
        apply_theme(app)
        MainWindow.SMOKE_TEST = True
        win = MainWindow(home)
        win.show()
        for _ in range(5):
            app.processEvents()
        tabs = len(win.card_tabs)
        win.close()
        # packaged-build check of the PDF libraries the Scenarios tab needs
        import io as _io

        import pypdf
        import pypdfium2
        from reportlab.pdfgen import canvas as _canvas
        buf = _io.BytesIO()
        cv = _canvas.Canvas(buf, pagesize=(200, 100))
        cv.drawString(10, 50, "smoke")
        cv.save()
        pdf_pages = len(pypdf.PdfReader(_io.BytesIO(buf.getvalue())).pages)
        doc = pypdfium2.PdfDocument(buf.getvalue())
        rendered = doc[0].render(scale=1).to_pil().size
        doc.close()
        from . import enhance
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f"ok {__version__} {sys.platform} {platform.machine()} tabs={tabs} "
                       f"ai_engine={enhance.platform_key()} pdf_pages={pdf_pages} pdfium={rendered[0]}x{rendered[1]}\n",
                       encoding="utf-8")
        return 0
    except Exception:  # noqa: BLE001 - report anything that breaks startup
        try:
            out.write_text("FAILED\n" + traceback.format_exc(), encoding="utf-8")
        except OSError:
            pass
        return 1


if __name__ == "__main__":
    sys.exit(main())
