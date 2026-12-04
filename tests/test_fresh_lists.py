"""1.0.1: list pages read fresh (past Bandai's CDN cache), followed past the pager, quieter change check."""
from __future__ import annotations

from pathlib import Path

from mecha_proxy import config, scraper
from mecha_proxy.cache import Cache

FIX = Path(__file__).parent / "fixtures"
UNIT = config.CARD_TYPES["unit"]
FIRST = config.SITE_BASE + UNIT.list_path


class _Resp:
    def __init__(self, status, text=""):
        self.status_code, self.text, self.encoding, self.headers = status, text, "utf-8", {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class _Sess:
    def __init__(self, routes, missing=404):
        self.routes, self.calls, self.headers, self.missing = routes, [], {}, missing

    def get(self, url, params=None, headers=None, timeout=None, **k):
        self.calls.append((url, params, headers))
        r = self.routes.get(url, self.missing)
        return _Resp(200, r) if isinstance(r, str) else _Resp(r) if isinstance(r, int) else r(url)


def _page(codes: list[str]) -> str:
    """The unit-list fixture with its three cards renamed, no pager links (Bandai's pager may hide them)."""
    html = (FIX / "unitlist.html").read_text()
    olds = ["ex02-u03", "st01-u01", "ex01-u01"]
    for i, old in enumerate(olds):  # via placeholders, so a new code can't be renamed again
        html = html.replace(old, f"@{i}@").replace(old.upper(), f"@{i}U@")
    for i, new in enumerate(codes):
        html = html.replace(f"@{i}@", new).replace(f"@{i}U@", new.upper())
    return html


def _cache(tmp_path, sess):
    return Cache(tmp_path, session=sess, delay_s=0, log=lambda *a: None)


def test_pages_are_followed_without_pager_links(tmp_path):
    sess = _Sess({FIRST: _page(["dx01-u01", "dx01-u02", "dx01-u03"]),
                  FIRST + "&page_id=2": _page(["ex01-u01", "ex01-u02", "ex01-u03"]),
                  FIRST + "&page_id=3": _page(["st01-u01", "st01-u02", "st01-u03"])})
    cards = scraper.scrape_type(_cache(tmp_path, sess), UNIT, log=lambda *a: None)
    assert len(cards) == 9 and {c.set for c in cards} == {"dx01", "ex01", "st01"}
    assert [u for u, _, _ in sess.calls][-1].endswith("page_id=4")  # one look past the end


def test_stops_when_a_page_repeats(tmp_path):
    """Some sites answer a page past the end with the last page again: no new cards → stop."""
    last = _page(["ex01-u01", "ex01-u02", "ex01-u03"])
    sess = _Sess({FIRST: _page(["dx01-u01", "dx01-u02", "dx01-u03"])}, missing=None)
    sess.routes = {FIRST: sess.routes[FIRST]}
    sess.get = lambda url, **k: (sess.calls.append(url) or
                                 _Resp(200, sess.routes.get(url, last)))
    cards = scraper.scrape_type(_cache(tmp_path, sess), UNIT, log=lambda *a: None)
    assert len(cards) == 6 and len(sess.calls) == 3


def test_page_fetches_bypass_the_cdn_cache(tmp_path):
    sess = _Sess({FIRST: _page(["dx01-u01", "dx01-u02", "dx01-u03"])})
    cache = _cache(tmp_path, sess)
    cache.get_text(FIRST)
    cache.get_text(FIRST)
    (_, p1, h1), (_, p2, _) = sess.calls
    assert p1["_cb"] != p2["_cb"]  # a new throwaway parameter every time
    assert h1["Cache-Control"] == "no-cache"


def test_spacing_and_missing_vs_empty_are_not_changes():
    old = {"effect": "If Wing Gundam Zero attacked, deal [Damage 2] to it.", "signature": None,
           "weapons": [{"name": "Beam Rifle", "effect": "", "critical": "[Damage +1]."}]}
    new = {"effect": "If Wing Gundam Zero attacked,deal [Damage 2] to it.", "signature": "",
           "weapons": [{"name": "Beam Rifle", "critical": "[Damage +1]."}]}
    assert scraper.changed_fields(old, new) == []
    new["effect"] = "If Wing Gundam Zero attacked, deal [Damage 3] to it."
    new["weapons"][0]["critical"] = "[Damage +2]."
    assert scraper.changed_fields(old, new) == ["weapons", "effect"]


# ---- "Updated" markers: 30 days or until reprinted; 1.0.0's false flags dropped ----
def test_markers_expire_and_clear_on_reprint():
    from datetime import datetime, timezone

    from mecha_proxy import service
    now = datetime(2026, 12, 20, tzinfo=timezone.utc)
    m = {"changes": {"st01-t01": {"date": "2026-12-10T10:00:00+00:00", "fields": ["effect"]},
                     "st01-t02": {"date": "2026-11-01T10:00:00+00:00", "fields": ["effect"]},
                     "st01-t03": {"date": "2026-12-10T10:00:00+00:00", "fields": ["effect"]},
                     "st01-t04": {"date": "2026-12-10T10:00:00+00:00", "fields": ["effect"]}}}
    printed = {"st01-t03": "2026-12-12T09:00:00+00:00",   # reprinted after the change
               "st01-t04": "2026-12-01T09:00:00+00:00"}   # printed before it
    assert sorted(service.active_changes(m, printed, now)) == ["st01-t01", "st01-t04"]  # t02: > 30 days


def test_one_time_cleanup_of_false_flags(tmp_path):
    import json
    cache = Cache(tmp_path, delay_s=0, log=lambda *a: None)
    cache.save_manifest({"cards": {}, "last_changed": ["a", "b"],
                         "changes": {"a": {"date": "2026-11-20T00:00:00+00:00", "fields": ["weapons"]},
                                     "b": {"date": "2026-12-04T22:32:40+00:00", "fields": ["effect"]}}})
    m = cache.load_manifest()
    assert list(m["changes"]) == ["a"] and m["last_changed"] == ["a"] and m["changes_checked"]
    m["changes"]["c"] = {"date": "2026-12-05T00:00:00+00:00", "fields": ["hp"]}  # found by 1.0.1
    cache.save_manifest(m)
    assert sorted(cache.load_manifest()["changes"]) == ["a", "c"]  # cleanup ran once only
    assert json.loads(cache.manifest_path.read_text())["changes_checked"] is True
