"""App translations: every UI string has a Japanese entry, placeholders and HTML survive."""
from __future__ import annotations

import ast
import re
import string
from pathlib import Path

from mecha_proxy import config, enhance, filters, i18n, lang_ja, rulesdocs, scraper

SRC = Path(__file__).parents[1] / "src" / "mecha_proxy"


def ui_strings() -> set[str]:
    """Literal arguments of tr() / N_() / i18n.tr_in() in the code, plus labels translated from data."""
    found = set()
    for f in SRC.glob("*.py"):
        for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if not isinstance(n, ast.Call):
                continue
            name = n.func.id if isinstance(n.func, ast.Name) else getattr(n.func, "attr", "")
            pos = {"tr": 0, "N_": 0, "tr_in": 1}.get(name)
            if pos is not None and len(n.args) > pos and isinstance(n.args[pos], ast.Constant) \
                    and isinstance(n.args[pos].value, str):
                found.add(n.args[pos].value)
    found |= {ct.label for ct in config.CARD_TYPES.values()}
    found |= {label for label, _ in config.PAPER_SIZES.values()}
    found |= set(filters.STAT_LABELS.values()) | set(scraper.FIELD_LABELS.values())
    found |= {p.label for p in enhance.PRESETS.values()} | set(rulesdocs.MODES.values()) | set(rulesdocs.LAYOUTS.values())
    found |= {p.credit for p in enhance.PRESETS.values()}
    return found


def fields(text: str) -> set[str]:
    return {f for _, f, _, _ in string.Formatter().parse(text) if f}


def test_every_ui_string_has_a_japanese_entry():
    missing = sorted(ui_strings() - set(lang_ja.STRINGS))
    assert not missing, "add these to lang_ja.py:\n" + "\n".join(map(repr, missing))


def test_no_unused_japanese_entries():
    assert sorted(set(lang_ja.STRINGS) - ui_strings()) == []


def test_japanese_keeps_placeholders_and_markup():
    tags = re.compile(r"</?\w+>|&\w+;")
    for en, ja in lang_ja.STRINGS.items():
        assert fields(ja) <= fields(en), (en, ja)  # may drop {s}, never invent one
        assert sorted(tags.findall(ja)) == sorted(tags.findall(en)), (en, ja)
        if re.search(r"&[A-Za-z]", en) and not re.search(r"&\w+;", en):  # menu mnemonic: keep one
            assert re.search(r"&\w", ja), (en, ja)
        assert ja.strip(), en


def test_tr_switching_and_fallback():
    try:
        assert i18n.set_language("ja") == "ja"
        assert i18n.tr("Open folder") == "フォルダを開く"
        assert i18n.tr("{n} new card{s} on the site", n=3, s="s") == "サイトに新しいカードが3枚"
        assert i18n.tr("Not a known string {x}", x=1) == "Not a known string 1"  # untranslated → English
        assert i18n.tr_in("en", "Open folder") == "Open folder"
    finally:
        i18n.set_language("en")
    assert i18n.tr("Open folder") == "Open folder" and i18n.current() == "en"
    assert i18n.set_language("zh-CN") == "en" and i18n.app_language("ja") == "ja"
    assert i18n.tr_in("ja", "Open folder") == "フォルダを開く"
