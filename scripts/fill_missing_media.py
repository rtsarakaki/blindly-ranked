#!/usr/bin/env python3
"""Fill missing catalog photos from multiple public sources (polite crawl).

Sources (no API keys):
  - Wikimedia Commons national flags (countries)
  - Wikipedia REST summary thumbs (en + pt)
  - Wikipedia action=query pageimages
  - Wikimedia Commons search API
  - iTunes Search API (artwork for songs/films)

Usage:
  python3 scripts/fill_missing_media.py
  python3 scripts/fill_missing_media.py --only=songs
  python3 scripts/fill_missing_media.py --only=players --limit=20
"""

from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import is_usable_jpg, write_dataset  # noqa: E402

UA = "BlindlyRankedBot/1.1 (educational; multi-source media fill; polite)"
MIN_BYTES = 1000
SLEEP = 0.4
BACKOFF_429 = 22.0

CATALOGS: list[dict] = [
    {
        "id": "players",
        "meta": ROOT / "frontend/public/assets/players/players.json",
        "photos": ROOT / "frontend/public/assets/players/photos",
        "prefix": "/assets/players/photos",
        "key": "players",
        "label": "name",
        "kind": "person",
        "extra_query": "footballer",
    },
    {
        "id": "actors",
        "meta": ROOT / "frontend/public/assets/actors/actors.json",
        "photos": ROOT / "frontend/public/assets/actors/photos",
        "prefix": "/assets/actors/photos",
        "key": "actors",
        "label": "name",
        "kind": "person",
        "extra_query": "actor",
    },
    {
        "id": "actresses",
        "meta": ROOT / "frontend/public/assets/actresses/actresses.json",
        "photos": ROOT / "frontend/public/assets/actresses/photos",
        "prefix": "/assets/actresses/photos",
        "key": "actresses",
        "label": "name",
        "kind": "person",
        "extra_query": "actress",
    },
    {
        "id": "films",
        "meta": ROOT / "frontend/public/assets/films/films.json",
        "photos": ROOT / "frontend/public/assets/films/photos",
        "prefix": "/assets/films/photos",
        "key": "films",
        "label": "title",
        "kind": "film",
        "extra_query": "film",
    },
    {
        "id": "songs",
        "meta": ROOT / "frontend/public/assets/songs/songs.json",
        "photos": ROOT / "frontend/public/assets/songs/photos",
        "prefix": "/assets/songs/photos",
        "key": "songs",
        "label": "title",
        "kind": "song",
        "extra_query": "song",
    },
    {
        "id": "countries",
        "meta": ROOT / "frontend/public/assets/countries/countries.json",
        "photos": ROOT / "frontend/public/assets/countries/photos",
        "prefix": "/assets/countries/photos",
        "key": "countries",
        "label": "name",
        "kind": "country",
        "extra_query": "country",
    },
    {
        "id": "singers",
        "meta": ROOT / "frontend/public/assets/singers/singers.json",
        "photos": ROOT / "frontend/public/assets/singers/photos",
        "prefix": "/assets/singers/photos",
        "key": "singers",
        "label": "name",
        "kind": "person",
        "extra_query": "singer",
    },
    {
        "id": "bands",
        "meta": ROOT / "frontend/public/assets/bands/bands.json",
        "photos": ROOT / "frontend/public/assets/bands/photos",
        "prefix": "/assets/bands/photos",
        "key": "bands",
        "label": "name",
        "kind": "band",
        "extra_query": "band",
    },
    {
        "id": "olympians",
        "meta": ROOT / "frontend/public/assets/olympians/olympians.json",
        "photos": ROOT / "frontend/public/assets/olympians/photos",
        "prefix": "/assets/olympians/photos",
        "key": "olympians",
        "label": "name",
        "kind": "person",
        "extra_query": "olympic athlete",
    },
    {
        "id": "olympian-women",
        "meta": ROOT / "frontend/public/assets/olympian-women/olympian-women.json",
        "photos": ROOT / "frontend/public/assets/olympians/photos",
        "prefix": "/assets/olympians/photos",
        "key": "olympianWomen",
        "label": "name",
        "kind": "person",
        "extra_query": "olympic athlete",
    },
    {
        "id": "clubs",
        "meta": ROOT / "frontend/public/assets/clubs/clubs.json",
        "photos": ROOT / "frontend/public/assets/clubs/photos",
        "prefix": "/assets/clubs/photos",
        "key": "clubs",
        "label": "name",
        "kind": "club",
        "extra_query": "football club",
    },
    {
        "id": "games",
        "meta": ROOT / "frontend/public/assets/games/games.json",
        "photos": ROOT / "frontend/public/assets/games/photos",
        "prefix": "/assets/games/photos",
        "key": "games",
        "label": "title",
        "kind": "game",
        "extra_query": "video game",
    },
]

