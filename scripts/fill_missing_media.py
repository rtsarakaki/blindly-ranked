#!/usr/bin/env python3
"""Fill missing catalog photos from multiple public sources (polite crawl).

Sources (no API keys):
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
        "id": "clubs",
        "meta": ROOT / "frontend/public/assets/clubs/clubs.json",
        "photos": ROOT / "frontend/public/assets/clubs/photos",
        "prefix": "/assets/clubs/photos",
        "key": "clubs",
        "label": "name",
        "kind": "club",
        "extra_query": "football club",
    },
]


def http_json(url: str, *, referer: str | None = None) -> dict | list | None:
    headers = {
        "User-Agent": UA,
        "Accept": "application/json",
    }
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            print("  rate-limited 429 — sleeping")
            time.sleep(BACKOFF_429)
        return None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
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
    if len(data) < MIN_BYTES:
        return None
    return data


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


def find_image_url(item: dict, cfg: dict) -> tuple[str | None, str | None]:
    """Return (url, source_label)."""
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
