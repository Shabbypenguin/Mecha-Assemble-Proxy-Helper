"""Build a card manifest from the publisher's public card-list pages.

Only metadata and image URLs are collected; images themselves go through the
local cache, straight from the publisher to the user's machine.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import PurePosixPath
from urllib.parse import urljoin, urlparse

from . import config
from .config import CardType

CODE_RE = re.compile(r"^[a-z]{2}\d{2}-[a-z]\d{2,3}[a-z]?$")
PAGE_RE = re.compile(r"[?&]page_id=(\d+)")


@dataclass
class Card:
    code: str          # lowercase, e.g. "ex02-u03"
    type: str          # "unit" | "tactics"
    set: str           # "ex02"
    name: str
    list_image: str    # image shown in the list
    print_image: str   # best image for printing (front variant for units)
    details: dict = field(default_factory=dict)  # stats, tags, card text (from the card's modal)

    @property
    def label(self) -> str:
        return self.code.upper()

    def image_relpath(self, url: str) -> str:
        """Readable cache location, e.g. 'unit/EX02/EX02-U03 Darilbalde.webp'."""
        ext = PurePosixPath(urlparse(url).path).suffix or ".webp"
        suffix = " (thumbnail)" if url == self.list_image != self.print_image else ""
        return f"{self.type}/{self.set.upper()}/{self.label} {safe_filename(self.name)}{suffix}{ext}"


_UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def safe_filename(text: str, limit: int = 60) -> str:
    """Make a card name safe as a Windows/macOS/Linux file name."""
    cleaned = " ".join(_UNSAFE.sub("", text).split()).rstrip(". ")
    return cleaned[:limit].rstrip(". ") or "card"


class _CardListParser(HTMLParser):
    """Collects (code, name, img src) from <li class="p-cardlist__item"> blocks."""

    def __init__(self, img_section: str):
        super().__init__(convert_charrefs=True)
        self.img_marker = f"/{img_section}/card/img_card_"
        self.items: list[dict] = []
        self._cur: dict | None = None
        self._li_depth = 0
        self._in_name = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "li":
            if self._cur is None and "p-cardlist__item" in classes:
                self._cur = {"code": (a.get("data-category") or "").strip(), "name": "", "img": ""}
                self._li_depth = 1
            elif self._cur is not None:
                self._li_depth += 1
        elif self._cur is not None:
            if tag == "img" and not self._cur["img"] and self.img_marker in (a.get("src") or ""):
                self._cur["img"] = a["src"]
                self._cur.setdefault("alt", a.get("alt") or "")
            elif tag == "p" and "p-cardlist__name" in classes:
                self._in_name = True

    def handle_endtag(self, tag):
        if self._cur is None:
            return
        if tag == "p":
            self._in_name = False
        elif tag == "li":
            self._li_depth -= 1
            if self._li_depth == 0:
                self.items.append(self._cur)
                self._cur = None

    def handle_data(self, data):
        if self._cur is not None and self._in_name:
            self._cur["name"] += data


def parse_card_list(html: str, ctype: CardType, page_url: str) -> list[Card]:
    p = _CardListParser(ctype.img_section)
    p.feed(html)
    cards = []
    for it in p.items:
        if not it["img"]:
            continue
        img = urljoin(page_url, it["img"])
        code = it["code"].lower()
        if not CODE_RE.match(code):  # fall back to the code embedded in the filename
            m = re.search(r"img_card_([a-z0-9]+-[a-z]\d+[a-z]?)_", img)
            code = m.group(1) if m else ""
        if not re.match(ctype.code_pattern, code):
            continue
        name = " ".join((it["name"] or it.get("alt", "")).split())
        print_img = img.replace("/img_card_", "/img_card_front_") if ctype.front_variant else img
        cards.append(Card(code=code, type=ctype.key, set=code.split("-")[0], name=name,
                          list_image=img, print_image=print_img))
    return cards


def page_count(html: str) -> int:
    nums = [int(n) for n in PAGE_RE.findall(html)]
    return max(nums, default=1)


MAX_PAGES = 50  # safety stop (~900 cards per type at Bandai's page size)


def scrape_type(cache, ctype: CardType, log=print) -> list[Card]:
    """Every card of one type, following the list pages until one adds no new cards.

    The pager's page numbers are only a hint (it may not link the last page), so the list is read
    one page past the last page that still had new cards."""
    first_url = urljoin(getattr(cache, "site_base", config.SITE_BASE), ctype.list_path)
    html = cache.get_text(first_url)
    hinted = page_count(html)
    cards = parse_card_list(html, ctype, first_url)
    pages, n = 1, 2
    while n <= MAX_PAGES:
        url = f"{first_url}&page_id={n}"
        try:
            found = parse_card_list(cache.get_text(url), ctype, url)
        except Exception:  # noqa: BLE001 - a page past the end may be an error page
            if n <= hinted:
                raise
            break
        known = {c.code for c in cards}
        new = [c for c in found if c.code not in known]
        if not new:
            if n <= hinted:
                log(f"{ctype.key}: page {n} had no new cards")
                n += 1
                continue
            break
        cards += found
        pages, n = n, n + 1
    # de-dupe, keep first occurrence
    seen, unique = set(), []
    for c in cards:
        if c.code not in seen:
            seen.add(c.code)
            unique.append(c)
    log(f"{ctype.key}: {len(unique)} cards across {pages} page(s)")
    if not unique:
        raise RuntimeError(f"no {ctype.key} cards found - the site layout may have changed")
    return sorted(unique, key=lambda c: c.code)


def modal_url(ctype: CardType, code: str, base: str = config.SITE_BASE) -> str:
    folder = ctype.list_path.split("/")[0]
    extra = "&view=card" if ctype.front_variant else ""
    return urljoin(base, f"{folder}/modal.php?cardid={code}{extra}&modal=true")


# Details that matter for play; "where" (which products include the card) can grow with
# reprints without the card itself changing.
CHANGE_FIELDS = ("hp", "vp", "tl", "signature", "traits", "weapons", "abilities",
                 "effect_type", "effect_name", "effect", "critical", "model_no")
FIELD_LABELS = {"hp": "HP", "vp": "VP", "tl": "TL", "signature": "signature", "traits": "traits",
                "weapons": "weapons", "abilities": "abilities", "effect_type": "effect type",
                "effect_name": "effect name", "effect": "effect text", "critical": "critical",
                "model_no": "model number"}
# If more than this share of known cards "change" in one update, the site layout most likely
# changed (our reader got different text, not Bandai): keep the old details, flag nothing.
MAX_CHANGE_SHARE = 0.5
MAX_SHRINK = 0.2            # a card list shrinking by more than this keeps the saved cards
MIN_FOR_SHRINK_CHECK = 5
DETAILS_PARSER = 2          # bump when parse_modal starts reading fields differently: cards saved by
                            # an older parser are then refreshed without being called a Bandai change
EFFECT_TITLES = {"effect", "効果"}   # heading of a tactics card's own effect block (en / ja sites)


def _comparable(value):
    """Card text as compared for "Updated by Bandai": spacing and missing-vs-empty don't count
    (Dec 2026: Bandai dropped the space after commas on ~10 cards, nothing else changed)."""
    if value is None:
        return ""
    if isinstance(value, str):
        return re.sub(r"\s+", "", value)
    if isinstance(value, list):
        return [_comparable(v) for v in value] if value else ""
    if isinstance(value, dict):
        return {k: _comparable(v) for k, v in value.items() if _comparable(v) not in ("", [], {})}
    return value


def changed_fields(old: dict, new: dict) -> list[str]:
    return [f for f in CHANGE_FIELDS
            if _comparable((old or {}).get(f)) != _comparable((new or {}).get(f))]


def build_manifest(cache, types: list[str], log=print, details: bool = True,
                   refresh_details: bool = False, on_step=None) -> dict:
    """Scrape the card lists; fetch each card's details once (or again if refresh_details).

    With refresh_details, cards whose play details differ from the saved ones are recorded in
    manifest["changes"][code] = {"date", "fields"} (kept until the card changes again).
    on_step(label, status, done, total) reports detail fetching progress.
    """
    manifest = cache.load_manifest() or {"cards": {}}
    manifest.pop("kept_previous", None)
    changes = manifest.setdefault("changes", {})
    # Which parser version produced each saved card's details. A card saved by an older parser is
    # refreshed without being compared, so a reader fix is never reported as a Bandai change; a
    # partial refresh or a failed fetch leaves the other cards to migrate next time.
    parsed_by = manifest.get("parsed_by") or {}
    pending: dict[str, tuple[Card, dict, list[str]]] = {}  # code -> (card, old details, fields)
    rechecked = 0
    for key in types:
        ctype = config.CARD_TYPES[key]
        known = {c["code"]: c.get("details") or {} for c in manifest["cards"].get(key, [])}
        cards = scrape_type(cache, ctype, log=log)
        previous = manifest["cards"].get(key, [])
        if len(previous) >= MIN_FOR_SHRINK_CHECK and len(cards) < (1 - MAX_SHRINK) * len(previous):
            # part of the list is probably no longer being read (e.g. a page went missing): never
            # let that make cards disappear – keep the ones we had, add any new ones
            found = {c.code for c in cards}
            kept = [Card(**d) for d in previous if d["code"] not in found]
            log(f"warning: {ctype.label} list shows {len(cards)} cards but {len(previous)} were saved – "
                f"the page may have changed, so the {len(kept)} missing card(s) were kept")
            manifest.setdefault("kept_previous", []).append(key)
            cards = sorted(cards + kept, key=lambda c: c.code)
        for c in cards:
            c.details = c.details or known.get(c.code, {})
        if details:
            todo = [c for c in cards if refresh_details or not c.details]
            for i, c in enumerate(todo, 1):
                old = c.details
                try:
                    new = parse_modal(cache.get_text(modal_url(ctype, c.code, getattr(cache, "site_base", config.SITE_BASE))))
                    status = "details"
                except Exception as exc:  # noqa: BLE001 - details are optional; keep going
                    new, status = None, f"details unavailable ({exc.__class__.__name__})"
                if new:
                    if old and parsed_by.get(c.code) == DETAILS_PARSER:
                        rechecked += 1
                        if fields := changed_fields(old, new):
                            pending[c.code] = (c, old, fields)
                            status = "changed: " + ", ".join(FIELD_LABELS[f] for f in fields)
                    c.details = new
                    parsed_by[c.code] = DETAILS_PARSER
                if on_step:
                    on_step(c.label, status, i, len(todo))
        for c in cards:
            c.print_image = print_image_for(c)
        manifest["cards"][key] = [asdict(c) for c in cards]
    if pending and len(pending) > MAX_CHANGE_SHARE * rechecked:
        log(f"warning: {len(pending)} of {rechecked} cards look different – the site layout probably "
            "changed, so card details were left as they were and nothing was flagged")
        for c, old, _ in pending.values():
            c.details = old
        for key in types:  # write the kept details back
            by_code = {c.code: c for c, _, _ in pending.values()}
            manifest["cards"][key] = [asdict(by_code[d["code"]]) if d["code"] in by_code else d
                                      for d in manifest["cards"][key]]
        pending = {}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for code, (c, _, fields) in pending.items():
        changes[code] = {"date": now, "fields": fields}
        log(f"{c.label} was updated by Bandai: {', '.join(FIELD_LABELS[f] for f in fields)}")
    if refresh_details and details:
        current = {c["code"] for cards in manifest["cards"].values() for c in cards}
        manifest["parsed_by"] = {code: v for code, v in parsed_by.items() if code in current}
    manifest["last_changed"] = sorted(pending)  # what this run found (for the after-update banner)
    manifest["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest["source"] = getattr(cache, "site_base", config.SITE_BASE)
    return manifest


def print_image_for(card: Card) -> str:
    """The side to print: the one Bandai's card details show, else the list-page guess."""
    shown = (card.details or {}).get("card_image")
    if shown:
        url = urljoin(card.list_image, shown)
        if urlparse(url).netloc == urlparse(card.list_image).netloc:
            return url
    return card.print_image


