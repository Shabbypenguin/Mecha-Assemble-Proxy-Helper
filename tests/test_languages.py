"""Card languages: per-language folders and sites, the download window's language/paper rules."""
from __future__ import annotations

import json
import os

import pytest

from mecha_proxy import config, scraper, service
from mecha_proxy.cache import Cache


def test_cache_folders_per_language(tmp_path):
    en = Cache(tmp_path, delay_s=0, log=lambda *a: None)
    ja = Cache(tmp_path, delay_s=0, log=lambda *a: None, lang="ja")
    assert en.root == tmp_path and en.site_base == config.SITE_BASE
    assert ja.root == tmp_path / "languages" / "ja"
    assert ja.site_base.startswith("https://bandai-hobby.net/")
    # shared between languages: settings, AI tools, printed PDFs
    assert en.shared_meta_dir == ja.shared_meta_dir == tmp_path / ".cache"
    assert en.output_dir == ja.output_dir == tmp_path / "output"
    assert Cache(tmp_path, log=lambda *a: None, lang="xx").lang == "en"  # unknown → English


def test_language_sites_and_papers():
    assert config.language(None).key == "en" and config.language("ja").papers == ("a4",)
    assert scraper.modal_url(config.CARD_TYPES["unit"], "st01-u01", config.LANGUAGES["ja"].site_base) \
        .startswith(config.LANGUAGES["ja"].site_base)
    assert "zh-CN" in config.WATCHED_SITES


def test_cli_lang_option(tmp_path):
    from mecha_proxy import cli
    args = cli.build_parser().parse_args(["--home", str(tmp_path), "--lang", "ja", "list"])
    assert cli._open_cache(args).lang == "ja"
    args = cli.build_parser().parse_args(["--home", str(tmp_path), "list"])
    assert cli._open_cache(args).lang == "en"


# ---- GUI ----------------------------------------------------------------------
@pytest.fixture(scope="module")
def app():
    pytest.importorskip("PySide6")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def test_download_window_forces_a4_for_japanese(app):
    from mecha_proxy.gui_choices import DownloadChoicesDialog
    dlg = DownloadChoicesDialog(None, {"paper": "letter"})
    assert dlg.language == "en" and dlg.paper == "letter"
    assert all(r.isEnabled() for r in dlg.paper_radios.values())
    dlg.lang_combo.setCurrentIndex(dlg.lang_combo.findData("ja"))
    assert dlg.paper == "a4" and not any(r.isEnabled() for r in dlg.paper_radios.values())
    assert "A4" in dlg.lang_note.text() and "Usable by" in dlg.lang_note.text()
    dlg.lang_combo.setCurrentIndex(dlg.lang_combo.findData("en"))
    assert dlg.paper == "letter"  # the user's own choice comes back
    assert DownloadChoicesDialog(None, {"language": "ja", "paper": "a4", "paper_user": "letter"}).language == "ja"


def test_switching_language_in_the_app(app, tmp_path, monkeypatch):
    from mecha_proxy import gui, gui_choices
    monkeypatch.setattr(gui.service, "latest_release", lambda *a, **k: None)
    monkeypatch.setattr(gui.QMessageBox, "question", lambda *a, **k: gui.QMessageBox.No)
    en = Cache(tmp_path, delay_s=0, log=lambda *a: None)
    unit = {"code": "st01-u01", "type": "unit", "set": "st01", "name": "Hero", "list_image": "",
            "print_image": "https://example.test/u.webp",
            "details": {"traits": ["Federation"], "signature": "Hero"}}
    tac = dict(unit, code="st01-t01", type="tactics", name="Charge",
               details={"traits": [], "signature": "Hero", "effect": "x"})
    en.save_manifest({"cards": {"unit": [unit], "tactics": [tac], "other": []}})
    (tmp_path / ".cache").mkdir(exist_ok=True)
    (tmp_path / ".cache" / "gui.json").write_text(json.dumps({"paper": "letter"}))

    w = gui.MainWindow(str(tmp_path))
    assert w.cache.lang == "en" and len(w.card_tabs["unit"].cards) == 1
    fp = w.card_tabs["tactics"].filters
    assert fp.deck_rules is True

    class Pick:  # the download window, answered "Japanese"
        def __init__(self, *a, **k):
            self.paper, self.types, self.language, self._user_paper = "a4", list(gui_choices.KINDS), "ja", "letter"

        def exec(self):
            return gui.QDialog.Accepted
    monkeypatch.setattr(gui, "DownloadChoicesDialog", Pick)
    assert w.ask_download_choices()
    assert w.cache.lang == "ja" and w.cache.root == tmp_path / "languages" / "ja"
    assert w.card_tabs["unit"].cards == []  # Japanese cards not downloaded yet
    assert fp.deck_rules is False and all(not fp.boxes[k].isVisibleTo(fp) for k in fp.DECK_RULES if k in fp.boxes)
    assert "日本語" in w.windowTitle()
    saved = json.loads((tmp_path / ".cache" / "gui.json").read_text())
    assert saved["language"] == "ja" and saved["paper"] == "a4" and saved["paper_user"] == "letter"
    w.close()

    w2 = gui.MainWindow(str(tmp_path))  # remembered on the next start
    assert w2.cache.lang == "ja" and w2.card_tabs["tactics"].filters.deck_rules is False
    w2.close()


