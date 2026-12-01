"""App (menu and button) language for the desktop app. Experimental.

The app language follows the card language (pref "language") and is fixed for the life of the
process: changing it asks for a restart. Strings are looked up by their English text, so anything
without a translation simply shows in English.

    tr("Open folder")                                  -> "フォルダを開く"
    tr("{n} new card{s} on the site", n=3, s="s")      -> "サイトに新しいカードが3枚"

Placeholders are str.format fields; a translation may drop or reorder them (Japanese has no plural,
so it ignores {s}). N_() marks a string for translation without translating it - for module-level
constants that are translated where they are shown (tr(MODE_LABELS[key])).

Translations live in lang_<key>.py as a plain dict, so fixing one is a one-line change. The test
suite fails when a tr()/N_() string has no entry, so new UI text can't be forgotten.
"""
from __future__ import annotations

_current = "en"
_strings: dict[str, str] = {}

# card languages that also have an app translation; English needs none
AVAILABLE = ("ja",)


def _load(key: str) -> dict[str, str]:
    if key == "ja":  # plain imports, so packaging tools see them
        from . import lang_ja
        return dict(lang_ja.STRINGS)
    return {}


def app_language(card_language: str | None) -> str:
    """The app language that goes with a card language (English when there's no translation)."""
    return card_language if card_language in AVAILABLE else "en"


def set_language(key: str | None) -> str:
    """Use this app language from now on (falls back to English). Returns the key in use."""
    global _current, _strings
    key = app_language(key)
    try:
        _strings = _load(key)
    except Exception:  # noqa: BLE001 - a broken translation must never stop the app
        key, _strings = "en", {}
    _current = key
    return key


def tr_in(key: str, text: str, **fields) -> str:
    """Translate into a language other than the current one (e.g. the restart question)."""
    try:
        strings = _load(app_language(key))
    except Exception:  # noqa: BLE001
        strings = {}
    out = strings.get(text) or text
    try:
        return out.format(**fields) if fields else out
    except (KeyError, IndexError, ValueError):
        return text.format(**fields) if fields else text


def current() -> str:
    return _current


def tr(text: str, **fields) -> str:
    out = _strings.get(text) or text
    if fields:
        try:
            return out.format(**fields)
        except (KeyError, IndexError, ValueError):  # bad translation: fall back to English
            return text.format(**fields)
    return out


def N_(text: str) -> str:  # noqa: N802 - gettext convention
    return text


def install_qt_translations(app) -> None:
    """Qt's own texts (OK / Cancel / Yes / No, file dialogs) in the app language."""
    if _current == "en":
        return
    try:
        from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
        tr_ = QTranslator(app)
        if tr_.load(QLocale(_current), "qtbase", "_", QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
            app.installTranslator(tr_)
            app._qt_translator = tr_  # keep it alive
    except Exception:  # noqa: BLE001 - cosmetic
        pass