def cards_from_manifest(manifest: dict, key: str) -> list[Card]:
    return [Card(**c) for c in manifest.get("cards", {}).get(key, [])]


# ---- card details (modal page) ----------------------------------------------------
class _Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children = tag, attrs, parent, []

    @property
    def classes(self) -> set[str]:
        return set((self.attrs.get("class") or "").split())

    def text(self) -> str:
        out = []
        for ch in self.children:
            out.append(ch if isinstance(ch, str) else ch.text())
        return " ".join(" ".join(out).split())

    def find_all(self, cls: str | None = None, tag: str | None = None) -> list["_Node"]:
        found = []
        for ch in self.children:
            if isinstance(ch, _Node):
                if (cls is None or cls in ch.classes) and (tag is None or ch.tag == tag):
                    found.append(ch)
                found += ch.find_all(cls, tag)
        return found

    def find(self, cls: str | None = None, tag: str | None = None) -> "_Node | None":
        hits = self.find_all(cls, tag)
        return hits[0] if hits else None


class _TreeBuilder(HTMLParser):
    VOID = {"img", "br", "hr", "input", "meta", "link", "source", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node("root", {}, None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        node = _Node(tag, dict(attrs), self.cur)
        self.cur.children.append(node)
        if tag not in self.VOID:
            self.cur = node

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        if data.strip():
            self.cur.children.append(data)


def _int(text: str) -> int | None:
    m = re.search(r"-?\d+", text or "")
    return int(m.group()) if m else None


def _dash_none(text: str) -> str:
    t = " ".join((text or "").split())
    return "" if t in ("", "-") else t


def parse_modal(html: str) -> dict:
    """Extract stats, tags and card text from a card's modal page (units, tactics, tokens)."""
    tb = _TreeBuilder()
    tb.feed(html)
    root = tb.root.find("pg-cardmodal")
    if root is None:
        raise ValueError("no card details on page")
    d: dict = {}

    # the card image Bandai shows here is the printable side: for two-sided cards (units, DX01's
    # Reinforcement tokens) the stats side (img_card_front_…), otherwise the only side
    wrap = root.find("p-cardmodal__imgWrap")
    for img in (wrap.find_all(tag="img") if wrap is not None else []):
        src = img.attrs.get("src") or ""
        if "/img_card_" in src:
            d["card_image"] = src
            break

    name_p = root.find("p-cardmodal__name")
    if name_p is not None:
        num = name_p.find("p-cardmodal__num")
        d["model_no"] = num.text() if num is not None else ""

    for key, cls in (("hp", "p-cardmodal_statusHp"), ("vp", "p-cardmodal_statusVp"),
                     ("tl", "p-cardmodal_statusTl")):
        box = root.find(cls)
        if box is not None:
            val = box.find("p-cardmodal__info-txt")
            if val is not None and _int(val.text()) is not None:
                d[key] = _int(val.text())

    sig = root.find("p-cardmodal__signatureTag")
    if sig is not None:
        tag = sig.find("p-cardmodal__tagName")
        d["signature"] = _dash_none(tag.text()) if tag is not None else ""

    fac = root.find("p-cardmodal__factionTag")
    d["traits"] = [t for t in (_dash_none(n.text()) for n in fac.find_all("p-cardmodal__tagName"))
                   if t] if fac is not None else []

    et = root.find("p-cardmodal__effectType")
    if et is not None:
        val = et.find("p-cardmodal__info-txt")
        d["effect_type"] = _dash_none(val.text()).lower() if val is not None else ""

    weapons, effect_text = [], None
    for wrap in root.find_all("p-cardmodal__weaponWrap"):
        title = wrap.find(tag="h3")
        title_txt = " ".join((title.text() if title is not None else "").split()).lower()
        crit = wrap.find("p-cardmodal__weapon-Critical")
        crit_txt = _dash_none(crit.find(tag="dd").text()) if crit is not None and crit.find(tag="dd") else ""
        name = wrap.find("p-cardmodal__info-weaponName")
        if title_txt in EFFECT_TITLES:  # tactics card: the card's own effect text
            # DX01 tactics cards name their weapon in the same block; the body is the other paragraph
            body = next((p for p in wrap.find_all("p-cardmodal__info-txt")
                         if "p-cardmodal__info-weaponName" not in p.classes), None)
            effect_text = {"effect": _dash_none(body.text()) if body is not None else "", "critical": crit_txt}
            if name is not None:
                effect_text["effect_name"] = name.text()
        elif name is not None:
            eff = wrap.find("p-cardmodal__weapon-effect")
            weapons.append({"name": name.text(),
                            "effect": _dash_none(eff.find(tag="dd").text()) if eff is not None and eff.find(tag="dd") else "",
                            "critical": crit_txt})
    if weapons:
        d["weapons"] = weapons
    if effect_text:
        d.update(effect_text)

    abilities = []
    for wrap in root.find_all("p-cardmodal__abilityWrap"):
        cats = [img.attrs.get("alt", "").strip().lower()
                for img in wrap.find_all(tag="img") if img.attrs.get("alt", "").strip()]
        name = wrap.find("p-cardmodal__info-description-name")
        eff = wrap.find("p-cardmodal__ability-effect")
        abilities.append({"name": name.text() if name is not None else "", "kinds": cats,
                          "effect": _dash_none(eff.find(tag="dd").text()) if eff is not None and eff.find(tag="dd") else ""})
    if abilities:
        d["abilities"] = abilities

    where = root.find("p-cardmodal__wheretogetit")
    if where is not None:
        d["where"] = [" ".join(a.text().split()) for a in where.find_all(tag="a")]

    rel = root.find("c-relatedCard__btn")
    if rel is not None:
        m = re.search(r"[?&]modal=([a-z0-9-]+)", rel.attrs.get("href", ""))
        if m:
            d["related"] = m.group(1)
    return d


def search_text(card: Card) -> str:
    """Everything searchable about a card, lowercased."""
    d = card.details or {}
    parts = [card.code, card.name, card.set, d.get("model_no", ""), d.get("signature", ""),
             d.get("effect_type", ""), d.get("effect_name", ""), d.get("effect", ""),
             d.get("critical", ""), " ".join(d.get("traits", []))]
    for w in d.get("weapons", []):
        parts += [w.get("name", ""), w.get("effect", ""), w.get("critical", "")]
    for a in d.get("abilities", []):
        parts += [a.get("name", ""), a.get("effect", ""), " ".join(a.get("kinds", []))]
    return " ".join(p for p in parts if p).lower()
