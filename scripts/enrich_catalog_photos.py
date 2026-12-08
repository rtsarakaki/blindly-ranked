#!/usr/bin/env python3
"""Retry Wikipedia photo downloads for catalog JSON files (sequential, polite)."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import (  # noqa: E402
    download_photo,
    fetch_thumbnail,
    is_usable_jpg,
    write_dataset,
    write_placeholder,
)

CATALOGS = [
    {
        "meta": ROOT / "frontend/public/assets/actors/actors.json",
        "photos": ROOT / "frontend/public/assets/actors/photos",
        "prefix": "/assets/actors/photos",
        "key": "actors",
        "label": "name",
        "colors": {
            "top": "#1d3557",
            "bottom": "#0b132b",
            "accent": "#457b9d",
            "text": "#f1faee",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/actresses/actresses.json",
        "photos": ROOT / "frontend/public/assets/actresses/photos",
        "prefix": "/assets/actresses/photos",
        "key": "actresses",
        "label": "name",
        "colors": {
            "top": "#6d2e46",
            "bottom": "#2b1d2e",
            "accent": "#c77a8a",
            "text": "#fceef2",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/films/films.json",
        "photos": ROOT / "frontend/public/assets/films/photos",
        "prefix": "/assets/films/photos",
        "key": "films",
        "label": "title",
        "colors": {
            "top": "#1a1a2e",
            "bottom": "#0f0f14",
            "accent": "#e94560",
            "text": "#f5f0e8",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/songs/songs.json",
        "photos": ROOT / "frontend/public/assets/songs/photos",
        "prefix": "/assets/songs/photos",
        "key": "songs",
        "label": "title",
        "colors": {
            "top": "#0d0221",
            "bottom": "#1a0533",
            "accent": "#ff2e63",
            "text": "#eaeaea",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/countries/countries.json",
        "photos": ROOT / "frontend/public/assets/countries/photos",
        "prefix": "/assets/countries/photos",
        "key": "countries",
        "label": "name",
        "colors": {
            "top": "#0b3d4a",
            "bottom": "#061820",
            "accent": "#3d9aad",
            "text": "#e6f4f6",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/singers/singers.json",
        "photos": ROOT / "frontend/public/assets/singers/photos",
        "prefix": "/assets/singers/photos",
        "key": "singers",
        "label": "name",
        "colors": {
            "top": "#3a1020",
            "bottom": "#14070c",
            "accent": "#f6d58a",
            "text": "#f8f1e6",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/bands/bands.json",
        "photos": ROOT / "frontend/public/assets/bands/photos",
        "prefix": "/assets/bands/photos",
        "key": "bands",
        "label": "name",
        "colors": {
            "top": "#2a1a0c",
            "bottom": "#120c08",
            "accent": "#d4a05a",
            "text": "#f4ebe0",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/olympians/olympians.json",
        "photos": ROOT / "frontend/public/assets/olympians/photos",
        "prefix": "/assets/olympians/photos",
        "key": "olympians",
        "label": "name",
        "colors": {
            "top": "#1a160c",
            "bottom": "#0c0e12",
            "accent": "#e0b03a",
            "text": "#f6f1e6",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/olympian-women/olympian-women.json",
        "photos": ROOT / "frontend/public/assets/olympians/photos",
        "prefix": "/assets/olympians/photos",
        "key": "olympianWomen",
        "label": "name",
        "colors": {
            "top": "#16181c",
            "bottom": "#0c0e12",
            "accent": "#d7dbe2",
            "text": "#f6f1e6",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/inventions/inventions.json",
        "photos": ROOT / "frontend/public/assets/inventions/photos",
        "prefix": "/assets/inventions/photos",
        "key": "inventions",
        "label": "name",
        "colors": {
            "top": "#3a2414",
            "bottom": "#140e0a",
            "accent": "#c4783a",
            "text": "#f6f1e6",
        },
    },
    {
        "meta": ROOT / "frontend/public/assets/clubs/clubs.json",
        "photos": ROOT / "frontend/public/assets/clubs/photos",
        "prefix": "/assets/clubs/photos",
        "key": "clubs",
        "label": "name",
        "colors": {
            "top": "#1a2740",
            "bottom": "#0a101c",
            "accent": "#c9a227",
            "text": "#f2ead8",
        },
    },
]


def enrich_one(cfg: dict, *, force: bool = False) -> tuple[int, int]:
    meta_path: Path = cfg["meta"]
    if not meta_path.exists():
        print(f"skip missing {meta_path}")
        return 0, 0
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    items = data[cfg["key"]]
    photos: Path = cfg["photos"]
    photos.mkdir(parents=True, exist_ok=True)
    ok = 0
    fixed = 0
    for i, item in enumerate(items, start=1):
        item_id = item["id"]
        jpg = photos / f"{item_id}.jpg"
        svg = photos / f"{item_id}.svg"
        if is_usable_jpg(jpg) and not force:
            item["photo"] = f"{cfg['prefix']}/{item_id}.jpg"
            item["photoOk"] = True
            ok += 1
            continue
        wiki = item.get("wikipediaTitle")
        source = None
        try:
            candidates: list[str] = []
            if isinstance(wiki, str) and wiki:
                candidates.append(wiki)
            # Songs often lack page thumbs — try artist page as cover fallback.
            if cfg["key"] == "songs":
                artist = item.get("artist")
                if isinstance(artist, str) and artist:
                    artist_title = artist.split("&")[0].split("ft.")[0].strip()
                    artist_title = artist_title.replace(" ", "_")
                    if artist_title and artist_title not in candidates:
                        candidates.append(artist_title)
            for candidate in candidates:
                source = fetch_thumbnail(candidate)
                time.sleep(0.4)
                if source:
                    break
            if source and download_photo(source, jpg):
                item["photo"] = f"{cfg['prefix']}/{item_id}.jpg"
                item["photoSource"] = source
                item["photoOk"] = True
                if svg.exists():
                    svg.unlink()
                ok += 1
                fixed += 1
                time.sleep(0.3)
            else:
                write_placeholder(
                    svg if svg.suffix == ".svg" else svg.with_suffix(".svg"),
                    str(item.get(cfg["label"], item_id)),
                    **cfg["colors"],
                )
                item["photo"] = f"{cfg['prefix']}/{item_id}.svg"
                item["photoSource"] = source
                item["photoOk"] = False
                time.sleep(0.2)
        except Exception as exc:  # noqa: BLE001
            msg = str(exc)
            print(f"  err {item_id}: {msg[:100]}")
            if "429" in msg:
                print("  rate limited — sleeping 25s")
                time.sleep(25)
            item["photoOk"] = False
        if cfg["key"] == "songs":
            item["mediaOk"] = bool(item.get("youtubeVideoId")) and bool(
                item.get("photoOk")
            )
        if i % 20 == 0:
            print(f"  {cfg['key']} {i}/{len(items)} ok={ok} fixed={fixed}")
            write_dataset(meta_path, data)
    data["count"] = len(items)
    write_dataset(meta_path, data)
    return ok, len(items) - ok


def main() -> None:
    only = None
    for arg in sys.argv[1:]:
        if arg.startswith("--only="):
            only = arg.split("=", 1)[1]
    for cfg in CATALOGS:
        if only and cfg["key"] != only:
            continue
        print(f"Enriching {cfg['key']}…")
        ok, bad = enrich_one(cfg)
        print(f"  done photoOk={ok} missing={bad}")


if __name__ == "__main__":
    main()