def test_japanese_app_builds_and_offers_restart(app, tmp_path, monkeypatch):
    from mecha_proxy import gui, i18n, print_dialog
    monkeypatch.setattr(gui.service, "latest_release", lambda *a, **k: None)
    i18n.set_language("ja")
    w = gui.MainWindow(str(tmp_path))  # every window part builds with the Japanese strings
    assert w.menuBar().actions()[0].text() == "ファイル(&F)"
    assert "翻訳の修正を提案(&T)…" in [a.text() for m in w.menuBar().actions() for a in m.menu().actions()]
    w.close()

    i18n.set_language("en")
    w = gui.MainWindow(str(tmp_path))
    asked, restarted = [], []
    monkeypatch.setattr(gui.QMessageBox, "question", lambda *a, **k: asked.append(a[2]) or gui.QMessageBox.Yes)
    monkeypatch.setattr(gui, "restart_app", lambda: restarted.append(True))
    w._restart_for = "ja"
    w.offer_restart()
    assert restarted and "再起動" in asked[0] and "Restart now" in asked[0]  # both languages
    w._restart_for = None
    w.offer_restart()
    assert len(restarted) == 1
    w.close()


def test_saved_language_read_before_the_window(tmp_path):
    from mecha_proxy import gui
    assert gui._saved_language(str(tmp_path)) == "en"
    (tmp_path / ".cache").mkdir()
    (tmp_path / ".cache" / "gui.json").write_text(json.dumps({"language": "ja"}))
    assert gui._saved_language(str(tmp_path)) == "ja"


def test_flag_buttons_switch_language_with_restart(app, tmp_path, monkeypatch):
    from mecha_proxy import gui
    monkeypatch.setattr(gui.service, "latest_release", lambda *a, **k: None)
    w = gui.MainWindow(str(tmp_path))
    sw = w.lang_switch
    assert w.menuBar().cornerWidget(gui.Qt.TopRightCorner) is sw and sw.buttons["en"].isChecked()
    restarted, answers = [], [gui.QMessageBox.No, gui.QMessageBox.Yes]
    monkeypatch.setattr(gui.QMessageBox, "question", lambda *a, **k: answers.pop(0))
    monkeypatch.setattr(gui, "restart_app", lambda: restarted.append(True))
    sw.buttons["ja"].click()  # answered No: nothing changes, English flag stays on
    assert not restarted and sw.buttons["en"].isChecked() and w.prefs.get("language", "en") == "en"
    sw.buttons["ja"].click()  # Yes
    saved = json.loads((tmp_path / ".cache" / "gui.json").read_text())
    assert restarted and saved["language"] == "ja" and saved["paper"] == "a4"
    sw.buttons["en"].click()  # already the language in use: no question, no restart
    assert len(restarted) == 1 or w.cache.lang != "en"
    w.close()
    assert not gui.flag_pixmap("ja").isNull() and not gui.flag_pixmap("en").isNull()
