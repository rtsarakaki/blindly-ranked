#!/usr/bin/env python3
"""Shared helpers for Blindly Ranked asset generators."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "BlindlyRankedBot/1.0 (educational project; local dataset build)"
MIN_JPG_BYTES = 1000


def slugify(name: str) -> str:
    s = name.lower()
    s = s.replace("'", "").replace(".", "").replace("&", "and")
    s = re.sub(r"[àáâãäå]", "a", s)
    s = re.sub(r"[èéêë]", "e", s)
    s = re.sub(r"[ìíîï]", "i", s)
    s = re.sub(r"[òóôõö]", "o", s)
    s = re.sub(r"[ùúûü]", "u", s)
    s = re.sub(r"[ñ]", "n", s)
    s = re.sub(r"[ç]", "c", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def fetch_thumbnail(title: str, lang: str = "en") -> str | None:
    url = (
        f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/"
        + urllib.parse.quote(title)
    )
    payload: dict | None = None
    for attempt in range(4):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as err:
            if err.code == 429 and attempt < 3:
                time.sleep(8.0 * (attempt + 1))
                continue
            return None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            return None
    if not isinstance(payload, dict):
        return None
    thumb = payload.get("thumbnail") or {}
    source = thumb.get("source")
    if isinstance(source, str) and source:
        return source.split("?")[0]
    return None


def download_photo(url: str, dest: Path) -> bool:
    cleaned = url.split("?")[0]
    req = urllib.request.Request(
        cleaned,
        headers={
            "User-Agent": USER_AGENT,
            "Referer": "https://en.wikipedia.org/",
            "Accept": "image/*,*/*",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        return False
    if len(data) < 800:
        return False
    dest.write_bytes(data)
    return True


def is_usable_jpg(path: Path) -> bool:
    """True for a local raster large enough to be a real photo or a flat flag."""
    if not path.exists():
        return False
    size = path.stat().st_size
    if size > MIN_JPG_BYTES:
        return True
    # Simple national flags compress under 1 KB even at 960px.
    if size < 300:
        return False
    head = path.read_bytes()[:8]
    return head.startswith(b"\x89PNG\r\n\x1a\n") or head.startswith(b"\xff\xd8\xff")


def write_placeholder(
    dest: Path,
    label: str,
    *,
    top: str = "#1b4332",
    bottom: str = "#081c15",
    accent: str = "#40916c",
    text: str = "#d8f3dc",
) -> None:
    initials = "".join(part[0] for part in label.split()[:2] if part).upper() or "?"
    short = label[:24]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="500" height="500" viewBox="0 0 500 500">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{top}"/>
      <stop offset="100%" stop-color="{bottom}"/>
    </linearGradient>
  </defs>
  <rect width="500" height="500" fill="url(#g)"/>
  <circle cx="250" cy="190" r="90" fill="{accent}"/>
  <text x="250" y="210" text-anchor="middle" font-family="Georgia, serif" font-size="72" fill="{text}">{initials}</text>
  <text x="250" y="360" text-anchor="middle" font-family="Georgia, serif" font-size="26" fill="{text}">{short}</text>
</svg>
"""
    dest.write_text(svg, encoding="utf-8")


def enrich_photos(
    items: list[dict],
    *,
    photos_dir: Path,
    asset_prefix: str,
    wiki_key: str = "wikipediaTitle",
    label_key: str = "name",
    sleep_summary: float = 0.35,
    sleep_download: float = 0.25,
    placeholder_colors: dict[str, str] | None = None,
) -> list[dict]:
    photos_dir.mkdir(parents=True, exist_ok=True)
    colors = placeholder_colors or {}
    enriched: list[dict] = []
    for i, item in enumerate(items, start=1):
        item_id = item["id"]
        photo_path = photos_dir / f"{item_id}.jpg"
        svg_path = photos_dir / f"{item_id}.svg"
        source = None
        if is_usable_jpg(photo_path):
            item["photo"] = f"{asset_prefix}/{item_id}.jpg"
            item["photoSource"] = item.get("photoSource") or "cached"
            item["photoOk"] = True
        else:
            candidates: list[tuple[str, str]] = []
            wiki = item.get(wiki_key)
            if isinstance(wiki, str) and wiki:
                candidates.append(("en", wiki))
            for fallback in item.get("wikiFallbacks") or []:
                if (
                    isinstance(fallback, (list, tuple))
                    and len(fallback) == 2
                    and isinstance(fallback[0], str)
                    and isinstance(fallback[1], str)
                    and fallback[1]
                ):
                    pair = (fallback[0], fallback[1])
                    if pair not in candidates:
                        candidates.append(pair)
            downloaded = False
            source = None
            for lang, wiki_title in candidates:
                source = fetch_thumbnail(wiki_title, lang)
                time.sleep(sleep_summary)
                if source and download_photo(source, photo_path):
                    item["photo"] = f"{asset_prefix}/{item_id}.jpg"
                    item["photoSource"] = source
                    item["photoOk"] = True
                    if svg_path.exists():
                        svg_path.unlink()
                    time.sleep(sleep_download)
                    downloaded = True
                    break
            if not downloaded:
                write_placeholder(svg_path, str(item.get(label_key, item_id)), **colors)
                item["photo"] = f"{asset_prefix}/{item_id}.svg"
                item["photoSource"] = source
                item["photoOk"] = False
        enriched.append(item)
        if i % 25 == 0:
            print(f"Processed {i}/{len(items)}")
    return enriched


def write_dataset(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def sync_photo_ok(
    meta_path: Path,
    photos_dir: Path,
    asset_prefix: str,
    items_key: str,
) -> tuple[int, int]:
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    ok = 0
    for item in data[items_key]:
        item_id = item["id"]
        jpg = photos_dir / f"{item_id}.jpg"
        svg = photos_dir / f"{item_id}.svg"
        if is_usable_jpg(jpg):
            item["photo"] = f"{asset_prefix}/{item_id}.jpg"
            item["photoOk"] = True
            ok += 1
        else:
            if svg.exists():
                item["photo"] = f"{asset_prefix}/{item_id}.svg"
            item["photoOk"] = False
    data["count"] = len(data[items_key])
    write_dataset(meta_path, data)
    return ok, len(data[items_key]) - ok