# Wikipedia page titles that do not match the catalog label.
GAME_WIKI_ALIASES = {
    "Pokémon Red/Green": "Pokémon Red, Blue, and Yellow",
    "GTA: Vice City": "Grand Theft Auto: Vice City",
    "GTA: San Andreas": "Grand Theft Auto: San Andreas",
    "GTA IV": "Grand Theft Auto IV",
    "PUBG: Battlegrounds": "PUBG: Battlegrounds",
    "Warcraft III": "Warcraft III: Reign of Chaos",
    "The Need for Speed": "The Need for Speed",
}

# Resolved article titles that still depict the catalog entry.
GAME_ACCEPTED_PAGES = {
    "Pokémon Red/Green": {"Pokémon Red, Blue, and Yellow"},
    "Pokémon Yellow": {"Pokémon Yellow", "Pokémon Red, Blue, and Yellow"},
}


def http_json(url: str, *, referer: str | None = None) -> dict | list | None:
    headers = {
        "User-Agent": UA,
        "Accept": "application/json",
    }
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(url, headers=headers)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < 4:
                wait = BACKOFF_429 * (attempt + 1)
                print(f"  rate-limited 429 — sleeping {wait:.0f}s")
                time.sleep(wait)
                continue
            return None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            return None
    return None


def download_bytes(url: str, *, referer: str | None = None) -> bytes | None:
    cleaned = url.split("?")[0]
    # Prefer larger iTunes art when possible
    cleaned = cleaned.replace("100x100bb", "600x600bb").replace(
        "60x60bb", "600x600bb"
    )
    headers = {
        "User-Agent": UA,
        "Accept": "image/*,*/*",
    }
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(cleaned, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            data = resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            print("  download 429 — sleeping")
            time.sleep(BACKOFF_429)
        return None
    except (urllib.error.URLError, TimeoutError):
        return None
    if len(data) >= MIN_BYTES:
        return data
    # Flat flags are valid PNGs well under 1 KB.
    if len(data) >= 300 and (
        data.startswith(b"\x89PNG\r\n\x1a\n") or data.startswith(b"\xff\xd8\xff")
    ):
        return data
    return None


def wiki_summary_thumb(lang: str, title: str) -> str | None:
    if not title:
        return None
    url = (
        f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/"
        + urllib.parse.quote(title.replace(" ", "_"))
    )
    payload = http_json(url, referer=f"https://{lang}.wikipedia.org/")
    time.sleep(SLEEP)
    if not isinstance(payload, dict):
        return None
    thumb = payload.get("thumbnail") or {}
    source = thumb.get("source")
    if isinstance(source, str) and source:
        return source.split("?")[0]
    return None


def wiki_pageimage(lang: str, title: str) -> str | None:
    if not title:
        return None
    params = {
        "action": "query",
        "format": "json",
        "prop": "pageimages",
        "piprop": "thumbnail",
        "pithumbsize": "800",
        "titles": title.replace("_", " "),
        "redirects": "1",
    }
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    payload = http_json(url, referer=f"https://{lang}.wikipedia.org/")
    time.sleep(SLEEP)
    if not isinstance(payload, dict):
        return None
    pages = ((payload.get("query") or {}).get("pages")) or {}
    for page in pages.values():
        thumb = (page or {}).get("thumbnail") or {}
        source = thumb.get("source")
        if isinstance(source, str) and source:
            return source.split("?")[0]
    return None


def commons_search_thumb(query: str) -> str | None:
    if not query:
        return None
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": "6",
        "gsrlimit": "5",
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": "800",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    payload = http_json(url, referer="https://commons.wikimedia.org/")
    time.sleep(SLEEP)
    if not isinstance(payload, dict):
        return None
    pages = ((payload.get("query") or {}).get("pages")) or {}
    for page in pages.values():
        infos = (page or {}).get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        thumb = info.get("thumburl") or info.get("url")
        if isinstance(thumb, str) and thumb:
            # Prefer raster over SVG/PDF
            low = thumb.lower()
            if low.endswith(".svg") or ".svg/" in low or low.endswith(".pdf"):
                continue
            return thumb.split("?")[0]
    return None


def norm_title(value: str) -> str:
    text = unicodedata.normalize("NFKD", value)
    text = text.encode("ascii", "ignore").decode("ascii").lower()
    text = text.replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


_REJECT_PAGE_MARKERS = (
    "list of",
    "history of",
    "music of",
    "development of",
    "esports",
    "pornography",
    "seasonal",
    "game award",
    "best-selling",
    "(character)",
    "(tv series)",
    "(film)",
    "(series)",
    "(franchise)",
    "(engine)",
    "city-building",
    "studios",
)


def game_page_matches(page_title: str, alias: str, raw: str = "") -> bool:
    """True when a Wikipedia page is the game itself, not a list, series, or other topic."""
    if raw and page_title in GAME_ACCEPTED_PAGES.get(raw, set()):
        return True
    page = norm_title(page_title)
    game = norm_title(alias)
    if not page or not game:
        return False
    low = page_title.lower()
    if any(marker in low for marker in _REJECT_PAGE_MARKERS):
        return False
    if page == game:
        return True
    if not page.startswith(game + " "):
        return False
    rest = page[len(game) + 1 :]
    return rest == "video game" or rest.startswith("video game") or rest[:4].isdigit()


def raster_image_url(url: str | None) -> str | None:
    if not isinstance(url, str) or not url:
        return None
    cleaned = url.split("?")[0]
    low = cleaned.lower()
    if low.endswith(".svg") or low.endswith(".pdf"):
        return None
    return cleaned


def score_game_file(filename: str, alias: str) -> int:
    """Prefer a cover or logo file whose name is the game, skip portraits and UI icons."""
    low = filename.lower()
    if low.endswith((".ogg", ".ogv", ".pdf", ".mid", ".webm")):
        return 0
    if any(
        marker in low
        for marker in (
            "flag of",
            "commons-logo",
            "oojs",
            "gnome-mime",
            "cscr-featured",
            "ambox",
            "question book",
        )
    ):
        return 0
    if any(marker in low for marker in ("cropped", "sdcc", "sxsw", "minecon", "pride")):
        return 0
    file_norm = norm_title(filename.split(":", 1)[-1])
    game = norm_title(alias)
    tokens = [token for token in game.split() if len(token) > 3]
    if game in file_norm:
        score = 12
    elif tokens and all(token in file_norm for token in tokens[:2]):
        score = 6
    elif tokens and any(token in file_norm for token in tokens):
        score = 2
    else:
        return 0
    for word, bonus in (
        ("cover", 8),
        ("box", 7),
        ("logo", 7),
        ("poster", 6),
        ("art", 4),
    ):
        if word in file_norm:
            score += bonus
    if low.endswith(".svg") and "logo" not in file_norm and "cover" not in file_norm:
        return 0
    return score


def wiki_file_thumb(page_title: str, alias: str) -> str | None:
    """Raster thumb of the best cover or logo file used on a Wikipedia page."""
    if not page_title:
        return None
    params = {
        "action": "query",
        "format": "json",
        "prop": "images",
        "titles": page_title,
        "imlimit": "50",
        "redirects": "1",
    }
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    payload = http_json(url, referer="https://en.wikipedia.org/")
    time.sleep(SLEEP)
    if not isinstance(payload, dict):
        return None
    pages = (payload.get("query") or {}).get("pages") or {}
    best_name = ""
    best_score = 0
    for page in pages.values():
        for image in (page or {}).get("images") or []:
            name = str(image.get("title") or "")
            score = score_game_file(name, alias)
            if score > best_score:
                best_score = score
                best_name = name
    if not best_name or best_score < 14:
        return None
    info_params = {
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "titles": best_name,
        "iiprop": "url",
        "iiurlwidth": "800",
    }
    info_url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(info_params)
    info_payload = http_json(info_url, referer="https://en.wikipedia.org/")
    time.sleep(SLEEP)
    if not isinstance(info_payload, dict):
        return None
    info_pages = (info_payload.get("query") or {}).get("pages") or {}
    for page in info_pages.values():
        infos = (page or {}).get("imageinfo") or []
        if not infos:
            continue
        thumb = infos[0].get("thumburl") or infos[0].get("url")
        if isinstance(thumb, str):
            return raster_image_url(thumb)
    return None


def wiki_search_thumb(
    query: str,
    accept_title=None,
) -> tuple[str | None, str | None]:
    """First Wikipedia search hit with a raster thumbnail that passes accept_title."""
    if not query:
        return None, None
    params = {
        "action": "query",
        "format": "json",
        "formatversion": "2",
        "generator": "search",
        "gsrsearch": query,
        "gsrlimit": "6",
        "prop": "pageimages",
        "piprop": "thumbnail",
        "pithumbsize": "720",
    }
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    payload = http_json(url, referer="https://en.wikipedia.org/")
    time.sleep(SLEEP)
    if not isinstance(payload, dict):
        return None, None
    pages = (payload.get("query") or {}).get("pages") or []
    if isinstance(pages, dict):
        pages = list(pages.values())
    for page in pages:
        title = str((page or {}).get("title") or "")
        if accept_title and not accept_title(title):
            continue
        thumb = (page or {}).get("thumbnail") or {}
        source = raster_image_url(thumb.get("source"))
        if source:
            return source, title
    return None, None


def wiki_exact_thumb(title: str) -> tuple[str | None, str | None]:
    """Thumbnail from an exact Wikipedia title, plus the resolved page title."""
    if not title:
        return None, None
    url = (
        "https://en.wikipedia.org/api/rest_v1/page/summary/"
        + urllib.parse.quote(title.replace(" ", "_"))
    )
    payload = http_json(url, referer="https://en.wikipedia.org/")
    time.sleep(SLEEP)
    if not isinstance(payload, dict) or payload.get("type") == "disambiguation":
        return None, None
    resolved = str(payload.get("title") or title)
    thumb = raster_image_url((payload.get("thumbnail") or {}).get("source"))
    if thumb:
        return thumb, resolved
    image = wiki_pageimage("en", resolved)
    return raster_image_url(image), resolved


def itunes_artwork(term: str, entity: str) -> str | None:
    if not term:
        return None
    params = {
        "term": term,
        "entity": entity,
        "limit": "5",
        "media": "all",
    }
    url = "https://itunes.apple.com/search?" + urllib.parse.urlencode(params)
    payload = http_json(url)
    time.sleep(SLEEP)
    if not isinstance(payload, dict):
        return None
    for result in payload.get("results") or []:
        art = result.get("artworkUrl100") or result.get("artworkUrl60")
        if isinstance(art, str) and art:
            return art
    return None


def candidate_titles(item: dict, cfg: dict) -> list[str]:
    titles: list[str] = []
    wiki = item.get("wikipediaTitle")
    if isinstance(wiki, str) and wiki:
        titles.append(wiki)
        titles.append(wiki.replace("_", " "))
    label = item.get(cfg["label"]) or item.get("name") or item.get("title")
    if isinstance(label, str) and label:
        titles.append(label)
        if cfg["kind"] == "film":
            year = item.get("releaseYear")
            titles.append(f"{label} (film)")
            if year:
                titles.append(f"{label} ({year} film)")
        if cfg["kind"] == "song":
            artist = item.get("artist")
            titles.append(f"{label} (song)")
            if isinstance(artist, str):
                titles.append(f"{label} ({artist} song)")
                titles.append(artist.split("&")[0].split("ft.")[0].strip())
        if cfg["kind"] == "person":
            titles.append(f"{label} ({cfg['extra_query']})")
            if cfg["id"] == "players":
                titles.append(f"{label} (footballer)")
        if cfg["kind"] == "band":
            titles.append(f"{label} (band)")
            titles.append(f"{label} (group)")
        if cfg["kind"] == "club":
            titles.append(f"{label} (football club)")
            titles.append(f"{label} FC")
        if cfg["kind"] == "country":
            titles.append(f"{label} (country)")
    # dedupe preserving order
    seen: set[str] = set()
    out: list[str] = []
    for t in titles:
        key = t.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(t.strip())
    return out


def game_alias(item: dict) -> str:
    raw = str(item.get("title") or item.get("name") or "").strip()
    return GAME_WIKI_ALIASES.get(raw, raw)


def find_game_image_url(item: dict) -> tuple[str | None, str | None]:
    raw = str(item.get("title") or item.get("name") or "").strip()
    alias = game_alias(item)
    if not alias:
        return None, None
    year = item.get("releaseYear")
    exact: list[str] = []
    if year:
        exact.append(f"{alias} ({year} video game)")
    exact.extend([f"{alias} (video game)", alias])
    seen: set[str] = set()
    resolved_page = ""
    for title in exact:
        if title in seen:
            continue
        seen.add(title)
        url, resolved = wiki_exact_thumb(title)
        page = resolved or title
        if page:
            resolved_page = page
        if url and game_page_matches(page, alias, raw):
            return url, f"wikipedia-exact:{page}"

    if resolved_page and game_page_matches(resolved_page, alias, raw):
        file_url = wiki_file_thumb(resolved_page, alias)
        if file_url:
            return file_url, f"wikipedia-file:{resolved_page}"

    url, page = wiki_search_thumb(
        f'"{alias}" video game',
        accept_title=lambda page_title: game_page_matches(page_title, alias, raw),
    )
    if url and page:
        return url, f"wikipedia-search:{page}"
    return None, None


def stored_page_title(source: object) -> str | None:
    if not isinstance(source, str):
        return None
    for prefix in ("wikipedia-search:", "wikipedia-exact:", "wikipedia-file:"):
        if not source.startswith(prefix):
            continue
        rest = source[len(prefix) :]
        for marker in ("https://", "http://"):
            idx = rest.find(marker)
            if idx != -1:
                return rest[:idx].rstrip(":")
        return rest
    return None


def drop_weak_game_photos(items: list[dict], photos: Path) -> int:
    """Remove covers taken from a page that is not the game."""
    dropped = 0
    for item in items:
        source = item.get("photoSource")
        if not isinstance(source, str):
            continue
        raw = str(item.get("title") or item.get("name") or "")
        alias = game_alias(item)
        page = stored_page_title(source)
        weak = source.startswith("commons-search") or (
            page is not None and not game_page_matches(page, alias, raw)
        )
        if not weak:
            continue
        jpg = photos / f"{item['id']}.jpg"
        jpg.unlink(missing_ok=True)
        item["photoOk"] = False
        item["photoSource"] = None
        item["wikipediaTitle"] = None
        dropped += 1
        print(f"  drop {item.get('title')} ({page or 'commons'})")
    return dropped


# Wikimedia file titles that are not "Flag of {Wikipedia title}.svg".
_COUNTRY_FLAG_FILES: dict[str, list[str]] = {
    "Republic of Ireland": ["Flag of Ireland.svg"],
    "Taiwan": ["Flag of the Republic of China.svg"],
    "Ivory Coast": ["Flag of Côte d'Ivoire.svg", "Flag of Ivory Coast.svg"],
    "Georgia (country)": ["Flag of Georgia.svg"],
    "Vatican City": ["Flag of Vatican City.svg"],
    "Czech Republic": ["Flag of the Czech Republic.svg"],
    "Netherlands": ["Flag of the Netherlands.svg"],
    "United Arab Emirates": ["Flag of the United Arab Emirates.svg"],
    "Dominican Republic": ["Flag of the Dominican Republic.svg"],
    "Democratic Republic of the Congo": [
        "Flag of the Democratic Republic of the Congo.svg"
    ],
}


def country_flag_candidates(wiki_title: str) -> list[str]:
    name = wiki_title.replace("_", " ").strip()
    plain = re.sub(r"\s*\([^)]*\)", "", name).strip()
    files = list(_COUNTRY_FLAG_FILES.get(name, []))
    files.append(f"Flag of {plain}.svg")
    files.append(f"Flag of the {plain}.svg")
    seen: set[str] = set()
    out: list[str] = []
    for filename in files:
        key = filename.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(filename)
    return out


def commons_file_thumb(filename: str) -> str | None:
    """Raster thumbnail of a Wikimedia Commons file, including SVG flags."""
    params = {
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "titles": f"File:{filename}",
        "iiprop": "url",
        "iiurlwidth": "640",
        "redirects": "1",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    payload = http_json(url, referer="https://commons.wikimedia.org/")
    time.sleep(SLEEP)
    if not isinstance(payload, dict):
        return None
    pages = (payload.get("query") or {}).get("pages") or {}
    for page in pages.values():
        infos = (page or {}).get("imageinfo") or []
        if not infos:
            continue
        thumb = infos[0].get("thumburl") or infos[0].get("url")
        raster = raster_image_url(thumb if isinstance(thumb, str) else None)
        if raster:
            return raster
    return None


def country_flag_url(item: dict) -> str | None:
    wiki = item.get("wikipediaTitle")
    if not isinstance(wiki, str) or not wiki.strip():
        return None
    for filename in country_flag_candidates(wiki):
        thumb = commons_file_thumb(filename)
        if thumb:
            return thumb
    return None


_NON_CREST_MARKERS = (
    "tower",
    "skyline",
    "stadium",
    "aerial",
    "cityscape",
    "panorama",
    "flag of",
    "map of",
    "squad",
    "team photo",
    "kit",
)


def looks_like_crest(url: str) -> bool:
    low = urllib.parse.unquote(url).lower()
    return not any(marker in low for marker in _NON_CREST_MARKERS)


def club_logo_thumb(lang: str, title: str) -> str | None:
    """Raster thumb of a logo or crest file on the club's Wikipedia page."""
    params = {
        "action": "query",
        "format": "json",
        "prop": "images",
        "titles": title,
        "imlimit": "40",
        "redirects": "1",
    }
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    payload = http_json(url, referer=f"https://{lang}.wikipedia.org/")
    time.sleep(SLEEP)
    if not isinstance(payload, dict):
        return None
    pages = (payload.get("query") or {}).get("pages") or {}
    best_name = ""
    best_score = 0
    for page in pages.values():
        for image in (page or {}).get("images") or []:
            name = str(image.get("title") or "")
            low = name.lower()
            if any(marker in low for marker in _NON_CREST_MARKERS):
                continue
            score = 0
            for word, bonus in (
                ("logo", 8),
                ("crest", 8),
                ("escudo", 8),
                ("badge", 7),
                ("emblem", 6),
            ):
                if word in low:
                    score += bonus
            if low.endswith(".svg") and score:
                score += 2
            if score > best_score:
                best_score = score
                best_name = name
    if not best_name or best_score < 6:
        return None
    info_params = {
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "titles": best_name,
        "iiprop": "url",
        "iiurlwidth": "640",
    }
    info_url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        info_params
    )
    info_payload = http_json(info_url, referer=f"https://{lang}.wikipedia.org/")
    time.sleep(SLEEP)
    if not isinstance(info_payload, dict):
        return None
    for page in ((info_payload.get("query") or {}).get("pages") or {}).values():
        infos = (page or {}).get("imageinfo") or []
        if not infos:
            continue
        thumb = infos[0].get("thumburl") or infos[0].get("url")
        if isinstance(thumb, str) and looks_like_crest(thumb):
            return raster_image_url(thumb)
    return None


def find_club_image_url(item: dict) -> tuple[str | None, str | None]:
    """Crest from the club's Wikipedia page, Portuguese first."""
    titles: list[str] = []
    wiki = item.get("wikipediaTitle")
    if isinstance(wiki, str) and wiki.strip():
        titles.append(wiki.replace("_", " "))
    label = item.get("name")
    if isinstance(label, str) and label.strip():
        titles.append(f"{label} (football club)")
        titles.append(f"{label} FC")
    seen: set[str] = set()
    for title in titles:
        key = title.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        for lang in ("pt", "en"):
            logo = club_logo_thumb(lang, title)
            if logo:
                return logo, f"wikipedia-{lang}-logo:{title}"
            url = wiki_pageimage(lang, title)
            raster = raster_image_url(url) if url else None
            if raster and looks_like_crest(raster):
                return raster, f"wikipedia-{lang}-pageimage:{title}"
    return None, None


def find_image_url(item: dict, cfg: dict) -> tuple[str | None, str | None]:
    """Return (url, source_label)."""
    if cfg["kind"] == "game":
        return find_game_image_url(item)

    if cfg["kind"] == "country":
        flag = country_flag_url(item)
        if flag:
            return flag, "commons-flag"

    if cfg["kind"] == "club":
        return find_club_image_url(item)

    titles = candidate_titles(item, cfg)
    label = str(item.get(cfg["label"]) or item.get("name") or "")

    # 1–2 Wikipedia summary en/pt
    for title in titles[:6]:
        for lang in ("en", "pt"):
            url = wiki_summary_thumb(lang, title)
            if url:
                return url, f"wikipedia-{lang}-summary"
        url = wiki_pageimage("en", title)
        if url:
            return url, "wikipedia-en-pageimage"

    # 3 Commons search
    commons_queries = [label]
    if cfg["kind"] == "film" and label:
        commons_queries.append(f"{label} poster")
        year = item.get("releaseYear")
        if year:
            commons_queries.append(f"{label} {year} poster")
    if cfg["kind"] == "song":
        artist = item.get("artist")
        if label and isinstance(artist, str):
            commons_queries.append(f"{label} {artist}")
            commons_queries.append(artist)
    if cfg["kind"] == "person" and label:
        commons_queries.append(f"{label} {cfg['extra_query']}")
    if cfg["kind"] == "band" and label:
        commons_queries.append(f"{label} band")
        commons_queries.append(f"{label} concert")
    if cfg["kind"] == "club" and label:
        commons_queries.append(f"{label} logo")
        commons_queries.append(f"{label} crest")
        commons_queries.append(f"{label} football")
    if cfg["kind"] == "country" and label:
        commons_queries.append(f"{label} landscape")
        commons_queries.append(f"{label} map")
    for q in commons_queries:
        url = commons_search_thumb(q)
        if url:
            return url, "commons-search"

    # 4 iTunes artwork
    if cfg["kind"] == "song":
        artist = item.get("artist") or ""
        term = f"{label} {artist}".strip()
        url = itunes_artwork(term, "song")
        if url:
            return url, "itunes-song"
        if artist:
            url = itunes_artwork(str(artist), "musicArtist")
            if url:
                return url, "itunes-artist"
    if cfg["kind"] == "film" and label:
        url = itunes_artwork(label, "movie")
        if url:
            return url, "itunes-movie"

    return None, None


def save_photo(url: str, dest: Path, source: str) -> bool:
    data = download_bytes(
        url,
        referer="https://en.wikipedia.org/"
        if "wiki" in source or "commons" in source
        else None,
    )
    time.sleep(SLEEP * 0.6)
    if not data:
        return False
    # Detect SVG masquerading
    head = data[:200].lstrip()
    if head.startswith(b"<svg") or head.startswith(b"<?xml"):
        return False
    dest.write_bytes(data)
    return is_usable_jpg(dest) or (dest.exists() and dest.stat().st_size > MIN_BYTES)


def process_catalog(cfg: dict, *, limit: int | None = None) -> dict:
    meta_path: Path = cfg["meta"]
    if not meta_path.exists():
        print(f"[{cfg['id']}] missing {meta_path}")
        return {"ok_before": 0, "ok_after": 0, "fixed": 0, "failed": 0, "total": 0}

    data = json.loads(meta_path.read_text(encoding="utf-8"))
    items: list[dict] = data[cfg["key"]]
    photos: Path = cfg["photos"]
    photos.mkdir(parents=True, exist_ok=True)

    if cfg["id"] == "games":
        dropped = drop_weak_game_photos(items, photos)
        if dropped:
            print(f"[{cfg['id']}] dropped {dropped} mismatched covers")

    ok_before = sum(1 for i in items if i.get("photoOk"))
    missing = [i for i in items if not i.get("photoOk")]
    if limit is not None:
        missing = missing[:limit]

    print(
        f"[{cfg['id']}] total={len(items)} photoOk={ok_before} "
        f"missing={len(items) - ok_before} filling={len(missing)}"
    )

    fixed = 0
    failed = 0
    for idx, item in enumerate(missing, start=1):
        item_id = item["id"]
        jpg = photos / f"{item_id}.jpg"
        svg = photos / f"{item_id}.svg"

        # Disk already has a good file
        if is_usable_jpg(jpg):
            item["photo"] = f"{cfg['prefix']}/{item_id}.jpg"
            item["photoOk"] = True
            item["photoSource"] = item.get("photoSource") or "cached-disk"
            if svg.exists():
                svg.unlink(missing_ok=True)
            fixed += 1
            continue

        url, source = find_image_url(item, cfg)
        label = item.get(cfg["label"]) or item_id
        if url and save_photo(url, jpg, source or ""):
            item["photo"] = f"{cfg['prefix']}/{item_id}.jpg"
            item["photoOk"] = True
            item["photoSource"] = f"{source}:{url}"
            if svg.exists():
                try:
                    svg.unlink()
                except OSError:
                    pass
            fixed += 1
            print(f"  + {idx}/{len(missing)} {label} via {source}")
        else:
            item["photoOk"] = False
            if not str(item.get("photo", "")).endswith(".svg") and svg.exists():
                item["photo"] = f"{cfg['prefix']}/{item_id}.svg"
            failed += 1
            if idx % 10 == 0 or idx == len(missing):
                print(f"  · {idx}/{len(missing)} still missing ({label})")

        if cfg["kind"] == "club":
            time.sleep(1.2)

        if cfg["id"] == "songs":
            item["mediaOk"] = bool(item.get("youtubeVideoId")) and bool(
                item.get("photoOk")
            )

        if idx % 15 == 0:
            data["count"] = len(items)
            write_dataset(meta_path, data)

    # Final sync for all items from disk
    ok_after = 0
    for item in items:
        item_id = item["id"]
        jpg = photos / f"{item_id}.jpg"
        if is_usable_jpg(jpg):
            item["photo"] = f"{cfg['prefix']}/{item_id}.jpg"
            item["photoOk"] = True
            ok_after += 1
        else:
            item["photoOk"] = False
        if cfg["id"] == "songs":
            item["mediaOk"] = bool(item.get("youtubeVideoId")) and bool(
                item.get("photoOk")
            )

    data["count"] = len(items)
    if "photoReadyCount" in data:
        data["photoReadyCount"] = ok_after
    write_dataset(meta_path, data)
    print(
        f"[{cfg['id']}] DONE photoOk {ok_before} → {ok_after} "
        f"(fixed={fixed} failed={failed})"
    )
    return {
        "ok_before": ok_before,
        "ok_after": ok_after,
        "fixed": fixed,
        "failed": failed,
        "total": len(items),
    }


def main() -> None:
    only = None
    limit = None
    for arg in sys.argv[1:]:
        if arg.startswith("--only="):
            only = arg.split("=", 1)[1]
        if arg.startswith("--limit="):
            limit = int(arg.split("=", 1)[1])

    summary: list[dict] = []
    for cfg in CATALOGS:
        if only and cfg["id"] != only:
            continue
        summary.append({"id": cfg["id"], **process_catalog(cfg, limit=limit)})

    print("\n=== SUMMARY ===")
    for row in summary:
        print(
            f"{row['id']}: {row['ok_before']}/{row['total']} → "
            f"{row['ok_after']}/{row['total']} (+{row['ok_after'] - row['ok_before']})"
        )


if __name__ == "__main__":
    main()
