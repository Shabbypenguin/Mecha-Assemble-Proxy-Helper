"""1.0.3: a details-parser change refreshes saved details quietly, without false update flags."""
from __future__ import annotations

import json
from pathlib import Path

from mecha_proxy import config, scraper

from .test_fresh_lists import _Sess, _cache, _page

FIX = Path(__file__).parent / "fixtures"
UNIT = config.CARD_TYPES["unit"]
FIRST = config.SITE_BASE + UNIT.list_path
CODES = ["dx01-u01", "dx01-u02", "dx01-u03"]


def _sess(missing_modal: str | None = None):
    routes = {FIRST: _page(CODES)}
    for code in CODES:
        if code != missing_modal:
            routes[scraper.modal_url(UNIT, code)] = (FIX / "modal_unit.html").read_text()
    return _Sess(routes)


def _build(cache, **kw):
    return scraper.build_manifest(cache, ["unit"], log=lambda *a: None, **kw)


def _manifest(details: dict) -> dict:
    return {"cards": {"unit": [{"code": c, "type": "unit", "set": c.split("-")[0], "name": c,
                                "list_image": "u", "print_image": "u", "details": dict(details)}
                               for c in CODES]}}


def test_parser_bump_refreshes_details_without_reporting_changes(tmp_path):
    cache = _cache(tmp_path, _sess())
    cache.save_manifest(_manifest({"hp": 1, "vp": 1}))  # what the old parser saved
    m = _build(cache, refresh_details=True)
    assert m["changes"] == {} and m["last_changed"] == []
    assert set(m["parsed_by"]) == set(CODES)
    assert all(c["details"]["hp"] == 12 for c in m["cards"]["unit"])


def test_plain_build_does_not_consume_the_parser_bump(tmp_path):
    cache = _cache(tmp_path, _sess())
    cache.save_manifest(_manifest({"hp": 1}))
    m = _build(cache)  # not a refresh: no details are re-read, so nothing is migrated
    assert "parsed_by" not in m and m["cards"]["unit"][0]["details"]["hp"] == 1


def test_partial_refresh_leaves_other_types_to_migrate_later(tmp_path):
    cache = _cache(tmp_path, _sess())
    m = _manifest({"hp": 1})
    m["cards"]["tactics"] = [{"code": "dx01-t01", "type": "tactics", "set": "dx01", "name": "T",
                              "list_image": "u", "print_image": "u",
                              "details": {"weapons": [{"name": "Beam Rifle"}]}}]
    cache.save_manifest(m)
    out = _build(cache, refresh_details=True)  # units only
    assert set(out["parsed_by"]) == set(CODES)  # tactics were not refreshed, so not marked
    assert out["cards"]["tactics"][0]["details"] == {"weapons": [{"name": "Beam Rifle"}]}


def test_failed_detail_fetch_is_retried_next_time(tmp_path):
    cache = _cache(tmp_path, _sess(missing_modal=CODES[0]))
    cache.save_manifest(_manifest({"hp": 1, "vp": 1}))
    m = _build(cache, refresh_details=True)
    assert set(m["parsed_by"]) == set(CODES[1:])  # the card whose modal failed stays unmarked
    assert next(c for c in m["cards"]["unit"] if c["code"] == CODES[0])["details"]["hp"] == 1
    cache.save_manifest(m)
    cache.session = _sess()  # the site is back: the one-time refresh finishes, still quietly
    again = _build(cache, refresh_details=True)
    assert set(again["parsed_by"]) == set(CODES) and again["changes"] == {}
    assert all(c["details"]["hp"] == 12 for c in again["cards"]["unit"])


def test_real_change_after_the_bump_is_reported(tmp_path):
    cache = _cache(tmp_path, _sess())
    m = _build(cache, refresh_details=True)
    cache.save_manifest(m)
    edited = json.loads(json.dumps(m))
    edited["cards"]["unit"][0]["details"]["hp"] = 1
    cache.save_manifest(edited)
    again = _build(cache, refresh_details=True)
    assert list(again["changes"]) == [CODES[0]]
    assert again["changes"][CODES[0]]["fields"] == ["hp"]
