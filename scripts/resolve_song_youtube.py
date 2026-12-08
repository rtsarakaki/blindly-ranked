#!/usr/bin/env python3
"""Fill scripts/song_youtube_cache.json with a playable YouTube id per extra song."""

from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import slugify  # noqa: E402
from songs_additions import EXTRA_SONGS  # noqa: E402

CACHE_PATH = ROOT / "scripts" / "song_youtube_cache.json"
REJECT = (
    "karaoke",
    "cover",
    "reaction",
    "tutorial",
    "nightcore",
    "slowed",
    "reverb",
    "8d",
    "tribute",
    "instrumental",
    "remix",
    "hour",
    "full album",
    "playlist",
    "aula de",
    "lesson",
)


def norm(value: str) -> str:
    text = unicodedata.normalize("NFKD", value)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def compact(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", norm(value))


def texts(node: object) -> str | None:
    if isinstance(node, dict):
        if isinstance(node.get("simpleText"), str):
            return node["simpleText"]
        runs = node.get("runs")
        if isinstance(runs, list):
            return "".join(str(run.get("text", "")) for run in runs if isinstance(run, dict))
    return None


def parse_duration(value: str | None) -> int:
    if not value:
        return 0
    parts = value.split(":")
    if not all(part.isdigit() for part in parts):
        return 0
    numbers = [int(part) for part in parts]
    if len(numbers) == 2:
        return numbers[0] * 60 + numbers[1]
    if len(numbers) == 3:
        return numbers[0] * 3600 + numbers[1] * 60 + numbers[2]
    return 0


def search(query: str) -> list[dict[str, str]]:
    body = {
        "context": {
            "client": {
                "clientName": "WEB",
                "clientVersion": "2.20240101.00.00",
                "hl": "en",
                "gl": "US",
            }
        },
        "query": query,
    }
    req = urllib.request.Request(
        "https://www.youtube.com/youtubei/v1/search?prettyPrint=false",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode())
    found: list[dict[str, str]] = []
    seen: set[str] = set()

    def walk(node: object) -> None:
        if isinstance(node, dict):
            video_id = node.get("videoId")
            if isinstance(video_id, str) and "title" in node and video_id not in seen:
                seen.add(video_id)
                found.append(
                    {
                        "id": video_id,
                        "title": texts(node.get("title")) or "",
                        "by": texts(node.get("longBylineText") or node.get("shortBylineText")) or "",
                        "length": texts(node.get("lengthText")) or "",
                    }
                )
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(data)
    return found


def title_matches(song_title: str, video_title: str) -> bool:
    tokens = [token for token in norm(song_title).split() if len(token) >= 3]
    if not tokens:
        tokens = [token for token in norm(song_title).split() if len(token) >= 2]
    blob = norm(video_title)
    return bool(tokens) and all(token in blob.split() for token in tokens)


def artist_matches(artist: str, video_title: str, channel: str) -> bool:
    blob = f"{video_title} {channel}"
    artist_compact = compact(artist)
    if artist_compact and len(artist_compact) <= 4 and artist_compact in compact(blob):
        return True
    tokens = [
        token
        for token in norm(artist).split()
        if token not in {"the", "and", "os", "as", "de", "da", "do", "dos", "das", "e"}
        and len(token) >= 3
    ]
    blob_tokens = set(norm(blob).split())
    return any(token in blob_tokens for token in tokens)


def score(song_title: str, artist: str, hit: dict[str, str]) -> int:
    duration = parse_duration(hit["length"])
    if duration < 80 or duration > 15 * 60:
        return -1
    video_title = hit["title"]
    lowered = video_title.lower()
    if any(word in lowered for word in REJECT):
        return -1
    if not title_matches(song_title, video_title):
        return -1
    if not artist_matches(artist, video_title, hit["by"]):
        return -1
    points = 50
    channel = hit["by"].lower()
    if "topic" in channel:
        points += 30
    if "vevo" in channel or "official" in lowered or "oficial" in lowered:
        points += 20
    if "live" in lowered or "ao vivo" in lowered:
        points -= 8
    if "lyric" in lowered or "letra" in lowered:
        points -= 6
    return points


def choose(title: str, artist: str) -> dict[str, str] | None:
    query = f"{title} {artist}"
    best: dict[str, str] | None = None
    best_score = 0
    for hit in search(query):
        points = score(title, artist, hit)
        if points > best_score:
            best = hit
            best_score = points
    return best


def main() -> None:
    cache: dict[str, str] = {}
    if CACHE_PATH.exists():
        loaded = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            cache = {str(key): str(value) for key, value in loaded.items() if value}
    missing = 0
    for title, artist, *_rest in EXTRA_SONGS:
        key = slugify(f"{title}-{artist}")
        if cache.get(key):
            continue
        try:
            hit = choose(title, artist)
        except Exception as err:  # noqa: BLE001 — keep going through the batch
            print(f"FAIL {title} — {artist}: {err}")
            missing += 1
            time.sleep(1.5)
            continue
        if hit is None:
            print(f"NONE {title} — {artist}")
            missing += 1
        else:
            cache[key] = hit["id"]
            print(f"OK {title} — {artist} | {hit['title']} | {hit['by']} | {hit['length']} | {hit['id']}")
        CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        time.sleep(0.35)
    print(f"cached={len(cache)} unresolved={missing}")


if __name__ == "__main__":
    main()
